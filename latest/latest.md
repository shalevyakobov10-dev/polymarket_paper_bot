# Paper session (paper only, no orders)

- started: 2026-12-03T05:47:58+00:00
- finished: 2026-12-03T11:18:14.915663+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47045157905

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1000.531393612912370000000000
- cash: 963.1587643913061200000000000
- open_positions: 3
- closed_positions: 20
- closed_net_pnl: 0.6763124593061200000000000024
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0951
- perf_closed_trades: 20
- perf_winning_trades: 9
- perf_losing_trades: 11
- perf_win_rate_pct: 45.00
- perf_profit_factor: 1.2643
- perf_net_expectancy_per_closed_trade: 0.033816
- perf_net_closed_pnl_after_fees_and_funding: 0.6763124593061200000000000024
- perf_total_fees_paid: 0.4981082395
- perf_funding_paid: 0.01050030119388
- perf_out_of_sample_validated: False
- event_counts: CLOSED=20, ENTRY_BLOCKED=16867, FUNDING_SETTLED=50, NO_SIGNAL=1170, PAPER_POSITION_OPENED=23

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
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7854
- history_rows: 38629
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
- updated_at: 2026-12-03T11:17:51.252802+00:00
- started_at: 2026-12-03T05:47:59.476215+00:00
- last_cycle_at: 2026-12-03T11:14:19.947922+00:00
- last_success_at: 2026-12-03T11:14:21.243600+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 7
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
- last_success_at: 2026-12-03T11:17:58.768592+00:00
- seconds_since_success: 16.1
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
- updated_at: 2026-12-03T11:17:58.765445+00:00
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
- last_heartbeat_at: 2026-12-03T11:17:55.204656+00:00
- last_success_at: 2026-12-03T11:17:55.204587+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7854
- history_rows: 38629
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
