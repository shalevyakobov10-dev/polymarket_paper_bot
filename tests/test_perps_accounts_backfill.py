from __future__ import annotations

import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import perps_accounts_backfill as backfill
from perps_market_data import PerpsAPIError

NOW = 1_797_976_800_000  # ms, 2026-12-22T22:00:00Z
HOUR = 3_600_000
T0 = NOW - 200 * HOUR


def address(index: int) -> str:
    return f"0x{index:040x}"


def fill(trade_id, quantity, previous_size, *, at, price=10.0, instrument_id=1, fee="0.5", taker=True, **extra):
    """``quantity`` is signed here; the API sends a side and a positive quantity."""
    return {"trade_id": trade_id, "instrument_id": instrument_id, "side": "long" if quantity > 0 else "short",
            "quantity": str(abs(quantity)), "previous_size": str(previous_size), "price": str(price), "timestamp": at,
            "fee": fee, "total_fee": fee, "fee_asset": "pUSD", "taker": taker, "liquidation": False, **extra}


def steady(count: int, *, start=T0, step=60_000, price=10.0, quantity=1) -> list[dict]:
    """``count`` buys of one contract, one minute apart."""
    return [fill(index + 1, quantity, index * quantity, at=start + index * step, price=price) for index in range(count)]


class StubVenue:
    """The public API as #113 measured it: newest first, 100 per page, ``end_timestamp`` included."""

    def __init__(self, accounts: dict[str, list[dict]], *, notional=None, errors=()):
        self.accounts, self.errors = accounts, set(errors)
        self.notional = notional or {}
        self.calls: list[tuple[str, dict]] = []

    def _get_json(self, path, params=None):
        self.calls.append((path, dict(params)))
        if path == "/v1/info/leaderboard":
            assert params["window"] == "all" and params["sort_by"] == "notional", params
            rows = [{"rank": index + 1, "account": name, "notional": str(self.traded(name)), "pnl": "-12.5"} for index, name in enumerate(self.accounts)]
            return {"total": 45042, "entries": rows[params["offset"]:params["offset"] + params["limit"]]}
        assert path == "/v1/info/fills", path
        if params["address"] in self.errors:
            raise PerpsAPIError("Perps API returned HTTP 500")
        rows = [row for row in self.accounts[params["address"]] if params["start_timestamp"] <= row["timestamp"] <= params["end_timestamp"]]
        rows.sort(key=lambda row: (row["timestamp"], row["trade_id"]), reverse=True)
        return {"data": rows[:100], "more": len(rows) > 100}

    def traded(self, name):
        return self.notional.get(name, sum(float(row["price"]) * float(row["quantity"]) for row in self.accounts[name]))

    def pages(self, name):
        return sum(1 for path, params in self.calls if path == "/v1/info/fills" and params["address"] == name)


class AggregateTests(unittest.TestCase):
    def test_an_hour_keeps_sizes_net_quantity_money_and_fees(self):
        rows, facts = backfill.aggregate([
            fill(1, 5, 0, at=T0 + 1), fill(2, -2, 5, at=T0 + 2, price=12.0, taker=False), fill(3, -4, 3, at=T0 + HOUR + 1, price=11.0)])
        self.assertEqual(rows, [
            (1, T0 // 1000, 0.0, 3.0, 3.0, 5 * 10 - 2 * 12, 74.0, 50.0, 1.0),
            (1, (T0 + HOUR) // 1000, 3.0, -1.0, -4.0, -44.0, 44.0, 44.0, 0.5)])
        self.assertEqual(facts, {"fills": 3, "moments": 2, "broken": 0, "malformed": 0, "liquidations": 0, "fee_assets": {"pUSD": 3}})

    def test_fills_of_one_millisecond_are_one_step_whatever_their_order(self):
        rows, facts = backfill.aggregate([fill(9, 3, 2, at=T0), fill(8, 4, 5, at=T0), fill(10, -9, 9, at=T0 + 5)])
        self.assertEqual((rows[0][2], rows[0][3], facts["broken"]), (2.0, 0.0, 0))

    def test_a_split_sale_starts_from_its_largest_size(self):
        rows, _ = backfill.aggregate([fill(9, -3, 5, at=T0), fill(8, -4, 9, at=T0)])
        self.assertEqual(rows[0][2:5], (9.0, 2.0, -7.0))

    def test_a_missing_fill_is_counted_and_the_published_size_wins(self):
        rows, facts = backfill.aggregate([fill(1, 5, 0, at=T0), fill(3, 1, 9, at=T0 + 9)])
        self.assertEqual((facts["moments"], facts["broken"], rows[0][3]), (1, 1, 10.0))

    def test_rounding_noise_of_large_sizes_is_not_a_missing_fill(self):
        self.assertNotEqual(290371701.7 + 4.9, 290371706.6)
        _, facts = backfill.aggregate([fill(1, 4.9, 290371701.7, at=T0), fill(2, 1, 290371706.6, at=T0 + 1)])
        self.assertEqual((facts["moments"], facts["broken"]), (1, 0))

    def test_instruments_do_not_mix_and_repeated_rows_count_once(self):
        same = fill(1, 5, 0, at=T0)
        rows, facts = backfill.aggregate([same, dict(same), fill(2, 1, 0, at=T0 + 1, instrument_id=2)])
        self.assertEqual([(row[0], row[3]) for row in rows], [(1, 5.0), (2, 1.0)])
        self.assertEqual((facts["fills"], facts["moments"]), (2, 0))

    def test_malformed_fills_are_counted_and_skipped(self):
        rows, facts = backfill.aggregate([{"trade_id": 1}, fill(2, 1, 0, at=T0, price="nan"), fill(3, 1, 0, at=T0, price=-1), fill(4, 1, 0, at=T0)])
        self.assertEqual((len(rows), facts["fills"], facts["malformed"]), (1, 1, 3))

    def test_a_rebate_lowers_the_fees_and_liquidations_are_counted(self):
        rows, facts = backfill.aggregate([fill(1, 1, 0, at=T0, fee="-0.25", liquidation=True), fill(2, 1, 1, at=T0 + 1, fee="1")])
        self.assertEqual((rows[0][8], facts["liquidations"]), (0.75, 1))


class FetchTests(unittest.TestCase):
    def fetch(self, fills, **options):
        venue = StubVenue({address(1): fills}, **options)
        state, rows = backfill.fetch_fills(venue._get_json, address(1), venue.traded(address(1)), NOW)
        return venue, state, rows

    def test_every_fill_is_read_once_across_pages(self):
        venue, state, rows = self.fetch(steady(250))
        self.assertEqual((state, sorted(row["trade_id"] for row in rows)), ("complete", list(range(1, 251))))
        self.assertEqual(venue.pages(address(1)), 3)

    def test_a_moment_split_between_two_pages_is_complete(self):
        fills = steady(99) + [fill(100 + index, 1, 99 + index, at=T0 + HOUR) for index in range(5)] + \
            [fill(200 + index, 1, 104 + index, at=T0 + 2 * HOUR + index) for index in range(97)]
        _, state, rows = self.fetch(fills)
        self.assertEqual((state, len(rows)), ("complete", 201))

    def test_a_crowded_millisecond_cannot_stop_the_paging(self):
        fills = steady(3) + [fill(1000 + index, 1, 3 + index, at=T0 + HOUR) for index in range(230)]
        _, state, rows = self.fetch(fills)
        self.assertEqual(state, "complete")
        self.assertLess({1, 2, 3}, {row["trade_id"] for row in rows})

    def test_an_obviously_fast_account_costs_one_page(self):
        venue, state, rows = self.fetch(steady(150), notional={address(1): 10.0 * backfill.CAP_FILLS * 3.1})
        self.assertEqual((state, rows, venue.pages(address(1))), ("fast", [], 1))

    def test_the_projection_gets_stricter_as_pages_add_up(self):
        venue, state, _ = self.fetch(steady(1200, quantity=4), notional={address(1): 40.0 * backfill.CAP_FILLS * 1.5})
        self.assertEqual((state, venue.pages(address(1))), ("fast", 5))

    def test_more_fills_than_the_cap_is_fast_even_if_the_projection_missed_it(self):
        venue, state, rows = self.fetch(steady(backfill.CAP_FILLS + 200, step=1000), notional={address(1): 10.0})
        self.assertEqual((state, rows, venue.pages(address(1))), ("fast", [], backfill.CAP_FILLS // 100))

    def test_a_response_without_rows_is_an_error(self):
        with self.assertRaises(PerpsAPIError):
            backfill.fetch_fills(lambda path, params: {"error": "x"}, address(1), 1.0, NOW)


class CollectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "accounts.sqlite3"

    def collect(self, venue, **options):
        options.setdefault("sleep", lambda _seconds: None)
        return backfill.collect(venue, self.db, now_ms=NOW, **options)

    def rows(self, sql):
        with closing(sqlite3.connect(self.db)) as conn:
            return conn.execute(sql).fetchall()

    def test_the_board_is_read_to_its_last_page(self):
        venue = StubVenue({address(index): [] for index in range(1, 1201)})
        digest = self.collect(venue)
        self.assertEqual((digest["listed"], digest["complete"]), (1000, 1000))
        self.assertEqual([params["offset"] for path, params in venue.calls if path == "/v1/info/leaderboard"], list(range(0, 1000, 100)))

    def test_the_clock_is_asked_in_milliseconds(self):
        venue = StubVenue({address(1): steady(3)})
        backfill.collect(venue, self.db, sleep=lambda _seconds: None)
        asked = next(params for path, params in venue.calls if path == "/v1/info/fills")
        self.assertTrue(1_700_000_000_000 < asked["start_timestamp"] < asked["end_timestamp"] < 4_000_000_000_000, asked)

    def test_no_address_is_stored_or_reported(self):
        digest = self.collect(StubVenue({address(0xABCDEF): steady(3)}))
        self.assertNotIn(address(0xABCDEF)[2:], self.db.read_bytes().decode("latin-1"))
        self.assertNotIn("0x", "\n".join(backfill.render(digest)) + repr(digest))
        self.assertEqual(self.rows("SELECT volume_rank, state, json_extract(facts, '$.fills') FROM perps_accounts"), [(1, "complete", 3)])

    def test_a_fast_account_is_remembered_without_rows(self):
        fast = {address(1): steady(150)}
        digest = self.collect(StubVenue(fast, notional={address(1): 1e9}))
        self.assertEqual((digest["fast"], digest["complete"], self.rows("SELECT COUNT(*) FROM perps_account_hours")), (1, 0, [(0,)]))

    def test_a_second_run_reads_only_what_is_missing(self):
        accounts = {address(1): steady(3), address(2): steady(4), address(3): steady(150)}
        first = self.collect(StubVenue(accounts, errors={address(2)}, notional={address(3): 1e9}))
        self.assertEqual((first["status"], first["failed"], first["complete"], first["fast"]), ("partial", 1, 1, 1))
        venue = StubVenue(accounts)
        second = self.collect(venue)
        self.assertEqual((second["status"], second["failed"], second["complete"], second["fast"]), ("ok", 0, 2, 1))
        self.assertEqual([venue.pages(address(index)) for index in (1, 2, 3)], [0, 1, 0])

    def test_the_list_of_the_first_run_is_the_sample(self):
        first = {address(1): steady(3), address(2): steady(4)}
        self.collect(StubVenue(first, errors={address(2)}))
        later = StubVenue({address(9): steady(50), **first})  # another account has more volume by now
        digest = self.collect(later)
        self.assertEqual((digest["listed"], digest["complete"], later.pages(address(9)), later.pages(address(2))), (2, 2, 0, 1))
        silent = StubVenue(first)
        self.assertEqual((self.collect(silent)["status"], silent.calls), ("ok", []))

    def test_a_whole_sample_stored_before_the_list_was_kept_is_the_sample(self):
        self.collect(StubVenue({address(index): [] for index in range(1, 1001)}))
        with closing(sqlite3.connect(self.db)) as conn, conn:
            conn.execute("DELETE FROM perps_accounts_listed")
        silent = StubVenue({address(5000): []})
        self.assertEqual((self.collect(silent)["listed"], silent.calls), (1000, []))

    def test_the_time_budget_stops_between_accounts(self):
        ticks = iter(range(0, 10_000, 40))
        digest = self.collect(StubVenue({address(index): steady(1) for index in range(1, 21)}), max_seconds=100, clock=lambda: next(ticks))
        self.assertEqual((digest["status"], digest["complete"] + digest["not_reached"]), ("partial", 20))
        self.assertTrue(0 < digest["complete"] < 20)

    def test_rate_limits_are_waited_out(self):
        venue, waits = StubVenue({address(1): steady(1)}), []
        real, refused = venue._get_json, iter([True, True])

        def limited(path, params=None):
            if path == "/v1/info/fills" and next(refused, False):
                raise PerpsAPIError("Perps API returned HTTP 429")
            return real(path, params)

        venue._get_json = limited
        self.assertEqual(self.collect(venue, sleep=waits.append)["complete"], 1)
        self.assertEqual([wait for wait in waits if wait >= 5], [5.0, 10.0])

    def test_quality_facts_add_up_over_accounts(self):
        gap = [fill(1, 5, 0, at=T0), fill(3, 1, 9, at=T0 + 9)]
        digest = self.collect(StubVenue({address(1): gap, address(2): steady(11)}, notional={address(1): 60.0, address(2): 100.0}))
        self.assertEqual((digest["fills"], digest["moment_pairs"], digest["broken_moments"]), (13, 11, 1))
        self.assertEqual(digest["median_notional_ratio"], 1.05)  # 60/60 and 110/100: price x quantity is what the board calls notional
        self.assertIn("9.09% of the steps", "\n".join(backfill.render(digest)))

    def test_load_returns_the_rows_of_complete_accounts_in_time_order(self):
        self.collect(StubVenue({address(1): [fill(1, 5, 0, at=T0), fill(2, -5, 5, at=T0 + 3 * HOUR)], address(2): []}))
        loaded = backfill.load(self.db)
        self.assertEqual(len(loaded), 2)
        hours = next(rows for rows in loaded.values() if rows)[1]
        self.assertEqual([(row.hour, row.before, row.after, row.net, row.cash, row.fees) for row in hours],
                         [(T0 // 1000, 0.0, 5.0, 5.0, 50.0, 0.5), (T0 // 1000 + 3 * 3600, 5.0, 0.0, -5.0, -50.0, 0.5)])

    def test_the_boards_own_profit_is_kept_as_a_check(self):
        self.collect(StubVenue({address(1): steady(3), address(2): steady(150)}, notional={address(2): 1e9}))
        self.assertEqual(list(backfill.board_pnl(self.db).values()), [-12.5])

    def test_loading_nothing_is_empty(self):
        self.assertEqual(backfill.board_pnl(self.db), {})
        self.assertEqual(backfill.load(self.db), {})
        self.assertIn("not_available", "\n".join(backfill.render({"status": "not_available", "reason": "x"})))


if __name__ == "__main__":
    unittest.main()
