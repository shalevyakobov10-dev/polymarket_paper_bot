# claim: בדיקת עומק ההיסטוריה הציבורית של Perps (klines / mark-history / trades)

- סוכן: Claude
- מטרה: המחקרים מוגבלים ל-14 ימי צילומים שאנחנו צוברים לבד. התיעוד מראה `GET /v1/info/klines` (עד 1000 נרות לבקשה), `GET /v1/info/mark-history` ו-`GET /v1/info/trades`, בלי לציין עומק היסטוריה, סדר שורות או משמעות `side`. לבדוק מול ה-API האמיתי לפני שבונים על זה: (1) backfill שעתי/יומי ל-H11, (2) markout לא מוטה למייקר מזרם העסקאות.
- קבצים: `perps_history_probe.py`, `tests/test_perps_history_probe.py`, `.github/workflows/perps-public-api-smoke.yml`, `.github/workflows/tests.yml` (Compile)
- ענף: `claude/perps-history-probe`
- בטיחות: כמה עשרות GET ציבוריים דרך הספק הקיים; בלי מפתחות, בלי כתיבת מצב, בלי קוד פקודות. לא מכשיל את ה-CI.
- סטטוס: done (מוזג ב-#107)
- עודכן לאחרונה: 2026-12-22
