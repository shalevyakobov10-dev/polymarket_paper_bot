# claim: היסטוריית funding מלאה, מחקר carry ‏(H14) ו-funding בפועל ב-H13

- סוכן: Claude
- מטרה: מחקר H8 ראה רק 14 ימים. ב-22.12 התברר שה-funding בחלק מהחוזים עצום (H100 ‏+167% בשנה, B200 ‏−171%) ושב-NVDA הוא כ-29% בשנה. להוריד את כל ה-settlements השעתיים מאז ההשקה, לבדוק אם הצד שמקבל תשלום מרוויח גם אחרי תנועת המחיר (H14, כלל רשום מראש), ולהוסיף ל-H13 את התשלומים בפועל.
- קבצים: `perps_funding_backfill.py`, `perps_carry_study.py`, `perps_gpu_momentum_study.py` (תנאי מחמיר בלבד), `perps_history_backfill.py` (חילוץ פונקציית ההמתנה ל-429), `paper_session_tools.py`, `.github/workflows/paper-session.yml`, `.github/workflows/tests.yml`, `PAPER_SESSION_HE.md`, `research/hypotheses-registry-he.md`, בדיקות
- ענף: `claude/perps-funding-carry`
- בטיחות: GET ציבוריים בלבד דרך הספק הקיים, מוגבל בזמן; כותב רק לטבלאות מחקר חדשות; בלי מפתחות או פקודות. לא נוגע במנוע, בשערים או במגבלות.
- סטטוס: done (מוזג ב-#109). H14 לא נתמך; H13 נשפט גם עם התשלומים בפועל. בשרשרת הראשית המילוי הראשון של ה-funding נמשך כשלושה ימים
- עודכן לאחרונה: 2026-12-22
