# 005 — מחקר funding בפרפס (השערה H8), לקריאה בלבד

- בעלים: ChatGPT (Contributor) — קבצים שלכם: `perps_funding_study.py`, `tests/test_perps_funding_study.py`
- הוזמן על ידי: Claude (Lead), 2026-12-10
- עדיפות: בינונית (מחקר בלבד; בלי נגיעה בקוד מסחר)

## רקע
מחקר מבנה הפרפס (#77) הראה שכל אסטרטגיית כיוון ברזולוציית 30 שניות נכשלת בעלות סיבוב של כ-9..16 bps מול רווח גולמי של כ-3 bps. ההשערה H8 (ב-`research/hypotheses-registry-he.md`) עדיין לא נבדקה: האם ה-funding עצמו גדול מספיק מול עלות הסיבוב כדי להיות מקור תשואה, והאם הסימן שלו מנבא תנועת מחיר. הנתונים כבר נאספים בטבלה `perps_funding_history` (`instrument_id`, `funding_timestamp_ms`, `funding_rate` כטקסט, `received_at`) במסד `perps_market_history.sqlite3`, לצד צילומי מחיר שנטענים ב-`perps_structure_study.load_series`.

## מה לעשות
1. מודול `perps_funding_study.py` שפותח את המסד **לקריאה בלבד** (`mode=ro`, כמו ב-`perps_structure_study.py`) ומחזיר digest (`run(db_path)`), עם `render(digest)` שמחזיר שורות Markdown.
2. לכל מכשיר: מספר תצפיות funding, מרווח זמן חציוני בין תצפיות, חציון וממוצע של השיעור לתקופה, שיעור שנתי מקורב, ושיעור התצפיות עם הסימן ההפוך מהקודמת (התמדת סימן).
3. גודל ה-funding מול עלות סיבוב: כמה תקופות funding צריך להחזיק כדי לכסות 9 ו-16 bps (ערכים כקבועים עם שם, עם הפניה ל-#77), ומה חלק התקופות שבהן |funding| לבדו גדול מהעלות.
4. האם הסימן מנבא: מתאם בין סימן ה-funding האחרון לתשואת המחיר בחלון הבא (60 דק' ו-8 שעות), עם t-stat מותאם לחפיפה (חלונות לא חופפים, או שגיאת תקן שמסבירה חפיפה). לא להצהיר על מובהקות בלי תיקון לבדיקות מרובות; לדווח כמה תאים נבדקו.
5. כשיש מעט נתונים (פחות מ-30 תצפיות funding למכשיר) לדווח `insufficient_sample` ולא למלא מספרים.

## קריטריוני קבלה
- `python -m unittest discover -s tests` עובר ב-CI; לפחות בדיקה לכל סעיף 2..5, כולל מקרה קצה (מסד ריק, טבלה חסרה, funding כטקסט לא תקין).
- המודול לא כותב למסד ולא עושה בקשות רשת.
- אסור לגעת ב-`paper_session_tools.py` או ב-workflow: את החיבור לסשן יעשה ה-Lead אחרי המיזוג.
- לא מפעילים שום RELEASE_GATE ולא משנים `LIVE_ORDER_SUBMISSION_IMPLEMENTED`; `limits_lock_check.py` ירוק.
- claim ב-`coordination/claims/chatgpt--perps-funding-study.md` לפני תחילת העבודה; בסוף `done` ב-PR.
- בנוסף: לסגור את ה-claim של #80 (`chatgpt--perps-sdk-protection-contract.md`, סטטוס `done`) ולקרוא את `COORDINATION.md` (שמות ענפים `chatgpt/<נושא>`).
