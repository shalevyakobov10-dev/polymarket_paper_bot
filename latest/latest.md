# Paper session (paper only, no orders)

- started: 2026-12-08T08:11:43+00:00
- finished: 2026-12-08T13:42:05.136156+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48017118045

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 997.6297147112760600000000000
- cash: 960.0903079221776300000000000
- open_positions: 3
- closed_positions: 65
- closed_net_pnl: -2.477627407822370000000000011
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.4380
- perf_closed_trades: 65
- perf_winning_trades: 22
- perf_losing_trades: 43
- perf_win_rate_pct: 33.85
- perf_profit_factor: 0.7717
- perf_net_expectancy_per_closed_trade: -0.038117
- perf_net_closed_pnl_after_fees_and_funding: -2.477627407822370000000000011
- perf_total_fees_paid: 1.6192669630
- perf_funding_paid: 0.01624644482237
- perf_out_of_sample_validated: False
- event_counts: CLOSED=65, ENTRY_BLOCKED=48303, FUNDING_SETTLED=140, NO_SIGNAL=3573, PAPER_POSITION_OPENED=68
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=45707, max_open_positions=1440, open_position_market_data_incomplete=1080, spread_too_wide=76

### event_paper_portfolio
- equity: 100.00940029
- cash: 96.0
- open_positions: 2
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.00940029
- total_fees: 0.00614
- win_rate_pct: 0.0
- max_drawdown_pct: 0.08476915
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
- snapshots_inserted_total: 7814
- history_rows: 210484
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
- updated_at: 2026-12-08T13:42:01.979028+00:00
- started_at: 2026-12-08T08:11:44.882185+00:00
- last_cycle_at: 2026-12-08T13:38:00.862316+00:00
- last_success_at: 2026-12-08T13:38:01.969745+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 290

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
- last_success_at: 2026-12-08T13:41:33.654421+00:00
- seconds_since_success: 31.5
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
- updated_at: 2026-12-08T13:41:33.649213+00:00
- starting_cash: 100.0
- cash: 96.0
- equity_peak: 100.02194841
- max_drawdown_usd: 0.08476915
- max_drawdown_pct: 0.08476915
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
- last_heartbeat_at: 2026-12-08T13:42:03.352204+00:00
- last_success_at: 2026-12-08T13:42:03.350988+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7814
- history_rows: 210484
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
- closed_trades: 207
- net_pnl_total: -10.4435
- gross_pnl_total: -5.1365
- entry_fees_total: 2.5808
- funding_total: 0.1496
- mean_net_per_trade: -0.05045
- stdev_net_per_trade: 0.46301
- t_stat_mean_net: -1.568
- mean_net_ci95_approx: [-0.11353, 0.01262]
- ci95_lower_above_zero: False
- win_rate_pct: 35.75
- avg_win: 0.3752
- avg_loss: -0.2873
- payoff_ratio: 1.306
- max_drawdown_of_closed_sequence: 10.9198
- median_hold_minutes: 58.4
- by_side: SHORT: n=106 net=-0.9193 win%=38.7; LONG: n=101 net=-9.5242 win%=32.7
- by_close_reason: stop_loss: n=132 net=-33.1547 win%=0.0; take_profit: n=75 net=22.7112 win%=98.7
- by_symbol: MU-USD: n=64 net=-4.9407 win%=39.1; SKHY-USD: n=63 net=-0.219 win%=39.7; SKHYNIX-USD: n=46 net=-4.5036 win%=26.1; SPCX-USD: n=34 net=-0.7803 win%=35.3
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-07T02:12:07.051250+00:00
- last_capture_at: 2026-12-08T13:42:03.286790+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=7, net_closed_pnl_after_fees_and_funding=-0.69059751669458, profit_factor=0.5564560231282389418712433520, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=0.24070276563200 pf=1.3847 dd%=0.0423 blocked=insufficient_closed_trades
- fold 2: closed=3 net=-0.69914741753908 pf=0.0000 dd%=0.0794 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=1 net=-0.23215286478750 pf=0.0000 dd%=0.0144 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 536 (failed 0), every 300.0s, 4 events / 158 books in the last round (7.8s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-08T13:41:45.940088+00:00
- complement_buy: observations=17803 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=189
- complement_sell: observations=17803 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=189
- set_buy: observations=619 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=289 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00043 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00043 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=7310 mean_spread=0.00392 mean_fee/share@mid=0.00041 mean_top5_depth_usd=1619.8
- spread[culture_fees]: books=872 mean_spread=0.00525 mean_fee/share@mid=0.00079 mean_top5_depth_usd=276.85
- spread[economics_fees]: books=2511 mean_spread=0.00115 mean_fee/share@mid=0.00012 mean_top5_depth_usd=118601.53
- spread[none]: books=189 mean_spread=0.00494 mean_fee/share@mid=0.0 mean_top5_depth_usd=5864.61
- spread[politics_elections_fees]: books=5572 mean_spread=0.0019 mean_fee/share@mid=0.00245 mean_top5_depth_usd=20249.94
- spread[politics_fees]: books=520 mean_spread=0.00402 mean_fee/share@mid=0.00037 mean_top5_depth_usd=1209.81
- spread[sports_fees_v3]: books=217 mean_spread=0.02702 mean_fee/share@mid=0.00536 mean_top5_depth_usd=29147.76
- spread[tech_fees]: books=70 mean_spread=0.01503 mean_fee/share@mid=0.00877 mean_top5_depth_usd=7385.21
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=166, market_unusable=428647, no_liquidity_on_a_leg=49862, set_augmented_event=1968, set_book_missing_or_unusable=4, set_incomplete_event=449, token_budget=6386
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1309 outcomes={'timeout': 29, 'stop': 698, 'gap': 188, 'take': 382, 'open_at_end': 12} take_rate=0.3537 (zero-edge 0.3333, z=1.42) gross_mean_bps=2.888 slippage_bps=6.15 | net bps/trade fee 4bps: mean -11.26 t=-3.05 n=1109; fee 5bps: mean -13.26 t=-3.59 n=1109
- overall contrarian: trades=1356 outcomes={'timeout': 29, 'gap': 191, 'stop': 766, 'take': 358, 'open_at_end': 12} take_rate=0.3185 (zero-edge 0.3333, z=-1.05) gross_mean_bps=-6.86 slippage_bps=4.75 | net bps/trade fee 4bps: mean -19.607 t=-5.57 n=1153; fee 5bps: mean -21.607 t=-6.13 n=1153
- category commodity: momentum: n=72 take=0.2459 net@4bps=-24.971 (t=-2.03); contrarian: n=62 take=0.1961 net@4bps=-32.982 (t=-2.8)
- category crypto: momentum: n=724 take=0.3546 net@4bps=-11.861 (t=-2.53); contrarian: n=765 take=0.3429 net@4bps=-15.142 (t=-3.35)
- category equity: momentum: n=293 take=0.3846 net@4bps=-4.12 (t=-0.58); contrarian: n=307 take=0.2833 net@4bps=-28.202 (t=-4.41)
- category index: momentum: n=20 take=0.0909 net@4bps=-44.749 (t=-3.2); contrarian: n=19 take=0.1111 net@4bps=-16.891 (t=-0.99)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15508 trades=27 take=0.2 net=-30.09 (n=18)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15508 trades=47 take=0.3438 net=-12.835 (n=35)
  - WTIOIL-USD [commodity] spread=4.87 slip=2.47 thin=0.0 snaps=15508 trades=28 take=0.0714 net=-42.477 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.21 thin=0.0 snaps=15508 trades=194 take=0.3446 net=-11.18 (n=178)
  - ETH-USD [crypto] spread=0.69 slip=0.42 thin=0.0 snaps=15507 trades=153 take=0.365 net=-10.459 (n=137)
  - HYPE-USD [crypto] spread=4.09 slip=1.87 thin=0.0 snaps=15506 trades=240 take=0.3822 net=-4.827 (n=225)
  - SOL-USD [crypto] spread=4.56 slip=2.3 thin=0.0 snaps=15507 trades=200 take=0.3224 net=-22.166 (n=184)
  - MU-USD [equity] spread=2.16 slip=1.37 thin=0.0 snaps=15301 trades=98 take=0.4231 net=7.945 (n=79)
  - SKHY-USD [equity] spread=6.28 slip=3.05 thin=0.0 snaps=15027 trades=105 take=0.4375 net=7.481 (n=81)
  - SKHYNIX-USD [equity] spread=6.6 slip=3.17 thin=0.0 snaps=14596 trades=114 take=0.3012 net=-30.069 (n=84)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15508 trades=63 take=0.3778 net=1.734 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.51 thin=0.0 snaps=15508 trades=28 take=0.1111 net=-48.234 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15508 trades=12 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.157 bps (t=0.34, n=8717); basis slope on next move 0.03126 (t=1.81, n=20290)
- drift 15m: after a momentum signal the signed forward move is mean -0.771 bps (t=-0.77, n=3970); basis slope on next move -0.06789 (t=-1.51, n=7187)
- drift 60m: after a momentum signal the signed forward move is mean -2.754 bps (t=-0.84, n=1255); basis slope on next move -0.48112 (t=-2.74, n=1819)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.
