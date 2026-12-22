# claude--perps-paper-session-flatten

- סוכן: Claude (Lead)
- מטרה: למנוע עצירות חוזרות של חשבון ה-paper בגבול בין סשנים. בין שני סשנים רצופים יש רווח של כ-13 דקות; כשהוא כולל settlement שעתי של funding ובחשבון יש פוזיציה פתוחה, המנוע עוצר בכוונה (`funding_mark_observation_missing` / `funding_history_gap`) ונפתח אפוק חדש. נצפה 5 פעמים ב-4 ימים (למשל 21.12: הסשן הקודם הסתיים 19:02, הבא התחיל 19:11, settlement ב-19:00), והפוזיציות הפתוחות נשמטות מסטטיסטיקת העסקאות. הפתרון: הוורקר בודק קובץ דגל בכל סבב ומעביר אותו למנוע (`set_flatten_requested`); כשהדגל פעיל המנוע סוגר את כל הפוזיציות הפתוחות בסיבה `session_end_flatten` (אחרי stop/take-profit בסדר העדיפויות, עם נעילת יציאה אם אין עומק) וחוסם כניסות חדשות בסיבה `session_ending`. ה-workflow מפעיל את הדגל כמה דקות לפני סוף הסשן.
- קבצים: `perps_paper_engine.py`, `perps_market_worker.py`, `.github/workflows/paper-session.yml`, `tests/test_perps_paper_engine.py`, `tests/test_perps_market_worker.py`, `PAPER_SESSION_HE.md`.
- ענף: `claude/perps-paper-session-flatten`
- בטיחות: מצמצם חשיפה בלבד; לא נוגע בשום מגבלת סיכון, ב-`limits.lock.json` או בשערי ה-live. המנוע נשאר מחמיר בדיוק כמו קודם (לא מעריך funding חסר). חוזה התצורה המשותף ל-replay (`perps_paper_config.py`) לא משתנה: ברירת המחדל של הדגל כבויה והוא מופעל רק על ידי הוורקר. נחתמת סגירת סשן אחת לכל גבול, תוויות הסיבה נפרדות כדי שסטטיסטיקת TP/SL לא תתערבב.
- סטטוס: done (מוזג ב-#106)
- עודכן לאחרונה: 2026-12-22
