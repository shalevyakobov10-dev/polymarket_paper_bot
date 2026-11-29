# כפילות בין `core/` למודולי השורש — ניתוח (Claude, 29.11.2026)

בסיס הניתוח: ענף האינטגרציה `claude/integrate-release-candidate` (PR #55). קריאת קוד וסריקת imports; לא הורצה מערכת חיה.

## תמונת מצב

- `core/` (כ-800 שורות) הוא **שכבת תזמור דקה מעל מודולי השורש**, לא מערכת מקבילה. `core/decision_loop.py` מייבא את `paper_trading.PaperTrader`, `live_order_preflight` ואת `risk_manager` שבשורש.
- מודולי השורש לא מייבאים כלום מ-`core/`.
- נקודת הכניסה שנפרסת (`Dockerfile` → `service_supervisor.py`) **לא משתמשת ב-`core/` בכלל**. `main.py` (לולאת ה-AI) רץ רק ב-workflow של CI בשם `ai-paper-cycle` על קובץ שווקים לדוגמה.

## טבלת חפיפה

| ב-`core/` | מקביל בשורש | חפיפה | מי חזק יותר | שימוש בפועל |
|---|---|---|---|---|
| `order_state_machine.py` (167 שורות; JSON בקובץ, 9 מצבים, נעילת thread) | `order_lifecycle.py` (475) + `order_journal.py` (1020, SQLite) | **חלקית.** שניהם מנהלים מחזור חיים של פקודה | השורש. יש בו מצב `submission_unknown`, התאמה (reconciliation) וביקורת עקביות. ב-`core/` אין דרך לייצג שליחה שתוצאתה לא ידועה | `core` בשימוש `main.py` ו-`decision_loop`; השורש בשימוש `live_execution_gateway`, `order_staging` |
| `live_gateway.py` (109; פקודת GTC אחת דרך `py-clob-client` הישן) | `live_execution_gateway.py` (552; FAK, יומן, נעילה, שערים) | **כן.** אותו תפקיד | השורש. `core` משתמש ב-SDK אחר (`py-clob-client`, רק ב-`requirements-live.txt`) מזה שהפרויקט מצמיד (`polymarket-client`) | `core`: רק `decision_loop`. חסום על ידי `LIVE_ORDER_SUBMISSION_IMPLEMENTED = False` |
| `public_stream.py` (54; `websockets`) | `market_stream.py` (209; `websocket-client`) | **כן.** אותו feed, ספריות שונות | השורש | `core/public_stream`: רק בדיקה. **קוד מת** בנתיב הרגיל |
| `risk_manager.py` (95; Kelly חלקי) | `risk_manager.py` (107) | **לא.** `core` עוטף את השורש ומוסיף קביעת גודל | משלימים | בשימוש |
| `trade_log.py` (90; CSV/JSON עם הסתרת סודות) | אין | לא | ייחודי | בשימוש |
| `decision_loop.py`, `ai/*`, `config.py`, `main.py` | אין | לא | ייחודיים | בשימוש |

## בעיות שנמצאו

1. `decision_loop` מזין את בדיקת ה-preflight בקלטים קבועים: `release_gates` כולם `True`, `book_age_seconds = 1.0`. הבטיחות נשענת רק על `LIVE_ORDER_SUBMISSION_IMPLEMENTED = False`. ב-#55 ה-gateway נכשל סגור כשחסרים קלטי חשבון, אבל הקלטים הקבועים עדיין שם.
2. נתיב חי נסתר שדורש ספריית SDK שאינה בתלויות הרגילות.
3. שתי מכונות מצב לפקודות, כשרק אחת יודעת לייצג "לא יודע אם נשלחה".

## המלצה (החלטת Lead, כל שלב ב-PR נפרד אחרי מיזוג #55)

1. **שורש הוא הקנוני לכל מה שקשור לביצוע חי ופקודות.** `core/live_gateway.py` יימחק, ו-`decision_loop` יפנה ל-`order_staging`/`live_execution_gateway` (שנשארים חסומים). זה מסיר את ה-SDK הישן ואת הקלטים הבדויים.
2. **`core/public_stream.py` יימחק** יחד עם הבדיקה שלו, כי הוא לא בשימוש.
3. **`core/order_state_machine.py` נשאר** לצינור ההחלטה המדומה בלבד, עם הערה מפורשת שאין להשתמש בו לביצוע חי.
4. אחרי כל שלב: הרצת כל הבדיקות וה-CI, ועדכון הבדיקות של #52 שנוגעות בקוד שהוסר.

## סטטוס ביצוע (29.11.2026)

בוצע ב-PR `claude/core-cleanup`:
- `core/live_gateway.py` נשאר כמעטפת קטנה **שאינה שולחת פקודות** (הוסרו `build_clob_client`, `post_limit_buy` וה-SDK הישן). זה במקום מחיקה מלאה, כדי לא לשבור את הממשק של `decision_loop`/`main.py`.
- `core/public_stream.py` נמחק; התלות `websockets` הוסרה מ-`requirements.txt`; `requirements-live.txt` (`py-clob-client`, `web3`) נמחק כי אינו מוזכר בשום מקום.
- `core/order_state_machine.py` נשאר עם הערה שאסור להשתמש בו לביצוע חי.
- נשאר פתוח: הקלטים הקבועים ב-`decision_loop` ל-preflight (שערי השקה כולם `True`, גיל ספר 1 שנייה). כרגע בלתי מסוכן כי ה-gateway לא שולח; יש להחליף בקלטים אמיתיים או להסיר את הקריאה.

## מה לא נבדק

- לא הרצתי את `main.py` מול נתוני שוק אמיתיים.
- לא בדקתי אם יש צרכנים חיצוניים של `core/live_gateway` או `core/public_stream` מחוץ למאגר.
- ChatGPT מתבקש לתקן את הטבלה אם יש לו הקשר שחסר לי (משימה 002).
