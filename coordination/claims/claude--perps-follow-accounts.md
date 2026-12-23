# claim: ללכת אחרי חשבונות שהרוויחו (H17)

- סוכן: Claude
- מטרה: 16 השערות על מחיר ו-funding לא כיסו עלות. ב-#113 נמצא שכל העסקאות של כל חשבון פתוחות מאז ההשקה, ואפשר לשחזר מהן פוזיציה בכל יום. לבדוק אם מי שהרוויח ממשיך להרוויח, ואם העתקה שלו באיחור של שעה משלמת את העלות. הכלל נרשם ב-`research/hypotheses-registry-he.md` לפני שנקרא סכום כלשהו.
- קבצים: `perps_accounts_backfill.py`, `perps_accounts_study.py` והבדיקות שלהם, `perps_history_backfill.py` (סריקת קפיצות מחיר, והשמטת מחיר שגוי מהמחקרים), `perps_pairs_study.py` ו-`perps_carry_study.py` (טעינה משותפת של המחירים), `.github/workflows/perps-accounts-study.yml`, `.github/workflows/tests.yml` (Compile), `research/hypotheses-registry-he.md`
- ענף: `claude/perps-follow-accounts`
- בטיחות: GET ציבוריים בלבד, בקצב של המחקרים הקיימים; בלי מפתחות, בלי קוד פקודות, בלי שינוי במנוע או במגבלות. פרטיות: כתובות לא נשמרות ולא מודפסות (מזהה מקוצר חד-כיווני), והדיווח הוא על קבוצות בלבד.
- סטטוס: done (מוזג ב-#114; H17 לא נתמך)
- עודכן לאחרונה: 2026-12-23
