# claude--reward-scan

- סוכן: Claude (Lead)
- מטרה: מדידה לקריאה בלבד של תשואת תגמולי הנזילות (liquidity rewards) בשוקי CLOB של Polymarket: איזה חלק מהבריכה היומית יקבל ציטוט דו-צדדי בגודל המינימלי, כאחוז מההון הכבול, ואיך זה יחסית לתנועת מחיר יומית. מנוע המומנטום בפרפס לא מראה יתרון ואחרי עלויות הוא שלילי (מחקר #77), ומייקרים לא משלמים עמלת taker; זו הכיוון הראשון שמודד מקור הכנסה שאינו כיוון מחיר.
- קבצים: `reward_scan.py` (חדש), `tests/test_reward_scan.py` (חדש), `paper_session_tools.py` (פקודה `reward-scan`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (דגימה ברקע + צעד דוח לא חוסם + טריגר ל-PR), `.github/workflows/tests.yml` (py_compile), `PAPER_SESSION_HE.md`.
- ענף: `claude/reward-scan`
- בטיחות: שני GET ציבוריים בלבד (`clob.polymarket.com/rewards/markets/multi` ו-`/book`); בלי מפתחות, חתימה או פקודות; לא נוגע במנועי המסחר ולא בשום שער. התוצאה חסם עליון מבוסס-מודל (מניח עמידה כל היום, מתעלם ממילויים, מלאי ובחירה שלילית) ולא טענה לרווחיות.
- סטטוס: in progress
- עודכן לאחרונה: 2026-12-07
