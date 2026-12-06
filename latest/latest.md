# Paper session (paper only, no orders)

- started: 2026-12-05T18:37:30+00:00
- finished: 2026-12-06T00:07:50.579442+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47554753948

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.1244446403530200000000000
- cash: 974.0637672499028400000000000
- open_positions: 2
- closed_positions: 11
- closed_net_pnl: -0.9326286245971600000000000058
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1063
- perf_closed_trades: 11
- perf_winning_trades: 3
- perf_losing_trades: 8
- perf_win_rate_pct: 27.27
- perf_profit_factor: 0.5427
- perf_net_expectancy_per_closed_trade: -0.084784
- perf_net_closed_pnl_after_fees_and_funding: -0.9326286245971600000000000058
- perf_total_fees_paid: 0.2740109670
- perf_funding_paid: 0.03308965759716
- perf_out_of_sample_validated: False
- event_counts: CLOSED=11, ENTRY_BLOCKED=11168, FUNDING_SETTLED=30, NO_SIGNAL=989, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10942, max_open_positions=215, spread_too_wide=11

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
- markets_loaded_last_cycle: 7
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7835
- history_rows: 124244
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
- updated_at: 2026-12-06T00:07:20.615331+00:00
- started_at: 2026-12-05T18:37:32.999863+00:00
- last_cycle_at: 2026-12-06T00:03:49.494898+00:00
- last_success_at: 2026-12-06T00:03:50.606712+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 7
- market_universe_discovered_last_cycle: 299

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
- last_success_at: 2026-12-06T00:07:39.891480+00:00
- seconds_since_success: 10.7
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
- updated_at: 2026-12-06T00:07:39.888175+00:00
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
- last_heartbeat_at: 2026-12-06T00:07:22.461195+00:00
- last_success_at: 2026-12-06T00:07:22.460181+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7835
- history_rows: 124244
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 12
- markets_with_verified_fee_schedule: 3
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 137
- net_pnl_total: -7.4172
- gross_pnl_total: -3.8835
- entry_fees_total: 1.7079
- funding_total: 0.1202
- mean_net_per_trade: -0.05414
- stdev_net_per_trade: 0.52794
- t_stat_mean_net: -1.2
- mean_net_ci95_approx: [-0.14255, 0.03426]
- ci95_lower_above_zero: False
- win_rate_pct: 37.23
- avg_win: 0.3733
- avg_loss: -0.3076
- payoff_ratio: 1.213
- max_drawdown_of_closed_sequence: 8.1294
- median_hold_minutes: 61.8
- by_side: LONG: n=70 net=-6.1835 win%=37.1; SHORT: n=67 net=-1.2337 win%=37.3
- by_close_reason: stop_loss: n=85 net=-21.4006 win%=0.0; take_profit: n=52 net=13.9834 win%=98.1
- by_symbol: MU-USD: n=51 net=-5.7617 win%=37.3; SKHY-USD: n=40 net=0.6499 win%=42.5; SKHYNIX-USD: n=28 net=-2.6254 win%=28.6; SPCX-USD: n=18 net=0.32 win%=38.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-04T12:31:48.902435+00:00
- last_capture_at: 2026-12-06T00:07:22.442617+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=10, net_closed_pnl_after_fees_and_funding=-1.456930788868640000000000002, profit_factor=0.3350545093336450580008239829, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=6 net=-0.2314634349036000000000000016 pf=0.7603 dd%=0.0274 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=1 net=-0.2563944600 pf=0.0000 dd%=0.0256 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.96907289396504 pf=0.0000 dd%=0.1253 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
