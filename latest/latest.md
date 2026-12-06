# Paper session (paper only, no orders)

- started: 2026-12-06T05:46:11+00:00
- finished: 2026-12-06T11:16:34.357188+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47614583770

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.5836593241609400000000000
- cash: 961.3298808734572000000000000
- open_positions: 3
- closed_positions: 13
- closed_net_pnl: -1.371315084042800000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1604
- perf_closed_trades: 13
- perf_winning_trades: 3
- perf_losing_trades: 10
- perf_win_rate_pct: 23.08
- perf_profit_factor: 0.4466
- perf_net_expectancy_per_closed_trade: -0.105486
- perf_net_closed_pnl_after_fees_and_funding: -1.371315084042800000000000006
- perf_total_fees_paid: 0.3239593620
- perf_funding_paid: 0.02834972204280
- perf_out_of_sample_validated: False
- event_counts: CLOSED=13, ENTRY_BLOCKED=22264, FUNDING_SETTLED=61, NO_SIGNAL=2120, PAPER_POSITION_OPENED=16
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=21949, max_open_positions=304, spread_too_wide=11

### event_paper_portfolio
- equity: 100.0
- cash: 100.0
- open_positions: 0
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.0
- total_fees: 0.0
- win_rate_pct: 0.0
- max_drawdown_pct: 0.0
- new_entries_halted: False
- circuit_breaker_tripped: False

### event_worker
- worker_state: running
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7772
- history_rows: 139871
- consecutive_failures: 0

### health
- status: degraded
- components: market_data=healthy, news=healthy, resolutions=healthy, gdelt=stale, model_learning=healthy, event_paper_worker=healthy, market_stream=healthy, perps_market_data=healthy, perps_paper_engine=healthy, perps_paper_backup=healthy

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
- updated_at: 2026-12-06T11:16:05.892926+00:00
- started_at: 2026-12-06T05:46:15.374847+00:00
- last_cycle_at: 2026-12-06T11:12:34.379848+00:00
- last_success_at: 2026-12-06T11:12:35.881032+00:00
- cycles: 66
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
- last_success_at: 2026-12-06T11:15:52.025786+00:00
- seconds_since_success: 42.3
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
- updated_at: 2026-12-06T11:15:52.022507+00:00
- starting_cash: 100.0
- cash: 100.0
- equity_peak: 100.0
- max_drawdown_usd: 0.0
- max_drawdown_pct: 0.0
- circuit_breaker_tripped: False
- circuit_breaker_reason: None
- circuit_breaker_at: None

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
- last_heartbeat_at: 2026-12-06T11:16:25.100110+00:00
- last_success_at: 2026-12-06T11:16:25.099025+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7772
- history_rows: 139871
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 13
- markets_with_verified_fee_schedule: 4
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 139
- net_pnl_total: -7.8559
- gross_pnl_total: -4.277
- entry_fees_total: 1.7329
- funding_total: 0.1154
- mean_net_per_trade: -0.05652
- stdev_net_per_trade: 0.52447
- t_stat_mean_net: -1.27
- mean_net_ci95_approx: [-0.14371, 0.03067]
- ci95_lower_above_zero: False
- win_rate_pct: 36.69
- avg_win: 0.3733
- avg_loss: -0.3056
- payoff_ratio: 1.221
- max_drawdown_of_closed_sequence: 8.1294
- median_hold_minutes: 62.7
- by_side: LONG: n=71 net=-6.4104 win%=36.6; SHORT: n=68 net=-1.4455 win%=36.8
- by_close_reason: stop_loss: n=87 net=-21.8393 win%=0.0; take_profit: n=52 net=13.9834 win%=98.1
- by_symbol: MU-USD: n=52 net=-5.9735 win%=36.5; SKHY-USD: n=41 net=0.423 win%=41.5; SKHYNIX-USD: n=28 net=-2.6254 win%=28.6; SPCX-USD: n=18 net=0.32 win%=38.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-04T23:34:06.841461+00:00
- last_capture_at: 2026-12-06T11:16:25.069815+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=4, net_closed_pnl_after_fees_and_funding=0.7629783674061999999999999937, profit_factor=3.413088118374204152777971199, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=0.3502097384061999999999999937 pf=2.1076 dd%=0.0407 blocked=insufficient_closed_trades
- fold 2: closed=0 net=0 pf=None dd%=0.0162 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=1 net=0.4127686290 pf=None dd%=0.0100 blocked=insufficient_closed_trades,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
