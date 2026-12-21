# claude--perps-funding-chunked

- סוכן: Claude (Lead)
- מטרה: לתקן את איסוף היסטוריית ה-funding. ה-API מחזיר עד 100 שורות לתשובה וכל המכשירים מתיישבים כל שעה (הוכח ב-#99), ולכן בקשת 14 הימים של מחקר ה-funding נחתכה (`more: true`) ונדחתה אצל כל המכשירים; H8 ראה רק 6 מכשירים. הספק מבקש עכשיו חלונות ארוכים בחלקים של 72 שעות וממזג; ה-worker קורא בהפעלה ראשונה את כל ה-lookback ואחר כך ממשיך מכמה שעות לפני ה-settlement האחרון השמור (בקשה אחת למכשיר בכל מחזור).
- קבצים: `perps_market_data.py` (`load_funding_history` בחלקים + `_load_funding_chunk`), `perps_market_history_store.py` (`latest_funding_timestamp_ms`), `perps_market_worker.py` (המשך מדורג והודעת `PerpsAPIError` ב-`last_error`), `tests/test_perps_market_data.py`, `tests/test_perps_market_history_store.py`, `tests/test_perps_market_worker.py`, `PAPER_SESSION_HE.md`, `research/hypotheses-registry-he.md`, `coordination/claims/claude--perps-funding-probe.md`.
- ענף: `claude/perps-funding-chunked`
- בטיחות: אוסף נתונים ציבורי בלבד, בלי מפתחות/חתימה/הזמנות ובלי שינוי מגבלות או מדיניות. הגנת "אין נתון חלקי" נשמרת: חלק עם `more: true` או שני חלקים שמתנגשים על settlement אחד מכשילים את כל הקריאה. חלון של עד 72 שעות הוא בקשה אחת בדיוק כמו קודם (מנוע ה-paper לא משתנה); חלון מעל 60 יום נדחה. חריגות שאינן `PerpsAPIError` נשארות בלי פרטים ב-status.
- סטטוס: done (#100). אימות בסשן PR אמיתי (3 דקות, API אמיתי): מחקר ה-funding ראה **21 מכשירים ו-6,525 תצפיות** (קודם 6 מכשירים ו-939), כולם עם n≥30 (336 settlements ל-14 ימים). ההיסטוריה נאספת עכשיו לכל המכשירים שנדגמים.
- עודכן לאחרונה: 2026-12-21
