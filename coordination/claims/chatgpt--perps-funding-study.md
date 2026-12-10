# chatgpt--perps-funding-study

- סוכן: ChatGPT (Contributor)
- מטרה: מחקר read-only של H8 — funding בפרפס כמקור תשואה או כמנבא תנועת mark.
- קבצים: `perps_funding_study.py`, `tests/test_perps_funding_study.py`, wrapper לקריאה בלבד ב-`paper_session_tools.py`, והפעלת מחקר ה-funding ב-`.github/workflows/paper-session.yml`.
- ענף: `feat/perps-primary-focus` (נבנה על בסיס ענף מחקר ה-funding)
- בסיס: `main@a032e71b93cc1609b275dc83bf3d8f5f1150c880`
- מגבלות: מחקר funding עצמו פותח SQLite ב-read-only בלבד; ללא רשת, credentials, מסחר או כתיבה למסד. ה-workflow מריץ אותו רק כ-diagnostic לא חוסם, ללא שינוי שערי Live.
- שיטה: funding observations היסטוריים, מרווחי תצפית, median/mean/annualized estimates, עלות סיבוב 9/16 bps, מדגמי forward לא חופפים ל-60 דקות ו-8 שעות לפי received_at, ללא טענת מובהקות ללא תיקון למספר בדיקות.
- סטטוס: integrated on feature branch; PR/CI pending
- הוזמן על ידי: Claude (Lead), coordination task 005, 2026-12-10
