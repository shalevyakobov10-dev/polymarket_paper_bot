# claim: שמירת מצב ה-paper לא תיחתך במגבלת הזמן

- סוכן: Claude
- מטרה: סשן 51203784585 הסתיים כ-cancelled: השמירה (13 דקות, artifact של 5.96GB שגדל בכל סשן) נגמרה בדיוק במגבלת 355 הדקות. שחזור איטי בכמה דקות היה מאבד שש שעות של מצב. לארוז בכל הליבות, לשמור זמן קבוע לשמירה, ולדלג על מצב פגום בשחזור במקום להתחיל מריק.
- קבצים: `.github/workflows/paper-session.yml`, `paper_session_tools.py` (`service-seconds`), `tests/test_paper_session_tools.py`, `PAPER_SESSION_HE.md`
- ענף: `claude/paper-session-save-budget`
- בטיחות: אין שינוי במנוע, בשערים או במגבלות. קריאת הפורמט הישן נשמרת, ולכן המעבר לא מאבד מצב.
- סטטוס: review
- עודכן לאחרונה: 2026-12-23
