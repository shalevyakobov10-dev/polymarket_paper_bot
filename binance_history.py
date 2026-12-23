"""Daily candles and funding of crypto perpetuals from Binance's public archive (research data for H18).

The venue we trade on has 231 days of history. The same coins trade as USDT-margined perpetuals on Binance since 2019,
and Binance publishes that history as monthly files for anyone to download (https://github.com/binance/binance-public-data),
coins that were delisted later included. This module lists the archive, downloads the daily candles of every such
perpetual and the funding of the ones a study asks for, and stores them in SQLite. The monthly files miss a few days of
about 50 coins in 2022; those come from the archive's daily files.

Left out by name, because H18 is about coins: stablecoins, index products, and contracts on metals, oil, stocks and funds,
which became some of the largest perpetuals in 2026.

A symbol can pass to another coin (LIT and PUMP in 2025) or change its unit. Trading never stops, so an open far from the
last close is not a move of the market; what follows it, or a gap of more than a week, is loaded as a contract of its own.
Public files only: no account, key or order code.
"""
from __future__ import annotations

import csv
import io
import re
import sqlite3
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable, NamedTuple
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen
from xml.etree import ElementTree

LISTING = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
FILES = "https://data.binance.vision/"
ROOT = "data/futures/um/monthly/"
DAILY = "data/futures/um/daily/klines/"
FIRST_MONTH, LAST_MONTH = "2020-01", "2026-11"
STABLECOINS = {"USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "USDE", "USD1", "EUR", "EURS", "USTC", "UST"}
INDEXES = {"DEFI", "BTCDOM", "FOOTBALL", "BLUEBIRD"}
COMMODITIES = {"PAXG", "XAUT", "XAU", "XAG", "XPT", "XPD", "COPPER", "CL", "BZ", "NATGAS"}
STOCKS = set("""AAOI AAPL ABBV ACN ADBE AKAM ALAB AMAT AMC AMD AMDL AMGN AMZN ANET ANTHROPIC APLD APP ARM ASML ASTS AVGO AXTI BABA BAC BE BITO BMNR BRKB BWET BX BYD CAT CBRS CCJ
    CEG CIEN COHR COIN COST CRCL CRDO CRM CRML CRWD CRWV CSCO CSOPSAMSUNG2L CSOPSKHYNIX2L CVNA CXMT DDOG DELL DIS DJT DKNG DRAM EBAY EIDO EQT ETN EWJ EWT EWY EWZ EWZS FLEX FLNC FRHC
    FWDI FXI GDX GEV GIGADEV GLW GME GOOGL GPRO GS HANMI HD HIMS HK0625 HK0700 HK0992 HK1810 HK1888 HOOD HPE HUT HYUNDAI IBIT IBKR IBM IGV INTC INTW IONQ IREN IWM JNJ JPM KLAC KO
    KODEX200 KORU KSTR KUAISHOU KWEB LGELECTRONICS LITE LLY LRCX MARA MCD MDB MEITUAN MELI META MINIMAX MOONSHOT MP MRK MRNA MRVL MSFT MSTR MSTU MU MUU MVLL NAVER NBIS NET NFLX NIO
    NKE NOK NOW NVDA NVDL NVO OKLO ONDS OPENAI ORCL OURA OXY PANW PATH PDD PFE PLTR POPMART PYPL QCOM QQQ RDDT RDW RIVN RKLB SAMSUNG SAMSUNGEM SHOP SKDD SKHY SKHYNIX SKUU SMCI SMH SMR
    SNDK SNOW SNPS SNXX SOFI SONY SOXL SOXS SOXX SPACEX SPCX SPY SQQQ STM STRC STXX TBT TEAM TEM TENCENT TER TMF TQQQ TSLA TSLL TSM TTWO TWST TXN TZA UBER UNH UNITREE URNM USAR
    USDBRL UVXY VKTX VRT VST WDC WEN WMT XBI XIAOMI XLE XOM ZHIPU ZHONGJI ZM ZS""".split())  # and funds and companies before their listing
EXCLUDED = {name + "USDT" for name in STABLECOINS | INDEXES | COMMODITIES | STOCKS}
EXCLUDED_CONTRACTS = {"ANTUSDT#2", "MDTUSDT#2", "NUUSDT#2"}  # symbols of old coins that passed to companies late in 2026
NEW_CONTRACT_RATIO = 1.5
NEW_CONTRACT_GAP = 7
WORKERS = 16
RETRY_WAITS = (1.0, 3.0, 10.0)  # the first run met a connection that timed out
DAY = 86_400
SCHEMA = """
CREATE TABLE IF NOT EXISTS files (name TEXT PRIMARY KEY, rows INTEGER NOT NULL, bad INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS candles (
    symbol TEXT NOT NULL, day INTEGER NOT NULL, open REAL NOT NULL, close REAL NOT NULL, vwap REAL NOT NULL, money REAL NOT NULL, PRIMARY KEY (symbol, day)
);
CREATE TABLE IF NOT EXISTS funding (symbol TEXT NOT NULL, ts INTEGER NOT NULL, rate REAL NOT NULL, PRIMARY KEY (symbol, ts));
"""
Get = Callable[[str], bytes]


class Candle(NamedTuple):
    """One UTC day: closing price, volume-weighted average price and traded USDT."""
    close: float
    vwap: float
    money: float


def fetch(url: str) -> bytes:
    with urlopen(Request(url, headers={"User-Agent": "research-download/1.0"}), timeout=30) as response:
        return response.read()


def _patient(get: Get, sleep: Callable[[float], None], read: Callable[[bytes], Any] = lambda content: content) -> Callable[[str], Any]:
    """``read(get(url))``, asked again after a pause when the connection or the content fails; the last failure is raised."""
    def ask(url: str) -> Any:
        for wait in RETRY_WAITS:
            try:
                return read(get(url))
            except (OSError, ValueError, IndexError, zipfile.BadZipFile) as exc:
                if isinstance(exc, HTTPError) and exc.code == 404:
                    raise
                sleep(wait)
        return read(get(url))
    return ask


# ------------------------------------------------------------------------------------------------ listing
def _list(get: Get, prefix: str) -> list[str]:
    """Names directly under ``prefix``; folders end with a slash."""
    names: list[str] = []
    marker = ""
    while True:
        page = ElementTree.fromstring(get(f"{LISTING}?delimiter=/&prefix={quote(prefix, safe='')}" + (f"&marker={quote(marker, safe='')}" if marker else "")))
        found = [node.text or "" for node in page.iter() if node.tag.endswith("}Key") or (node.tag.endswith("}Prefix") and node.text != prefix)]
        names.extend(found)
        if (page.findtext("{*}IsTruncated") or "false") != "true" or not found:
            return names
        marker = page.findtext("{*}NextMarker") or max(found)


def symbols(get: Get) -> list[str]:
    names = (name.removesuffix("/").rsplit("/", 1)[-1] for name in _list(get, ROOT + "klines/"))
    return sorted(name for name in names if name.endswith("USDT") and name not in EXCLUDED)


def monthly_files(get: Get, kind: str, symbol: str) -> list[str]:
    folder = f"{ROOT}{kind}/{symbol}/" + ("1d/" if kind == "klines" else "")
    dated = ((re.search(r"-(\d{4}-\d{2})\.zip$", name), name) for name in _list(get, folder))
    return sorted(name for month, name in dated if month and FIRST_MONTH <= month[1] <= LAST_MONTH)


# ------------------------------------------------------------------------------------------------ files
def _csv(content: bytes) -> list[list[str]]:
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        rows = list(csv.reader(io.StringIO(archive.read(archive.namelist()[0]).decode("utf-8"))))
    return [row for row in rows if row and row[0].isdigit()]  # files up to 2021 have no header line


def _seconds(stamp: str) -> int:
    value = int(stamp)
    return value // (1_000_000 if value > 10 ** 14 else 1000)


def parse_candles(content: bytes) -> tuple[list[tuple[int, float, float, float, float]], int]:
    """``(day, open, close, vwap, money)`` per row, and how many rows made no sense.

    On a few days of 2023 the published volumes give an average outside the day's own range; the middle of the range and
    the close stands in for it then. A day without a price is dropped.
    """
    out, bad = [], 0
    for row in _csv(content):
        opened, high, low, close, volume, money = (float(row[index]) for index in (1, 2, 3, 4, 5, 7))
        if low <= 0:
            bad += 1
            continue
        vwap = money / volume if volume > 0 else close
        if not low * 0.999 <= vwap <= high * 1.001:
            bad += 1
            vwap = (high + low + close) / 3
            money = volume * vwap
        out.append((_seconds(row[0]) // DAY, opened, close, vwap, money))
    return out, bad


def parse_funding(content: bytes) -> tuple[list[tuple[int, float]], int]:
    return [(_seconds(row[0]), float(row[-1])) for row in _csv(content)], 0


def _download(get: Get, names: Iterable[str], parse, store, conn: sqlite3.Connection, sleep: Callable[[float], None]) -> list[str]:
    """Fetch what is not stored yet in parallel and store each file whole; returns the files that failed and why."""
    known = {row[0] for row in conn.execute("SELECT name FROM files")}
    ask = _patient(get, sleep, parse)

    def work(name: str):
        try:
            return name, ask(FILES + quote(name))
        except (OSError, ValueError, IndexError, zipfile.BadZipFile) as exc:
            return name, f"{name.rsplit('/', 1)[-1]}: {type(exc).__name__}: {str(exc)[:80]}"

    failed: list[str] = []
    with ThreadPoolExecutor(WORKERS) as pool:
        for name, parsed in pool.map(work, [name for name in names if name not in known]):
            if isinstance(parsed, str):
                failed.append(parsed)
                continue
            rows, bad = parsed
            with conn:
                store(name.split("/")[5], rows)
                conn.execute("INSERT INTO files VALUES (?,?,?)", (name, len(rows), bad))
    return failed


def _names(get: Get, kind: str, chosen: list[str]) -> dict[str, list[str]]:
    with ThreadPoolExecutor(WORKERS) as pool:
        return dict(zip(chosen, pool.map(lambda symbol: monthly_files(get, kind, symbol), chosen)))


def _flat(listed: dict[str, list[str]]) -> list[str]:
    return [name for names in listed.values() for name in names]


def _digest(conn: sqlite3.Connection, kind: str, listed: dict[str, list[str]], failed: list[str]) -> dict[str, Any]:
    files, rows, bad = conn.execute("SELECT COUNT(*), COALESCE(SUM(rows), 0), COALESCE(SUM(bad), 0) FROM files WHERE name LIKE ?", (f"{ROOT}{kind}/%",)).fetchone()
    return {"status": "partial" if failed or not files else "ok", "symbols": len(listed), "files": files, "rows": rows, "bad_rows": bad, "failed": failed,
            "without_files": [symbol for symbol, names in listed.items() if not names]}


def _short_gaps(conn: sqlite3.Connection, chosen: Iterable[str]) -> list[str]:
    """Daily files of the days that a symbol's monthly files leave out between two days a week apart at most."""
    names = []
    for symbol in chosen:
        days = [row[0] for row in conn.execute("SELECT day FROM candles WHERE symbol = ? ORDER BY day", (symbol,))]
        missing = (day for earlier, later in zip(days, days[1:]) if later - earlier <= NEW_CONTRACT_GAP for day in range(earlier + 1, later))
        names.extend(f"{DAILY}{symbol}/1d/{symbol}-1d-{datetime.fromtimestamp(day * DAY, timezone.utc).date()}.zip" for day in missing)
    return names


def collect_candles(get: Get, db: str | Path, *, sleep: Callable[[float], None] = time.sleep) -> dict[str, Any]:
    path = Path(db)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    try:
        conn.executescript(SCHEMA)
        listing = _patient(get, sleep)
        listed = _names(listing, "klines", symbols(listing))
        store = lambda symbol, rows: conn.executemany("INSERT OR REPLACE INTO candles VALUES (?,?,?,?,?,?)", [(symbol, *row) for row in rows])  # noqa: E731
        failed = _download(get, _flat(listed), parse_candles, store, conn, sleep)
        gaps = _short_gaps(conn, listed)
        missing = _download(get, gaps, parse_candles, store, conn, sleep)
        return {**_digest(conn, "klines", listed, failed), "days_filled": len(gaps) - len(missing), "days_not_published": len(missing)}
    finally:
        conn.close()


def collect_funding(get: Get, db: str | Path, chosen: Iterable[str], *, sleep: Callable[[float], None] = time.sleep) -> dict[str, Any]:
    conn = sqlite3.connect(db)
    try:
        conn.executescript(SCHEMA)
        listed = _names(_patient(get, sleep), "fundingRate", sorted(chosen))
        store = lambda symbol, rows: conn.executemany("INSERT OR REPLACE INTO funding VALUES (?,?,?)", [(symbol, *row) for row in rows])  # noqa: E731
        failed = _download(get, _flat(listed), parse_funding, store, conn, sleep)
        return _digest(conn, "fundingRate", listed, failed)
    finally:
        conn.close()


def load(db: str | Path) -> tuple[dict[str, dict[int, Candle]], dict[str, list[tuple[int, float]]]]:
    """``({contract: {day: Candle}}, {contract: [(ts, rate)] in time order})``; a symbol's second contract is ``SYMBOL#2``."""
    path = Path(db)
    if not path.is_file():
        return {}, {}
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        prices: dict[str, dict[int, Candle]] = {}
        starts: dict[str, list[tuple[int, str]]] = {}  # per symbol: first day and name of each contract
        last: tuple[str, int, float] | None = None
        for symbol, day, opened, close, vwap, money in conn.execute("SELECT symbol, day, open, close, vwap, money FROM candles ORDER BY symbol, day"):
            if symbol in EXCLUDED:
                continue
            if last is None or last[0] != symbol:
                starts[symbol] = [(day, symbol)]
            elif day - last[1] > NEW_CONTRACT_GAP or not 1 / NEW_CONTRACT_RATIO < opened / last[2] < NEW_CONTRACT_RATIO:
                starts[symbol].append((day, f"{symbol}#{len(starts[symbol]) + 1}"))
            if starts[symbol][-1][1] not in EXCLUDED_CONTRACTS:
                prices.setdefault(starts[symbol][-1][1], {})[day] = Candle(close, vwap, money)
            last = symbol, day, close
        rates: dict[str, list[tuple[int, float]]] = {}
        for symbol, ts, rate in conn.execute("SELECT symbol, ts, rate FROM funding ORDER BY symbol, ts"):
            for day, name in reversed(starts.get(symbol, [])):
                if ts >= day * DAY:
                    if name in prices:
                        rates.setdefault(name, []).append((ts, rate))
                    break
    finally:
        conn.close()
    return prices, rates
