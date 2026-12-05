# claude--blocked-reasons-sanitizer

- סוכן: Claude (Lead)
- מטרה: תיקון פער ב-#65. `entry_blocked_reasons` נוסף לסיכום המנוע אבל `_sanitize_paper_summary` (רשימת ההיתר שמשרתת את `/perps-paper`) זרק אותו, ולכן הוא לא הופיע בתקציר הסשן. הבדיקות של #65 בדקו את המנוע ואת ה-highlights בנפרד על מטען מדומה, בלי המעבר דרך המנקה.
- קבצים: `perps_market_worker.py`, `tests/test_perps_market_worker.py`.
- ענף: `claude/blocked-reasons-sanitizer`
- בטיחות: מוסיף שדה תיאורי בלבד (מילון מחרוזת→מספר שלם, עד 12 ערכים, מפתח עד 80 תווים); לא משנה החלטות מסחר.
- סטטוס: done (ממוזג מיד אחרי CI)
- עודכן לאחרונה: 2026-12-05
