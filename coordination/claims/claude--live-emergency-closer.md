# claude--live-emergency-closer

- סוכן: Claude (Lead)
- מטרה: רכיב סגירת חירום reduce-only לפוזיציות perps שלא הצלחנו להגן עליהן (פלט של `live_bot/protection.py`), מעל `PerpsLiveExecutionGateway` הקיים.
- קבצים: `live_bot/closer.py`, `live_bot/protection.py` (פונקציה `read_open_positions` מוצאת החוצה, בלי שינוי התנהגות), `live_bot/README_HE.md`, `tests/test_live_bot_closer.py`, שורת compile ב-`tests.yml`.
- ענף: `claude/live-emergency-closer`
- בטיחות: לא נוגע בשערי השחרור, בדגלי ה-live או בגייטוויי. רק סגירות (`close_long`/`close_short`), רק דרך הגייטוויי; כל עוד המסחר נעול הוא מחזיר `blocked`. לא מחובר לשום שירות.
- מגבלות: הוכח מול בורסה מדומה בלבד (ראו README_HE.md, "מה לא הוכח").
- סטטוס: in_progress
- עודכן לאחרונה: 2026-12-03
