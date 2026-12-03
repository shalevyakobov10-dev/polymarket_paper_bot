# claude--live-perps-protection

- סוכן: Claude
- מטרה: שכבת הגנה לביצוע חי בפרפס — stop חובה בצד הבורסה, בדיקת מרחק מחיסול, התמדת מזהי stops, סיווג כשלים חולפים מול סופיים.
- קבצים: `live_bot/**`, `tests/test_live_bot_protection.py` (שטוח — כדי לא להצל את חבילת `live_bot`), שורת compile ב-`.github/workflows/tests.yml`. לא נוגעים בקבצי ChatGPT.
- ענף: `claude/live-perps-protection`
- בסיס: `main`
- סטטוס: done — שלב 1 (`protection.py`, #60) ושלב 2 (`closer.py`, #66) מוזגו; חיבור לשירות, מפעיל וניהול סשן/credentials ידרשו הכרעת בעלים על שחרור (לא התחיל)
- ראיות כיום: unit/fake-exchange בלבד (לא נבדק מול בורסה חיה)
- עודכן לאחרונה: 2026-11-30
