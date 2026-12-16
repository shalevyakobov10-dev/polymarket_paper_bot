# Paper session (paper only, no orders)

- started: 2026-12-16T15:24:08+00:00
- finished: 2026-12-16T20:54:27.864480+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49830703963

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 986.8462678212608600000000000
- cash: 949.2265102203046100000000000
- open_positions: 3
- closed_positions: 25
- closed_net_pnl: -13.34964382019539000000000000
- halted: False
- halt_reason: None
- peak_drawdown_pct: 1.3405
- perf_closed_trades: 25
- perf_winning_trades: 11
- perf_losing_trades: 14
- perf_win_rate_pct: 44.00
- perf_profit_factor: 0.2319
- perf_net_expectancy_per_closed_trade: -0.533986
- perf_net_closed_pnl_after_fees_and_funding: -13.34964382019539000000000000
- perf_total_fees_paid: 0.6173637455
- perf_funding_paid: 0.03222107469539
- perf_out_of_sample_validated: False
- event_counts: CLOSED=25, ENTRY_BLOCKED=22809, FUNDING_SETTLED=63, NO_SIGNAL=1583, PAPER_POSITION_OPENED=28
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=21544, max_open_positions=782, spread_too_wide=483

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7926
- history_rows: 470088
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
- updated_at: 2026-12-16T20:54:12.998617+00:00
- started_at: 2026-12-16T15:24:11.581094+00:00
- last_cycle_at: 2026-12-16T20:51:39.415055+00:00
- last_success_at: 2026-12-16T20:51:42.989420+00:00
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
- last_success_at: 2026-12-16T20:53:32.505109+00:00
- seconds_since_success: 55.4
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
- updated_at: 2026-12-16T20:53:32.502072+00:00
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
- last_heartbeat_at: 2026-12-16T20:53:56.894648+00:00
- last_success_at: 2026-12-16T20:53:56.891768+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7926
- history_rows: 470088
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
- closed_trades: 500
- net_pnl_total: -39.1479
- gross_pnl_total: -26.4354
- entry_fees_total: 6.2347
- funding_total: 0.2527
- mean_net_per_trade: -0.0783
- stdev_net_per_trade: 0.66096
- t_stat_mean_net: -2.649
- mean_net_ci95_approx: [-0.13623, -0.02036]
- ci95_lower_above_zero: False
- win_rate_pct: 33.4
- avg_win: 0.3722
- avg_loss: -0.3042
- payoff_ratio: 1.223
- max_drawdown_of_closed_sequence: 41.2468
- median_hold_minutes: 45.2
- by_side: LONG: n=258 net=-29.6087 win%=32.9; SHORT: n=242 net=-9.5391 win%=33.9
- by_close_reason: stop_loss: n=329 net=-81.5776 win%=0.0; take_profit: n=171 net=42.4297 win%=97.7
- by_symbol: MU-USD: n=165 net=-9.2172 win%=35.8; SKHY-USD: n=140 net=-4.3625 win%=37.1; SKHYNIX-USD: n=108 net=-22.3336 win%=25.9; SPCX-USD: n=87 net=-3.2345 win%=32.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-15T08:09:19.228562+00:00
- last_capture_at: 2026-12-16T20:54:29.501983+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=13, closed_trades=13, net_closed_pnl_after_fees_and_funding=-0.566582125018749999999999998, profit_factor=0.7327351014039219407585263587, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=5 net=-0.0026705015062499999999999975 pf=0.9964 dd%=0.0297 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=5 net=-1.13812451464375 pf=0.0000 dd%=0.1168 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=0.57421289113125 pf=3.4593 dd%=0.0132 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2880 (failed 0), every 300.0s, 5 events / 159 books in the last round (10.3s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-16T20:54:13.029353+00:00
- complement_buy: observations=116248 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3836
- complement_sell: observations=116247 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3836
- set_buy: observations=3374 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2845 gross>0=212 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33596 mean_spread=0.00456 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2815.03
- spread[culture_fees]: books=10633 mean_spread=0.01007 mean_fee/share@mid=0.00054 mean_top5_depth_usd=3303.79
- spread[economics_fees]: books=13339 mean_spread=0.00362 mean_fee/share@mid=0.00058 mean_top5_depth_usd=239759.47
- spread[none]: books=3836 mean_spread=0.0086 mean_fee/share@mid=0.0 mean_top5_depth_usd=17678.28
- spread[politics_elections_fees]: books=35149 mean_spread=0.00183 mean_fee/share@mid=0.0016 mean_top5_depth_usd=8187.48
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=16632 mean_spread=0.10656 mean_fee/share@mid=0.0091 mean_top5_depth_usd=91437.41
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=638, market_unusable=1437970, no_liquidity_on_a_leg=225970, set_augmented_event=17340, set_book_missing_or_unusable=6, set_incomplete_event=1099, token_budget=38153
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=794 outcomes={'gap': 294, 'stop': 360, 'open_at_end': 12, 'take': 128} take_rate=0.2623 (zero-edge 0.3333, z=-3.33) gross_mean_bps=-18.625 slippage_bps=18.01 | net bps/trade fee 4bps: mean -44.632 t=-4.05 n=488; fee 5bps: mean -46.632 t=-4.23 n=488
- overall contrarian: trades=745 outcomes={'gap': 296, 'stop': 294, 'open_at_end': 13, 'take': 142} take_rate=0.3257 (zero-edge 0.3333, z=-0.34) gross_mean_bps=-5.928 slippage_bps=9.19 | net bps/trade fee 4bps: mean -23.114 t=-3.58 n=436; fee 5bps: mean -25.114 t=-3.89 n=436
- category commodity: momentum: n=44 take=0.1818 net@4bps=-48.246 (t=-3.48); contrarian: n=47 take=0.3191 net@4bps=-14.024 (t=-0.87)
- category crypto: momentum: n=208 take=0.2548 net@4bps=-33.343 (t=-4.31); contrarian: n=188 take=0.3457 net@4bps=-18.649 (t=-1.85)
- category equity: momentum: n=224 take=0.2946 net@4bps=-52.977 (t=-2.33); contrarian: n=192 take=0.3125 net@4bps=-29.039 (t=-2.91)
- category index: momentum: n=12 take=0.0833 net@4bps=-71.3 (t=-3.69); contrarian: n=9 take=0.2222 net@4bps=-37.468 (t=-1.08)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15509 trades=20 take=0.0 net=-84.879 (n=5)
  - SILVER-USD [commodity] spread=1.85 slip=0.91 thin=0.0 snaps=15508 trades=48 take=0.1667 net=-52.441 (n=30)
  - WTIOIL-USD [commodity] spread=4.51 slip=2.33 thin=0.0 snaps=15509 trades=27 take=0.3333 net=-13.911 (n=9)
  - BTC-USD [crypto] spread=0.21 slip=0.13 thin=0.0 snaps=15508 trades=70 take=0.2667 net=-23.364 (n=45)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15508 trades=60 take=0.2286 net=-36.82 (n=35)
  - HYPE-USD [crypto] spread=3.28 slip=1.58 thin=0.0 snaps=15509 trades=107 take=0.2927 net=-30.829 (n=82)
  - SOL-USD [crypto] spread=2.43 slip=1.2 thin=0.0 snaps=15508 trades=72 take=0.1957 net=-44.939 (n=46)
  - MU-USD [equity] spread=2.66 slip=2.34 thin=0.0 snaps=15214 trades=100 take=0.2647 net=-34.675 (n=68)
  - SKHY-USD [equity] spread=6.58 slip=3.24 thin=0.0 snaps=15040 trades=90 take=0.3898 net=-19.552 (n=59)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.27 thin=0.0 snaps=14660 trades=95 take=0.2982 net=-117.017 (n=57)
  - SPCX-USD [equity] spread=0.73 slip=1.45 thin=0.0 snaps=15509 trades=63 take=0.2 net=-42.133 (n=40)
  - NAS100-USD [index] spread=1.14 slip=0.77 thin=0.0 snaps=15509 trades=28 take=0.1 net=-67.739 (n=10)
  - SP500-USD [index] spread=0.98 slip=0.7 thin=0.0 snaps=15509 trades=14 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.214 bps (t=0.64, n=5995); basis slope on next move 0.0312 (t=1.96, n=19924)
- drift 15m: after a momentum signal the signed forward move is mean -0.565 bps (t=-0.78, n=3056); basis slope on next move 0.0497 (t=1.1, n=7169)
- drift 60m: after a momentum signal the signed forward move is mean 3.015 bps (t=1.4, n=1097); basis slope on next move 0.08892 (t=0.47, n=1865)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1190 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-16T20:54:13.025581+00:00
- estimated daily return on the capital tied up (reward only): median 10.609%, best 1214.660%; markets >= 0.5%/day: 120, >= 2%/day: 95
- skipped: book_unavailable=1, one_sided_or_crossed_book=27
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=232 v=4.5c min=20 capital=$19 reward=$232.00 ret=1214.660% cover=4640.0 range=0.0 over 0.0h n=1
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=699.557% cover=42.017 range=0.3105 over 10.66h n=31
  - Will the US national average gas price be between $3.3600 and $3.3699  | pool=200 v=4.5c min=20 capital=$19 reward=$70.01 ret=439.519% cover=1400.173 range=0.02 over 3.17h n=20
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Anthropic (ANT) 2027 revenue be above $220B? | pool=400 v=4.5c min=50 capital=$48 reward=$18.11 ret=171.611% cover=144.872 range=0.04 over 2.83h n=18
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 10), quote at 0.5 x max spread
- trade fetch: requests=35 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/10 markets; per day: trading -8.62 USD + reward +107.23 USD = +98.61 USD (median market 3.0294, median return 0.015745)
  - trading alone, markets pooled per day: mean -8.62 USD/day (t=-0.39, worst day -301.63, 15 days) on 1898 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 70.65 USD/day = 66% of all reward): trading +2.13 + reward +36.58 = +38.71 USD/day over 9 markets
- touch: net positive in 9/10 markets; per day: trading -8.86 USD + reward +107.23 USD = +98.37 USD (median market 3.0294, median return 0.015745)
  - trading alone, markets pooled per day: mean -8.86 USD/day (t=-0.4, worst day -301.63, 15 days) on 1898 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 70.65 USD/day = 66% of all reward): trading +1.88 + reward +36.58 = +38.47 USD/day over 9 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=70.65 trade=-10.748588/-10.748588 worst=-148.444417 events=1900 days=14.0 inv_end=142.6851
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=100 reward=21.46 trade=-0.812264/-0.812264 worst=-54.55026 events=1231 days=14.0 inv_end=257.6523
  - Will Anthropic (ANT) 2027 revenue be above $220B? | n=50 reward=18.11 trade=0.047966/0.047966 worst=0.0 events=5 days=14.0 inv_end=50.0
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at lea | n=100 reward=13.37 trade=-5.710629/-5.710629 worst=-99.452121 events=2481 days=14.0 inv_end=66.3428
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.52 trade=4.075643/4.075643 worst=-5.070708 events=5290 days=14.0 inv_end=86.0247
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.32 trade=3.970777/3.970777 worst=-24.314044 events=5675 days=14.0 inv_end=398.7496
  - Will Anthropic (ANT) Q1 revenue be above $33B? | n=50 reward=4.09 trade=-0.200596/-0.200596 worst=-3.008947 events=20 days=14.0 inv_end=100.0
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.13 trade=1.638391/1.638391 worst=-0.076114 events=583 days=14.0 inv_end=400.0
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.12 trade=0.154862/0.154862 worst=-17.561721 events=2928 days=14.0 inv_end=600.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.21 trade=0.0/0.0 worst=0.0 events=693 days=14.0 inv_end=0.0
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
