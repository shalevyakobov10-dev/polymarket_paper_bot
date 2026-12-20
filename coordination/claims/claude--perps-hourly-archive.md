# claude--perps-hourly-archive

- סוכן: Claude (Lead)
- מטרה: ארכיון הצילומים של הפרפס נשמר רק 14 יום, ולכן מחקרי שעות/ימים (H11 ו-12h בפרט: 19 חלונות, מתחת לרף 20) לא יכולים לצבור דגימה. כאן נוסף ארכיון שעתי קומפקטי וקבוע (שורה לכל מכשיר ולכל שעת UTC) בתיקיית הנתונים, שעובר עם מצב ה-paper ואינו נמחק, ומחקר H11 קורא ממנו כשיש בו שורות.
- קבצים: `perps_hourly_archive.py` (חדש), `tests/test_perps_hourly_archive.py` (חדש), `perps_horizon_study.py` (`--archive`, שדה `source`), `paper_session_tools.py` (פקודה `hourly-archive`, `--archive` ב-`horizon-study`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml` (צעד אחד + פילטר נתיבים + `--archive`), `.github/workflows/tests.yml` (רשימת compile), `PAPER_SESSION_HE.md`.
- ענף: `claude/perps-hourly-archive`
- בטיחות: המקור נפתח `mode=ro` ולא נכתב; הכתיבה היא רק לקובץ המחקר החדש ב-`$DATA_DIR`; אידמפוטנטי (`INSERT OR IGNORE`), בלי אינטרפולציה ובלי גישור על פערים; בלי רשת, מפתחות, חתימה או פקודות; הצעד `continue-on-error`.
- סטטוס: done (#96; הגיבוי הראשון ב-CI: 4231 שורות, 35 מכשירים, 13.75 ימים)
- עודכן לאחרונה: 2026-12-20
