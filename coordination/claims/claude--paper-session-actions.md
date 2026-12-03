# claude--paper-session-actions

- סוכן: Claude (Lead)
- מטרה: הרצת שירות ה-paper (אותו `service_supervisor.py` ואותן הגדרות של `.railway/railway.ts`) ב-GitHub Actions בחלונות של ~5.5 שעות, עם העברת מצב SQLite בין חלונות כ-artifact, כדי שייאסף ניסיון paper לפני שיש פריסה ב-Railway.
- קבצים: `.github/workflows/paper-session.yml`, `paper_session_tools.py`, `tests/test_paper_session_tools.py`, `PAPER_SESSION_HE.md`, שורת compile ב-`tests.yml`. לא נוגעים בקוד השירות.
- ענף: `claude/paper-session-github-actions`
- בטיחות: paper בלבד, בלי סודות. הכלי מאמת שכל מתג חי/חשבון כבוי (DRY_RUN=true, LIVE_*=false, ENABLE_USER_ORDER_MONITOR=false) ושאין מפתח פרטי בסביבה, אחרת ה-job נכשל לפני שהשירות עולה.
- מגבלות: לא מחליף פריסה אמיתית (פערים קצרים בין חלונות, התזמון best-effort, ה-artifact נשמר 30 יום).
- סטטוס: in_progress (פעיל: שרשרת סשנים רצה; #63, #64)
- עודכן לאחרונה: 2026-12-03
