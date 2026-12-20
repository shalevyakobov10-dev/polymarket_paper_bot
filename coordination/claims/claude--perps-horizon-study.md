# claude--perps-horizon-study

- סוכן: Claude (Lead)
- מטרה: השערה H11. בטווח של שניות ודקות עלות סיבוב (9..16 נקודות בסיס) גדולה מהתנועה הטיפוסית, ולכן כל כלל כיוון הפסיד. עלות קבועה לעסקה, ותנועה גדלה עם זמן ההחזקה, כך שהשאלה הראשונה לבוט שמתרכז בפרפס היא אם אותות איטיים (1/4/12 שעות) מכסים עלות. מחקר תיאורי לקריאה בלבד על ארכיון הסנאפשוטים, בחוק קבוע מראש.
- קבצים: `perps_horizon_study.py` (חדש), `tests/test_perps_horizon_study.py` (חדש), `paper_session_tools.py` (פקודה `horizon-study`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (צעד אחד + פילטר נתיבים), `.github/workflows/tests.yml` (רשימת compile), `PAPER_SESSION_HE.md`, `research/hypotheses-registry-he.md`.
- ענף: `claude/perps-horizon-study`
- בטיחות: קריאה בלבד מקובץ SQLite (`mode=ro`); בלי רשת, מפתחות, חתימה או פקודות; לא נוגע במנועי המסחר. הצעד ב-workflow הוא `continue-on-error` ולא יכול להפיל סשן.
- סטטוס: in-progress
- עודכן לאחרונה: 2026-12-20
