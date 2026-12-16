# Paper session (paper only, no orders)

- started: 2026-12-16T09:36:27+00:00
- finished: 2026-12-16T15:06:48.302650+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49764186700

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 985.9528008378671500000000000
- cash: 948.2699252751103100000000000
- open_positions: 3
- closed_positions: 17
- closed_net_pnl: -14.44794133638969000000000000
- halted: False
- halt_reason: None
- peak_drawdown_pct: 1.4298
- perf_closed_trades: 17
- perf_winning_trades: 6
- perf_losing_trades: 11
- perf_win_rate_pct: 35.29
- perf_profit_factor: 0.1335
- perf_net_expectancy_per_closed_trade: -0.849879
- perf_net_closed_pnl_after_fees_and_funding: -14.44794133638969000000000000
- perf_total_fees_paid: 0.4176269340
- perf_funding_paid: 0.00576440238969
- perf_out_of_sample_validated: False
- event_counts: CLOSED=17, ENTRY_BLOCKED=17058, FUNDING_SETTLED=48, NO_SIGNAL=1242, PAPER_POSITION_OPENED=20
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=16054, max_open_positions=521, spread_too_wide=483

### event_paper_portfolio
- equity: 99.93921197
- cash: 99.93921197
- open_positions: 0
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: 0.0
- total_fees: 0.03682
- win_rate_pct: 33.3333
- max_drawdown_pct: 0.14052011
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
- snapshots_inserted_total: 7916
- history_rows: 467360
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
- updated_at: 2026-12-16T15:06:23.314371+00:00
- started_at: 2026-12-16T09:36:28.442999+00:00
- last_cycle_at: 2026-12-16T15:03:21.698477+00:00
- last_success_at: 2026-12-16T15:03:23.150927+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 9
- market_universe_discovered_last_cycle: 298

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
- last_success_at: 2026-12-16T15:06:27.149001+00:00
- seconds_since_success: 21.1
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
- updated_at: 2026-12-16T15:06:27.144544+00:00
- starting_cash: 100.0
- cash: 99.93921197
- equity_peak: 100.05885652
- max_drawdown_usd: 0.14060282
- max_drawdown_pct: 0.14052011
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
- last_heartbeat_at: 2026-12-16T15:06:43.117730+00:00
- last_success_at: 2026-12-16T15:06:43.114037+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7916
- history_rows: 467360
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
- closed_trades: 492
- net_pnl_total: -40.2462
- gross_pnl_total: -27.7599
- entry_fees_total: 6.1352
- funding_total: 0.2263
- mean_net_per_trade: -0.0818
- stdev_net_per_trade: 0.66473
- t_stat_mean_net: -2.73
- mean_net_ci95_approx: [-0.14054, -0.02306]
- ci95_lower_above_zero: False
- win_rate_pct: 32.93
- avg_win: 0.3726
- avg_loss: -0.3049
- payoff_ratio: 1.222
- max_drawdown_of_closed_sequence: 41.2468
- median_hold_minutes: 44.8
- by_side: LONG: n=253 net=-30.8245 win%=32.0; SHORT: n=239 net=-9.4217 win%=33.9
- by_close_reason: stop_loss: n=326 net=-80.8705 win%=0.0; take_profit: n=166 net=40.6243 win%=97.6
- by_symbol: MU-USD: n=162 net=-9.1018 win%=35.8; SKHY-USD: n=139 net=-4.7159 win%=36.7; SKHYNIX-USD: n=106 net=-23.055 win%=24.5; SPCX-USD: n=85 net=-3.3735 win%=31.8
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-15T02:25:10.055244+00:00
- last_capture_at: 2026-12-16T15:06:42.922043+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=11, net_closed_pnl_after_fees_and_funding=-1.984904413949039999999999998, profit_factor=0.1535817562024405518724542124, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=4 net=-0.8932648028875000000000000008 pf=0.0000 dd%=0.0940 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=4 net=-0.34756669806250 pf=0.5089 dd%=0.0478 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.7440729129990399999999999967 pf=0.0000 dd%=0.0895 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2813 (failed 0), every 300.0s, 4 events / 160 books in the last round (8.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-16T15:06:30.250406+00:00
- complement_buy: observations=114868 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- complement_sell: observations=114867 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- set_buy: observations=3307 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2778 gross>0=188 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33596 mean_spread=0.00456 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2815.03
- spread[culture_fees]: books=10519 mean_spread=0.01014 mean_fee/share@mid=0.00054 mean_top5_depth_usd=3117.22
- spread[economics_fees]: books=13049 mean_spread=0.0036 mean_fee/share@mid=0.00058 mean_top5_depth_usd=239120.83
- spread[none]: books=3830 mean_spread=0.00861 mean_fee/share@mid=0.0 mean_top5_depth_usd=17705.36
- spread[politics_elections_fees]: books=34278 mean_spread=0.00182 mean_fee/share@mid=0.00157 mean_top5_depth_usd=8090.59
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=16594 mean_spread=0.10677 mean_fee/share@mid=0.00911 mean_top5_depth_usd=91522.08
- spread[tech_fees]: books=1089 mean_spread=0.00939 mean_fee/share@mid=0.00726 mean_top5_depth_usd=20711.2
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=638, market_unusable=1421780, no_liquidity_on_a_leg=218088, set_augmented_event=16957, set_book_missing_or_unusable=6, set_incomplete_event=1067, token_budget=37148
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=797 outcomes={'stop': 363, 'gap': 290, 'open_at_end': 13, 'take': 131} take_rate=0.2652 (zero-edge 0.3333, z=-3.21) gross_mean_bps=-18.241 slippage_bps=17.96 | net bps/trade fee 4bps: mean -44.2 t=-4.05 n=494; fee 5bps: mean -46.2 t=-4.23 n=494
- overall contrarian: trades=758 outcomes={'stop': 299, 'take': 151, 'gap': 295, 'open_at_end': 13} take_rate=0.3356 (zero-edge 0.3333, z=0.1) gross_mean_bps=-3.392 slippage_bps=9.12 | net bps/trade fee 4bps: mean -20.509 t=-3.21 n=450; fee 5bps: mean -22.509 t=-3.53 n=450
- category commodity: momentum: n=47 take=0.234 net@4bps=-35.657 (t=-2.42); contrarian: n=50 take=0.3 net@4bps=-20.487 (t=-1.32)
- category crypto: momentum: n=210 take=0.2476 net@4bps=-35.483 (t=-4.63); contrarian: n=187 take=0.3583 net@4bps=-15.858 (t=-1.56)
- category equity: momentum: n=223 take=0.296 net@4bps=-53.494 (t=-2.34); contrarian: n=199 take=0.3266 net@4bps=-24.851 (t=-2.51)
- category index: momentum: n=14 take=0.1429 net@4bps=-55.622 (t=-2.47); contrarian: n=14 take=0.2857 net@4bps=-21.001 (t=-0.71)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15510 trades=20 take=0.2 net=-39.317 (n=5)
  - SILVER-USD [commodity] spread=1.86 slip=0.91 thin=0.0 snaps=15509 trades=48 take=0.2258 net=-37.945 (n=31)
  - WTIOIL-USD [commodity] spread=4.51 slip=2.34 thin=0.0 snaps=15510 trades=28 take=0.2727 net=-27.544 (n=11)
  - BTC-USD [crypto] spread=0.21 slip=0.12 thin=0.0 snaps=15509 trades=67 take=0.2619 net=-25.757 (n=42)
  - ETH-USD [crypto] spread=0.69 slip=0.36 thin=0.0 snaps=15509 trades=63 take=0.1842 net=-47.142 (n=38)
  - HYPE-USD [crypto] spread=3.28 slip=1.62 thin=0.0 snaps=15509 trades=111 take=0.3023 net=-28.147 (n=86)
  - SOL-USD [crypto] spread=2.45 slip=1.22 thin=0.0 snaps=15509 trades=70 take=0.1818 net=-49.036 (n=44)
  - MU-USD [equity] spread=2.7 slip=2.23 thin=0.0 snaps=15209 trades=96 take=0.2969 net=-27.834 (n=64)
  - SKHY-USD [equity] spread=6.59 slip=3.27 thin=0.0 snaps=15037 trades=93 take=0.371 net=-24.906 (n=62)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.28 thin=0.0 snaps=14659 trades=96 take=0.2759 net=-120.287 (n=58)
  - SPCX-USD [equity] spread=0.73 slip=2.02 thin=0.0 snaps=15510 trades=62 take=0.2051 net=-41.712 (n=39)
  - NAS100-USD [index] spread=1.14 slip=0.77 thin=0.0 snaps=15510 trades=29 take=0.1667 net=-50.486 (n=12)
  - SP500-USD [index] spread=0.87 slip=0.58 thin=0.0 snaps=15510 trades=14 take=0.0 net=-86.441 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.132 bps (t=0.38, n=6104); basis slope on next move 0.02076 (t=1.3, n=19924)
- drift 15m: after a momentum signal the signed forward move is mean -0.672 bps (t=-0.89, n=3102); basis slope on next move 0.01486 (t=0.33, n=7195)
- drift 60m: after a momentum signal the signed forward move is mean 4.403 bps (t=2.01, n=1099); basis slope on next move -0.41841 (t=-2.29, n=1867)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1156 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-16T15:06:30.247532+00:00
- estimated daily return on the capital tied up (reward only): median 9.618%, best 1214.660%; markets >= 0.5%/day: 118, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=27
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=232 v=4.5c min=20 capital=$19 reward=$232.00 ret=1214.660% cover=4640.0 range=0.0 over 0.0h n=1
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=699.557% cover=42.017 range=0.3105 over 10.66h n=31
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
  - Buccaneers vs. Ravens: O/U 44.5 | pool=2742.86 v=2.5c min=1000 capital=$975 reward=$809.02 ret=118.693% cover=1.528 range=0.597 over 2.72h n=17
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=36 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -14.77 USD + reward +168.88 USD = +154.11 USD (median market 0.1711, median return 0.000767)
  - trading alone, markets pooled per day: mean -14.77 USD/day (t=-1.08, worst day -165.61, 15 days) on 2188 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 146.67 USD/day = 87% of all reward): trading -14.62 + reward +22.21 = +7.59 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -14.92 USD + reward +168.88 USD = +153.96 USD (median market 0.1711, median return 0.000767)
  - trading alone, markets pooled per day: mean -14.92 USD/day (t=-1.1, worst day -165.92, 15 days) on 2188 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 146.67 USD/day = 87% of all reward): trading -14.75 + reward +22.21 = +7.45 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=146.67 trade=-0.145531/-0.166145 worst=-64.401491 events=844 days=14.0 inv_end=117.4082
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=1.09 trade=4.170224/4.170224 worst=-20.526707 events=5673 days=14.0 inv_end=426.466
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.19 trade=4.10694/4.10694 worst=-5.070708 events=5299 days=14.0 inv_end=86.0247
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=15.12 trade=-12.46965/-12.46965 worst=-185.511014 events=1689 days=14.0 inv_end=443.4893
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.634563/1.634563 worst=-0.076114 events=582 days=14.0 inv_end=400.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.19 trade=0.0/0.0 worst=0.0 events=696 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.15 trade=0.0/0.0 worst=0.0 events=2823 days=14.0 inv_end=0.0
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.18 trade=-0.128804/-0.128804 worst=-17.561721 events=2978 days=14.0 inv_end=600.0
  - Will the average Ornn H200 rental price in December 2026 be ab | n=50 reward=4.36 trade=-4.379471/-4.379471 worst=-21.3773 events=2015 days=14.0 inv_end=141.5091
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.25 trade=-0.480921/-0.480921 worst=-4.130883 events=1234 days=14.0 inv_end=200.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 4; verdict: collecting (4/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -46.92 USD/day (t=-0.87), net with reward +34.49 USD/day (t=0.64, worst day -126.31); markets net positive 10/10
- touch: trading pooled -47.81 USD/day (t=-0.89), net with reward +33.61 USD/day (t=0.63, worst day -126.31); markets net positive 10/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.0484/-0.0484 events=181
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=-0.0176/-0.0176 events=56
  - Will Anthropic (ANT) guide 2027 revenue above $110B? | reward=0.29 trade=0.0745/0.0745 events=15
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
