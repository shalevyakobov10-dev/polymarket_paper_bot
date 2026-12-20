# Paper session (paper only, no orders)

- started: 2026-12-20T02:33:51+00:00
- finished: 2026-12-20T08:04:10.186797+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50570460777

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.6904465814281300000000000
- cash: 962.1198764097368200000000000
- open_positions: 3
- closed_positions: 2
- closed_net_pnl: -0.4482370982631799999999999994
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0310
- perf_closed_trades: 2
- perf_winning_trades: 0
- perf_losing_trades: 2
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.224119
- perf_net_closed_pnl_after_fees_and_funding: -0.4482370982631799999999999994
- perf_total_fees_paid: 0.0499362950
- perf_funding_paid: 0.00086280326318
- perf_out_of_sample_validated: False
- event_counts: CLOSED=2, ENTRY_BLOCKED=38243, FUNDING_SETTLED=50, NO_SIGNAL=2013, PAPER_POSITION_OPENED=5
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=35257, max_open_positions=30, spread_too_wide=2956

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
- markets_loaded_last_cycle: 6
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 12650
- history_rows: 471775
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
- updated_at: 2026-12-20T08:03:55.980282+00:00
- started_at: 2026-12-20T02:33:52.700804+00:00
- last_cycle_at: 2026-12-20T07:49:24.586380+00:00
- last_success_at: 2026-12-20T07:49:25.943226+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 6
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
- last_success_at: 2026-12-20T08:03:52.797805+00:00
- seconds_since_success: 17.4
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
- updated_at: 2026-12-20T08:03:52.794129+00:00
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
- last_heartbeat_at: 2026-12-20T08:03:40.593288+00:00
- last_success_at: 2026-12-20T08:03:40.590454+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 12650
- history_rows: 471775
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 23
- markets_with_verified_fee_schedule: 3
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 553
- net_pnl_total: -42.8065
- gross_pnl_total: -28.7491
- entry_fees_total: 6.8952
- funding_total: 0.276
- mean_net_per_trade: -0.07741
- stdev_net_per_trade: 0.63715
- t_stat_mean_net: -2.857
- mean_net_ci95_approx: [-0.13051, -0.0243]
- ci95_lower_above_zero: False
- win_rate_pct: 33.45
- avg_win: 0.3702
- avg_loss: -0.3024
- payoff_ratio: 1.224
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.5
- by_side: LONG: n=285 net=-30.7651 win%=34.0; SHORT: n=268 net=-12.0414 win%=32.8
- by_close_reason: stop_loss: n=364 net=-91.5697 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-19T05:32:42.713531+00:00
- last_capture_at: 2026-12-20T08:03:40.536151+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=6, closed_trades=2, net_closed_pnl_after_fees_and_funding=-0.4357269544749999999999999935, profit_factor=0E+28, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0613 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0038 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=-0.4357269544749999999999999935 pf=0.0000 dd%=0.0469 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
