from __future__ import annotations

import contextlib
import io
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import unquote

import binance_history as history

DAY_MS = 86_400_000
JAN = 1_704_067_200_000  # 2024-01-01T00:00:00Z
HEADER = "open_time,open,high,low,close,volume,close_time,quote_volume,count,taker_buy_volume,taker_buy_quote_volume,ignore\n"


def zipped(text: str) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("data.csv", text)
    return buffer.getvalue()


def candles(first_ms: int, closes, *, volume=10.0, header=True, unit=1) -> str:
    rows = [f"{(first_ms + index * DAY_MS) * unit},{close},{close * 1.1},{close * 0.9},{close},{volume},{(first_ms + (index + 1) * DAY_MS) * unit - 1},"
            f"{close * volume * 1.01},5,1,1,0" for index, close in enumerate(closes)]
    return (HEADER if header else "") + "\n".join(rows) + "\n"


def funding(first_ms: int, rates, *, header=True) -> str:
    rows = [f"{first_ms + index * DAY_MS // 3},8,{rate}" for index, rate in enumerate(rates)]
    return ("calc_time,funding_interval_hours,last_funding_rate\n" if header else "") + "\n".join(rows) + "\n"


class Archive:
    """The bucket: a listing that is cut at ``page`` names, and the files."""

    def __init__(self, files: dict[str, bytes], *, page=1000, broken=()):
        self.files, self.page, self.broken, self.asked = files, page, set(broken), []

    def __call__(self, url: str) -> bytes:
        url.encode("ascii")  # what the real connection demands
        self.asked.append(url)
        if url.startswith(history.FILES):
            name = unquote(url[len(history.FILES):])
            if name in self.broken:
                raise OSError("reset")
            if name not in self.files:
                raise HTTPError(url, 404, "Not Found", {}, None)
            return self.files[name]
        query = dict(part.split("=", 1) for part in url.split("?", 1)[1].split("&"))
        prefix, marker = unquote(query["prefix"]), unquote(query.get("marker", ""))
        names, folders = [], []
        for name in sorted(self.files):
            if not name.startswith(prefix):
                continue
            rest = name[len(prefix):]
            entry = prefix + rest.split("/")[0] + "/" if "/" in rest else name
            if entry > marker and entry not in names + folders:
                (folders if entry.endswith("/") else names).append(entry)
        entries = sorted(names + folders)
        shown = entries[:self.page]
        more = len(entries) > self.page
        body = "".join(f"<CommonPrefixes><Prefix>{entry}</Prefix></CommonPrefixes>" if entry.endswith("/") else f"<Contents><Key>{entry}</Key></Contents>" for entry in shown)
        return (f'<?xml version="1.0"?><ListBucketResult xmlns="http://s3.amazonaws.com/doc/2006-03-01/"><IsTruncated>{str(more).lower()}</IsTruncated>'
                f"{f'<NextMarker>{shown[-1]}</NextMarker>' if more else ''}{body}</ListBucketResult>").encode()

    def downloads(self):
        return [url[len(history.FILES):] for url in self.asked if url.startswith(history.FILES)]


def candle_file(symbol, month):
    return f"data/futures/um/monthly/klines/{symbol}/1d/{symbol}-1d-{month}.zip"


def daily_file(symbol, date):
    return f"data/futures/um/daily/klines/{symbol}/1d/{symbol}-1d-{date}.zip"


def funding_file(symbol, month):
    return f"data/futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{month}.zip"


class ListingTests(unittest.TestCase):
    def test_only_perpetuals_in_usdt_that_are_not_excluded(self):
        names = ["BTCUSDT", "BTCUSDT_240329", "ETHBUSD", "USDCUSDT", "BTCDOMUSDT", "PAXGUSDT", "1000PEPEUSDT", "LUNAUSDT", "MUUSDT", "CLUSDT", "QQQUSDT"]
        archive = Archive({candle_file(name, "2024-01"): b"" for name in names}, page=3)
        self.assertEqual(history.symbols(archive), ["1000PEPEUSDT", "BTCUSDT", "LUNAUSDT"])

    def test_months_inside_the_sample_without_checksums(self):
        months = ["2019-12", "2020-01", "2024-05", "2026-11", "2026-12"]
        files = {candle_file("BTCUSDT", month): b"" for month in months}
        files.update({name + ".CHECKSUM": b"" for name in list(files)})
        found = history.monthly_files(Archive(files, page=2), "klines", "BTCUSDT")
        self.assertEqual(found, [candle_file("BTCUSDT", month) for month in ("2020-01", "2024-05", "2026-11")])


class ParseTests(unittest.TestCase):
    def test_candles_with_and_without_a_header(self):
        for header in (True, False):
            rows, bad = history.parse_candles(zipped(candles(JAN, [100.0, 110.0], header=header)))
            self.assertEqual(([(day, opened, close, round(vwap, 6), round(money, 6)) for day, opened, close, vwap, money in rows], bad),
                             ([(JAN // DAY_MS, 100.0, 100.0, 101.0, 1010.0), (JAN // DAY_MS + 1, 110.0, 110.0, 111.1, 1111.0)], 0))

    def test_microseconds_are_read_as_the_same_day(self):
        rows, _ = history.parse_candles(zipped(candles(JAN, [100.0], unit=1000)))
        self.assertEqual(rows[0][0], JAN // DAY_MS)

    def test_a_day_without_trades_keeps_its_close(self):
        rows, bad = history.parse_candles(zipped(candles(JAN, [100.0], volume=0.0)))
        self.assertEqual((rows[0][1:], bad), ((100.0, 100.0, 100.0, 0.0), 0))

    def test_an_average_outside_the_days_range_is_replaced_and_a_day_without_a_price_dropped(self):
        text = f"{JAN},100,106,94,103,10,{JAN + DAY_MS - 1},5000,5,1,1,0\n{JAN + DAY_MS},0,0,0,0,0,{JAN},0,0,0,0,0\n"
        self.assertEqual(history.parse_candles(zipped(text)), ([(JAN // DAY_MS, 100.0, 103.0, 101.0, 1010.0)], 2))

    def test_funding_keeps_time_and_rate(self):
        for header in (True, False):
            self.assertEqual(history.parse_funding(zipped(funding(JAN, ["0.0001", "-0.0003"], header=header))),
                             ([(JAN // 1000, 0.0001), (JAN // 1000 + 28_800, -0.0003)], 0))


class CollectTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "history.sqlite3"
        self.files = {candle_file("BTCUSDT", "2024-01"): zipped(candles(JAN, [100.0, 101.0, 102.0])),
                      candle_file("BTCUSDT", "2024-02"): zipped(candles(JAN + 31 * DAY_MS, [103.0])),
                      candle_file("LUNAUSDT", "2024-01"): zipped(candles(JAN, [5.0])),
                      funding_file("BTCUSDT", "2024-01"): zipped(funding(JAN, ["0.0001"] * 3))}

    def test_candles_of_every_symbol_then_funding_of_the_chosen(self):
        archive = Archive(self.files)
        digest = history.collect_candles(archive, self.db)
        self.assertEqual((digest["status"], digest["symbols"], digest["files"], digest["rows"], digest["failed"]), ("ok", 2, 3, 5, []))
        digest = history.collect_funding(archive, self.db, ["BTCUSDT", "LUNAUSDT"])
        self.assertEqual((digest["status"], digest["files"], digest["rows"], digest["without_files"]), ("ok", 1, 3, ["LUNAUSDT"]))
        prices, rates = history.load(self.db)
        self.assertEqual(sorted(prices), ["BTCUSDT", "BTCUSDT#2", "LUNAUSDT"])  # January ends on the 3rd here: a gap of 28 days
        self.assertEqual([prices["BTCUSDT"][JAN // DAY_MS + index].close for index in (0, 1, 2)], [100.0, 101.0, 102.0])
        self.assertEqual(prices["BTCUSDT#2"][JAN // DAY_MS + 31].close, 103.0)
        self.assertAlmostEqual(prices["BTCUSDT"][JAN // DAY_MS].vwap, 101.0)
        self.assertEqual(rates, {"BTCUSDT": [(JAN // 1000 + index * 28_800, 0.0001) for index in range(3)]})

    def store(self, symbol, opened_closed, *, first=0, gap_after=None, gap=0):
        with contextlib.closing(sqlite3.connect(self.db)) as conn, conn:
            conn.executescript(history.SCHEMA)
            for index, (opened, close) in enumerate(opened_closed):
                day = first + index + (gap if gap_after is not None and index > gap_after else 0)
                conn.execute("INSERT INTO candles VALUES (?,?,?,?,?,?)", (symbol, day, opened, close, close, 1.0))
                conn.execute("INSERT INTO funding VALUES (?,?,?)", (symbol, day * 86_400 + 28_800, 0.0001 * day))

    def test_a_symbol_handed_to_another_coin_becomes_a_new_contract(self):
        self.store("LITUSDT", [(1.0, 1.1), (1.1, 0.5), (3.1, 3.0), (3.0, 9.0)])  # trading never stops, so an open far from the last close is not a move
        prices, rates = history.load(self.db)
        self.assertEqual({name: sorted(series) for name, series in prices.items()}, {"LITUSDT": [0, 1], "LITUSDT#2": [2, 3]})
        self.assertEqual({name: [ts // 86_400 for ts, _ in rows] for name, rows in rates.items()}, {"LITUSDT": [0, 1], "LITUSDT#2": [2, 3]})

    def test_a_crash_inside_a_day_and_a_short_gap_stay_one_contract(self):
        self.store("LUNAUSDT", [(80.0, 30.0), (30.0, 1.0), (1.0, 0.001)])
        self.store("ADAUSDT", [(1.0, 1.0), (1.4, 1.4)], gap_after=0, gap=6)
        self.assertEqual(sorted(history.load(self.db)[0]), ["ADAUSDT", "LUNAUSDT"])

    def test_a_long_gap_starts_a_new_contract(self):
        self.store("CVXUSDT", [(1.0, 1.0), (1.0, 1.0), (1.0, 1.0)], gap_after=0, gap=7)
        self.assertEqual({name: sorted(series) for name, series in history.load(self.db)[0].items()}, {"CVXUSDT": [0], "CVXUSDT#2": [8, 9]})

    def test_an_old_coins_symbol_that_passed_to_a_company_keeps_only_the_coin(self):
        self.store("ANTUSDT", [(1.0, 1.0), (1.0, 1.0)], gap_after=0, gap=900)
        prices, rates = history.load(self.db)
        self.assertEqual((sorted(prices), sorted(rates)), (["ANTUSDT"], ["ANTUSDT"]))

    def test_a_stored_symbol_that_is_excluded_later_is_not_loaded(self):
        self.store("MUUSDT", [(1.0, 1.0)])
        self.assertEqual(history.load(self.db), ({}, {}))

    def test_days_missing_from_a_monthly_file_are_read_from_the_daily_files(self):
        rows = candles(JAN, [float(100 + day) for day in range(12)], header=False).splitlines()
        files = {candle_file("SOLUSDT", "2024-01"): zipped("\n".join(rows[:3] + rows[5:7] + rows[8:])),
                 daily_file("SOLUSDT", "2024-01-04"): zipped(rows[3]), daily_file("SOLUSDT", "2024-01-05"): zipped(rows[4])}
        waits, archive = [], Archive(files)
        digest = history.collect_candles(archive, self.db, sleep=waits.append)
        self.assertEqual((digest["days_filled"], digest["days_not_published"], digest["status"], waits), (2, 1, "ok", []))  # a file that does not exist is not asked for again
        self.assertEqual(sorted(history.load(self.db)[0]["SOLUSDT"]), [JAN // DAY_MS + day for day in range(12) if day != 7])

    def test_a_long_absence_is_not_filled(self):
        archive = Archive({candle_file("BTCUSDT", "2024-01"): zipped(candles(JAN, [1.0, 1.0])), candle_file("BTCUSDT", "2024-03"): zipped(candles(JAN + 60 * DAY_MS, [1.0]))})
        self.assertEqual(history.collect_candles(archive, self.db)["days_not_published"], 0)
        self.assertEqual([name for name in archive.downloads() if "/daily/" in name], [])

    def test_a_second_run_downloads_nothing_again(self):
        history.collect_candles(Archive(self.files), self.db)
        again = Archive(self.files)
        digest = history.collect_candles(again, self.db)
        self.assertEqual((again.downloads(), digest["files"], digest["rows"]), ([], 3, 5))

    def test_a_broken_file_is_tried_again_reported_and_left_for_the_next_run(self):
        waits = []
        broken = Archive(self.files, broken={candle_file("LUNAUSDT", "2024-01")})
        digest = history.collect_candles(broken, self.db, sleep=waits.append)
        self.assertEqual((digest["status"], digest["failed"], digest["files"]), ("partial", ["LUNAUSDT-1d-2024-01.zip: OSError: reset"], 2))
        self.assertEqual((broken.downloads().count(candle_file("LUNAUSDT", "2024-01")), waits), (len(history.RETRY_WAITS) + 1, list(history.RETRY_WAITS)))
        self.assertEqual(history.collect_candles(Archive(self.files), self.db)["status"], "ok")

    def test_a_listing_that_times_out_is_asked_again(self):
        archive, waits, failures = Archive(self.files), [], iter([TimeoutError(), OSError("reset")])

        def shaky(url):
            failure = next(failures, None) if url.startswith(history.LISTING) else None
            if failure:
                raise failure
            return archive(url)

        self.assertEqual(history.collect_candles(shaky, self.db, sleep=waits.append)["rows"], 5)
        self.assertEqual(waits, list(history.RETRY_WAITS[:2]))

    def test_a_listing_that_stays_down_is_an_error_not_an_empty_archive(self):
        def down(_url):
            raise TimeoutError

        with self.assertRaises(TimeoutError):
            history.collect_candles(down, self.db, sleep=lambda _seconds: None)

    def test_a_coin_with_a_chinese_name_is_read_like_any_other(self):
        self.files[candle_file("币安人生USDT", "2024-01")] = zipped(candles(JAN, [7.0]))
        digest = history.collect_candles(Archive(self.files), self.db)
        self.assertEqual((digest["status"], digest["failed"]), ("ok", []))
        self.assertIn("币安人生USDT", history.load(self.db)[0])

    def test_nothing_stored_is_empty(self):
        self.assertEqual(history.load(self.db), ({}, {}))


if __name__ == "__main__":
    unittest.main()
