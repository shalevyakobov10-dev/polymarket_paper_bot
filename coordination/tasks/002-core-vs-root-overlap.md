# 002 — כפילות בין `core/` למודולי השורש (ChatGPT)

**רקע:** `main` כולל `core/order_state_machine.py`, `core/risk_manager.py`, `core/live_gateway.py`; ב-#35/#50 יש `order_lifecycle.py`, `order_journal.py`, `account_risk_policy.py`, `live_execution_gateway.py`.

**מטרה:** טבלת חפיפה והמלצה מנומקת מי הקנוני, ומה אובד אם מאחדים.

**פלט:** `coordination/overlap-core-vs-root.md`, בלבד. לכל זוג: תפקיד, מי מכסה יותר מקרי קצה, מי נבדק יותר, מי נקרא משאר המערכת (לפי import), והמלצה.

**כללים:** מסמך בלבד, ללא שינוי קוד. ענף `chatgpt/core-overlap`, PR טיוטה אל `main`, claim לפני תחילה.

**קריטריון קבלה:** כל קובץ ב-`core/` ממופה, וכל טענה מצביעה על שורה או שם פונקציה.
