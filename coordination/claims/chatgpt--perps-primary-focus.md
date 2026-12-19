# chatgpt--perps-primary-focus

- סוכן: ChatGPT (Contributor)
- מטרה: להתאים את מחקר ה-Paper להעדפת Perps ראשי ו-Event/Prediction Markets משני וקטן.
- בחירת נתונים: סריקת Perps מדרגת חוזים חדשים לפי נפח מסחר 24 שעות ואז Open Interest; פוזיציות פתוחות נשארות בעדיפות עליונה. זהו ranking של תקציב איסוף ספרים, לא signal כניסה.
- Fee coverage: סטטוס ה-worker כולל כיסוי לוחות עמלות לפי category וסמלי שווקים שאין להם schedule מאומת. לא ממציאים עמלה חסרה; מנוע הכניסה ממשיך לחסום כניסה בלי נתוני עמלה עדכניים.
- פרופיל Event משני ב-Paper: חשיפה פתוחה מקסימלית $2.50, פוזיציה $1, עד שתי פוזיציות, סבב כל 15 דקות, הון התחלתי מתוכנן $25, הפסד יומי $1.25. הערכים אינם מאפסים מסד SQLite קיים.
- חיסכון במחקר: הוסר מסשן ה-Paper המתוזמן איסוף CLOB event/reward וחישוביו; הכלים נשארו ידניים. זמן הסשן מוקצה ל-Perps market structure ול-funding study.
- תפעול: PERPS_MARKET_LIMIT=20 ו-watchdog timeout=420s, שמכסה את תקציב הסריקה והעדפת עד 10 פוזיציות פתוחות.
- בטיחות: Paper-only, DRY_RUN=true, כל live flags נשארים false. אין מפתחות, חתימות, פקודות, או פריסה בשינוי הזה.
- קבצים: perps_market_data.py, perps_market_worker.py, paper_session_tools.py, perps_funding_study.py, control_center.py, app.py, .railway/railway.ts, .env.example, workflow, tests, limits.lock.json.
- הסתייגות: הראיות הקיימות ב-Paper עדיין מראות תוחלת נטו שלילית לאסטרטגיות שנבדקו; השינויים משפרים כיסוי, דירוג וניטור ואינם טוענים שיש edge או מוכנות ל-Live.
- ענף: feat/perps-primary-focus
- סטטוס: implementation ready for CI/review
