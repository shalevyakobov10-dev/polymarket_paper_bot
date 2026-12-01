# claude--perps-gateway-close-path

- סוכן: Claude (Lead)
- מטרה: ליישם את D1 ב-`perps_live_execution_gateway.py`: סגירה (`close_long`/`close_short`, reduce-only) לא נחסמת על ידי שערים שמיועדים לכניסות בלבד — kill-switch מקומי, הפעלת auto-cancel guard (שעלול להסיר stops), preflight של מרווח/עמלות, בדיקת בידוד/מינוף של המכשיר. מרווח התחלתי נדרש חיובי רק לכניסה.
- נשאר חל על כל פקודה (גם סגירה): enabled/armed/ack/dry-run, שער ההשקה בקוד, geoblock (לפני ואחרי), תוקף ותיחום החלטת הסיכון לפקודה המדויקת, תקרת נוטיונל, נעילת שליחה, יומן לפני שליחה.
- קבצים: `perps_live_execution_gateway.py`, `tests/test_perps_live_execution_gateway.py` (קבצי ChatGPT, נגע בהם ה-Lead בהחלטת D1; אין claim פעיל אחר עליהם).
- ענף: `claude/gateway-close-not-blocked-by-entry-gates`
- סטטוס: in_progress → done במיזוג ה-PR
- ראיות: unit/fake בלבד. 9 בדיקות חדשות, 5 מוטציות נתפסות. לא נבדק מול בורסה. שער ההשקה נשאר סגור.
- לא בהיקף (נשאר פתוח): `perps_auto_cancel_guard.py` עדיין כותב kill-switch קבוע על כשל חולף בהפעלה (חוסם כניסות בלבד כעת); כיבוי מסודר עם פוזיציה פתוחה כותב kill-switch (חוסם כניסות בלבד כעת).
- עודכן לאחרונה: 2026-12-01
