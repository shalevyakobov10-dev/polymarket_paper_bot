# ריצת paper ב-GitHub Actions (בלי פריסה)

השירות של הריפו עדיין **לא פרוס בענן** (ראו `DEPLOY_RAILWAY_HE.md`). כדי שיצטבר ניסיון paper בינתיים, ה-workflow
`.github/workflows/paper-session.yml` מריץ את אותו שירות (`service_supervisor.py`) עם אותן הגדרות של `.railway/railway.ts`,
בחלונות של כ-5.5 שעות כל 6 שעות, ומעביר את מסדי ה-SQLite מחלון לחלון כ-artifact (`paper-data`, נשמר 30 יום).

**paper בלבד.** אין סודות. לפני שהשירות עולה `paper_session_tools.py` בודק ש-`DRY_RUN=true`, כל `LIVE_*=false`,
`ENABLE_USER_ORDER_MONITOR=false` ושאין מפתח פרטי בסביבה; אחרת ה-job נכשל.

## שרשור סשנים (כי ה-cron של GitHub לא הופעל)
ה-cron של GitHub הוא best-effort, ולא הפעיל את הסשן הבא ביממה הראשונה. לכן כל סשן, בסיומו, מבקש את הסשן הבא
(`gh workflow run`, עם `GITHUB_TOKEN`). הגנות: לא מ-PR; לא כש-`chain=false`; לא אם הסשן מת בתוך פחות מ-30 דקות
(כדי שלולאת קריסות תיעצר); בהרצה ידנית אפשר לבחור `chain=false`. **לעצירה מלאה:** Actions → "Paper session" → ⋯ → Disable workflow.
כל המצב נשמר ב-artifact, וסשן שנכשל בלי artifact מתחיל ממצב ריק (נרשם בלוג).

## מנוע הפרפס עוצר על פער ב-funding (ופיוס)
מנוע ה-paper של הפרפס (של ChatGPT) **עוצר את עצמו בכוונה** כשהשירות היה למטה בזמן שהיה funding settlement ופוזיציה פתוחה
(`funding_history_gap` ודומיו): הוא מסרב להעריך funding שלא נצפה ודורש "פיוס ידני". בלי טיפול, כל פער כזה עוצר את
צבירת הראיות לתמיד. לכן לפני שהשירות עולה, `paper_session_tools.py reconcile` בודק את חשבון ה-paper: **רק** אם הוא עצור
בגלל משפחת `funding_*` / `published_funding_*`, הוא מארכב אותו לקובץ `perps_paper.archived-<זמן>-<סיבה>.sqlite3` (עם מצב הסגירה
ביומן `reconciliations.jsonl`) והמנוע פותח אפוק חדש. עצירות על מגבלות סיכון (drawdown) **אף פעם** לא עוקפים.
מספרי הביצועים לכן הם לפי אפוק, והם תיאוריים בלבד (`out_of_sample_validated: False`).

## איפה רואים תוצאות
- ענף `paper-data` בריפו: `latest/latest.md` (תקציר אחרון, עם פרק Highlights: ביצועי paper מצטברים, עסקאות, עמלות, בריאות רכיבים), `latest/endpoints/*.json`, ו-`history/*.json` (קובץ קטן לכל חלון).
  בסוף כל חלון נוסף גם פרק **"Perps paper trade statistics"**: ממוצע/סטיית תקן/t-stat ורווח-סמך משוער לעסקה, פירוק לפי כיוון/סיבת סגירה/מכשיר, ו-drawdown של רצף העסקאות, מאוחד על חשבון ה-paper הנוכחי וכל האפוקים שהועברו לארכיון. בלי טענה ליתרון: אם רווח-הסמך כולל אפס, אין עדות ליתרון.
  בסוף כל חלון רץ גם **walk-forward** של המדיניות הקפואה על כל היסטוריית השוק שנצברה עד כה (`latest/walk_forward.json`, ופרק "Walk-forward diagnostic" בתקציר). זה אבחון תיאורי בלבד: עד שיש מספיק עסקאות הוא יציג `insufficient_sample`, וגם "עבר" אינו אימות או אישור למסחר חי.
- דף ה-job ב-Actions (Summary).
- הרצה ידנית: Actions → "Paper session (GitHub-hosted)" → Run workflow (אפשר לבחור דקות).

## מגבלות (בכוונה, בגלל שזה לא שרת)
- פערים של עד כמה דקות בין חלונות, ותזמון ה-cron של GitHub הוא best-effort.
- הריפו ציבורי, ולכן ענף `paper-data` ציבורי: הוא מכיל רק נתוני paper ציבוריים, בלי חשבון ובלי סודות.
- זה לא מחליף פריסה אמיתית ב-Railway ולא נותן ראיות על ביצוע חי (השהיה, מילויים, עמלות אמיתיות).
- אם ה-artifact הקודם פג או חסר, הסשן מתחיל ממצב ריק (ונאמר זאת בלוג).
