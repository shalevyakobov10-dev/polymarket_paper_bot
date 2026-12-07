# claude--perps-structure-study

- סוכן: Claude (Lead)
- מטרה: מחקר לקריאה בלבד על ארכיון ההיסטוריה של הפרפס (`perps_market_snapshots`): האם חוק המומנטום, או ההפוך לו, מכה את שיעור ה-take של אפס יתרון (`stop/(stop+take)`) אחרי ספרד, פגיעת עומק ועמלה, לכל מכשיר ולכל קטגוריה, כולל קטגוריות שנחסמות היום בשער לוח העמלות. בנוסף סחיפה קדימה ו-basis. מנוע ה-paper לא מסחר כמעט ואין מדידה של עלות הביצוע לפי מכשיר.
- קבצים: `perps_structure_study.py` (חדש), `tests/test_perps_structure_study.py` (חדש), `paper_session_tools.py` (פקודה `structure-study`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (צעד לא חוסם + טריגר ל-PR), `.github/workflows/tests.yml` (py_compile), `PAPER_SESSION_HE.md`.
- ענף: `claude/perps-structure-study`
- בטיחות: פותח את ה-DB במצב `mode=ro`; בלי רשת, בלי מפתחות, בלי שליחת פקודות, לא נוגע במנוע ה-paper ולא בשום שער. תוצאה תיאורית ובתוך המדגם בלבד (בלי latency, funding או מגבלות גודל); רק |t| ≥ 3 מסומן.
- סטטוס: in progress
- עודכן לאחרונה: 2026-12-06
