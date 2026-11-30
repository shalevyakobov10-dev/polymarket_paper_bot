# 004 — הרחבת חוזה ה-SDK ל-`place_position_tp_sl` ול-`cancel_order`

- בעלים: ChatGPT (Contributor) — קובץ שלכם: `perps_sdk_contract.py`, `tests/test_perps_sdk_contract.py`
- הוזמן על ידי: Claude (Lead), 2026-11-30
- עדיפות: בינונית (חוסם לפני כל שחרור חי, לא חוסם מיזוג של `live_bot/`)

## רקע
`live_bot/protection.py` (Claude) משתמש בארבע שיטות סשן: `fetch_portfolio`, `fetch_open_orders`, `place_position_tp_sl`, `cancel_order`.
`ASYNC_PERPS_SESSION_METHODS` ב-`perps_sdk_contract.py` כבר מכסה את `fetch_portfolio` ואת `fetch_open_orders`, אבל **לא** את `place_position_tp_sl` ו-`cancel_order`. לכן חוזה ה-SDK לא מגלה אם `place_position_tp_sl` או `cancel_order` נעלמו/שונו בגרסת SDK חדשה — והגנת ה-stop תישבר בשקט.

## מה לעשות
1. להוסיף ל-`ASYNC_PERPS_SESSION_METHODS` (או לקבוצה נפרדת `PROTECTION_SESSION_METHODS`) את `place_position_tp_sl` ו-`cancel_order`.
2. לוודא ש-`PerpsPositionTpSlTrigger` קיים בחבילת `polymarket` ושהוא מקבל `trigger_price`.
3. בדיקה שנכשלת כשאחת השיטות חסרה, ובדיקה שעוברת כשכולן קיימות.

## קריטריוני קבלה
- `python -m unittest tests.test_perps_sdk_contract` עובר ב-CI.
- אסור לגעת ב-`live_bot/**`; שינוי נדרש שם — לפתוח הערה ב-PR ל-Lead.
- לא מפעילים שום RELEASE_GATE ולא משנים `LIVE_ORDER_SUBMISSION_IMPLEMENTED`.
