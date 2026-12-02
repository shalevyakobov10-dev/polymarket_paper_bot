# claude--perps-blocked-reasons

- סוכן: Claude (Lead)
- מטרה: לחשוף למה כניסות של מנוע ה-Perps paper נחסמות (בסשן הפייפר הראשון: 5,564 אירועי ENTRY_BLOCKED מול 7 כניסות), כדי שאפשר יהיה להבדיל בין חסימה תקינה (למשל max_open_positions, spread) לבין תקלה במידע (למשל חסר fee schedule).
- קבצים: `perps_paper_engine.py` (שדה תיאורי חדש `entry_blocked_reasons` ב-`summary()` בלבד, בלי שינוי בהחלטות המסחר), `paper_session_tools.py`, בדיקות מתאימות.
- ענף: `claude/perps-blocked-reasons`
- בטיחות: קריאה בלבד מטבלת האירועים; אין שינוי בלוגיקת כניסה/יציאה, בסיכון או במתגי live.
- סטטוס: in_progress
- עודכן לאחרונה: 2026-12-02
