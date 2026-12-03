"""Exchange-side stop-loss maintenance for open Perps positions.

Why this exists: the live path (``perps_live_execution_gateway``) only submits IOC/FOK
limit orders, so a position it opens has no protection on the exchange if this process
dies. This module keeps ONE stop-loss per open position on the exchange, and reports
every position it could not protect so the caller can close it.

What it does NOT do: it never opens or closes a position, never reads credentials, and
never calls ``cancel_all_orders`` or ``arm_auto_cancel`` (per the documentation, both can
remove stop orders). It only places a stop through ``place_position_tp_sl`` and cancels
orders by the id it remembers.

Evidence level: unit tests against a stateful fake session only. The SDK names and the
behaviours assumed below come from docs.polymarket.com/perps and have NOT been verified
against the real exchange (see ``live_bot/README_HE.md`` for the first-live-run checklist).

Rules enforced:
- A stop is only ever tightened (moved toward the entry), never loosened.
- A stop must sit inside half of the way from entry to the liquidation price, so the stop
  triggers before liquidation (and its extra fee). The exchange-reported liquidation price
  is used when present, otherwise ``1/leverage - maintenance_margin`` as a conservative cap.
- An unrecognised portfolio shape or a failed read raises ``ProtectionError``: unknown is
  never treated as "flat".
"""
from __future__ import annotations

import asyncio
import json
import os
import tempfile
from dataclasses import dataclass, field
from decimal import ROUND_DOWN, ROUND_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Mapping

REQUIRED_SESSION_METHODS = ("fetch_portfolio", "fetch_open_orders", "place_position_tp_sl", "cancel_order")
TRANSIENT_WORDS = (
    "503", "502", "504", "429", "timeout", "timed out", "unavailable", "connection",
    "temporar", "rate limit",
)
_ONE = Decimal(1)
_STATE_VERSION = 1


class ProtectionError(RuntimeError):
    """Raised when the account state cannot be trusted; the caller must not assume 'flat'."""


@dataclass(frozen=True)
class InstrumentSpec:
    instrument_id: int
    symbol: str
    tick_size: Decimal
    max_leverage: Decimal

    @property
    def maintenance_margin_rate(self) -> Decimal:
        # documented relation: MMR = 0.5 / max leverage
        return Decimal("0.5") / self.max_leverage


@dataclass(frozen=True)
class OpenPosition:
    instrument_id: int
    symbol: str
    size: Decimal  # signed: positive long, negative short
    entry_price: Decimal
    leverage: Decimal
    liquidation_price: Decimal | None

    @property
    def is_long(self) -> bool:
        return self.size > 0


@dataclass(frozen=True)
class PositionOutcome:
    instrument_id: int
    symbol: str
    status: str  # protected | placed | replaced | adopted | unprotected
    stop_price: Decimal | None = None
    order_id: str | None = None
    cause: str | None = None  # for unprotected: "transient" | "refused"
    note: str = ""


@dataclass
class ProtectionReport:
    outcomes: list[PositionOutcome] = field(default_factory=list)

    @property
    def unprotected(self) -> list[PositionOutcome]:
        return [o for o in self.outcomes if o.status == "unprotected"]

    @property
    def all_protected(self) -> bool:
        return not self.unprotected


def _g(obj: Any, *names: str, default: Any = None) -> Any:
    for name in names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]
        if hasattr(obj, name):
            return getattr(obj, name)
    return default


def _dec(value: Any, what: str) -> Decimal:
    try:
        out = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ProtectionError(f"{what}_not_a_decimal") from None
    if not out.is_finite():
        raise ProtectionError(f"{what}_not_finite")
    return out


def _is_transient(exc: BaseException) -> bool:
    text = f"{type(exc).__name__} {exc}".lower()
    return isinstance(exc, (asyncio.TimeoutError, ConnectionError)) or any(w in text for w in TRANSIENT_WORDS)


def _default_trigger_factory(price: str) -> Any:
    from polymarket import PerpsPositionTpSlTrigger  # lazy: tests and tooling run without the SDK

    return PerpsPositionTpSlTrigger(trigger_price=price)


async def read_open_positions(session: Any, timeout: float = 10.0) -> list[OpenPosition]:
    """Open positions from the account portfolio. Unknown is never reported as flat: any failure or
    unrecognised shape raises ``ProtectionError``."""
    try:
        portfolio = await asyncio.wait_for(session.fetch_portfolio(), timeout=timeout)
    except Exception as exc:  # noqa: BLE001 - any failure means "unknown", never "flat"
        raise ProtectionError(f"portfolio_unavailable:{type(exc).__name__}") from None
    margin, raw_positions = _g(portfolio, "margin"), _g(portfolio, "positions")
    if margin is None or raw_positions is None or _g(margin, "total_account_value") is None:
        raise ProtectionError("portfolio_shape_unrecognized")
    positions: list[OpenPosition] = []
    for raw in raw_positions:
        size = _dec(_g(raw, "size", default=0), "position_size")
        if size == 0:
            continue
        liq_raw = _g(raw, "liquidation_price")
        liq = None
        if liq_raw not in (None, "", "0", 0):
            liq = _dec(liq_raw, "liquidation_price")
        positions.append(OpenPosition(
            instrument_id=int(_g(raw, "instrument_id")),
            symbol=str(_g(raw, "symbol", default=_g(raw, "instrument_id"))),
            size=size,
            entry_price=_dec(_g(raw, "entry_price", default=0), "entry_price"),
            leverage=_dec(_g(raw, "leverage", default=1), "leverage"),
            liquidation_price=liq,
        ))
    return positions


class PerpsPositionProtector:
    def __init__(
        self,
        *,
        session: Any,
        state_path: str | Path,
        default_stop_pct: Decimal | str = Decimal("0.0075"),
        trigger_factory: Callable[[str], Any] | None = None,
        call_timeout_seconds: float = 10.0,
    ) -> None:
        missing = [m for m in REQUIRED_SESSION_METHODS if not callable(getattr(session, m, None))]
        if missing:
            raise ValueError("session lacks required methods: " + ",".join(missing))
        pct = Decimal(str(default_stop_pct))
        if not pct.is_finite() or not Decimal("0.0005") <= pct <= Decimal("0.25"):
            raise ValueError("default_stop_pct must be between 0.05% and 25%")
        if call_timeout_seconds <= 0:
            raise ValueError("call_timeout_seconds must be positive")
        self.session = session
        self.state_path = Path(state_path).expanduser()
        self.default_stop_pct = pct
        self.trigger_factory = trigger_factory or _default_trigger_factory
        self.timeout = float(call_timeout_seconds)
        self._stops: dict[int, dict[str, Any]] = {}
        self.state_was_reset = False
        self._load_state()

    # ------------------------------------------------------------------ state
    def _load_state(self) -> None:
        try:
            raw = json.loads(self.state_path.read_text(encoding="utf-8"))
            if raw.get("version") != _STATE_VERSION:
                raise ValueError("version")
            self._stops = {
                int(k): {"order_id": str(v["order_id"]), "price": Decimal(str(v["price"]))}
                for k, v in raw["stops"].items()
            }
        except FileNotFoundError:
            self._stops = {}
        except (ValueError, KeyError, TypeError, InvalidOperation, AttributeError):
            self._stops, self.state_was_reset = {}, True

    def _save_state(self) -> None:
        payload = {
            "version": _STATE_VERSION,
            "stops": {str(k): {"order_id": v["order_id"], "price": str(v["price"])} for k, v in self._stops.items()},
        }
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self.state_path.parent), prefix=f".{self.state_path.name}.", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(json.dumps(payload, sort_keys=True))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(tmp, self.state_path)
        finally:
            try:
                os.unlink(tmp)
            except FileNotFoundError:
                pass

    # ---------------------------------------------------------------- SDK I/O
    async def _call(self, coro: Any) -> Any:
        return await asyncio.wait_for(coro, timeout=self.timeout)

    async def _read_positions(self) -> list[OpenPosition]:
        return await read_open_positions(self.session, self.timeout)

    async def _listed_orders(self, instrument_id: int) -> list[Any] | None:
        try:
            result = await self._call(self.session.fetch_open_orders(instrument_id=instrument_id))
        except Exception:  # noqa: BLE001
            return None
        items = result if isinstance(result, (list, tuple)) else _g(result, "items", "orders", "data")
        return list(items) if items is not None else None

    async def _cancel(self, order_id: str) -> bool:
        try:
            await self._call(self.session.cancel_order(order_id=int(order_id) if order_id.isdigit() else order_id))
            return True
        except Exception:  # noqa: BLE001
            return False

    # ------------------------------------------------------------ stop maths
    @staticmethod
    def _round_toward_entry(price: Decimal, tick: Decimal, long_: bool) -> Decimal:
        # long stop sits below entry: rounding UP moves it toward entry (tighter); short is the mirror image
        return (price / tick).to_integral_value(ROUND_UP if long_ else ROUND_DOWN) * tick

    def desired_stop(
        self, pos: OpenPosition, spec: InstrumentSpec, intended: Decimal | None = None
    ) -> Decimal | None:
        """The stop this position should have, or None when it cannot be computed safely.

        A strategy-supplied ``intended`` stop is honoured only when it is tighter than the default and still
        valid after tick rounding; otherwise the default stop is used, so a position is never left bare
        just because a requested stop was unusable.
        """
        if intended is not None:
            tightened = self._compute_stop(pos, spec, intended)
            if tightened is not None:
                return tightened
        return self._compute_stop(pos, spec, None)

    def _compute_stop(
        self, pos: OpenPosition, spec: InstrumentSpec, intended: Decimal | None
    ) -> Decimal | None:
        if pos.entry_price <= 0 or pos.leverage <= 0 or spec.tick_size <= 0 or spec.max_leverage <= 0:
            return None
        long_ = pos.is_long
        cap = _ONE / pos.leverage - spec.maintenance_margin_rate  # fresh-position distance to liquidation
        distance = self.default_stop_pct
        if cap > 0:
            distance = min(distance, cap / 2)
        want = pos.entry_price * (_ONE - distance) if long_ else pos.entry_price * (_ONE + distance)
        if intended is not None and intended > 0:
            # a strategy may ask for a tighter stop; a looser request is ignored
            want = max(want, intended) if long_ else min(want, intended)
        liq = pos.liquidation_price
        if liq is not None and liq > 0 and ((long_ and liq < pos.entry_price) or (not long_ and liq > pos.entry_price)):
            half = abs(pos.entry_price - liq) / 2
            limit = pos.entry_price - half if long_ else pos.entry_price + half
            want = max(want, limit) if long_ else min(want, limit)
        want = self._round_toward_entry(want, spec.tick_size, long_)
        valid = 0 < want < pos.entry_price if long_ else want > pos.entry_price
        return want if valid else None

    @staticmethod
    def _at_least_as_tight(existing: Decimal, wanted: Decimal, long_: bool) -> bool:
        return existing >= wanted if long_ else existing <= wanted

    # -------------------------------------------------------------- main loop
    async def protect(
        self,
        instruments: Mapping[int, InstrumentSpec],
        intended_stops: Mapping[int, Decimal] | None = None,
    ) -> ProtectionReport:
        positions = await self._read_positions()
        open_ids = {p.instrument_id for p in positions}
        stale = [i for i in self._stops if i not in open_ids]
        for iid in stale:
            self._stops.pop(iid)
        if stale:
            self._save_state()
        report = ProtectionReport()
        for pos in positions:
            report.outcomes.append(await self._protect_one(pos, instruments.get(pos.instrument_id), intended_stops))
        return report

    async def _protect_one(
        self, pos: OpenPosition, spec: InstrumentSpec | None, intended_stops: Mapping[int, Decimal] | None
    ) -> PositionOutcome:
        iid, long_ = pos.instrument_id, pos.is_long

        def failed(cause: str, note: str, price: Decimal | None = None) -> PositionOutcome:
            return PositionOutcome(iid, pos.symbol, "unprotected", price, None, cause, note)

        if spec is None:
            return failed("refused", "unknown_instrument")
        want = self.desired_stop(pos, spec, (intended_stops or {}).get(iid))
        if want is None:
            return failed("refused", "stop_not_computable")

        remembered = self._stops.get(iid)
        listed = await self._listed_orders(iid)
        listed_ids = None if listed is None else {str(_g(o, "id", "order_id")) for o in listed}

        if remembered is not None and listed_ids is not None and remembered["order_id"] not in listed_ids:
            self._stops.pop(iid)  # our stop is gone from the exchange (triggered, cancelled, expired)
            self._save_state()
            remembered = None
        if remembered is not None:
            if self._at_least_as_tight(remembered["price"], want, long_):
                return PositionOutcome(iid, pos.symbol, "protected", remembered["price"], remembered["order_id"])
            if not await self._cancel(remembered["order_id"]):  # replace: one stop per instrument is allowed
                return failed("transient", "could_not_cancel_old_stop", want)
            self._stops.pop(iid)
            self._save_state()
            status = "replaced"
        else:
            adopted = self._adopt_listed_stop(listed, want, long_)
            if adopted is not None:
                self._stops[iid] = adopted
                self._save_state()
                return PositionOutcome(iid, pos.symbol, "adopted", adopted["price"], adopted["order_id"])
            status = "placed"

        last_cause, last_note = "refused", "placement_failed"
        for attempt in (1, 2):
            try:
                result = await self._call(self.session.place_position_tp_sl(
                    instrument_id=iid, stop_loss=self.trigger_factory(str(want))))
            except Exception as exc:  # noqa: BLE001
                last_cause = "transient" if _is_transient(exc) else "refused"
                last_note = f"{type(exc).__name__}"
                if last_cause == "transient" and attempt == 1:
                    continue  # one retry: a transient glitch should not close a healthy position
                break  # a refusal (e.g. mark already through the stop) will not change on retry
            stop = _g(result, "stop_loss")
            order_id = _g(stop, "order_id", "id") if stop is not None else None
            if order_id in (None, "") or _g(result, "error") or _g(result, "errors"):
                return failed("refused", "exchange_did_not_confirm_stop", want)
            self._stops[iid] = {"order_id": str(order_id), "price": want}
            self._save_state()  # the id must survive a crash right now, not at the end of the cycle
            return PositionOutcome(iid, pos.symbol, status, want, str(order_id))
        return failed(last_cause, last_note, want)

    @staticmethod
    def _adopt_listed_stop(listed: list[Any] | None, want: Decimal, long_: bool) -> dict[str, Any] | None:
        """If state was lost but a stop-like order for this instrument is on the exchange and is tight enough, keep it."""
        for order in listed or []:
            raw_trigger = _g(order, "trigger_price", "triggerPrice", "stop_price")
            order_id = _g(order, "id", "order_id")
            if raw_trigger in (None, "") or order_id in (None, ""):
                continue
            try:
                trigger = Decimal(str(raw_trigger))
            except InvalidOperation:
                continue
            if trigger.is_finite() and PerpsPositionProtector._at_least_as_tight(trigger, want, long_):
                return {"order_id": str(order_id), "price": trigger}
        return None
