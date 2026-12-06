# Paper session (paper only, no orders)

- started: 2026-12-06T16:56:52+00:00
- finished: 2026-12-06T22:27:13.425499+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47675975160

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.3184018234399300000000000
- cash: 961.8418048116591100000000000
- open_positions: 3
- closed_positions: 5
- closed_net_pnl: -0.7530373983408899999999999995
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0790
- perf_closed_trades: 5
- perf_winning_trades: 1
- perf_losing_trades: 4
- perf_win_rate_pct: 20.00
- perf_profit_factor: 0.3237
- perf_net_expectancy_per_closed_trade: -0.150607
- perf_net_closed_pnl_after_fees_and_funding: -0.7530373983408899999999999995
- perf_total_fees_paid: 0.1247130065
- perf_funding_paid: 0.01777939184089
- perf_out_of_sample_validated: False
- event_counts: CLOSED=5, ENTRY_BLOCKED=8515, FUNDING_SETTLED=24, NO_SIGNAL=766, PAPER_POSITION_OPENED=8
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=7864, max_open_positions=104, open_position_market_data_incomplete=480, spread_too_wide=67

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
- snapshots_inserted_total: 7864
- history_rows: 155230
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
- updated_at: 2026-12-06T22:26:49.224424+00:00
- started_at: 2026-12-06T16:56:55.141935+00:00
- last_cycle_at: 2026-12-06T22:23:47.241035+00:00
- last_success_at: 2026-12-06T22:23:49.215974+00:00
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
- last_success_at: 2026-12-06T22:27:00.956862+00:00
- seconds_since_success: 12.5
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
- updated_at: 2026-12-06T22:27:00.953580+00:00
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
- last_heartbeat_at: 2026-12-06T22:26:42.863148+00:00
- last_success_at: 2026-12-06T22:26:42.861793+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7864
- history_rows: 155230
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
- closed_trades: 147
- net_pnl_total: -8.719
- gross_pnl_total: -4.905
- entry_fees_total: 1.8326
- funding_total: 0.1511
- mean_net_per_trade: -0.05931
- stdev_net_per_trade: 0.51393
- t_stat_mean_net: -1.399
- mean_net_ci95_approx: [-0.14239, 0.02377]
- ci95_lower_above_zero: False
- win_rate_pct: 36.05
- avg_win: 0.3727
- avg_loss: -0.3029
- payoff_ratio: 1.23
- max_drawdown_of_closed_sequence: 8.8428
- median_hold_minutes: 65.3
- by_side: LONG: n=77 net=-6.7949 win%=36.4; SHORT: n=70 net=-1.9241 win%=35.7
- by_close_reason: stop_loss: n=93 net=-23.416 win%=0.0; take_profit: n=54 net=14.6971 win%=98.1
- by_symbol: MU-USD: n=52 net=-5.9735 win%=36.5; SKHY-USD: n=44 net=0.234 win%=40.9; SKHYNIX-USD: n=30 net=-3.0924 win%=26.7; SPCX-USD: n=21 net=0.113 win%=38.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-05T10:34:48.091093+00:00
- last_capture_at: 2026-12-06T22:27:15.208515+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=5, net_closed_pnl_after_fees_and_funding=0.59831403473404, profit_factor=2.206714414922052592529591298, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.2380082490 pf=0.0000 dd%=0.0660 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=2 net=0.73375846101936 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 3: closed=2 net=0.10256382271468 pf=1.3978 dd%=0.0346 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 67 (failed 0), every 300.0s, 6 events / 160 books in the last round (8.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-06T22:26:56.637014+00:00
- complement_buy: observations=996 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=28
- complement_sell: observations=996 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=28
- set_buy: observations=107 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=96 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00061 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00061 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=249 mean_spread=0.00824 mean_fee/share@mid=0.00085 mean_top5_depth_usd=5131.6
- spread[economics_fees]: books=330 mean_spread=0.00115 mean_fee/share@mid=0.00012 mean_top5_depth_usd=72280.86
- spread[none]: books=28 mean_spread=0.00479 mean_fee/share@mid=0.0 mean_top5_depth_usd=2704.61
- spread[politics_elections_fees]: books=144 mean_spread=0.00178 mean_fee/share@mid=0.00223 mean_top5_depth_usd=16089.41
- spread[politics_fees]: books=83 mean_spread=0.00159 mean_fee/share@mid=0.00018 mean_top5_depth_usd=1664.47
- spread[sports_fees_v3]: books=130 mean_spread=0.01324 mean_fee/share@mid=0.0058 mean_top5_depth_usd=39547.79
- spread[zero_fees]: books=32 mean_spread=0.02853 mean_fee/share@mid=0.0 mean_top5_depth_usd=1963.55
- skipped: book_missing_or_unusable=123, market_unusable=48292, no_liquidity_on_a_leg=8481, set_augmented_event=162, set_book_missing_or_unusable=3, set_incomplete_event=28, token_budget=1125
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.
