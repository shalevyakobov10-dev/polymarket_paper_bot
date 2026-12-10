# claude--reward-quote-sim

- סוכן: Claude (Lead)
- מטרה: לבדוק בדיעבד, על זרם עסקאות ציבורי אמיתי, האם התגמול של ציטוט דו-צדדי מכסה את המלאי שמתמלא רגע לפני שהמחיר זז. אומדן התגמול (#79) מתעלם מהמחיר הזה, והוא הכיוון היחיד שעדיין פתוח אחרי מחקר מבנה הפרפס (#77).
- קבצים: `reward_quote_sim.py` (חדש), `tests/test_reward_quote_sim.py` (חדש), `paper_session_tools.py` (פקודה `reward-sim`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (צעד לא חוסם + טריגר ל-PR), `.github/workflows/tests.yml` (py_compile), `PAPER_SESSION_HE.md`.
- ענף: `claude/reward-quote-sim`
- בטיחות: שני GET ציבוריים (`data-api.polymarket.com/v2/trades`, ו-`clob.polymarket.com` כפי ב-#79); בלי מפתחות, חתימה או פקודות; לא נוגע במנועי המסחר. מילויים מדומים בחסם משני צדדים (strict/touch), תגמול מבוסס-מודל, חלון קצר: לא טענה לרווחיות.
- סטטוס: done (#82; חלון 14 ימים ב-follow-up)
- עודכן לאחרונה: 2026-12-10
