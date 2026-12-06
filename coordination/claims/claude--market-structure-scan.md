# claude--market-structure-scan

- סוכן: Claude (Lead)
- מטרה: מחקר "מבנה שוק" לקריאה בלבד בשוקי CLOB של Polymarket, אחרי עמלות: האם קיים פער מחיר מתועד (קנייה של YES+NO מתחת ל-$1, סכום YES בכל תוצאות אירוע negRisk מתחת ל-$1), כמה זמן הוא נשאר, כמה עומק יש בו, ומה רוחבי הספרים לעומת העמלה. מנוע המומנטום של הפרפס לא מראה יתרון, ואין בריפו שום בדיקה של פערי מבנה.
- קבצים: `market_structure_scan.py` (חדש), `tests/test_market_structure_scan.py` (חדש), `paper_session_tools.py` (פקודה `market-structure`), `.github/workflows/paper-session.yml` (דגימה ברקע בזמן הסשן + צעד דוח לא חוסם), `.github/workflows/tests.yml` (py_compile), `PAPER_SESSION_HE.md`.
- ענף: `claude/market-structure-scan`
- בטיחות: קריאה בלבד מ-Gamma ומספרי פקודות ציבוריים; בלי חתימה, בלי מפתחות, בלי שליחת פקודות; לא נוגע בשום מנוע מסחר. תוצאה חיובית בתמונת-מצב אינה הזדמנות ניתנת לביצוע (ספרים זזים בין קריאות, מילוי חלקי), ולכן נמדדת גם התמדה לאורך סבבים.
- סטטוס: done (#74, #75)
- עודכן לאחרונה: 2026-12-05
