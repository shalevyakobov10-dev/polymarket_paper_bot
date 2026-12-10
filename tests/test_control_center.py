import unittest

from control_center import CONTROL_CENTER_HTML


class ControlCenterReadinessTests(unittest.TestCase):
    def test_live_readiness_card_uses_read_only_execution_readiness_endpoint(self):
        self.assertIn('id="card-execution-readiness"', CONTROL_CENTER_HTML)
        self.assertIn('url:"/execution-readiness"', CONTROL_CENTER_HTML)
        self.assertIn('id==="execution-readiness"', CONTROL_CENTER_HTML)
        self.assertIn("Live execution readiness", CONTROL_CENTER_HTML)
        self.assertIn("Perps live release gates", CONTROL_CENTER_HTML)

    def test_perps_first_profile_and_net_performance_are_visible(self):
        self.assertIn("Perps-first", CONTROL_CENTER_HTML)
        self.assertIn("Perps market data · Primary", CONTROL_CENTER_HTML)
        self.assertIn("Perps Paper engine · Primary", CONTROL_CENTER_HTML)
        self.assertIn("Event Paper engine · Secondary", CONTROL_CENTER_HTML)
        self.assertIn("Net expectancy per closed trade (USD)", CONTROL_CENTER_HTML)
        self.assertIn("Net closed PnL after fees and funding (USD)", CONTROL_CENTER_HTML)
        self.assertIn("Profit factor", CONTROL_CENTER_HTML)
        self.assertIn("Funding paid (USD)", CONTROL_CENTER_HTML)

    def test_perps_market_panel_displays_rotating_archive_coverage(self):
        self.assertIn('["Public instruments in universe",d.universe_instrument_count]', CONTROL_CENTER_HTML)
        self.assertIn('["Distinct instruments in retained history",d.historical_instruments_covered]', CONTROL_CENTER_HTML)
        self.assertIn('["Discovery rotation active",d.discovery_rotation_enabled]', CONTROL_CENTER_HTML)
        self.assertIn('["Next discovery offset",d.discovery_next_offset]', CONTROL_CENTER_HTML)
        self.assertIn("Fee coverage by category", CONTROL_CENTER_HTML)
        self.assertLess(
            CONTROL_CENTER_HTML.index('id="card-perps-paper"'),
            CONTROL_CENTER_HTML.index('id="card-event-paper"'),
        )

    def test_perps_market_panel_displays_activity_and_fee_coverage_diagnostics(self):
        self.assertIn("24h volume / Open Interest coverage", CONTROL_CENTER_HTML)
        self.assertIn("Markets selected", CONTROL_CENTER_HTML)
        self.assertIn("Fee coverage by category", CONTROL_CENTER_HTML)
        self.assertIn("Markets without a verified fee schedule", CONTROL_CENTER_HTML)
        self.assertIn("d.markets_missing_fee_schedule", CONTROL_CENTER_HTML)

    def test_dashboard_displays_adapter_and_shared_risk_blockers(self):
        self.assertIn("Event gateway present / integrated", CONTROL_CENTER_HTML)
        self.assertIn("Perps gateway present / integrated", CONTROL_CENTER_HTML)
        self.assertIn("Shared admission wired to both engines", CONTROL_CENTER_HTML)
        self.assertIn("Combined daily loss enforced", CONTROL_CENTER_HTML)
        self.assertIn("Combined drawdown enforced", CONTROL_CENTER_HTML)
        self.assertIn("Runtime geoblock checked by this endpoint", CONTROL_CENTER_HTML)


if __name__ == "__main__":
    unittest.main()
