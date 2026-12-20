# claude--perps-fee-probe

- סוכן: Claude (Lead)
- מטרה: בנתוני ה-CI האמיתיים רק 2–4 מתוך 22–34 חוזים תמידיים מקבלים לוח עמלות ציבורי (מניות כן; קריפטו 0/18, סחורות 0/2), ולכן מנוע ה-paper חוסם ~98.6% מהכניסות (`current_public_taker_fee_schedule_missing_or_stale`). לפני כל החלטה על טיפול בקטגוריות החסרות נוסף כאן אבחון read-only שמדפיס מה בדיוק `/v1/info/fees` מחזיר (שורות, קטגוריות, שיעורים, מדרגות) ואילו קטגוריות של מכשירים אין להן שורת עמלה.
- קבצים: `perps_fee_probe.py` (חדש), `tests/test_perps_fee_probe.py` (חדש), `.github/workflows/perps-public-api-smoke.yml` (צעד אבחון אחד, `continue-on-error`, + compile), `.github/workflows/tests.yml` (רשימת compile).
- ענף: `claude/perps-fee-probe`
- בטיחות: קורא רק שני endpoints ציבוריים דרך ה-provider הקיים; לא כותב לשום מצב מנוע, לא משנה עמלה/מגבלה/מדיניות; בלי מפתחות, חתימה, הזמנות או פקודות; כל כשל מדווח בשדה `error` ולא נזרק. אין שינוי בהתנהגות מנוע ה-paper — החלטה על עמלת ברירת מחדל לקטגוריות חסרות תתקבל בנפרד ובמודע (משנה את ראיות מדיניות ה-paper הקפואה).
- סטטוס: in progress (PR פתוח; אחרי הרצת ה-smoke ב-CI ממלאים כאן את הממצא)
- עודכן לאחרונה: 2026-12-20
