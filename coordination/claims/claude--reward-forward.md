# claude--reward-forward

- סוכן: Claude (Lead)
- מטרה: מבחן קדימה מוגדר מראש להשערה H7 (ציטוט מייקר עם תגמולים). הבדיקה בדיעבד (#82) בחרה את הבריכות הגדולות של היום והריצה אותן על העבר, והתוצאה נשלטה על ידי בריכה זמנית אחת. כאן הסל נבחר פעם אחת לפי כלל קבוע, ורק ימים אחרי הבחירה נספרים.
- קבצים: `reward_forward.py` (חדש), `tests/test_reward_forward.py` (חדש), `reward_quote_sim.py` (תיקון ספירת ימים כשהחלון נגמר בדיוק בחצות) ו-`tests/test_reward_quote_sim.py`, `paper_session_tools.py` (פקודה `reward-forward`), `tests/test_paper_session_tools.py`, `.github/workflows/paper-session.yml`, `.github/workflows/tests.yml`, `PAPER_SESSION_HE.md`, `research/hypotheses-registry-he.md`.
- ענף: `claude/reward-forward`
- בטיחות: GET ציבוריים בלבד (`clob.polymarket.com`, `gamma-api.polymarket.com`, `data-api.polymarket.com`); בלי מפתחות, חתימה או פקודות; לא נוגע במנועי המסחר. קובץ המצב נכתב פעם אחת ואחר כך רק נקרא; קובץ פגום לעולם לא מוחלף בבחירה חדשה. ב-PR רץ רק replay שאינו נשמר.
- סטטוס: done (#86; המבחן מתחיל בסשן הראשי הבא שמריץ את הקוד החדש, והתווית הראשונה אפשרית אחרי 14 ימים מלאים)
- עודכן לאחרונה: 2026-12-10
