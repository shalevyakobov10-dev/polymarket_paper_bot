# Paper session (paper only, no orders)

- started: 2026-12-07T09:44:22+00:00
- finished: 2026-12-07T15:14:43.708538+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47792751011

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1000.363094197064800000000000
- cash: 962.9701553990751200000000000
- open_positions: 3
- closed_positions: 43
- closed_net_pnl: 0.319474406075119999999999993
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1652
- perf_closed_trades: 43
- perf_winning_trades: 18
- perf_losing_trades: 25
- perf_win_rate_pct: 41.86
- perf_profit_factor: 1.0483
- perf_net_expectancy_per_closed_trade: 0.007430
- perf_net_closed_pnl_after_fees_and_funding: 0.319474406075119999999999993
- perf_total_fees_paid: 1.0709201885
- perf_funding_paid: 0.02407640542488
- perf_out_of_sample_validated: False
- event_counts: CLOSED=43, ENTRY_BLOCKED=25678, FUNDING_SETTLED=74, NO_SIGNAL=1845, PAPER_POSITION_OPENED=46
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=24316, max_open_positions=814, open_position_market_data_incomplete=480, spread_too_wide=68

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
- snapshots_inserted_total: 7875
- history_rows: 178924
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
- updated_at: 2026-12-07T15:14:38.728542+00:00
- started_at: 2026-12-07T09:44:23.525835+00:00
- last_cycle_at: 2026-12-07T15:11:37.023346+00:00
- last_success_at: 2026-12-07T15:11:38.720392+00:00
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
- status: degraded
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-07T15:14:03.196998+00:00
- seconds_since_success: 40.5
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
- updated_at: 2026-12-07T15:14:03.192395+00:00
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
- last_heartbeat_at: 2026-12-07T15:14:28.085464+00:00
- last_success_at: 2026-12-07T15:14:28.084110+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7875
- history_rows: 178924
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
- closed_trades: 185
- net_pnl_total: -7.6464
- gross_pnl_total: -2.88
- entry_fees_total: 2.3068
- funding_total: 0.1574
- mean_net_per_trade: -0.04133
- stdev_net_per_trade: 0.48254
- t_stat_mean_net: -1.165
- mean_net_ci95_approx: [-0.11087, 0.0282]
- ci95_lower_above_zero: False
- win_rate_pct: 37.84
- avg_win: 0.376
- avg_loss: -0.2954
- payoff_ratio: 1.273
- max_drawdown_of_closed_sequence: 9.0923
- median_hold_minutes: 59.2
- by_side: SHORT: n=97 net=0.6444 win%=41.2; LONG: n=88 net=-8.2908 win%=34.1
- by_close_reason: stop_loss: n=114 net=-28.9158 win%=0.0; take_profit: n=71 net=21.2694 win%=98.6
- by_symbol: MU-USD: n=60 net=-5.1938 win%=38.3; SKHY-USD: n=54 net=1.316 win%=44.4; SKHYNIX-USD: n=41 net=-3.3502 win%=29.3; SPCX-USD: n=30 net=-0.4184 win%=36.7
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-06T03:30:07.464376+00:00
- last_capture_at: 2026-12-07T15:14:28.031726+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-0.1393959275595200000000000004, profit_factor=0.8832721311286282634788990229, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=0.10256382271468 pf=1.3978 dd%=0.0368 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=0.4427087100935799999999999996 pf=2.7588 dd%=0.0002 blocked=insufficient_closed_trades
- fold 3: closed=3 net=-0.68466846036778 pf=0.0000 dd%=0.0884 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 268 (failed 0), every 300.0s, 8 events / 156 books in the last round (8.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-07T15:14:24.516189+00:00
- complement_buy: observations=7969 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- complement_sell: observations=7969 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- set_buy: observations=341 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=196 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00059 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00059 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=2744 mean_spread=0.00506 mean_fee/share@mid=0.00048 mean_top5_depth_usd=2063.18
- spread[culture_fees]: books=371 mean_spread=0.00427 mean_fee/share@mid=0.00074 mean_top5_depth_usd=361.87
- spread[economics_fees]: books=1254 mean_spread=0.00112 mean_fee/share@mid=0.00013 mean_top5_depth_usd=95245.93
- spread[none]: books=109 mean_spread=0.00371 mean_fee/share@mid=0.0 mean_top5_depth_usd=2600.36
- spread[politics_elections_fees]: books=2829 mean_spread=0.00187 mean_fee/share@mid=0.00252 mean_top5_depth_usd=20903.84
- spread[politics_fees]: books=203 mean_spread=0.00291 mean_fee/share@mid=0.00016 mean_top5_depth_usd=1511.49
- spread[sports_fees_v3]: books=167 mean_spread=0.01336 mean_fee/share@mid=0.00483 mean_top5_depth_usd=34924.2
- spread[zero_fees]: books=292 mean_spread=0.01595 mean_fee/share@mid=0.0 mean_top5_depth_usd=2947.07
- skipped: book_missing_or_unusable=125, market_unusable=255305, no_liquidity_on_a_leg=26675, set_augmented_event=823, set_book_missing_or_unusable=3, set_incomplete_event=155, token_budget=2824
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1210 outcomes={'timeout': 29, 'stop': 654, 'gap': 147, 'open_at_end': 12, 'take': 368} take_rate=0.3601 (zero-edge 0.3333, z=1.81) gross_mean_bps=4.359 slippage_bps=8.45 | net bps/trade fee 4bps: mean -12.091 t=-2.84 n=1051; fee 5bps: mean -14.091 t=-3.31 n=1051
- overall contrarian: trades=1263 outcomes={'timeout': 29, 'gap': 148, 'open_at_end': 13, 'stop': 733, 'take': 340} take_rate=0.3169 (zero-edge 0.3333, z=-1.14) gross_mean_bps=-7.304 slippage_bps=5.23 | net bps/trade fee 4bps: mean -20.534 t=-5.66 n=1102; fee 5bps: mean -22.534 t=-6.22 n=1102
- category commodity: momentum: n=69 take=0.2241 net@4bps=-26.016 (t=-2.19); contrarian: n=62 take=0.2157 net@4bps=-29.456 (t=-2.44)
- category crypto: momentum: n=690 take=0.3619 net@4bps=-10.981 (t=-2.26); contrarian: n=734 take=0.3383 net@4bps=-16.514 (t=-3.57)
- category equity: momentum: n=272 take=0.3962 net@4bps=-8.972 (t=-0.86); contrarian: n=286 take=0.2867 net@4bps=-28.91 (t=-4.28)
- category index: momentum: n=20 take=0.0909 net@4bps=-44.749 (t=-3.2); contrarian: n=20 take=0.1 net@4bps=-20.61 (t=-1.24)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=13920 trades=24 take=0.2 net=-30.103 (n=18)
  - SILVER-USD [commodity] spread=2.24 slip=1.08 thin=0.0 snaps=13920 trades=40 take=0.3571 net=-4.638 (n=31)
  - WTIOIL-USD [commodity] spread=4.91 slip=2.41 thin=0.0 snaps=13920 trades=27 take=0.0 net=-55.475 (n=20)
  - BTC-USD [crypto] spread=0.22 slip=0.17 thin=0.0 snaps=13920 trades=183 take=0.355 net=-8.562 (n=170)
  - ETH-USD [crypto] spread=0.69 slip=0.48 thin=0.0 snaps=13920 trades=144 take=0.3817 net=-7.133 (n=131)
  - HYPE-USD [crypto] spread=4.23 slip=2.03 thin=0.0 snaps=13920 trades=230 take=0.3761 net=-8.569 (n=218)
  - SOL-USD [crypto] spread=4.65 slip=2.22 thin=0.0 snaps=13920 trades=184 take=0.3353 net=-19.41 (n=171)
  - MU-USD [equity] spread=2.18 slip=1.37 thin=0.0 snaps=13523 trades=91 take=0.4521 net=-13.883 (n=74)
  - SKHY-USD [equity] spread=6.33 slip=3.04 thin=0.0 snaps=13276 trades=90 take=0.4507 net=11.162 (n=72)
  - SKHYNIX-USD [equity] spread=6.61 slip=3.18 thin=0.0 snaps=12925 trades=101 take=0.3158 net=-26.916 (n=77)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=13920 trades=60 take=0.3556 net=-2.946 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.51 thin=0.0 snaps=13920 trades=25 take=0.1111 net=-48.234 (n=14)
  - SP500-USD [index] spread=0.41 slip=0.41 thin=0.0 snaps=13920 trades=11 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.164 bps (t=0.32, n=7830); basis slope on next move 0.03094 (t=1.7, n=18141)
- drift 15m: after a momentum signal the signed forward move is mean -0.766 bps (t=-0.7, n=3534); basis slope on next move -0.08114 (t=-1.73, n=6415)
- drift 60m: after a momentum signal the signed forward move is mean -2.858 bps (t=-0.79, n=1107); basis slope on next move -0.37967 (t=-2.02, n=1610)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.
