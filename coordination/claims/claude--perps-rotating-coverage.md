# claude--perps-rotating-coverage

- סוכן: Claude (Lead)
- מטרה: להרחיב את כיסוי הנתונים של ה-Perps לכל היקום (89 חוזים, לא רק ה-20 הפעילים ביותר). נמדד ב-CI: רק חוזי equity (38) מכוסים בלוח עמלות ציבורי ולכן רק הם ניתנים למסחר במנוע ה-paper, אבל הדגימה לפי נפח מושכת בעיקר קריפטו (נעקבו כ-7 חוזי equity). הפתרון: הפרוסה היציבה (`PERPS_MARKET_LIMIT`, מדורגת לפי נפח ו-OI) נדגמת בכל סבב בדיוק כמו קודם, ו-`PERPS_ROTATING_SLOTS` חוזים נוספים מתחלפים בין שאר היקום לפי סמן שנשמר בקובץ הסטטוס, כך שכל חוזה צובר היסטוריה לאורך זמן. ברירת מחדל 0 = אין שינוי בהתנהגות.
- קבצים: `perps_market_data.py` (`rotating_slots`, `discovery_offset`, מטא-דאטה של הסבב), `perps_market_history_store.py` (`instrument_count`), `perps_market_worker.py` (סמן, כיסוי היקום, תקציב watchdog, קידום הסמן לפי `rotating_slots`), `service_supervisor.py` (העברת `PERPS_ROTATING_SLOTS` ותקציב watchdog), `.railway/railway.ts` (`PERPS_ROTATING_SLOTS=10`, watchdog 500), `.env.example`, `README.md`, טסטים מתאימים.
- ענף: `claude/perps-rotating-coverage`
- קרדיט: ליבת הרוטציה (הסמן המתמשך, ספירת מכשירים מובחנים, בדיקות) נלקחה מ-#91 של ChatGPT באמצעות `git cherry-pick -x` (ששת הקומיטים המקוריים נשמרים בהיסטוריה). שיניתי את הסמנטיקה: ב-#91 הרוטציה החליפה את כל הפרוסה; כאן הפרוסה היציבה נשארת קבועה והרוטציה היא תוספת. לא נלקחו שינויי הסיכון/ה-Event sleeve של #91.
- בטיחות: אוסף נתונים ציבורי בלבד. אין שינוי בשערי ה-live, ב-`limits.lock.json` או במגבלות סיכון (`limits_lock_check.py` ירוק). פוזיציות פתוחות נשארות בעדיפות ראשונה ומחוץ לפרוסות. תקרה: `PERPS_MARKET_LIMIT + PERPS_ROTATING_SLOTS <= 50`.
- סטטוס: done (מוזג ב-#102; אומת בסשן אמיתי: 30 שווקים בסבב מתוך 89, בריכת רוטציה 69)
- עודכן לאחרונה: 2026-12-21
