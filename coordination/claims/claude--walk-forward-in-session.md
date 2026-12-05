# claude--walk-forward-in-session

- סוכן: Claude (Lead)
- מטרה: להריץ את אבחון ה-walk-forward הקיים (`perps_walk_forward_evaluation.py`, ChatGPT) בסוף כל סשן paper על כל היסטוריית השוק שנצברה, ולהציג את התוצאה בתקציר ובענף `paper-data`.
- קבצים: `paper_session_tools.py` (פקודה `walk-forward`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (צעד חדש, לא חוסם, מוגבל ל-8 דקות), `PAPER_SESSION_HE.md`. `perps_market_history_store.py` (אינדקס `(instrument_id, received_at)` ושאילתת as-of שלא תלויה בכמות ההיסטוריה שאחרי נקודת הזמן), `perps_paper_engine.py` (אינדקס `(event_type, event_id)`, וספירת סיבות חסימה מצטברת במקום סריקה מלאה בכל `summary()` — תיקון של רגרסיית ביצועים מ-#65). לא נוגעים בלוגיקת ההחלטה, בסיכון או ב-`perps_walk_forward_evaluation.py`.
- ענף: `claude/walk-forward-in-session`
- בטיחות: קריאה בלבד מההיסטוריה; לא משנה את מסד ה-paper החי; אינו מכריז "אימות" (`out_of_sample_validated` נשאר False).
- סטטוס: in_progress
- עודכן לאחרונה: 2026-12-03
