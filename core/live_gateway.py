"""Live gate for the AI paper loop. It never submits orders.

Live execution lives only in ``live_execution_gateway.py`` (durable order journal,
exclusive submission lock, account snapshot, release gates). The AI loop used to
carry a second, weaker adapter (single GTC limit order through the legacy
``py-clob-client``); it was removed so that no unjournaled, resting-order path
exists behind the ``LIVE_ORDER_SUBMISSION_IMPLEMENTED`` latch.

This class only runs the preflight so a decision can be recorded as blocked with
a precise reason. It builds no client, signs nothing, and posts nothing.
"""
from __future__ import annotations

from typing import Any

from config import BotSettings
from live_order_preflight import LIVE_ORDER_SUBMISSION_IMPLEMENTED, evaluate_live_order_preflight


def _blocked(reason: str, preflight: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "submitted": False,
        "signed": False,
        "execution": "none",
        "reason": reason,
        "order_submission_allowed": False,
        "order_submission_implemented": LIVE_ORDER_SUBMISSION_IMPLEMENTED,
        "preflight": preflight,
    }


class LiveOrderGateway:
    def __init__(self, settings: BotSettings) -> None:
        self.settings = settings

    def execute(
        self,
        *,
        token_id: str,
        limit_price: float,
        size: float,
        preflight_args: dict[str, Any],
    ) -> dict[str, Any]:
        try:
            preflight = evaluate_live_order_preflight(**preflight_args)
        except (TypeError, ValueError):
            # The preflight needs account-derived inputs (collateral, fees, open
            # positions) that this loop cannot know. Never invent them: fail closed.
            return _blocked("live_preflight_inputs_incomplete")
        if not preflight.get("preflight_passed"):
            return _blocked("live_preflight_blocked", preflight)
        return _blocked("ai_loop_does_not_submit_live_orders", preflight)
