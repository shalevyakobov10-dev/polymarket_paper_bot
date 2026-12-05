# claude--trade-stats-in-session

- סוכן: Claude (Lead)
- מטרה: סטטיסטיקת עסקאות לכל סשן paper (mean/stdev/t-stat/רווח-סמך, פירוק לפי כיוון/סיבת סגירה/מכשיר, drawdown של הרצף), מאוחדת על חשבון ה-paper הנוכחי והאפוקים שהועברו לארכיון, כדי שאפשר יהיה לשפוט אם יש יתרון סטטיסטי ולא רק PnL גולמי.
- קבצים: `paper_session_tools.py` (`trade-stats`, `_append_section`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml`, `PAPER_SESSION_HE.md`.
- ענף: `claude/trade-stats-in-session`
- בטיחות: קריאה בלבד (sqlite mode=ro); לא משנה החלטות מסחר; אינו טוען לאימות.
- סטטוס: in_progress
- עודכן לאחרונה: 2026-12-05
