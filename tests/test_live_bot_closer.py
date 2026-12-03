"""Emergency closer tests: the REAL gateway, journal and reconciler run against a stateful fake exchange."""
from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from decimal import ROUND_DOWN, Decimal
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from live_bot.closer import (
    RISK_SOURCE, CloserError, EmergencyCloser, Quote, public_quote_source,
)
from live_bot.protection import PositionOutcome, ProtectionReport
from perps_live_execution_gateway import LIVE_ACKNOWLEDGEMENT, PerpsLiveExecutionGateway
from perps_order_journal import PerpsOrderJournal
from perps_sdk_reconciler import PerpsSdkReconciler

NOW = datetime(2026, 12, 3, 8, 0, tzinfo=timezone.utc)
D = Decimal


class _Fills:
    def __init__(self, rows):
        self.rows = rows

    def __aiter__(self):
        async def gen():
            for row in self.rows:
                yield row
        return gen()


class FakeExchange:
    """Account session with a signed position per instrument; IOC orders fill by a scripted fraction."""

    def __init__(self, positions):
        self.positions = {k: D(v) for k, v in positions.items()}
        self.fill_script: list[Decimal] = []
        self.place_calls: list[dict] = []
        self.orders: dict = {}
        self.fills: list = []
        self.portfolio_error: Exception | None = None
        self.place_error: Exception | None = None
        self.remote_status_override: str | None = None
        self.on_place = None
        self._order_id = 100

    async def fetch_portfolio(self):
        await asyncio.sleep(0)  # a real network call yields to the event loop
        if self.portfolio_error is not None:
            raise self.portfolio_error
        rows = [
            SimpleNamespace(instrument_id=i, symbol=f"SYM{i}", size=str(s), entry_price="2000",
                            leverage="2", liquidation_price="0")
            for i, s in self.positions.items() if s != 0
        ]
        return SimpleNamespace(margin=SimpleNamespace(total_account_value="1000"), positions=rows)

    async def place_order(self, **kw):
        await asyncio.sleep(0)
        self.place_calls.append(kw)
        if self.on_place:
            self.on_place()
        if self.place_error is not None:
            raise self.place_error
        iid, qty, side = kw["instrument_id"], D(str(kw["quantity"])), kw["side"].lower()
        fraction = self.fill_script.pop(0) if self.fill_script else D(1)
        pos = self.positions.get(iid, D(0))
        reduces = (side == "sell" and pos > 0) or (side == "buy" and pos < 0)
        if kw["reduce_only"] and not reduces:
            fill, status = D(0), "reduce_only_invalid"
        else:
            fill = (qty * fraction).quantize(D("0.0001"), ROUND_DOWN)
            if kw["reduce_only"]:
                fill = min(fill, abs(pos))
            status = "filled" if fill == qty else ("partially_filled" if fill > 0 else "ioc_no_fill")
        self.positions[iid] = pos - fill if side == "sell" else pos + fill
        self._order_id += 1
        remote = SimpleNamespace(
            id=self._order_id, instrument_id=iid, side=side, quantity=str(qty), filled_quantity=str(fill),
            resting_quantity="0", status=self.remote_status_override or status,
            client_order_id=kw["client_order_id"], created_at=NOW, updated_at=NOW + timedelta(seconds=1),
        )
        if self.remote_status_override == "accepted":
            remote.resting_quantity, remote.filled_quantity = str(qty), "0"
        self.orders[kw["client_order_id"]] = (remote,)
        if fill > 0:
            self.fills.append(SimpleNamespace(order_id=self._order_id, instrument_id=iid,
                                              quantity=str(fill), price=str(kw["price"])))
        return SimpleNamespace(order=SimpleNamespace(id=self._order_id, client_order_id=kw["client_order_id"]))

    async def fetch_orders(self, *, client_order_id):
        return self.orders.get(client_order_id, ())

    def list_fills(self, **kwargs):
        return _Fills(self.fills)


class Counter:
    def __init__(self, report):
        self.report, self.calls = report, 0

    async def run(self, *, now=None):
        self.calls += 1
        return self.report

    async def arm_once(self, *, now=None):
        self.calls += 1
        return self.report


class QuoteBox:
    def __init__(self):
        self.quote = Quote(D("1999.9"), D("2000.1"), NOW, D("0.1"), D("0.0001"))
        self.error: Exception | None = None
        self.calls = 0

    async def __call__(self, instrument_id):
        self.calls += 1
        if self.error:
            raise self.error
        return self.quote


class CloserTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.journal = PerpsOrderJournal(self.root / "j.sqlite3")
        self.exchange = FakeExchange({17: "0.03"})
        self.preflight = Counter({"read_only_preflight_passed": True})
        self.guard = Counter({"state": "armed"})
        self.quotes = QuoteBox()
        gate = patch("perps_live_execution_gateway.evaluate_perps_live_release_gate",
                     return_value={"eligible_for_separate_gateway_review": True})
        gate.start()
        self.addCleanup(gate.stop)
        self.kill = self.root / "kill.json"

    def gateway(self, **over):
        opts = dict(
            session=self.exchange, journal=self.journal,
            reconciler=PerpsSdkReconciler(journal=self.journal, session=self.exchange),
            account_preflight=self.preflight, auto_cancel_guard=self.guard, enabled=True, manually_armed=True,
            dry_run=False, acknowledgement=LIVE_ACKNOWLEDGEMENT, kill_switch_path=self.kill,
            submission_lock_path=self.root / "lock", max_order_notional_usd="25", now_provider=lambda: NOW,
            geoblock_checker=lambda: {"verified": True, "blocked": False, "country": "IL", "region": "TA",
                                      "checked_at_utc": NOW.isoformat(), "ip_redacted": True},
        )
        opts.update(over)
        return PerpsLiveExecutionGateway(**opts)

    def closer(self, gateway=None, **over):
        opts = dict(gateway=gateway or self.gateway(), session=self.exchange, quote_source=self.quotes,
                    now_provider=lambda: NOW, audit_path=self.root / "audit.jsonl")
        opts.update(over)
        return EmergencyCloser(**opts)

    # ------------------------------------------------------------- happy paths
    async def test_closes_a_long_in_reduce_only_slices_under_the_gateway_cap(self):
        report = await self.closer().close_positions([17], reason="stop_not_placed")
        outcome = report.outcomes[0]
        self.assertEqual((outcome.status, outcome.slices), ("closed", 3))
        self.assertEqual(outcome.closed_quantity, D("0.03"))
        self.assertTrue(report.all_flat)
        self.assertEqual(self.exchange.positions[17], D(0))
        quantities = [D(str(c["quantity"])) for c in self.exchange.place_calls]
        self.assertEqual(quantities, [D("0.0126"), D("0.0126"), D("0.0048")])
        for call in self.exchange.place_calls:
            self.assertTrue(call["reduce_only"])
            self.assertEqual(call["side"].lower(), "sell")
            self.assertEqual(call["time_in_force"], "ioc")
            self.assertLessEqual(D(str(call["quantity"])) * D(str(call["price"])), D(25))
            self.assertEqual(D(str(call["price"])), D("1979.9"))  # bid 1999.9 less 1%, rounded down to the tick

    async def test_closes_a_short_with_a_buy_priced_above_the_ask_rounded_up(self):
        self.exchange.positions = {17: D("-0.01")}
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "closed")
        call = self.exchange.place_calls[0]
        self.assertEqual((call["side"].lower(), call["reduce_only"]), ("buy", True))
        self.assertEqual(D(str(call["price"])), D("2020.2"))  # 2000.1 * 1.01 = 2020.101 rounded UP to 0.1 -> 2020.2

    async def test_entry_only_gates_are_not_consulted_and_kill_switch_does_not_trap_a_close(self):
        self.kill.write_text("{}")
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "closed")
        self.assertEqual((self.preflight.calls, self.guard.calls), (0, 0))

    async def test_flat_account_places_no_order(self):
        self.exchange.positions = {}
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.slices), ("already_flat", 0))
        self.assertEqual(self.exchange.place_calls, [])

    async def test_only_the_requested_instruments_are_touched(self):
        self.exchange.positions = {17: D("0.01"), 18: D("0.01")}
        report = ProtectionReport(outcomes=[
            PositionOutcome(17, "A", "unprotected", None, None, "refused", "x"),
            PositionOutcome(18, "B", "protected", D("1900"), "9"),
        ])
        result = await self.closer().close_unprotected(report)
        self.assertEqual([o.instrument_id for o in result.outcomes], [17])
        self.assertEqual(self.exchange.positions, {17: D(0), 18: D("0.01")})
        self.assertEqual((await self.closer().close_unprotected(ProtectionReport())).outcomes, [])

    async def test_duplicate_instrument_ids_are_closed_once(self):
        report = await self.closer().close_positions([17, 17], reason="r")
        self.assertEqual(len(report.outcomes), 1)

    # ------------------------------------------------------- partial progress
    async def test_partial_fills_continue_until_flat_and_progress_resets_the_attempt_counter(self):
        self.exchange.positions = {17: D("0.0126")}
        self.exchange.fill_script = [D("0.5"), D("0"), D("0.5"), D("0"), D("1")]
        outcome = (await self.closer(max_attempts_per_instrument=2).close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "closed")
        self.assertEqual(self.exchange.positions[17], D(0))

    async def test_no_fill_stops_after_the_attempt_budget_and_never_loops(self):
        self.exchange.fill_script = [D(0)] * 10
        outcome = (await self.closer(max_attempts_per_instrument=3).close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("failed", "no_progress_after_attempts"))
        self.assertEqual(len(self.exchange.place_calls), 3)
        self.assertEqual(outcome.remaining_quantity, D("0.03"))

    async def test_slice_budget_is_a_hard_bound(self):
        self.exchange.positions = {17: D("0.06")}
        outcome = (await self.closer(max_slices_per_instrument=2).close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason, outcome.slices), ("partial", "max_slices_reached", 2))
        self.assertEqual(len(self.exchange.place_calls), 2)

    async def test_never_sends_more_than_the_position_even_when_quote_moves(self):
        self.exchange.positions = {17: D("0.0049")}
        await self.closer().close_positions([17], reason="r")
        for call in self.exchange.place_calls:
            self.assertLessEqual(D(str(call["quantity"])), D("0.0049"))

    async def test_dust_below_one_step_is_sent_as_is(self):
        self.exchange.positions = {17: D("0.00005")}
        self.quotes.quote = Quote(D("1999.9"), D("2000.1"), NOW, D("0.1"), D("0.0001"))
        await self.closer().close_positions([17], reason="r")
        self.assertEqual(D(str(self.exchange.place_calls[0]["quantity"])), D("0.00005"))

    # ----------------------------------------------------------- fail closed
    async def test_unreadable_portfolio_is_unknown_and_places_nothing(self):
        self.exchange.portfolio_error = ConnectionError("down")
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "unknown")
        self.assertIsNone(outcome.remaining_quantity)
        self.assertEqual(self.exchange.place_calls, [])

    async def test_quote_problems_block_without_an_order(self):
        cases = {
            "quote_stale": Quote(D("1999.9"), D("2000.1"), NOW - timedelta(seconds=60), D("0.1"), D("0.0001")),
            "quote_crossed_or_locked": Quote(D("2001"), D("2000"), NOW, D("0.1"), D("0.0001")),
            "quote_invalid": Quote(D("0"), D("2000"), NOW, D("0.1"), D("0.0001")),
        }
        for expected, quote in cases.items():
            self.quotes.quote = quote
            outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
            self.assertEqual((outcome.status, outcome.reason), ("blocked", expected), expected)
        self.quotes.quote = "not a quote"
        self.assertEqual((await self.closer().close_positions([17], reason="r")).outcomes[0].reason, "quote_invalid")
        self.quotes.error = TimeoutError("slow")
        reason = (await self.closer().close_positions([17], reason="r")).outcomes[0].reason
        self.assertTrue(reason.startswith("quote_unavailable"))
        self.assertEqual(self.exchange.place_calls, [])

    async def test_a_closed_gateway_blocks_and_nothing_is_sent(self):
        for override, expected in (
            ({"enabled": False}, "live_execution_not_explicitly_enabled_and_armed"),
            ({"manually_armed": False}, "live_execution_not_explicitly_enabled_and_armed"),
            ({"geoblock_checker": lambda: {"verified": True, "blocked": True, "country": "US", "region": "NY",
                                           "checked_at_utc": NOW.isoformat(), "ip_redacted": True}}, None),
        ):
            outcome = (await self.closer(self.gateway(**override)).close_positions([17], reason="r")).outcomes[0]
            self.assertEqual(outcome.status, "blocked")
            if expected:
                self.assertEqual(outcome.reason, f"gateway:{expected}")
        self.assertEqual(self.exchange.place_calls, [])

    async def test_release_gate_closed_blocks(self):
        with patch("perps_live_execution_gateway.evaluate_perps_live_release_gate",
                   return_value={"eligible_for_separate_gateway_review": False}):
            outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.reason, "gateway:source_controlled_perps_release_gate_closed")
        self.assertEqual(self.exchange.place_calls, [])

    async def test_a_gateway_notional_cap_is_respected_by_slicing_not_bypassed(self):
        self.exchange.positions = {17: D("0.04")}
        outcome = (await self.closer(self.gateway(max_order_notional_usd="5")).close_positions([17], reason="r")
                   ).outcomes[0]
        self.assertEqual(outcome.status, "partial")  # 12 slices of <= $5 cannot cover $80: reported, not forced
        for call in self.exchange.place_calls:
            self.assertLessEqual(D(str(call["quantity"])) * D(str(call["price"])), D(5))

    async def test_a_slice_smaller_than_one_quantity_step_is_blocked(self):
        self.exchange.positions = {17: D("3")}
        self.quotes.quote = Quote(D("1999.9"), D("2000.1"), NOW, D("0.1"), D("1"))  # whole units only: $25 < 1 unit
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("blocked", "slice_below_quantity_step"))
        self.assertEqual(self.exchange.place_calls, [])

    async def test_dust_that_still_exceeds_the_gateway_cap_is_blocked_not_forced(self):
        self.quotes.quote = Quote(D("1999.9"), D("2000.1"), NOW, D("0.1"), D("1"))  # position 0.03 < one step
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("blocked", "slice_exceeds_gateway_cap"))
        self.assertEqual(self.exchange.place_calls, [])

    # ------------------------------------------------- unclear order outcomes
    async def test_a_lost_response_is_never_resubmitted(self):
        self.exchange.place_error = TimeoutError("lost")
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "unknown")
        self.assertTrue(outcome.reason.startswith("order_outcome_unknown"))
        self.assertEqual(len(self.exchange.place_calls), 1)
        self.assertEqual(outcome.remaining_quantity, D("0.03"))

    async def test_a_lost_response_for_an_order_that_did_fill_is_recognised_from_the_account(self):
        self.exchange.positions = {17: D("0.01")}

        def fill_then_fail():
            self.exchange.positions[17] = D(0)  # the venue executed it; only the answer was lost
            self.exchange.place_error = TimeoutError("lost")

        self.exchange.on_place = fill_then_fail
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "closed")
        self.assertTrue(outcome.reason.startswith("flat_after_unclear_order"))
        self.assertEqual(len(self.exchange.place_calls), 1)

    async def test_an_order_that_stays_open_is_not_resubmitted(self):
        self.exchange.remote_status_override = "accepted"
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "unknown")
        self.assertTrue(outcome.reason.startswith("order_not_terminal"))
        self.assertEqual(len(self.exchange.place_calls), 1)

    async def test_a_gateway_exception_is_unknown_not_a_crash(self):
        gateway = self.gateway()

        async def boom(**kwargs):
            raise RuntimeError("bug")

        gateway.submit_limit_order = boom
        outcome = (await self.closer(gateway).close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("unknown", "gateway_raised:RuntimeError"))

    async def test_a_position_that_flips_direction_mid_close_stops_the_closer(self):
        self.exchange.positions = {17: D("0.01")}
        self.exchange.on_place = lambda: self.exchange.positions.__setitem__(17, D("-0.02"))
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("unknown", "position_direction_changed_during_close"))
        self.assertEqual(outcome.remaining_quantity, D("0.02"))
        self.assertEqual(len(self.exchange.place_calls), 1)

    async def test_portfolio_failure_after_an_order_is_unknown_not_flat(self):
        self.exchange.on_place = lambda: setattr(self.exchange, "portfolio_error", ConnectionError("down"))
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(outcome.status, "unknown")

    # ------------------------------------------------- approval and audit trail
    async def test_the_self_issued_approval_is_labelled_bound_and_reduce_only(self):
        gateway = self.gateway()
        seen = []
        real = gateway.submit_limit_order

        async def spy(**kwargs):
            seen.append(kwargs)
            return await real(**kwargs)

        gateway.submit_limit_order = spy
        self.exchange.positions = {17: D("0.01")}
        await self.closer(gateway).close_positions([17], reason="stop_not_placed")
        call = seen[0]
        approval = call["risk_decision"]
        self.assertEqual(call["position_intent"], "close_long")
        self.assertEqual(approval["risk_source"], RISK_SOURCE)
        self.assertEqual(approval["close_reason"], "stop_not_placed")
        self.assertIs(approval["approved"], True)
        self.assertEqual(approval["required_initial_margin_usd"], "0")
        self.assertEqual(approval["captured_at"], NOW.isoformat())
        self.assertEqual(D(approval["quantity"]), D(str(call["quantity"])))
        self.assertEqual(D(approval["limit_price"]), D(str(call["limit_price"])))
        self.assertEqual(D(approval["order_notional_usd"]), D(str(call["quantity"])) * D(str(call["limit_price"])))
        self.assertTrue(call["client_order_id"] and len(call["client_order_id"]) == 32)

    async def test_the_closer_can_only_ever_send_close_intents(self):
        self.exchange.positions = {17: D("0.02"), 18: D("-0.02")}
        gateway = self.gateway()
        intents = []
        real = gateway.submit_limit_order

        async def spy(**kwargs):
            intents.append(kwargs["position_intent"])
            return await real(**kwargs)

        gateway.submit_limit_order = spy
        await self.closer(gateway).close_positions([17, 18], reason="r")
        self.assertTrue(intents)
        self.assertTrue(set(intents) <= {"close_long", "close_short"})
        self.assertEqual(set(intents), {"close_long", "close_short"})

    async def test_every_order_is_journalled_by_the_gateway_with_unique_ids(self):
        outcome = (await self.closer().close_positions([17], reason="r")).outcomes[0]
        self.assertEqual(len(set(outcome.client_order_ids)), 3)
        for client_id in outcome.client_order_ids:
            self.assertEqual(self.journal.get_intent(client_id)["status"], "filled")

    async def test_audit_log_records_submissions_and_outcome(self):
        await self.closer().close_positions([17], reason="r")
        rows = [json.loads(line) for line in (self.root / "audit.jsonl").read_text().splitlines()]
        events = [row["event"] for row in rows]
        self.assertEqual(events.count("submit"), 3)
        self.assertEqual(events[-1], "outcome")
        self.assertEqual(rows[-1]["status"], "closed")

    async def test_audit_failure_never_stops_a_close(self):
        blocker = self.root / "not_a_dir"
        blocker.write_text("x")
        outcome = (await self.closer(audit_path=blocker / "audit.jsonl").close_positions([17], reason="r")
                   ).outcomes[0]
        self.assertEqual(outcome.status, "closed")

    async def test_concurrent_calls_are_serialised(self):
        closer = self.closer()
        first, second = await asyncio.gather(
            closer.close_positions([17], reason="a"), closer.close_positions([17], reason="b"))
        statuses = sorted(r.outcomes[0].status for r in (first, second))
        self.assertEqual(statuses, ["already_flat", "closed"])
        self.assertEqual(self.exchange.positions[17], D(0))

    # --------------------------------------------------------- configuration
    def test_constructor_rejects_unsafe_configuration(self):
        gateway = self.gateway()
        bad = [
            dict(max_slippage_pct="0.5"), dict(max_slippage_pct="0"), dict(max_quote_age_seconds=120),
            dict(max_attempts_per_instrument=0), dict(max_slices_per_instrument=0),
            dict(call_timeout_seconds=0), dict(quote_source=None),
        ]
        for override in bad:
            with self.assertRaises(ValueError, msg=str(override)):
                self.closer(gateway, **override)
        with self.assertRaises(ValueError):
            EmergencyCloser(gateway=object(), session=self.exchange, quote_source=self.quotes)
        with self.assertRaises(ValueError):
            EmergencyCloser(gateway=gateway, session=object(), quote_source=self.quotes)

    async def test_naive_clock_is_rejected_not_guessed(self):
        closer = self.closer(now_provider=lambda: datetime(2026, 12, 3, 8, 0))
        outcome = (await closer.close_positions([17], reason="r")).outcomes[0]
        self.assertEqual((outcome.status, outcome.reason), ("blocked", "quote_unavailable:CloserError"))
        self.assertEqual(self.exchange.place_calls, [])


class PublicQuoteSourceTests(unittest.IsolatedAsyncioTestCase):
    def provider(self, snapshots):
        return SimpleNamespace(load=lambda **kw: snapshots, calls=[])

    def snapshot(self, iid=17):
        return {
            "instrument": {"instrument_id": iid, "price_decimals": 1, "quantity_decimals": 4},
            "book": {"best_bid": "1999.9", "best_ask": "2000.1", "timestamp": NOW.isoformat()},
        }

    async def test_builds_a_quote_from_the_public_snapshot(self):
        quote = await public_quote_source(self.provider([self.snapshot(5), self.snapshot(17)]))(17)
        self.assertEqual((quote.best_bid, quote.best_ask), (D("1999.9"), D("2000.1")))
        self.assertEqual((quote.tick_size, quote.quantity_step), (D("0.1"), D("0.0001")))
        self.assertEqual(quote.observed_at, NOW)

    async def test_missing_instrument_is_an_error_not_a_guess(self):
        with self.assertRaises(CloserError):
            await public_quote_source(self.provider([self.snapshot(5)]))(17)


if __name__ == "__main__":
    unittest.main()
