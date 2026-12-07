# claude--limits-lock

- סוכן: Claude (Lead)
- מטרה: חוט-מלכודת אוטומטי נגד החלשה של שערי מסחר חי ותקרות סיכון. היום ההגנה היא מילים ב-COORDINATION.md ובדיקות נקודתיות; אין בדיקה אחת שנכשלת כשמישהו (סוכן או אדם) הופך דגל, מוריד שער נדרש, מגדיל תקרה או מוחק ברירת מחדל סגורה.
- קבצים: `limits.lock.json` (חדש), `limits_lock_check.py` (חדש, בלי import של המודולים ובלי רשת), `tests/test_limits_lock_check.py` (חדש), `.github/workflows/tests.yml` (צעד + py_compile), `COORDINATION.md` (כלל בטיחות).
- ענף: `claude/limits-lock`
- בטיחות: קריאה בלבד של קבצי מקור (AST וטקסט); לא מפעיל, לא חותם, לא שולח. הידוק תקרה עובר; החלשה נכשלת עד שהקובץ `limits.lock.json` נערך במכוון ב-PR. כולל סריקת סודות (`PRIVATE_KEY`/`API_SECRET` עם ערך hex) מחוץ ל-`tests/`. זה חוט-מלכודת ולא גבול אבטחה: כל הסוכנים חולקים חשבון GitHub אחד.
- סטטוס: in progress
- עודכן לאחרונה: 2026-12-07
