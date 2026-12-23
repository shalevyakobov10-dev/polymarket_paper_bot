# claim: העברת המועמד של H18 לזירה שלנו (H20) ותיק נייר קדימה (H21)

- סוכן: Claude
- מטרה: H18 הוא המועמד הראשון של הפרויקט, ו-H19 לא הצליח להפיל אותו, אבל הכול במחירי Binance. לבדוק שאותן פוזיציות נותנות אותה תוצאה במטבעות, במחירים וב-funding של Polymarket, ואז להפעיל תיק נייר בציטוטים שלנו מ-28.12.2026. שני הכללים נרשמו ב-`research/hypotheses-registry-he.md` לפני שחושבה תוצאה.
- קבצים: `perps_factor_transfer.py`, `perps_factor_book.py`, `crypto_factors_study.py` (הפרדה בין משקלים להערכה), הבדיקות שלהם, `.github/workflows/perps-factor-transfer.yml`, `.github/workflows/paper-session.yml` (צעד לקריאה בלבד, ותיקון של שחזור ושמירה), `tests/test_paper_session_restore.py`, `PAPER_SESSION_HE.md`, `.github/workflows/tests.yml` (Compile)
- ענף: `claude/perps-factor-transfer` (H20), `claude/perps-factor-book` (H21)
- בטיחות: קריאה בלבד וחישוב על נתונים ששמורים; בלי קוד פקודות, בלי מפתחות, בלי שינוי בשערים או במגבלות.
- סטטוס: H20 הושלם (עובר, #117); H21, תיק הנייר, בענף `claude/perps-factor-book`
- עודכן לאחרונה: 2026-12-23
