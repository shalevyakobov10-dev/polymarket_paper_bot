import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

from backtest import diagnose_price_changes, evaluate_forward_returns, fetch_price_history, list_field, run_backtest, run_threshold_sensitivity, run_execution_cost_sensitivity, run_walk_forward_backtest, run_segment
from paper_trading import PaperConfig


class BacktestTests(unittest.TestCase):
    def test_list_field_accepts_json_and_rejects_bad_values(self):
        self.assertEqual(list_field('["a", "b"]'), ["a", "b"])
        self.assertEqual(list_field({"not": "a list"}), [])
        self.assertEqual(list_field("invalid"), [])

    def test_backtest_uses_chronological_train_test_split(self):
        prices = [0.40, 0.44, 0.50, 0.48, 0.52, 0.46, 0.50, 0.47, 0.51, 0.48, 0.53, 0.50]
        history = [
            {
                "timestamp": 1_800_000_000 + i * 3600,
                "token_id": "token-a",
                "market_id": "market-a",
                "question": "Synthetic test market",
                "outcome": "Yes",
                "observed_price": price,
            }
            for i, price in enumerate(prices)
        ]
        report = run_backtest(history, PaperConfig(), train_ratio=0.7)
        self.assertEqual(report["data"]["split_method"], "chronological")
        self.assertLess(
            report["in_sample"]["window_end_utc"],
            report["out_of_sample"]["window_start_utc"],
        )
        self.assertEqual(report["in_sample"]["metrics"]["cash"] >= 0, True)
        self.assertEqual(report["out_of_sample"]["metrics"]["cash"] >= 0, True)
        self.assertEqual(report["out_of_sample"]["open_positions_at_end"] <= 5, True)
        self.assertEqual(report["evaluation_quality"]["out_of_sample"]["status"], "BELOW_MINIMUM_SAMPLE")
        self.assertIn("does not guarantee future performance", " ".join(report["limitations"]).lower())

    def test_fetch_price_history_uses_data_api_window_and_filters_requested_window(self):
        token = {"token_id": "token-123", "market_id": "m", "question": "q", "outcome": "Yes"}
        payload = {
            "data": [
                {"timestamp": 99, "price": 0.4, "resolution_seconds": 3600},
                {"timestamp": 100, "price": 0.41, "resolution_seconds": 3600},
                {"timestamp": 150, "price": 0.5, "resolution_seconds": 3600},
                {"timestamp": 200, "price": 0.6, "resolution_seconds": 3600},
                {"timestamp": 201, "price": 0.7, "resolution_seconds": 3600},
            ],
            "pagination": {"has_more": False, "next_cursor": None},
        }
        with patch("backtest.get_json", return_value=payload) as mocked:
            rows = fetch_price_history(token, start_ts=100, end_ts=200, fidelity_minutes=60)
        self.assertEqual([row["timestamp"] for row in rows], [100, 150, 200])
        url = mocked.call_args.args[0]
        self.assertTrue(url.startswith("https://data-api.polymarket.com/v2/prices-history?"))
        query = parse_qs(urlparse(url).query)
        self.assertEqual(query["token_id"], ["token-123"])
        self.assertEqual(query["start"], ["100"])
        self.assertEqual(query["end"], ["201"])
        self.assertEqual(query["bucket_seconds"], ["3600"])
        self.assertNotIn("interval", query)

    def test_fetch_price_history_chunks_long_windows_and_follows_cursor(self):
        token = {"token_id": "t", "market_id": "m", "question": "q", "outcome": "Yes"}
        day = 24 * 3600
        pages = [
            {"data": [{"timestamp": 10, "price": 0.5, "resolution_seconds": 300}], "pagination": {"next_cursor": "c1"}},
            {"data": [{"timestamp": 20, "price": 0.6, "resolution_seconds": 300}], "pagination": {"next_cursor": None}},
            {"data": [{"timestamp": 15 * day, "price": 0.7, "resolution_seconds": 300},
                      {"timestamp": 15 * day + 5, "price": 1.0, "resolution_seconds": 0}],
             "pagination": {"next_cursor": None}},
        ]
        with patch("backtest.get_json", side_effect=pages) as mocked:
            rows = fetch_price_history(token, start_ts=0, end_ts=20 * day, fidelity_minutes=5)
        self.assertEqual([row["timestamp"] for row in rows], [10, 20, 15 * day])
        self.assertEqual(mocked.call_count, 3)
        second = parse_qs(urlparse(mocked.call_args_list[1].args[0]).query)
        self.assertEqual(second, {"cursor": ["c1"]})
        third = parse_qs(urlparse(mocked.call_args_list[2].args[0]).query)
        self.assertEqual(third["start"], [str(14 * day)])

    def test_price_change_diagnostics_count_threshold_crossings(self):
        history = [
            {"timestamp": 1, "token_id": "a", "observed_price": 0.50},
            {"timestamp": 2, "token_id": "a", "observed_price": 0.51},
            {"timestamp": 3, "token_id": "a", "observed_price": 0.55},
            {"timestamp": 4, "token_id": "a", "observed_price": 0.53},
        ]
        result = diagnose_price_changes(history)
        self.assertEqual(result["consecutive_price_pairs"], 3)
        self.assertEqual(result["positive_moves_by_minimum_delta"]["0.0050"], 2)
        self.assertEqual(result["positive_moves_by_minimum_delta"]["0.0300"], 1)
        self.assertAlmostEqual(result["largest_positive_delta"], 0.04)
        self.assertAlmostEqual(result["largest_negative_delta_abs"], 0.02)

    def test_threshold_sensitivity_reuses_same_history_for_each_preset(self):
        prices = [0.40, 0.41, 0.45, 0.43, 0.48, 0.46, 0.50, 0.47, 0.52, 0.50, 0.54, 0.51]
        history = [
            {"timestamp": 1_800_000_000 + i * 3600, "token_id": "token-a",
             "observed_price": price}
            for i, price in enumerate(prices)
        ]
        results = run_threshold_sensitivity(history, PaperConfig(), train_ratio=0.7, thresholds=(0.005, 0.03))
        self.assertEqual([row["signal_delta"] for row in results], [0.005, 0.03])
        self.assertIn("return_pct", results[0]["in_sample"])
        self.assertIn("return_pct", results[1]["out_of_sample"])
        self.assertIn("trade_sample_quality", results[0]["out_of_sample"])
        self.assertEqual(results[0]["out_of_sample"]["trade_sample_quality"]["status"], "BELOW_MINIMUM_SAMPLE")

    def test_forward_returns_compares_signals_with_same_window_baseline(self):
        # Signal: price increases from 0.50 to 0.56; one-hour later it falls.
        prices = [0.50, 0.56, 0.50, 0.52, 0.53, 0.54, 0.55]
        history = [
            {"timestamp": 1_800_000_000 + i * 3600,
             "token_id": "token-a", "observed_price": price}
            for i, price in enumerate(prices)
        ]
        result = evaluate_forward_returns(history, threshold=0.03, horizons_hours=(1,))
        stats = result["horizons"]["1h"]
        self.assertEqual(stats["signals_detected"], 1)
        self.assertEqual(stats["signal_forward_returns"]["n"], 1)
        self.assertLess(stats["signal_forward_returns"]["mean_return_pct"], 0)
        self.assertGreater(stats["all_observation_baseline"]["n"], 0)
        self.assertIsNotNone(stats["signal_minus_baseline_mean_return_pct"])

    def test_forward_return_concentration_reports_token_and_market_clustering(self):
        history = []
        token_prices = {
            "token-a": ("market-a", [0.50, 0.56, 0.50, 0.56, 0.50]),
            "token-b": ("market-b", [0.50, 0.54, 0.60]),
        }
        for token_id, (market_id, prices) in token_prices.items():
            history.extend([
                {
                    "timestamp": 1_800_000_000 + index * 3600,
                    "token_id": token_id,
                    "market_id": market_id,
                    "observed_price": price,
                }
                for index, price in enumerate(prices)
            ])
        stats = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,)
        )["horizons"]["1h"]
        concentration = stats["positive_move_return_sample_concentration"]
        self.assertEqual(concentration["return_observations"], 3)
        self.assertEqual(concentration["unique_tokens"], 2)
        self.assertEqual(concentration["unique_markets_with_market_id"], 2)
        self.assertEqual(concentration["market_id_coverage_pct"], 100.0)
        self.assertEqual(concentration["max_events_from_one_token"], 2)
        self.assertAlmostEqual(concentration["top_token_event_share_pct"], 66.667)
        self.assertAlmostEqual(concentration["top_three_tokens_event_share_pct"], 100.0)
        self.assertIsNotNone(concentration["market_equal_weight_mean_return_pct"])
        interval = concentration["market_equal_weight_bootstrap_95pct_interval"]
        self.assertEqual(interval["status"], "insufficient_market_clusters")
        self.assertEqual(interval["market_clusters"], 2)
        self.assertIsNone(interval["lower_mean_return_pct"])
        self.assertIn("shared news", concentration["interpretation"])

    def test_forward_return_concentration_marks_missing_market_identity(self):
        history = [
            {"timestamp": 1_800_000_000 + index * 3600,
             "token_id": "token-a", "observed_price": price}
            for index, price in enumerate([0.50, 0.56, 0.50])
        ]
        stats = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,)
        )["horizons"]["1h"]
        concentration = stats["positive_move_return_sample_concentration"]
        self.assertEqual(concentration["unique_tokens"], 1)
        self.assertEqual(concentration["unique_markets_with_market_id"], 0)
        self.assertEqual(concentration["market_id_coverage_pct"], 0.0)
        self.assertIsNone(concentration["market_equal_weight_mean_return_pct"])
        self.assertEqual(
            concentration["market_equal_weight_bootstrap_95pct_interval"]["status"],
            "insufficient_market_clusters",
        )

    def test_market_cluster_bootstrap_interval_is_reproducible(self):
        history = []
        for index in range(10):
            token_id = f"token-{index}"
            market_id = f"market-{index}"
            start = 1_800_000_000 + index * 10_000
            future_price = 0.54 + index * 0.003
            history.extend([
                {"timestamp": start, "token_id": token_id,
                 "market_id": market_id, "observed_price": 0.50},
                {"timestamp": start + 3600, "token_id": token_id,
                 "market_id": market_id, "observed_price": 0.56},
                {"timestamp": start + 7200, "token_id": token_id,
                 "market_id": market_id, "observed_price": future_price},
            ])

        first = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,)
        )["horizons"]["1h"]["positive_move_return_sample_concentration"]
        second = evaluate_forward_returns(
            list(reversed(history)), threshold=0.03, horizons_hours=(1,)
        )["horizons"]["1h"]["positive_move_return_sample_concentration"]
        interval = first["market_equal_weight_bootstrap_95pct_interval"]

        self.assertEqual(first["return_observations"], 10)
        self.assertEqual(interval["status"], "estimated")
        self.assertEqual(interval["market_clusters"], 10)
        self.assertEqual(interval["bootstrap_replicates"], 2000)
        self.assertLess(interval["lower_mean_return_pct"], interval["upper_mean_return_pct"])
        self.assertEqual(
            interval,
            second["market_equal_weight_bootstrap_95pct_interval"],
        )

    def test_forward_returns_reports_both_momentum_and_contrarian_long_directions(self):
        prices = [0.50, 0.56, 0.50, 0.56, 0.50, 0.48, 0.52]
        history = [
            {
                "timestamp": 1_800_000_000 + index * 3600,
                "token_id": "token-a",
                "observed_price": price,
            }
            for index, price in enumerate(prices)
        ]
        result = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,)
        )
        stats = result["horizons"]["1h"]
        self.assertEqual(stats["positive_move_signals_detected"], 3)
        self.assertEqual(stats["negative_move_signals_detected"], 2)
        self.assertEqual(stats["positive_move_forward_returns"]["n"], 2)
        self.assertEqual(stats["negative_move_long_forward_returns"]["n"], 2)
        self.assertLess(
            stats["positive_move_forward_returns"]["mean_return_pct"], 0.0
        )
        self.assertGreater(
            stats["negative_move_long_forward_returns"]["mean_return_pct"], 0.0
        )
        self.assertEqual(
            stats["signals_detected"], stats["positive_move_signals_detected"]
        )
        self.assertEqual(
            stats["signal_forward_returns"], stats["positive_move_forward_returns"]
        )
        self.assertEqual(
            result["directional_hypotheses"]["positive_move"],
            "long_after_price_rise_momentum",
        )
        self.assertIn("Descriptive research only", result["interpretation"])

    def test_forward_returns_counts_directional_signals_without_future_returns(self):
        history = [
            {"timestamp": 1_800_000_000, "token_id": "token-a", "observed_price": 0.50},
            {"timestamp": 1_800_003_600, "token_id": "token-a", "observed_price": 0.56},
        ]
        stats = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,)
        )["horizons"]["1h"]
        self.assertEqual(stats["positive_move_signals_detected"], 1)
        self.assertEqual(stats["positive_move_forward_returns"]["n"], 0)
        self.assertEqual(stats["negative_move_signals_detected"], 0)

    def test_forward_returns_rejects_invalid_threshold_and_horizons(self):
        with self.assertRaises(ValueError):
            evaluate_forward_returns([], threshold=0.0)
        with self.assertRaises(ValueError):
            evaluate_forward_returns([], threshold=0.03, horizons_hours=(0,))
        with self.assertRaises(ValueError):
            evaluate_forward_returns([], threshold=float("nan"))

    def test_forward_returns_uses_prior_price_for_first_holdout_observation(self):
        history = [
            {"timestamp": 1_800_000_000, "token_id": "token-a", "observed_price": 0.56},
            {"timestamp": 1_800_003_600, "token_id": "token-a", "observed_price": 0.50},
        ]
        result = evaluate_forward_returns(
            history, threshold=0.03, horizons_hours=(1,), prior_prices={"token-a": 0.50}
        )
        self.assertEqual(result["horizons"]["1h"]["signals_detected"], 1)
        self.assertEqual(result["horizons"]["1h"]["signal_forward_returns"]["n"], 1)

    def test_forward_returns_uses_prior_price_for_first_negative_holdout_move(self):
        history = [
            {"timestamp": 1_800_000_000, "token_id": "token-a", "observed_price": 0.44},
            {"timestamp": 1_800_003_600, "token_id": "token-a", "observed_price": 0.48},
        ]
        result = evaluate_forward_returns(
            history,
            threshold=0.03,
            horizons_hours=(1,),
            prior_prices={"token-a": 0.50},
        )
        stats = result["horizons"]["1h"]
        self.assertEqual(stats["negative_move_signals_detected"], 1)
        self.assertEqual(stats["negative_move_long_forward_returns"]["n"], 1)
        self.assertGreater(
            stats["negative_move_long_forward_returns"]["mean_return_pct"], 0.0
        )
        self.assertTrue(result["research_only"])
        self.assertEqual(result["execution"], "none")

    def test_backtest_rejects_too_few_points(self):
        history = [
            {"timestamp": 1_800_000_000 + i, "token_id": "t", "observed_price": 0.5}
            for i in range(5)
        ]
        with self.assertRaises(ValueError):
            run_backtest(history, PaperConfig())

    def test_backtest_requires_valid_chronological_ratio(self):
        with self.assertRaises(ValueError):
            run_backtest([], PaperConfig(), train_ratio=0.2)



    def test_standard_backtest_ignores_malformed_history_rows(self):
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "t",
             "observed_price": 0.5 + (0.01 if index % 2 else 0.0)}
            for index in range(12)
        ]
        history.extend([
            {"timestamp": 1_800_000_000.5, "token_id": "t", "observed_price": 0.6},
            {"timestamp": float("nan"), "token_id": "t", "observed_price": 0.6},
            {"timestamp": 1_800_000_000, "token_id": "t", "observed_price": float("inf")},
            None,
        ])
        report = run_backtest(history, PaperConfig(), train_ratio=0.7)
        self.assertEqual(report["data"]["unique_timestamps"], 12)
        self.assertEqual(report["data"]["price_observations"], 12)


    def test_execution_cost_sensitivity_replays_fixed_strategy_across_cost_grid(self):
        prices = [0.40, 0.44, 0.50, 0.48, 0.52, 0.46, 0.50, 0.47, 0.51, 0.48, 0.53, 0.50]
        history = [
            {
                "timestamp": 1_800_000_000 + i * 3600,
                "token_id": "token-a",
                "market_id": "market-a",
                "question": "Synthetic cost test",
                "outcome": "Yes",
                "observed_price": price,
            }
            for i, price in enumerate(prices)
        ]
        scenarios = run_execution_cost_sensitivity(
            history,
            PaperConfig(),
            train_ratio=0.7,
            fee_rates=(0.0, 0.01),
            slippage_rates=(0.005, 0.02),
        )
        self.assertEqual(len(scenarios), 4)
        self.assertEqual(
            [(row["fee_rate_assumption_each_side"], row["slippage_rate_each_side"]) for row in scenarios],
            [(0.0, 0.005), (0.0, 0.02), (0.01, 0.005), (0.01, 0.02)],
        )
        self.assertTrue(all(row["same_strategy_and_history"] for row in scenarios))
        self.assertTrue(all(row["execution"] == "none" for row in scenarios))
        self.assertTrue(all("return_pct" in row["out_of_sample"] for row in scenarios))

    def test_execution_cost_sensitivity_rejects_invalid_cost_assumptions(self):
        with self.assertRaises(ValueError):
            run_execution_cost_sensitivity([], PaperConfig(), fee_rates=())
        with self.assertRaises(ValueError):
            run_execution_cost_sensitivity([], PaperConfig(), fee_rates=(-0.01,))
        with self.assertRaises(ValueError):
            run_execution_cost_sensitivity([], PaperConfig(), slippage_rates=(float("nan"),))


    def test_walk_forward_uses_expanding_train_and_non_overlapping_test_windows(self):
        prices = [0.40, 0.46, 0.43, 0.51, 0.48, 0.55, 0.50, 0.58, 0.54, 0.61,
                  0.56, 0.64, 0.59, 0.67, 0.62, 0.70, 0.65, 0.73, 0.68, 0.76,
                  0.71, 0.79, 0.74, 0.82, 0.77, 0.85, 0.80, 0.88, 0.83, 0.90]
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "token-a",
             "market_id": "market-a", "observed_price": price}
            for index, price in enumerate(prices)
        ]
        report = run_walk_forward_backtest(
            history, PaperConfig(), folds=3, initial_train_ratio=0.5
        )
        self.assertEqual(report["mode"], "EXPANDING_WALK_FORWARD_PAPER_BACKTEST")
        self.assertTrue(report["strategy_fixed_across_folds"])
        self.assertTrue(report["test_windows_non_overlapping"])
        self.assertTrue(report["portfolio_reset_each_fold"])
        self.assertEqual(len(report["folds"]), 3)
        for index, fold in enumerate(report["folds"]):
            directional = fold["directional_forward_return_study"]
            self.assertTrue(directional["research_only"])
            self.assertEqual(directional["execution"], "none")
            self.assertIn("positive_move_forward_returns", directional["horizons"]["1h"])
            self.assertIn("negative_move_long_forward_returns", directional["horizons"]["1h"])
            self.assertLess(
                fold["training_window"]["end_utc"],
                fold["test_window"]["start_utc"],
            )
            self.assertEqual(fold["research_only"], True)
            self.assertEqual(fold["execution"], "none")
            if index:
                self.assertLess(
                    report["folds"][index - 1]["test_window"]["end_utc"],
                    fold["test_window"]["start_utc"],
                )
                self.assertGreater(
                    fold["training_window"]["unique_timestamps"],
                    report["folds"][index - 1]["training_window"]["unique_timestamps"],
                )
        self.assertEqual(report["aggregate_out_of_sample"]["total_test_observations"], 15)
        self.assertIn("weighted_win_rate_pct", report["aggregate_out_of_sample"])
        self.assertIn("worst_fold_max_drawdown_pct", report["aggregate_out_of_sample"])
        self.assertIn("folds_with_closed_trades", report["aggregate_out_of_sample"])
        self.assertIn("folds_without_closed_trades", report["aggregate_out_of_sample"])
        self.assertIn("mean_trade_active_fold_return_pct", report["aggregate_out_of_sample"])
        self.assertEqual(report["aggregate_out_of_sample"]["trade_sample_quality"]["status"], "BELOW_MINIMUM_SAMPLE")
        self.assertTrue(all("max_drawdown_pct" in fold["out_of_sample"] for fold in report["folds"]))


    def test_walk_forward_separates_trade_active_folds_from_idle_folds(self):
        # The first OOS fold has one completed trade; the remaining folds are idle.
        prices = [0.50] * 15 + [0.54, 0.61] + [0.61] * 13
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "token-a",
             "market_id": "market-a", "observed_price": price}
            for index, price in enumerate(prices)
        ]
        report = run_walk_forward_backtest(
            history, PaperConfig(), folds=3, initial_train_ratio=0.5
        )
        aggregate = report["aggregate_out_of_sample"]
        self.assertEqual(aggregate["folds_with_closed_trades"], 1)
        self.assertEqual(aggregate["folds_without_closed_trades"], 2)
        self.assertEqual(aggregate["positions_closed"], 1)
        self.assertIsNotNone(aggregate["mean_trade_active_fold_return_pct"])
        self.assertEqual(aggregate["trade_sample_quality"]["status"], "BELOW_MINIMUM_SAMPLE")
        self.assertTrue(any("basic descriptive sample floor" in warning for warning in report["warnings"]))

    def test_walk_forward_requires_two_timestamps_in_every_test_fold(self):
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "t",
             "observed_price": 0.5 + index * 0.001}
            for index in range(9)
        ]
        with self.assertRaisesRegex(ValueError, "at least 2 unique timestamps"):
            run_walk_forward_backtest(
                history, PaperConfig(), folds=3, initial_train_ratio=0.5
            )

    def test_history_normalization_rejects_fractional_and_nonfinite_timestamps(self):
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "t",
             "observed_price": 0.5 + index * 0.001}
            for index in range(16)
        ]
        history.extend([
            {"timestamp": 1_800_000_000.5, "token_id": "t", "observed_price": 0.6},
            {"timestamp": float("nan"), "token_id": "t", "observed_price": 0.6},
            {"timestamp": 1_800_000_000, "token_id": "t", "observed_price": float("inf")},
            None,
        ])
        report = run_walk_forward_backtest(
            history, PaperConfig(), folds=3, initial_train_ratio=0.5
        )
        self.assertEqual(report["data"]["unique_timestamps"], 16)
        self.assertEqual(report["data"]["price_observations"], 16)

    def test_segment_reports_snapshot_marked_maximum_drawdown(self):
        prices = [0.50, 0.54, 0.50, 0.45, 0.47, 0.50]
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "drawdown-token",
             "market_id": "drawdown-market", "question": "Drawdown test",
             "outcome": "Yes", "observed_price": price}
            for index, price in enumerate(prices)
        ]
        with tempfile.TemporaryDirectory() as temp_dir:
            report = run_segment(history, PaperConfig(), Path(temp_dir) / "state.json")
        self.assertGreater(report["max_drawdown_usd"], 0.0)
        self.assertGreater(report["max_drawdown_pct"], 0.0)
        self.assertIn("intraperiod", report["drawdown_method"])

    def test_walk_forward_rejects_invalid_fold_configuration_and_insufficient_history(self):
        history = [
            {"timestamp": 1_800_000_000 + index * 3600, "token_id": "t",
             "observed_price": 0.5 + index * 0.001}
            for index in range(12)
        ]
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(history, PaperConfig(), folds=1)
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(history, PaperConfig(), folds=3, initial_train_ratio=0.95)
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(history[:6], PaperConfig(), folds=2)
        with self.assertRaises(ValueError):
            run_walk_forward_backtest(history[:8], PaperConfig(), folds=5, initial_train_ratio=0.5)

if __name__ == "__main__":
    unittest.main()
