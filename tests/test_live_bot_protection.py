"""Tests for live_bot.protection against a stateful fake exchange session (no network, no SDK)."""
import asyncio
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

from live_bot.protection import (
    InstrumentSpec,
    OpenPosition,
    PerpsPositionProtector,
    ProtectionError,
)

SPEC = InstrumentSpec(instrument_id=1, symbol="BTC-PERP", tick_size=Decimal("0.5"), max_leverage=Decimal("10"))


def _trigger(price):
    return SimpleNamespace(trigger_price=price)


class FakeSession:
    """Mimics the documented behaviour: signed size, one stop per instrument, stop rejected if mark already crossed."""

    def __init__(self):
        self.positions = {}  # instrument_id -> dict
        self.orders = {}  # order_id -> dict
        self.mark = {1: Decimal("100")}
        self.calls = []
        self.fail_portfolio = None
        self.fail_orders = None
        self.place_errors = []  # exceptions raised by successive place calls
        self.cancel_fails = False
        self.unconfirmed = False
        self.delay = 0.0
        self._next = 100

    def open(self, iid, size, entry, leverage, liq=None, symbol="BTC-PERP"):
        self.positions[iid] = {
            "instrument_id": iid, "symbol": symbol, "size": str(size), "entry_price": str(entry),
            "leverage": str(leverage), "liquidation_price": None if liq is None else str(liq),
        }

    async def fetch_portfolio(self):
        self.calls.append("fetch_portfolio")
        if self.delay:
            await asyncio.sleep(self.delay)
        if self.fail_portfolio:
            raise self.fail_portfolio
        return SimpleNamespace(
            margin=SimpleNamespace(total_account_value="1000"), positions=list(self.positions.values()))

    async def fetch_open_orders(self, instrument_id=None):
        self.calls.append("fetch_open_orders")
        if self.fail_orders:
            raise self.fail_orders
        return [dict(o) for o in self.orders.values() if o["instrument_id"] == instrument_id]

    async def place_position_tp_sl(self, instrument_id, stop_loss):
        self.calls.append("place_position_tp_sl")
        if self.place_errors:
            raise self.place_errors.pop(0)
        if self.unconfirmed:
            return SimpleNamespace(stop_loss=None)
        if any(o["instrument_id"] == instrument_id for o in self.orders.values()):
            raise ValueError("one stop per instrument")
        trigger = Decimal(stop_loss.trigger_price)
        size = Decimal(self.positions[instrument_id]["size"])
        mark = self.mark[instrument_id]
        if (size > 0 and trigger >= mark) or (size < 0 and trigger <= mark):
            raise ValueError("stop would trigger immediately")
        self._next += 1
        self.orders[str(self._next)] = {
            "id": str(self._next), "instrument_id": instrument_id, "trigger_price": str(trigger)}
        return SimpleNamespace(stop_loss=SimpleNamespace(order_id=str(self._next)))

    async def cancel_order(self, order_id):
        self.calls.append("cancel_order")
        if self.cancel_fails:
            raise ConnectionError("503 unavailable")
        self.orders.pop(str(order_id), None)

    async def cancel_all_orders(self, *a, **k):
        raise AssertionError("cancel_all_orders must never be called: it can strip stops")

    async def arm_auto_cancel(self, *a, **k):
        raise AssertionError("arm_auto_cancel must never be called: it can strip stops")


class ProtectorCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.state = Path(self._tmp.name) / "nested" / "stops.json"
        self.session = FakeSession()

    def make(self, **kw):
        kw.setdefault("trigger_factory", _trigger)
        return PerpsPositionProtector(session=self.session, state_path=self.state, **kw)

    def run_protect(self, protector, intended=None):
        return asyncio.run(protector.protect({1: SPEC}, intended))


class StopPlacementTests(ProtectorCase):
    def test_flat_account_makes_no_trading_calls(self):
        report = self.run_protect(self.make())
        self.assertEqual(report.outcomes, [])
        self.assertTrue(report.all_protected)
        self.assertEqual(self.session.calls, ["fetch_portfolio"])

    def test_long_gets_stop_below_entry_rounded_toward_entry(self):
        self.session.open(1, "0.5", "100", "5")
        report = self.run_protect(self.make())
        out = report.outcomes[0]
        self.assertEqual(out.status, "placed")
        # 0.75% below 100 = 99.25 -> already on the 0.5 tick grid? 99.25 rounds UP (toward entry) to 99.5
        self.assertEqual(out.stop_price, Decimal("99.5"))
        self.assertEqual(Decimal(self.session.orders[out.order_id]["trigger_price"]), Decimal("99.5"))

    def test_short_gets_stop_above_entry_rounded_toward_entry(self):
        self.session.open(1, "-0.5", "100", "5")
        self.session.mark[1] = Decimal("100")
        out = self.run_protect(self.make()).outcomes[0]
        self.assertEqual(out.status, "placed")
        # 100.75 rounds DOWN (toward entry) to 100.5
        self.assertEqual(out.stop_price, Decimal("100.5"))

    def test_second_cycle_does_not_place_again(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make()
        self.run_protect(protector)
        before = self.session.calls.count("place_position_tp_sl")
        out = self.run_protect(protector).outcomes[0]
        self.assertEqual(out.status, "protected")
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), before)
        self.assertEqual(len(self.session.orders), 1)

    def test_state_survives_restart(self):
        self.session.open(1, "1", "100", "5")
        self.run_protect(self.make())
        restarted = self.make()
        out = self.run_protect(restarted).outcomes[0]
        self.assertEqual(out.status, "protected")
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), 1)

    def test_high_leverage_pulls_stop_inside_liquidation_distance(self):
        # 10x with max 10x: MMR 5%, fresh liq distance 10%-5% = 5% -> stop at half = 2.5% beats default 0.75%? no:
        # default 0.75% is tighter than 2.5%, so use a wide default to force the cap.
        self.session.open(1, "1", "100", "10")
        out = self.run_protect(self.make(default_stop_pct="0.2")).outcomes[0]
        self.assertGreaterEqual(out.stop_price, Decimal("97.5"))

    def test_exchange_liquidation_price_bounds_the_stop(self):
        self.session.open(1, "1", "100", "5", liq="96")
        out = self.run_protect(self.make(default_stop_pct="0.2")).outcomes[0]
        self.assertGreaterEqual(out.stop_price, Decimal("98"))  # halfway between 100 and 96

    def test_strategy_may_tighten_but_not_loosen(self):
        fine = InstrumentSpec(1, "BTC-PERP", Decimal("0.1"), Decimal("10"))
        self.session.open(1, "1", "100", "5")
        tight = asyncio.run(self.make().protect({1: fine}, {1: Decimal("99.9")})).outcomes[0]
        self.assertEqual(tight.stop_price, Decimal("99.9"))
        self.setUp()
        self.session.open(1, "1", "100", "5")
        loose = asyncio.run(self.make().protect({1: fine}, {1: Decimal("80")})).outcomes[0]
        self.assertEqual(loose.stop_price, Decimal("99.3"))  # default 0.75% -> 99.25 rounded toward entry

    def test_unusable_requested_stop_falls_back_to_default_instead_of_leaving_position_bare(self):
        self.session.open(1, "1", "100", "5")
        # 99.9 rounds up onto the entry price on a 0.5 tick grid, which is not a valid stop
        out = self.run_protect(self.make(), {1: Decimal("99.9")}).outcomes[0]
        self.assertEqual((out.status, out.stop_price), ("placed", Decimal("99.5")))


class StopNeverLoosensTests(ProtectorCase):
    def test_existing_tighter_stop_is_kept(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make()
        self.run_protect(protector)
        out = self.run_protect(protector, {1: Decimal("90")}).outcomes[0]  # looser request ignored
        self.assertEqual(out.status, "protected")
        self.assertEqual(out.stop_price, Decimal("99.5"))

    def test_looser_existing_stop_is_replaced_by_tighter(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make(default_stop_pct="0.05")
        first = self.run_protect(protector).outcomes[0]
        self.assertEqual(first.stop_price, Decimal("95"))
        out = self.run_protect(protector, {1: Decimal("99")}).outcomes[0]
        self.assertEqual(out.status, "replaced")
        self.assertEqual(out.stop_price, Decimal("99"))
        self.assertEqual(len(self.session.orders), 1)
        self.assertEqual(Decimal(next(iter(self.session.orders.values()))["trigger_price"]), Decimal("99"))


class FailureHandlingTests(ProtectorCase):
    def test_transient_error_is_retried_once_and_succeeds(self):
        self.session.open(1, "1", "100", "5")
        self.session.place_errors = [ConnectionError("503 service unavailable")]
        out = self.run_protect(self.make()).outcomes[0]
        self.assertEqual(out.status, "placed")
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), 2)

    def test_two_transient_errors_report_unprotected_transient(self):
        self.session.open(1, "1", "100", "5")
        self.session.place_errors = [ConnectionError("503"), ConnectionError("503")]
        report = self.run_protect(self.make())
        self.assertFalse(report.all_protected)
        self.assertEqual(report.unprotected[0].cause, "transient")
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), 2)

    def test_refusal_is_not_retried_and_reported_refused(self):
        self.session.open(1, "1", "100", "5")
        self.session.mark[1] = Decimal("99")  # mark already through the stop -> exchange refuses
        report = self.run_protect(self.make())
        self.assertEqual(report.unprotected[0].cause, "refused")
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), 1)
        self.assertEqual(self.session.orders, {})

    def test_unconfirmed_placement_is_unprotected(self):
        self.session.open(1, "1", "100", "5")
        self.session.unconfirmed = True
        out = self.run_protect(self.make()).outcomes[0]
        self.assertEqual((out.status, out.cause), ("unprotected", "refused"))

    def test_unknown_instrument_is_reported_not_guessed(self):
        self.session.open(7, "1", "100", "5", symbol="MYSTERY")
        self.session.mark[7] = Decimal("100")
        out = asyncio.run(self.make().protect({1: SPEC})).outcomes[0]
        self.assertEqual((out.status, out.note), ("unprotected", "unknown_instrument"))

    def test_portfolio_failure_raises_instead_of_looking_flat(self):
        self.session.fail_portfolio = ConnectionError("down")
        with self.assertRaises(ProtectionError):
            self.run_protect(self.make())

    def test_unrecognised_portfolio_shape_raises(self):
        async def odd():
            return {"unexpected": True}
        self.session.fetch_portfolio = odd
        with self.assertRaises(ProtectionError):
            self.run_protect(self.make())

    def test_non_numeric_position_fields_raise(self):
        self.session.open(1, "abc", "100", "5")
        with self.assertRaises(ProtectionError):
            self.run_protect(self.make())

    def test_slow_exchange_counts_as_unavailable_not_flat(self):
        self.session.delay = 0.2
        with self.assertRaises(ProtectionError):
            self.run_protect(self.make(call_timeout_seconds=0.01))

    def test_failed_cancel_of_old_stop_keeps_it_remembered(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make(default_stop_pct="0.05")
        self.run_protect(protector)
        self.session.cancel_fails = True
        out = self.run_protect(protector, {1: Decimal("99")}).outcomes[0]
        self.assertEqual((out.status, out.cause), ("unprotected", "transient"))
        self.assertEqual(len(self.session.orders), 1)  # old (looser) stop is still protecting the position
        self.assertIn("1", json.loads(self.state.read_text())["stops"])


class ExchangeDriftTests(ProtectorCase):
    def test_triggered_or_cancelled_stop_is_replaced_if_position_still_open(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make()
        first = self.run_protect(protector).outcomes[0]
        self.session.orders.pop(first.order_id)  # someone/something removed it
        out = self.run_protect(protector).outcomes[0]
        self.assertEqual(out.status, "placed")
        self.assertNotEqual(out.order_id, first.order_id)

    def test_closed_position_forgets_its_stop(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make()
        self.run_protect(protector)
        self.session.positions.clear()
        self.assertEqual(self.run_protect(protector).outcomes, [])
        self.assertEqual(json.loads(self.state.read_text())["stops"], {})

    def test_lost_state_adopts_existing_tight_stop_instead_of_duplicating(self):
        self.session.open(1, "1", "100", "5")
        self.session.orders["55"] = {"id": "55", "instrument_id": 1, "trigger_price": "99.5"}
        out = self.run_protect(self.make()).outcomes[0]
        self.assertEqual((out.status, out.order_id), ("adopted", "55"))
        self.assertEqual(self.session.calls.count("place_position_tp_sl"), 0)

    def test_lost_state_with_loose_existing_stop_is_not_adopted(self):
        self.session.open(1, "1", "100", "5")
        self.session.orders["55"] = {"id": "55", "instrument_id": 1, "trigger_price": "90"}
        out = self.run_protect(self.make()).outcomes[0]
        # exchange allows one stop per instrument, so the new placement is refused -> reported, never silently "protected"
        self.assertEqual(out.status, "unprotected")

    def test_corrupt_state_file_is_reset_and_flagged(self):
        self.state.parent.mkdir(parents=True)
        self.state.write_text("{not json")
        protector = self.make()
        self.assertTrue(protector.state_was_reset)
        self.session.open(1, "1", "100", "5")
        self.assertEqual(self.run_protect(protector).outcomes[0].status, "placed")

    def test_no_temp_files_left_behind(self):
        self.session.open(1, "1", "100", "5")
        self.run_protect(self.make())
        self.assertEqual([p.name for p in self.state.parent.iterdir()], ["stops.json"])


class ConstructionAndMathTests(ProtectorCase):
    def test_session_missing_methods_is_rejected(self):
        with self.assertRaises(ValueError):
            PerpsPositionProtector(session=SimpleNamespace(), state_path=self.state)

    def test_extreme_default_stop_pct_is_rejected(self):
        for bad in ("0", "0.9", "NaN", "-0.01"):
            with self.assertRaises((ValueError, ArithmeticError)):
                self.make(default_stop_pct=bad)

    def test_desired_stop_none_for_nonsense_inputs(self):
        protector = self.make()
        pos = OpenPosition(1, "X", Decimal("1"), Decimal("0"), Decimal("5"), None)
        self.assertIsNone(protector.desired_stop(pos, SPEC))

    def test_desired_stop_never_crosses_entry(self):
        protector = self.make()
        for size in ("1", "-1"):
            pos = OpenPosition(1, "X", Decimal(size), Decimal("100"), Decimal("5"), None)
            stop = protector.desired_stop(pos, SPEC)
            self.assertTrue(stop < 100 if pos.is_long else stop > 100)

    def test_protector_never_calls_cancel_all_or_auto_cancel(self):
        self.session.open(1, "1", "100", "5")
        protector = self.make(default_stop_pct="0.05")
        self.run_protect(protector)
        self.run_protect(protector, {1: Decimal("99")})  # replace path; fake raises AssertionError if forbidden calls happen
        self.assertNotIn("cancel_all_orders", self.session.calls)


if __name__ == "__main__":
    unittest.main()
