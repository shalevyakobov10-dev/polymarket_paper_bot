# claim: backfill שעתי של Perps מאז ההשקה, H11 על מדגם מלא ו-H12

- סוכן: Claude
- מטרה: הבדיקה ב-#107 הראתה ש-`/v1/info/mark-history` מחזיר מחירי mark שעתיים מאז ההשקה (147–231 ימים) בסדר עולה. למלא אותם פעם אחת ולהמשיך בהדרגה בכל סשן, להריץ את H11 (כלל קפוא) על המדגם המלא, ולבדוק את H12 (כלל רשום מראש ב-`research/hypotheses-registry-he.md`, לפני שנקרא נתון אחד).
- קבצים: `perps_history_backfill.py`, `perps_slow_study.py`, `perps_gpu_momentum_study.py` (H13), `perps_horizon_study.py` (מקור הנתונים בלבד), `paper_session_tools.py`, `.github/workflows/paper-session.yml`, `.github/workflows/tests.yml`, `PAPER_SESSION_HE.md`, `research/hypotheses-registry-he.md`, בדיקות
- ענף: `claude/perps-history-backfill`
- בטיחות: GET ציבוריים בלבד דרך הספק הקיים, מוגבל בזמן; כותב רק לטבלה חדשה בארכיון המחקר; בלי מפתחות או פקודות. לא נוגע במנוע, בשערים או במגבלות.
- סטטוס: done (מוזג ב-#108; בסשן הראשי הראשון: 89/89 חוזים, 254,319 שורות)
- עודכן לאחרונה: 2026-12-22
