"""Emergency reduce-only closer for open Perps positions.

Why this exists: ``live_bot.protection`` keeps a stop on every open position and reports the positions it
could not protect. A position without protection must not stay open, so this module closes it - and only
that. It never opens, adds to or flips a position.

How it stays small and safe:
- It does not talk to the exchange to place orders. Every order goes through the existing
  ``PerpsLiveExecutionGateway`` (enabled/armed/acknowledged flags, source-controlled release gate, geoblock,
  per-order notional cap, durable journal, submission lock). If any of those is closed the close is simply
  reported as ``blocked``; this module never bypasses the gateway and never loosens it.
- The only intents it can send are ``close_long`` / ``close_short`` (reduce-only IOC), derived from the sign
  of the position it has just read from the account, never from a cached view.
- Slices are capped by the gateway's own notional cap (a winning position can exceed it in dollars), and
  never exceed what is left of the position.
- The close approval it hands the gateway is *self-issued and labelled as such*
  (``risk_source = "emergency_reduce_only_closer"``). That is acceptable only because a reduce-only close cannot
  add risk; it is not an independent risk sign-off and must never be reused for entries.
- Unknown is never "done": an unreadable portfolio, an unclear order outcome or a non-terminal order stops the
  closer for that instrument and is reported for manual review. It never retries an order whose outcome is
  unknown (the gateway forbids automatic retry too).

Evidence level: unit tests against a stateful fake exchange behind the REAL gateway, journal and reconciler.
Nothing here has run against the real exchange.
"""
from __future__ import annotations

import asyncio
import json
import os
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import ROUND_DOWN, ROUND_UP, Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Awaitable, Callable, Iterable

from live_bot.protection import OpenPosition, ProtectionError, ProtectionReport, read_open_positions
from perps_live_execution_gateway import POSITION_SIDES

RISK_SOURCE = "emergency_reduce_only_closer"

# gateway outcomes where an order may or may not exist on the exchange: never resubmit automatically
_UNKNOWN_EXECUTIONS = frozenset({"submission_outcome_unknown", "acknowledgement_unresolved"})
_UNKNOWN_STATES = frozenset({"submission_unknown", "submission_pending", "manual_review", "journal_state_missing"})
_TERMINAL_STATES = frozenset({"filled", "partially_filled", "cancelled", "rejected"})


class CloserError(RuntimeError):
    pass


@dataclass(frozen=True)
class Quote:
    best_bid: Decimal
    best_ask: Decimal
    observed_at: datetime  # timezone-aware
    tick_size: Decimal
    quantity_step: Decimal


QuoteSource = Callable[[int], Awaitable[Quote]]


@dataclass(frozen=True)
class CloseOutcome:
    instrument_id: int
    symbol: str
    status: str  # closed | already_flat | partial | blocked | unknown | failed
    reason: str
    slices: int = 0
    closed_quantity: Decimal = Decimal(0)
    remaining_quantity: Decimal | None = None  # None when the position could not be read
    client_order_ids: tuple[str, ...] = ()


@dataclass
class CloseReport:
    outcomes: list[CloseOutcome] = field(default_factory=list)

    @property
    def all_flat(self) -> bool:
        return all(o.status in ("closed", "already_flat") for o in self.outcomes)

    @property
    def needs_manual_review(self) -> list[CloseOutcome]:
        return [o for o in self.outcomes if o.status not in ("closed", "already_flat")]


def _round_to(value: Decimal, step: Decimal, rounding: str) -> Decimal:
    return (value / step).to_integral_value(rounding) * step


def _plain(value: Decimal) -> str:
    text = format(value.normalize(), "f")
    return text if "." not in text else text.rstrip("0").rstrip(".") or "0"


class EmergencyCloser:
    def __init__(
        self,
        *,
        gateway: Any,
        session: Any,
        quote_source: QuoteSource,
        max_slippage_pct: Decimal | str = Decimal("0.01"),
        max_quote_age_seconds: float = 10.0,
        max_attempts_per_instrument: int = 3,
        max_slices_per_instrument: int = 12,
        call_timeout_seconds: float = 10.0,
        audit_path: str | Path | None = None,
        now_provider: Callable[[], datetime] | None = None,
        id_factory: Callable[[], str] | None = None,
    ) -> None:
        if not callable(getattr(gateway, "submit_limit_order", None)):
            raise ValueError("gateway must expose submit_limit_order")
        if not callable(getattr(session, "fetch_portfolio", None)):
            raise ValueError("session must expose fetch_portfolio")
        if not callable(quote_source):
            raise ValueError("quote_source must be callable")
        cap = getattr(gateway, "max_order_notional_usd", None)
        if not isinstance(cap, Decimal) or cap <= 0:
            raise ValueError("gateway must expose a positive Decimal max_order_notional_usd")
        slip = Decimal(str(max_slippage_pct))
        if not slip.is_finite() or not Decimal("0.001") <= slip <= Decimal("0.05"):
            raise ValueError("max_slippage_pct must be between 0.1% and 5%")
        if not 0.5 <= float(max_quote_age_seconds) <= 30:
            raise ValueError("max_quote_age_seconds must be between 0.5 and 30")
        if not 1 <= max_attempts_per_instrument <= 10:
            raise ValueError("max_attempts_per_instrument must be between 1 and 10")
        if not 1 <= max_slices_per_instrument <= 50:
            raise ValueError("max_slices_per_instrument must be between 1 and 50")
        if call_timeout_seconds <= 0:
            raise ValueError("call_timeout_seconds must be positive")
        self.gateway = gateway
        self.session = session
        self.quote_source = quote_source
        self.max_slippage_pct = slip
        self.max_quote_age_seconds = float(max_quote_age_seconds)
        self.max_attempts = int(max_attempts_per_instrument)
        self.max_slices = int(max_slices_per_instrument)
        self.timeout = float(call_timeout_seconds)
        self.audit_path = Path(audit_path).expanduser() if audit_path else None
        self.now_provider = now_provider or (lambda: datetime.now(timezone.utc))
        self.id_factory = id_factory or (lambda: uuid.uuid4().hex)
        self._lock = asyncio.Lock()  # one emergency close at a time; the gateway has a file lock as well

    # ------------------------------------------------------------------ public
    async def close_unprotected(self, report: ProtectionReport, *, reason: str = "stop_not_placed") -> CloseReport:
        return await self.close_positions([o.instrument_id for o in report.unprotected], reason=reason)

    async def close_positions(self, instrument_ids: Iterable[int], *, reason: str) -> CloseReport:
        ids = list(dict.fromkeys(instrument_ids))  # unique, order kept
        result = CloseReport()
        async with self._lock:
            for instrument_id in ids:
                result.outcomes.append(await self._close_one(instrument_id, reason))
        return result

    # ----------------------------------------------------------------- helpers
    def _now(self) -> datetime:
        current = self.now_provider()
        if not isinstance(current, datetime) or current.tzinfo is None or current.utcoffset() is None:
            raise CloserError("clock_unavailable")
        return current.astimezone(timezone.utc)

    def _audit(self, record: dict[str, Any]) -> None:
        if self.audit_path is None:
            return
        try:
            self.audit_path.parent.mkdir(parents=True, exist_ok=True)
            line = json.dumps({"at": self._now().isoformat(), **record}, sort_keys=True, default=str)
            with open(self.audit_path, "a", encoding="utf-8") as handle:
                handle.write(line + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        except Exception:  # noqa: BLE001 - the audit trail must never stop a risk-reducing close
            pass

    async def _position(self, instrument_id: int) -> OpenPosition | None:
        positions = await read_open_positions(self.session, self.timeout)  # raises ProtectionError if unknown
        for position in positions:
            if position.instrument_id == instrument_id:
                return position
        return None

    def _limit_price(self, quote: Quote, long_: bool) -> Decimal:
        if long_:  # selling to close: accept down to bid - slippage, rounded DOWN to the tick
            return _round_to(quote.best_bid * (1 - self.max_slippage_pct), quote.tick_size, ROUND_DOWN)
        return _round_to(quote.best_ask * (1 + self.max_slippage_pct), quote.tick_size, ROUND_UP)

    def _check_quote(self, quote: Any, now: datetime) -> str | None:
        if not isinstance(quote, Quote):
            return "quote_invalid"
        try:
            values = (quote.best_bid, quote.best_ask, quote.tick_size, quote.quantity_step)
            if not all(isinstance(v, Decimal) and v.is_finite() and v > 0 for v in values):
                return "quote_invalid"
            if quote.best_bid >= quote.best_ask:
                return "quote_crossed_or_locked"
            if quote.observed_at.tzinfo is None or quote.observed_at.utcoffset() is None:
                return "quote_invalid"
            age = (now - quote.observed_at.astimezone(timezone.utc)).total_seconds()
        except (AttributeError, TypeError, InvalidOperation):
            return "quote_invalid"
        if age < -2 or age > self.max_quote_age_seconds:
            return "quote_stale"
        return None

    def _risk_approval(
        self, *, instrument_id: int, side: str, intent: str, quantity: Decimal, price: Decimal,
        notional: Decimal, now: datetime, reason: str, order_no: int,
    ) -> dict[str, Any]:
        stamp = now.strftime("%Y%m%dT%H%M%S%fZ")
        return {
            "approved": True,
            "risk_source": RISK_SOURCE,  # self-issued: valid for reduce-only closes only
            "close_reason": reason,
            "risk_approval_id": f"emergency-close-{instrument_id}-{stamp}-{order_no}",
            "risk_snapshot_id": f"emergency-close-snapshot-{instrument_id}-{stamp}",
            "strategy_signal_id": f"emergency-close-signal-{instrument_id}-{reason}",
            "instrument_id": instrument_id,
            "side": side.lower(),
            "position_intent": intent,
            "time_in_force": "ioc",
            "quantity": _plain(quantity),
            "limit_price": _plain(price),
            "order_notional_usd": _plain(notional),
            "max_notional_usd": _plain(notional),
            "required_initial_margin_usd": "0",  # a reduce-only close reserves no margin
            "captured_at": now.isoformat(),
        }

    # -------------------------------------------------------------------- core
    async def _close_one(self, instrument_id: int, reason: str) -> CloseOutcome:
        symbol = str(instrument_id)
        original: Decimal | None = None
        remaining: Decimal | None = None
        order_ids: list[str] = []
        slices = attempts_without_progress = 0

        def outcome(status: str, why: str) -> CloseOutcome:
            closed = (original - remaining) if original is not None and remaining is not None else Decimal(0)
            self._audit({"event": "outcome", "instrument_id": instrument_id, "status": status, "reason": why,
                         "slices": slices, "remaining": None if remaining is None else str(remaining)})
            return CloseOutcome(instrument_id, symbol, status, why, slices, closed, remaining, tuple(order_ids))

        while True:
            try:
                position = await self._position(instrument_id)
            except ProtectionError as exc:
                return outcome("unknown", str(exc))
            if position is None:
                remaining = Decimal(0)
                return outcome("closed" if slices else "already_flat", "position_flat_on_exchange")
            symbol = position.symbol
            size = abs(position.size)
            if original is None:
                original = size
            remaining = size
            long_ = position.is_long
            if slices >= self.max_slices:
                return outcome("partial", "max_slices_reached")
            if attempts_without_progress >= self.max_attempts:
                return outcome("failed", "no_progress_after_attempts")

            try:
                now = self._now()
                quote = await asyncio.wait_for(self.quote_source(instrument_id), timeout=self.timeout)
            except Exception as exc:  # noqa: BLE001
                return outcome("blocked", f"quote_unavailable:{type(exc).__name__}")
            problem = self._check_quote(quote, now)
            if problem is not None:
                return outcome("blocked", problem)

            price = self._limit_price(quote, long_)
            if price <= 0:
                return outcome("blocked", "limit_price_not_positive")
            cap_quantity = _round_to(self.gateway.max_order_notional_usd / price, quote.quantity_step, ROUND_DOWN)
            whole = _round_to(size, quote.quantity_step, ROUND_DOWN)
            # dust below one quantity step: send exactly what is left and let the venue decide
            quantity = size if whole == 0 else min(whole, cap_quantity)
            if quantity <= 0:
                return outcome("blocked", "slice_below_quantity_step")
            notional = quantity * price
            if notional > self.gateway.max_order_notional_usd:
                return outcome("blocked", "slice_exceeds_gateway_cap")

            intent = "close_long" if long_ else "close_short"
            side = POSITION_SIDES[intent]
            client_order_id = self.id_factory()
            order_ids.append(client_order_id)
            slices += 1
            approval = self._risk_approval(
                instrument_id=instrument_id, side=side, intent=intent, quantity=quantity, price=price,
                notional=notional, now=now, reason=reason, order_no=slices,
            )
            self._audit({"event": "submit", "instrument_id": instrument_id, "intent": intent,
                         "quantity": str(quantity), "limit_price": str(price), "client_order_id": client_order_id,
                         "reason": reason})
            try:
                result = await self.gateway.submit_limit_order(
                    instrument_id=instrument_id, quantity=quantity, position_intent=intent, limit_price=price,
                    risk_decision=approval, time_in_force="ioc", client_order_id=client_order_id, now=now,
                )
            except asyncio.CancelledError:
                raise
            except Exception as exc:  # noqa: BLE001
                return outcome("unknown", f"gateway_raised:{type(exc).__name__}")
            if not isinstance(result, dict):
                return outcome("unknown", "gateway_result_unrecognised")
            self._audit({"event": "gateway_result", "instrument_id": instrument_id,
                         "client_order_id": client_order_id, "state": result.get("state"),
                         "reason_code": result.get("reason_code"), "execution": result.get("execution")})

            if not result.get("order_placement_attempted"):
                # a gate refused it before anything was sent: nothing to reconcile, nothing to retry
                return outcome("blocked", f"gateway:{result.get('reason_code')}")
            state = str(result.get("state") or "")
            unclear = None
            if result.get("execution") in _UNKNOWN_EXECUTIONS or state in _UNKNOWN_STATES:
                unclear = f"order_outcome_unknown:{result.get('reason_code') or state}"
            elif state not in _TERMINAL_STATES:
                unclear = f"order_not_terminal:{state or 'missing'}"
            if unclear is not None:
                # Never resubmit after an unclear order. The account is the only truth: if the position is
                # gone the close worked (a lost response is not a failed order); otherwise stop and report.
                try:
                    after = await self._position(instrument_id)
                except ProtectionError:
                    return outcome("unknown", unclear)
                if after is None:
                    remaining = Decimal(0)
                    return outcome("closed", f"flat_after_unclear_order:{unclear}")
                remaining = abs(after.size)
                return outcome("unknown", unclear)

            # ground truth is the account, not the order state: loop re-reads the position
            try:
                after = await self._position(instrument_id)
            except ProtectionError as exc:
                return outcome("unknown", str(exc))
            after_size = Decimal(0) if after is None else abs(after.size)
            if after is not None and after.is_long != long_:
                remaining = after_size
                return outcome("unknown", "position_direction_changed_during_close")
            if after_size < size:
                attempts_without_progress = 0
            else:
                attempts_without_progress += 1
            remaining = after_size
            if after_size == 0:
                return outcome("closed", "position_flat_on_exchange")


def public_quote_source(provider: Any | None = None) -> QuoteSource:
    """A QuoteSource backed by the public Perps market-data provider (no credentials, read-only)."""
    if provider is None:
        from perps_market_data import PerpsPublicMarketDataProvider

        provider = PerpsPublicMarketDataProvider(market_limit=1, max_age_seconds=10.0, depth=10)

    async def source(instrument_id: int) -> Quote:
        snapshots = await asyncio.to_thread(provider.load, priority_instrument_ids=[instrument_id])
        for snap in snapshots:
            instrument, book = snap["instrument"], snap["book"]
            if int(instrument["instrument_id"]) != instrument_id:
                continue
            return Quote(
                best_bid=Decimal(book["best_bid"]),
                best_ask=Decimal(book["best_ask"]),
                observed_at=datetime.fromisoformat(book["timestamp"]),
                tick_size=Decimal(1).scaleb(-int(instrument["price_decimals"])),
                quantity_step=Decimal(1).scaleb(-int(instrument["quantity_decimals"])),
            )
        raise CloserError("instrument_not_in_public_snapshot")

    return source
