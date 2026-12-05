# Paper session (paper only, no orders)

- started: 2026-12-05T07:29:53+00:00
- finished: 2026-12-05T13:00:14.053659+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47494283459

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1000.389613552044040000000000
- cash: 962.6361626130621000000000000
- open_positions: 3
- closed_positions: 110
- closed_net_pnl: 0.120301305062100000000000001
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3588
- perf_closed_trades: 110
- perf_winning_trades: 45
- perf_losing_trades: 65
- perf_win_rate_pct: 40.91
- perf_profit_factor: 1.0074
- perf_net_expectancy_per_closed_trade: 0.001094
- perf_net_closed_pnl_after_fees_and_funding: 0.120301305062100000000000001
- perf_total_fees_paid: 2.7424467690
- perf_funding_paid: 0.10453192593790
- perf_out_of_sample_validated: False
- event_counts: CLOSED=110, ENTRY_BLOCKED=67588, FUNDING_SETTLED=196, NO_SIGNAL=4319, PAPER_POSITION_OPENED=113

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
- markets_loaded_last_cycle: 9
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7779
- history_rows: 108667
- consecutive_failures: 0

### health
- status: healthy
- components: market_data=healthy, news=healthy, resolutions=healthy, gdelt=healthy, model_learning=healthy, event_paper_worker=healthy, market_stream=healthy, perps_market_data=healthy, perps_paper_engine=healthy, perps_paper_backup=healthy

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
- updated_at: 2026-12-05T13:00:04.873713+00:00
- started_at: 2026-12-05T07:29:57.567203+00:00
- last_cycle_at: 2026-12-05T12:56:33.214027+00:00
- last_success_at: 2026-12-05T12:56:34.774805+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 9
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
- status: healthy
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-05T12:59:23.622761+00:00
- seconds_since_success: 50.4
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
- updated_at: 2026-12-05T12:59:23.620314+00:00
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
- last_heartbeat_at: 2026-12-05T12:59:52.180538+00:00
- last_success_at: 2026-12-05T12:59:52.179747+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7779
- history_rows: 108667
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
- closed_trades: 126
- net_pnl_total: -6.4846
- gross_pnl_total: -3.258
- entry_fees_total: 1.5712
- funding_total: 0.0871
- mean_net_per_trade: -0.05146
- stdev_net_per_trade: 0.54433
- t_stat_mean_net: -1.061
- mean_net_ci95_approx: [-0.14651, 0.04358]
- ci95_lower_above_zero: False
- win_rate_pct: 38.1
- avg_win: 0.3735
- avg_loss: -0.313
- payoff_ratio: 1.193
- max_drawdown_of_closed_sequence: 8.1294
- median_hold_minutes: 62.3
- by_side: LONG: n=63 net=-6.291 win%=36.5; SHORT: n=63 net=-0.1936 win%=39.7
- by_close_reason: stop_loss: n=77 net=-19.3612 win%=0.0; take_profit: n=49 net=12.8767 win%=98.0
- by_symbol: MU-USD: n=47 net=-5.4418 win%=38.3; SKHY-USD: n=36 net=1.0697 win%=44.4; SKHYNIX-USD: n=27 net=-2.3892 win%=29.6; SPCX-USD: n=16 net=0.2767 win%=37.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-04T01:26:42.694162+00:00
- last_capture_at: 2026-12-05T12:59:52.111658+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=11, net_closed_pnl_after_fees_and_funding=-1.047727085323769999999999997, profit_factor=0.5053306451164507743276001375, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.22471128472325 pf=0.6035 dd%=0.1047 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=5 net=0.0091124260690000000000000036 pf=1.0127 dd%=0.0004 blocked=insufficient_closed_trades
- fold 3: closed=3 net=-0.8321282266695200000000000004 pf=0.0000 dd%=0.1097 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
