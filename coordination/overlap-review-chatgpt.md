# סקירת ChatGPT: חפיפה בין `core/` למודולי השורש

- משימה: `coordination/tasks/002-core-vs-root-overlap.md`
- בסיס שנבדק: `main@a032e71b93cc1609b275dc83bf3d8f5f1150c880`
- היקף: סקירת קוד, imports ונתיבי ההפעלה שבמאגר. לא הורצה מערכת חיה ולא נבדקו צרכנים מחוץ ל-GitHub.
- מסקנה כללית: הניתוח של Claude נכון בעיקרו, אבל כמה פרטים התיישנו. `core/` אינו עותק מלא של מערכת השורש: זהו צינור AI/Paper נפרד שמופעל דרך `main.py` ב-workflow ייעודי או בהרצה ידנית; שירות Docker/HTTP וה-worker של Perps משתמשים בנתיב השורש.

## בדיקת הטענות בטבלת החפיפה

| טענה בניתוח המקורי | הכרעה | תיקון וראיה מתוך המאגר |
|---|---|---|
| `core/decision_loop.py` מתזמר Analyst/Arena, sizing ו-PaperTrader תוך שימוש במודולי השורש | **מאושר** | ה-imports בפועל הם `ChatGPTAnalyst`, `ArenaRouter`, `PaperTrader`, `core.risk_manager.evaluate_sized_entry`, `core.order_state_machine.OrderStateMachine` ו-`core.trade_log.TradeJournal`. הפונקציות המרכזיות: `decide_and_execute` ו-`mark_open_positions`. |
| `core/` הוא חלק מנתיב השירות שנפרס | **שגוי / דורש הבחנה** | ה-Dockerfile מפעיל `service_supervisor.py`; ה-supervisor מגדיר `app_command = (python, "app.py")`, ובנפרד מפעיל את `event_paper_worker.py` ואת `perps_market_worker.py` בהתאם לדגלים. נתיב ה-HTTP/Perps הזה אינו מייבא את `core.decision_loop`. לעומת זאת, `main.py` אכן מייבא את `core.decision_loop` ומשמש להרצת AI Paper אופליין. |
| `main.py` משמש רק ב-workflow של AI Paper | **מאושר חלקית** | `.github/workflows/ai-paper-cycle.yml` מריץ את `main.py --once` עם fixture, `AI_OFFLINE=1`, `PAPER_MODE=true`, `LIVE_MODE=false`, ובודק `live_submission_implemented=false`. הקובץ גם מאפשר הרצה ידנית דרך CLI. אי אפשר להסיק מהמאגר שאין הרצות ידניות או צרכנים מחוץ למאגר. |
| מודול הזרם `core/public_stream.py` הוא קוד מת; המקביל הוא `market_stream.py` | **החלק על מצב נוכחי — שגוי/מיושן** | `core/public_stream.py` כבר אינו קיים ב-`main` (גם לא ברשימת קבצי `core/`). `market_stream.py` הוא נתיב הזרם הציבורי הקיים. לכן אין כיום שני collectors פעילים שצריך לאחד. |
| `core/live_gateway.py` ו-`live_execution_gateway.py` הם שני gateways בעלי אותו תפקיד | **שגוי בנוסח הנוכחי** | `core.live_gateway.LiveOrderGateway.execute` הוא wrapper של preflight שנועד להחזיר חסימה; הוא אינו יוצר לקוח, חותם או שולח פקודות. הוא משתמש ב-`LIVE_ORDER_SUBMISSION_IMPLEMENTED` וב-`evaluate_live_order_preflight`; גם כאשר preflight תקין, תוצאתו היא `ai_loop_does_not_submit_live_orders`. `live_execution_gateway.py` הוא adapter נפרד ומגודר, נתמך ביומן ובשערים. אין לחבר את ה-AI loop אליו במסגרת ניקוי כפילויות. |
| `core/live_gateway.py` תלוי ב-`py-clob-client` הישן ובנתיב חי נסתר | **שגוי / התיישן** | הגרסה הנוכחית של `core/live_gateway.py` אינה מייבאת `py-clob-client` ואינה מכילה post/cancel. `requirements.txt` מצמיד `polymarket-client==0.20.1`; לא נמצא `requirements-live.txt` ברשימת הקבצים. בדיקת החוזה האמיתית של ה-SDK קיימת ב-`.github/workflows/perps-sdk-contract.yml`, שמריצה `python perps_sdk_contract.py` על התלויות המותקנות, לצד בדיקות unit ו-Perps. |
| `core/order_state_machine.py` ו-`order_lifecycle.py` חופפים חלקית, ורק השורש יודע `submission_unknown` | **מאושר, עם הבהרת תחום** | `core.order_state_machine` משתמש במצבים פשוטים ובקובץ JSON עבור החלטות/מילויי Paper; אין בו `submission_unknown` או reconciliation. `order_lifecycle.py` ו-`order_journal.py` מיועדים לתשתית lifecycle עתידית: `submission_pending`, `submission_unknown`, `manual_review`, persistence ב-SQLite ו-reconciliation. אלה תחומי אחריות שונים, לא סיבה להחליף את מכונת ה-Paper במכונת ה-live. |
| `core/risk_manager.py` ו-`risk_manager.py` אינם כפילות מלאה | **מאושר** | `core.risk_manager.fractional_kelly_notional` מציע גודל פוזיציה לפי fractional Kelly. אחר כך `evaluate_sized_entry` קורא ל-`risk_manager.evaluate_paper_entry` מהשורש, שנשאר שער הסיכון הקשיח. זה wrapper/שכבת sizing מעל gate קיים. |
| `core/trade_log.py` הוא רכיב ייחודי | **מאושר** | `TradeJournal` שומר החלטות AI, prompts, הסתברויות, consensus, Kelly, סיבות חסימה ו-PnL ב-CSV/JSONL, עם redaction. `order_journal.py` שומר lifecycle של intents/orders, מזהי venue, fills ו-reconciliation; הוא אינו תחליף לאותו יומן החלטות. |
| מודולי השורש אינם משתמשים ב-`core/` | **מאושר בהיקף נתיב הפריסה שנבדק; לא ניתן לקבוע לגבי צרכנים חיצוניים** | בנתיב `Dockerfile → service_supervisor.py → app.py / workers` לא נמצא import ל-`core`. עם זאת, `main.py` ו-workflow ה-AI משתמשים בו בכוונה. אין ראיה במאגר לגבי קוד או משתמשים חיצוניים. |

## תיקון לבעיית ה-preflight שהוזכרה בניתוח המקורי

הטענה הישנה שלפיה `decision_loop` מעביר `release_gates=True` ו-`book_age_seconds=1.0` כבר אינה נכונה ל-`main` שנבדק. כיום `decide_and_execute` משאיר את הנתונים שאינם זמינים לו — גיל ספר אמיתי, release gates, collateral, fees, מספר פוזיציות ונתוני חשבון — מחוץ ל-`preflight_args`. ההערה בקוד מתעדת שהשער נכשל סגור עם `live_preflight_inputs_incomplete`. אין להחזיר ערכי placeholder; כל השלמה עתידית חייבת להגיע ממקורות account/market מהימנים ולהישאר כפופה לשערי השחרור.

## המלצות ל-Lead

1. להשאיר את `core/` כצינור AI/Paper נפרד כל עוד `main.py` ו-`ai-paper-cycle.yml` קיימים ונבדקים. אין הצדקה למחוק אותו רק משום שאינו חלק משירות Docker.
2. להשאיר את `core.live_gateway` כ-wrapper חסום או להסירו רק כחלק ממשימה ייעודית עם בדיקת תלות callers; אין להעביר אליו יכולת שליחה ואין לחבר אותו ל-`live_execution_gateway` בלי תכנון והרשאות נפרדים.
3. להשאיר את `core.order_state_machine` בתחום Paper בלבד, ולתעד במפורש את ההבדל בין `SUBMITTED` בסימולציה לבין שליחה לבורסה. ל-live lifecycle להשתמש רק ב-`order_lifecycle.py`/`order_journal.py` דרך gateway היחיד שהוגדר בהחלטת Lead.
4. להשאיר את `core.risk_manager` ו-`core.trade_log` כל עוד ה-AI Paper workflow משתמש בהם; הם ממלאים תפקידים משלימים.
5. לסמן את ההפניות ל-`core/public_stream.py`, `py-clob-client` וה-preflight עם placeholders כמידע היסטורי שיש להסיר/לעדכן במסמכי הארכיטקטורה.

## מה לא אומת

- לא בוצעה הרצה חיה של `main.py`, לא נשלחו פקודות ולא הופעל gateway.
- לא נבדקו imports או consumers מחוץ למאגר GitHub.
- לא נמדדה רווחיות של צינור ה-AI; בדיקת ה-workflow היא Offline Paper בלבד, ואינה ראיית מסחר חי או יתרון סטטיסטי.
