# claude--backtest-data-api-prices-history

- סוכן: Claude (Lead)
- מטרה: לתקן את ה-workflow `Historical paper backtest`, שנכשל מאז 2026-12-15. `clob.polymarket.com/prices-history` מחזיר עכשיו HTTP 410 ("CLOB price history has been retired") לכל token, אז לא נאספות נקודות מחיר והריצה יוצאת עם קוד 1. `fetch_price_history` עובר ל-`data-api.polymarket.com/v2/prices-history`: `token_id`, חלון `start`/`end` (end לא כולל, עד 15 יום לבקשה, ולכן חלקים של 14 יום), `bucket_seconds` = fidelity בשניות, ומעבר עמודים עם `next_cursor`. נקודת ה-settlement (`resolution_seconds` 0) מדולגת.
- קבצים: `backtest.py`, `tests/test_backtest.py`.
- ענף: `claude/backtest-data-api-prices-history`
- בסיס: `main`
- בטיחות: קריאת נתונים ציבוריים בלבד; בלי מפתחות, בלי שינוי במגבלות או ב-`limits.lock.json`.
- סטטוס: review
- עודכן לאחרונה: 2026-12-22
