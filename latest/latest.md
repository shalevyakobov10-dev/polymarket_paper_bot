# Paper session (paper only, no orders)

- started: 2026-12-07T04:07:38+00:00
- finished: 2026-12-07T09:38:01.788952+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47746907317

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1000.061635151130470000000000
- cash: 962.3138706759016500000000000
- open_positions: 3
- closed_positions: 25
- closed_net_pnl: -0.1818294910983500000000000003
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1953
- perf_closed_trades: 25
- perf_winning_trades: 10
- perf_losing_trades: 15
- perf_win_rate_pct: 40.00
- perf_profit_factor: 0.9533
- perf_net_expectancy_per_closed_trade: -0.007273
- perf_net_closed_pnl_after_fees_and_funding: -0.1818294910983500000000000003
- perf_total_fees_paid: 0.6223896325
- perf_funding_paid: 0.03501485859835
- perf_out_of_sample_validated: False
- event_counts: CLOSED=25, ENTRY_BLOCKED=19993, FUNDING_SETTLED=57, NO_SIGNAL=1438, PAPER_POSITION_OPENED=28
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=18817, max_open_positions=629, open_position_market_data_incomplete=480, spread_too_wide=67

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
- snapshots_inserted_total: 7927
- history_rows: 171036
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
- updated_at: 2026-12-07T09:37:45.897823+00:00
- started_at: 2026-12-07T04:07:39.868794+00:00
- last_cycle_at: 2026-12-07T09:33:44.954534+00:00
- last_success_at: 2026-12-07T09:33:45.887407+00:00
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
- last_success_at: 2026-12-07T09:37:49.705245+00:00
- seconds_since_success: 11.6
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
- updated_at: 2026-12-07T09:37:49.700572+00:00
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
- last_heartbeat_at: 2026-12-07T09:37:30.260574+00:00
- last_success_at: 2026-12-07T09:37:30.259308+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7927
- history_rows: 171036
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
- closed_trades: 167
- net_pnl_total: -8.1478
- gross_pnl_total: -3.8188
- entry_fees_total: 2.082
- funding_total: 0.1683
- mean_net_per_trade: -0.04879
- stdev_net_per_trade: 0.49482
- t_stat_mean_net: -1.274
- mean_net_ci95_approx: [-0.12384, 0.02626]
- ci95_lower_above_zero: False
- win_rate_pct: 37.13
- avg_win: 0.3726
- avg_loss: -0.2976
- payoff_ratio: 1.252
- max_drawdown_of_closed_sequence: 9.0923
- median_hold_minutes: 61.8
- by_side: SHORT: n=84 net=-0.5188 win%=39.3; LONG: n=83 net=-7.6289 win%=34.9
- by_close_reason: stop_loss: n=104 net=-26.1931 win%=0.0; take_profit: n=63 net=18.0454 win%=98.4
- by_symbol: MU-USD: n=57 net=-5.8879 win%=36.8; SKHY-USD: n=50 net=1.1225 win%=44.0; SKHYNIX-USD: n=38 net=-3.853 win%=26.3; SPCX-USD: n=22 net=0.4707 win%=40.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-05T21:53:17.010249+00:00
- last_capture_at: 2026-12-07T09:38:02.778429+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=9, net_closed_pnl_after_fees_and_funding=1.032427784833020000000000001, profit_factor=1.858857285444683432108953690, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=1.53423883312622 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 2: closed=2 net=-0.46974755606784 pf=0.0000 dd%=0.0470 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=5 net=-0.0320634922253599999999999993 pf=0.9562 dd%=0.0720 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 201 (failed 0), every 300.0s, 5 events / 160 books in the last round (6.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-07T09:37:40.679299+00:00
- complement_buy: observations=5461 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- complement_sell: observations=5461 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- set_buy: observations=274 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=146 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00061 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00061 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=1571 mean_spread=0.00627 mean_fee/share@mid=0.00053 mean_top5_depth_usd=2553.55
- spread[culture_fees]: books=371 mean_spread=0.00427 mean_fee/share@mid=0.00074 mean_top5_depth_usd=361.87
- spread[economics_fees]: books=916 mean_spread=0.00112 mean_fee/share@mid=0.00013 mean_top5_depth_usd=92666.45
- spread[none]: books=109 mean_spread=0.00371 mean_fee/share@mid=0.0 mean_top5_depth_usd=2600.36
- spread[politics_elections_fees]: books=1891 mean_spread=0.00189 mean_fee/share@mid=0.00251 mean_top5_depth_usd=21357.6
- spread[politics_fees]: books=203 mean_spread=0.00291 mean_fee/share@mid=0.00016 mean_top5_depth_usd=1511.49
- spread[sports_fees_v3]: books=164 mean_spread=0.01336 mean_fee/share@mid=0.00473 mean_top5_depth_usd=35248.18
- spread[zero_fees]: books=236 mean_spread=0.01722 mean_fee/share@mid=0.0 mean_top5_depth_usd=1875.3
- skipped: book_missing_or_unusable=125, market_unusable=221459, no_liquidity_on_a_leg=20996, set_augmented_event=584, set_book_missing_or_unusable=3, set_incomplete_event=120, token_budget=2227
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.
