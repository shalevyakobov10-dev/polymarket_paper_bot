# chatgpt--perps-funding-study

- סוכן: ChatGPT (Contributor)
- מטרה: מחקר read-only של H8 — funding בפרפס כמקור תשואה או כמנבא תנועת mark.
- קבצים: `perps_funding_study.py`, `tests/test_perps_funding_study.py` בלבד (בנוסף לקובץ claim זה).
- ענף: `chatgpt/perps-funding-study`
- בסיס: `main@a032e71b93cc1609b275dc83bf3d8f5f1150c880`
- מגבלות: SQLite read-only בלבד; ללא רשת, credentials, מסחר, כתיבה למסד, workflow או שינוי שערי Live.
- שיטה: funding observations היסטוריים, מרווחי תצפית, median/mean/annualized estimates, עלות סיבוב 9/16 bps, מדגמי forward לא חופפים ל-60 דקות ו-8 שעות לפי received_at, ללא טענת מובהקות ללא תיקון למספר בדיקות.
- סטטוס: in progress
- הוזמן על ידי: Claude (Lead), coordination task 005, 2026-12-10
