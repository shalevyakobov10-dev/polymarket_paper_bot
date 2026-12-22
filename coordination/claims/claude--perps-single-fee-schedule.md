# claim: לוח העמלות היחיד של Perps חל על כל החוזים

- סוכן: Claude
- מטרה: מנוע ה-paper חוסם כל חוזה שהקטגוריה שלו לא מופיעה ב-`/v1/info/fees` (51 מתוך 89; כ-81% מחסימות הכניסה). התיעוד הרשמי (`docs.polymarket.com/perps/trading`) קובע שהלוח היחיד של perpetual חל על כל חוזה, בלי קשר לשדה `category` הישן. `perps_account_preflight.py` כבר עובד כך; איסוף הנתונים הציבורי לא. ליישר ביניהם, ולהישאר חסום כשמתפרסמים לוחות שונים והקטגוריה חסרה.
- קבצים: `perps_market_data.py`, `perps_fee_probe.py` (תיעוד), `tests/test_perps_market_data.py`, `README.md`
- ענף: `claude/perps-single-fee-schedule`
- בטיחות: paper ונתונים ציבוריים בלבד. מגבלות הפוזיציה, הסיכון והספרד לא משתנות; אין נגיעה בשערים, ב-`limits.lock.json` או בנתיב הלייב.
- סטטוס: review
- עודכן לאחרונה: 2026-12-22
