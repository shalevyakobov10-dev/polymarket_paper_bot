# Paper session (paper only, no orders)

- started: 2026-12-06T11:21:08+00:00
- finished: 2026-12-06T16:51:12.276395+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47643247178

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.44188282651628
- cash: 962.2406214211154
- open_positions: 3
- closed_positions: 1
- closed_net_pnl: -0.2578179823846
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0666
- perf_closed_trades: 1
- perf_winning_trades: 0
- perf_losing_trades: 1
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.257818
- perf_net_closed_pnl_after_fees_and_funding: -0.2578179823846
- perf_total_fees_paid: 0.0248885945
- perf_funding_paid: 0.0106523878846
- perf_out_of_sample_validated: False
- event_counts: CLOSED=1, ENTRY_BLOCKED=2919, FUNDING_SETTLED=6, NO_SIGNAL=277, PAPER_POSITION_OPENED=4
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=2880, max_open_positions=39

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
- cycles: 34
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
- snapshots_inserted_total: 3935
- history_rows: 147366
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
- updated_at: 2026-12-06T16:50:49.554827+00:00
- started_at: 2026-12-06T14:01:21.474424+00:00
- last_cycle_at: 2026-12-06T16:47:17.527315+00:00
- last_success_at: 2026-12-06T16:47:19.545770+00:00
- cycles: 34
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 9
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
- last_success_at: 2026-12-06T16:50:38.570380+00:00
- seconds_since_success: 33.7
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
- updated_at: 2026-12-06T16:50:38.565525+00:00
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
- last_heartbeat_at: 2026-12-06T16:50:47.068644+00:00
- last_success_at: 2026-12-06T16:50:47.067591+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 3935
- history_rows: 147366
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
- closed_trades: 143
- net_pnl_total: -8.2237
- gross_pnl_total: -4.5167
- entry_fees_total: 1.7827
- funding_total: 0.144
- mean_net_per_trade: -0.05751
- stdev_net_per_trade: 0.51886
- t_stat_mean_net: -1.325
- mean_net_ci95_approx: [-0.14255, 0.02753]
- ci95_lower_above_zero: False
- win_rate_pct: 36.36
- avg_win: 0.3729
- avg_loss: -0.3035
- payoff_ratio: 1.229
- max_drawdown_of_closed_sequence: 8.4431
- median_hold_minutes: 63.4
- by_side: LONG: n=74 net=-6.5408 win%=36.5; SHORT: n=69 net=-1.6829 win%=36.2
- by_close_reason: stop_loss: n=90 net=-22.5605 win%=0.0; take_profit: n=53 net=14.3367 win%=98.1
- by_symbol: MU-USD: n=52 net=-5.9735 win%=36.5; SKHY-USD: n=43 net=0.5185 win%=41.9; SKHYNIX-USD: n=29 net=-2.8513 win%=27.6; SPCX-USD: n=19 net=0.0826 win%=36.8
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-05T04:58:40.940632+00:00
- last_capture_at: 2026-12-06T16:50:47.051822+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=6, closed_trades=5, net_closed_pnl_after_fees_and_funding=0.65243779643744, profit_factor=1.739892299160121402017145714, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.88180103668878 pf=0.0000 dd%=0.1382 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=0 net=0 pf=None dd%=0.0067 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=1.53423883312622 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval
