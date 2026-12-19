# Paper session (paper only, no orders)

- started: 2026-12-19T14:55:18+00:00
- finished: 2026-12-19T20:25:41.151015+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50501070319

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.67548408794675
- cash: 962.29599117431250
- open_positions: 3
- closed_positions: 1
- closed_net_pnl: -0.22744369968750
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0325
- perf_closed_trades: 1
- perf_winning_trades: 0
- perf_losing_trades: 1
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.227444
- perf_net_closed_pnl_after_fees_and_funding: -0.22744369968750
- perf_total_fees_paid: 0.0250865190
- perf_funding_paid: -0.00109681931250
- perf_out_of_sample_validated: False
- event_counts: CLOSED=1, ENTRY_BLOCKED=16397, FUNDING_SETTLED=21, NO_SIGNAL=1155, PAPER_POSITION_OPENED=4
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=15379, max_open_positions=21, spread_too_wide=997

### event_paper_portfolio
- equity: 99.86720193
- cash: 99.86720193
- open_positions: 0
- closed_trades: 4
- realized_pnl: -0.13279807
- unrealized_pnl: 0.0
- total_fees: 0.04423
- win_rate_pct: 25.0
- max_drawdown_pct: 0.21274734
- new_entries_halted: True
- circuit_breaker_tripped: True

### event_worker
- worker_state: running
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 13001
- history_rows: 462576
- consecutive_failures: 0

### health
- status: degraded
- components: market_data=healthy, news=healthy, resolutions=healthy, gdelt=starting, model_learning=healthy, event_paper_worker=healthy, market_stream=healthy, perps_market_data=healthy, perps_paper_engine=healthy, perps_paper_backup=healthy

## /event-live-gate — 200
- schema_version: 1
- mode: EVENT_MARKET_LIVE_RELEASE_GATE_ONLY
- all_release_gates_passed: False
- eligible_for_separate_gateway_review: False
- order_submission_allowed: False
- order_signing_allowed: False
- live_execution_enabled: False
- execution: none
- read_only: True
- private_credentials_loaded: False

## /event-paper — 200
- schema_version: 1
- worker_state: running
- updated_at: 2026-12-19T20:25:15.838385+00:00
- started_at: 2026-12-19T14:55:20.180465+00:00
- last_cycle_at: 2026-12-19T20:10:44.773791+00:00
- last_success_at: 2026-12-19T20:10:45.801897+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 300

## /execution-readiness — 200
- schema_version: 3
- mode: paper_only
- status: blocked
- live_order_submission_implemented: True
- live_execution_enabled: False
- live_order_submission_enabled: False
- order_submission_allowed: False
- order_signing_enabled: False
- kill_switch: engaged
- research_only: True
- execution: none

## /health — 200
- ok: True
- status: degraded
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-19T20:24:52.668529+00:00
- seconds_since_success: 48.5
- stale_after_seconds: 180
- last_error: None
- consecutive_failures: 0
- retry_delay_seconds: 0.0
- next_retry_at: None
- health_policy: market_data_is_required; event_paper_worker_is_required_when_enabled; perps_account_supervisor_is_required_when_enabled; news_gdelt_resolution_stream_and_model_learning_are_optional; perps_market_data_is_required_when_enabled; perps_paper_engine_is_required_when_enabled; recent_verified_perps_paper_and_market_history_backups_are_required_when_enabled

## /paper — 200
- schema_version: 1
- mode: PAPER_ONLY
- created_at: 2026-12-01T08:06:51.523890+00:00
- updated_at: 2026-12-19T20:24:52.662253+00:00
- starting_cash: 100.0
- cash: 99.86720193
- equity_peak: 100.05885652
- max_drawdown_usd: 0.21287256
- max_drawdown_pct: 0.21274734
- circuit_breaker_tripped: True
- circuit_breaker_reason: max_portfolio_drawdown_reached
- circuit_breaker_at: 2026-12-17T22:18:40.830646+00:00

## /perps-live-gate — 200
- schema_version: 1
- mode: PERPS_LIVE_RELEASE_GATE_ONLY
- all_release_gates_passed: False
- runtime_flags_passed: False
- eligible_for_separate_gateway_review: False
- order_submission_allowed: False
- live_execution_enabled: False
- execution: none
- read_only: True
- private_credentials_loaded: False
- order_signing_allowed: False

## /perps-market — 200
- schema_version: 1
- enabled: True
- worker_state: healthy
- last_heartbeat_at: 2026-12-19T20:25:24.609246+00:00
- last_success_at: 2026-12-19T20:25:24.605986+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 13001
- history_rows: 462576
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 23
- markets_with_verified_fee_schedule: 4
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 552
- net_pnl_total: -42.5857
- gross_pnl_total: -28.5552
- entry_fees_total: 6.8827
- funding_total: 0.274
- mean_net_per_trade: -0.07715
- stdev_net_per_trade: 0.63769
- t_stat_mean_net: -2.842
- mean_net_ci95_approx: [-0.13035, -0.02395]
- ci95_lower_above_zero: False
- win_rate_pct: 33.51
- avg_win: 0.3702
- avg_loss: -0.3027
- payoff_ratio: 1.223
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.4
- by_side: LONG: n=284 net=-30.5443 win%=34.2; SHORT: n=268 net=-12.0414 win%=32.8
- by_close_reason: stop_loss: n=363 net=-91.3489 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=181 net=-11.525 win%=35.4; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-18T03:41:23.453215+00:00
- last_capture_at: 2026-12-19T20:25:24.560555+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=3, closed_trades=0, net_closed_pnl_after_fees_and_funding=0, profit_factor=None, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0106 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0157 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=0 net=0 pf=None dd%=0.0083 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
