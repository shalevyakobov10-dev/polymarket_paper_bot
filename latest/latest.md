# Paper session (paper only, no orders)

- started: 2026-12-17T22:18:34+00:00
- finished: 2026-12-18T03:48:57.260627+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50169659017

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1001.533914636923810000000000
- cash: 963.8521981576363100000000000
- open_positions: 3
- closed_positions: 10
- closed_net_pnl: 1.310929968136310000000000001
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0591
- perf_closed_trades: 10
- perf_winning_trades: 6
- perf_losing_trades: 4
- perf_win_rate_pct: 60.00
- perf_profit_factor: 2.3810
- perf_net_expectancy_per_closed_trade: 0.131093
- perf_net_closed_pnl_after_fees_and_funding: 1.310929968136310000000000001
- perf_total_fees_paid: 0.2483573655
- perf_funding_paid: 0.00922166636369
- perf_out_of_sample_validated: False
- event_counts: CLOSED=10, ENTRY_BLOCKED=5867, FUNDING_SETTLED=15, NO_SIGNAL=270, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5535, max_open_positions=332

### event_paper_portfolio
- equity: 99.86083354
- cash: 97.93921197
- open_positions: 1
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: -0.07837843
- total_fees: 0.03903
- win_rate_pct: 33.3333
- max_drawdown_pct: 0.21274734
- new_entries_halted: True
- circuit_breaker_tripped: True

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
- snapshots_inserted_total: 7985
- history_rows: 469800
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
- updated_at: 2026-12-18T03:48:30.712904+00:00
- started_at: 2026-12-17T22:20:39.991146+00:00
- last_cycle_at: 2026-12-18T03:47:28.861235+00:00
- last_success_at: 2026-12-18T03:47:30.710965+00:00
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
- last_success_at: 2026-12-18T03:48:34.881397+00:00
- seconds_since_success: 22.4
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
- updated_at: 2026-12-18T03:48:34.878110+00:00
- starting_cash: 100.0
- cash: 97.93921197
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
- last_heartbeat_at: 2026-12-18T03:48:56.957177+00:00
- last_success_at: 2026-12-18T03:48:56.954466+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7985
- history_rows: 469800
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
- closed_trades: 537
- net_pnl_total: -40.9541
- gross_pnl_total: -27.2949
- entry_fees_total: 6.6955
- funding_total: 0.278
- mean_net_per_trade: -0.07626
- stdev_net_per_trade: 0.64283
- t_stat_mean_net: -2.749
- mean_net_ci95_approx: [-0.13064, -0.02189]
- ci95_lower_above_zero: False
- win_rate_pct: 33.52
- avg_win: 0.3706
- avg_loss: -0.3016
- payoff_ratio: 1.229
- max_drawdown_of_closed_sequence: 42.389
- median_hold_minutes: 47.0
- by_side: LONG: n=276 net=-30.5623 win%=33.3; SHORT: n=261 net=-10.3918 win%=33.7
- by_close_reason: stop_loss: n=353 net=-87.9248 win%=0.0; take_profit: n=184 net=46.9707 win%=97.8
- by_symbol: MU-USD: n=177 net=-10.7572 win%=35.0; SKHY-USD: n=153 net=-5.849 win%=35.9; SKHYNIX-USD: n=116 net=-20.8109 win%=29.3; SPCX-USD: n=91 net=-3.537 win%=31.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-16T12:53:15.350580+00:00
- last_capture_at: 2026-12-18T03:48:56.938901+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-0.642056391982199999999999999, profit_factor=0.6438477692390145924388735674, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.48916877140000 pf=0.0000 dd%=0.0576 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=4 net=0.89979714129905 pf=4.4488 dd%=0.0000 blocked=insufficient_closed_trades
- fold 3: closed=2 net=-1.052684761881249999999999999 pf=0.0000 dd%=0.1144 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3211 (failed 0), every 300.0s, 5 events / 160 books in the last round (9.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-18T03:48:38.315218+00:00
- complement_buy: observations=129532 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4015
- complement_sell: observations=129531 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4015
- set_buy: observations=3858 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3232 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=34189 mean_spread=0.00458 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2871.89
- spread[culture_fees]: books=11383 mean_spread=0.00977 mean_fee/share@mid=0.00053 mean_top5_depth_usd=4884.72
- spread[economics_fees]: books=15070 mean_spread=0.00373 mean_fee/share@mid=0.00058 mean_top5_depth_usd=271193.65
- spread[none]: books=4015 mean_spread=0.00832 mean_fee/share@mid=0.0 mean_top5_depth_usd=16965.11
- spread[politics_elections_fees]: books=44288 mean_spread=0.00175 mean_fee/share@mid=0.00153 mean_top5_depth_usd=7278.99
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=17101 mean_spread=0.10456 mean_fee/share@mid=0.00906 mean_top5_depth_usd=89367.88
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=845, market_unusable=1660148, no_liquidity_on_a_leg=251537, set_augmented_event=19964, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=44601
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=739 outcomes={'stop': 312, 'gap': 282, 'take': 134, 'open_at_end': 11} take_rate=0.3004 (zero-edge 0.3333, z=-1.47) gross_mean_bps=-9.008 slippage_bps=18.86 | net bps/trade fee 4bps: mean -35.866 t=-2.97 n=446; fee 5bps: mean -37.866 t=-3.14 n=446
- overall contrarian: trades=736 outcomes={'gap': 284, 'stop': 303, 'open_at_end': 12, 'take': 137} take_rate=0.3114 (zero-edge 0.3333, z=-0.98) gross_mean_bps=-9.623 slippage_bps=21.93 | net bps/trade fee 4bps: mean -39.553 t=-2.98 n=440; fee 5bps: mean -41.553 t=-3.13 n=440
- category commodity: momentum: n=37 take=0.1351 net@4bps=-57.224 (t=-4.25); contrarian: n=32 take=0.2812 net@4bps=-22.352 (t=-1.18)
- category crypto: momentum: n=198 take=0.3081 net@4bps=-20.854 (t=-2.49); contrarian: n=213 take=0.3286 net@4bps=-24.796 (t=-2.66)
- category equity: momentum: n=201 take=0.3333 net@4bps=-45.101 (t=-1.78); contrarian: n=185 take=0.3027 net@4bps=-59.396 (t=-2.02)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=10 take=0.2 net@4bps=-41.839 (t=-1.34)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15521 trades=21 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.83 slip=0.91 thin=0.0 snaps=15520 trades=40 take=0.1739 net=-50.394 (n=23)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15521 trades=25 take=0.1429 net=-59.593 (n=7)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=15521 trades=65 take=0.2821 net=-20.519 (n=39)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15521 trades=67 take=0.3571 net=-5.163 (n=42)
  - HYPE-USD [crypto] spread=3.33 slip=1.51 thin=0.0 snaps=15521 trades=104 take=0.3291 net=-22.498 (n=79)
  - SOL-USD [crypto] spread=2.34 slip=1.1 thin=0.0 snaps=15521 trades=64 take=0.2368 net=-35.123 (n=38)
  - MU-USD [equity] spread=4.16 slip=2.37 thin=0.0 snaps=15245 trades=88 take=0.2982 net=-23.068 (n=57)
  - SKHY-USD [equity] spread=6.61 slip=3.24 thin=0.0 snaps=15069 trades=87 take=0.386 net=-20.66 (n=57)
  - SKHYNIX-USD [equity] spread=6.85 slip=3.2 thin=0.0 snaps=14477 trades=94 take=0.377 net=-89.393 (n=61)
  - SPCX-USD [equity] spread=3.46 slip=2.04 thin=0.0 snaps=15521 trades=49 take=0.1923 net=-43.07 (n=26)
  - NAS100-USD [index] spread=1.15 slip=0.85 thin=0.0 snaps=15521 trades=24 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.13 slip=0.85 thin=0.0 snaps=15521 trades=11 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.48 bps (t=1.38, n=5656); basis slope on next move 0.03953 (t=2.61, n=19848)
- drift 15m: after a momentum signal the signed forward move is mean -0.135 bps (t=-0.18, n=2900); basis slope on next move 0.09019 (t=2.1, n=7125)
- drift 60m: after a momentum signal the signed forward move is mean 3.053 bps (t=1.39, n=1062); basis slope on next move 0.06033 (t=0.35, n=1851)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1359 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-18T03:48:38.340305+00:00
- estimated daily return on the capital tied up (reward only): median 15.408%, best 1227.749%; markets >= 0.5%/day: 120, >= 2%/day: 96
- skipped: book_unavailable=1, one_sided_or_crossed_book=31
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will "Collect & Praise: Season 1" be the top global Netflix show this  | pool=200 v=6.5c min=20 capital=$19 reward=$75.09 ret=401.557% cover=1501.822 range=0.0 over 0.0h n=1
  - Will the next governing coalition of New Zealand include National + AC | pool=200 v=6.5c min=20 capital=$19 reward=$4.28 ret=358.296% cover=5.347 range=0.055 over 34.54h n=8
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=35 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/12 markets; per day: trading -64.06 USD + reward +2708.98 USD = +2644.92 USD (median market 1.6734, median return 0.008761)
  - trading alone, markets pooled per day: mean -64.06 USD/day (t=-1.09, worst day -855.55, 15 days) on 3735 USD tied up
  - without the biggest reward estimate (49ers vs. Chargers: O/U 50.5: 1948.79 USD/day = 72% of all reward): trading -77.22 + reward +760.19 = +682.98 USD/day over 11 markets
- touch: net positive in 9/12 markets; per day: trading -64.18 USD + reward +2708.98 USD = +2644.80 USD (median market 1.6734, median return 0.008761)
  - trading alone, markets pooled per day: mean -64.18 USD/day (t=-1.09, worst day -855.50, 15 days) on 3735 USD tied up
  - without the biggest reward estimate (49ers vs. Chargers: O/U 50.5: 1948.79 USD/day = 72% of all reward): trading -77.33 + reward +760.19 = +682.86 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - 49ers vs. Chargers: O/U 50.5 | n=1000 reward=1948.79 trade=13.158504/13.158504 worst=-31.203195 events=471 days=14.0 inv_end=488.5778
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=467.00 trade=-3.844125/-3.844125 worst=-118.882531 events=2018 days=14.0 inv_end=389.8265
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=222.41 trade=-3.212751/-3.209608 worst=-61.096172 events=1773 days=14.0 inv_end=232.2827
  - Will Loki die in Avengers: Doomsday? | n=75 reward=16.72 trade=3.032198/3.032198 worst=-6.792055 events=1213 days=14.0 inv_end=152.9854
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.17 trade=4.982899/4.982899 worst=-21.024099 events=5903 days=14.0 inv_end=222.826
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.11 trade=1.633598/1.633598 worst=-0.076114 events=567 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.06 trade=1.535552/1.535552 worst=-8.067101 events=4771 days=14.0 inv_end=18.6742
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.22 trade=0.0/0.0 worst=0.0 events=593 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=200 reward=0.08 trade=0.0/0.0 worst=0.0 events=2752 days=14.0 inv_end=0.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.07 trade=-2.088691/-2.211357 worst=-48.896806 events=6113 days=14.0 inv_end=537.4182
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 6; verdict: collecting (6/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -37.15 USD/day (t=-1.06), net with reward +44.27 USD/day (t=1.27, worst day -126.31); markets net positive 9/10
- touch: trading pooled -40.08 USD/day (t=-1.15), net with reward +41.34 USD/day (t=1.19, worst day -126.31); markets net positive 8/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-17.0165/-17.0165 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-17.0165/-17.0165 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-8.4102/-9.4584 events=374
  - Will the average Ornn B300 rental price in January 2027 be abo | reward=0.91 trade=-0.1707/-2.0207 events=90
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=0.0176/0.0176 events=584
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
