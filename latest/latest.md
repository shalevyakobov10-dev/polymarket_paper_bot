# Paper session (paper only, no orders)

- started: 2026-12-11T20:49:32+00:00
- finished: 2026-12-12T02:19:57.315339+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48872476334

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.4621042432721700000000000
- cash: 952.8321939014659200000000000
- open_positions: 3
- closed_positions: 169
- closed_net_pnl: -9.859080144034080000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9547
- perf_closed_trades: 169
- perf_winning_trades: 52
- perf_losing_trades: 117
- perf_win_rate_pct: 30.77
- perf_profit_factor: 0.6638
- perf_net_expectancy_per_closed_trade: -0.058338
- perf_net_closed_pnl_after_fees_and_funding: -9.859080144034080000000000006
- perf_total_fees_paid: 4.2164812720
- perf_funding_paid: 0.04182487203408
- perf_out_of_sample_validated: False
- event_counts: CLOSED=169, ENTRY_BLOCKED=73484, FUNDING_SETTLED=211, NO_SIGNAL=5354, PAPER_POSITION_OPENED=172
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=71097, max_open_positions=2368, spread_too_wide=19

### event_paper_portfolio
- equity: 100.05885652
- cash: 100.05885652
- open_positions: 0
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: 0.0
- total_fees: 0.00909
- win_rate_pct: 50.0
- max_drawdown_pct: 0.08476915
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
- snapshots_inserted_total: 7812
- history_rows: 327937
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
- updated_at: 2026-12-12T02:19:43.358024+00:00
- started_at: 2026-12-11T20:49:34.503254+00:00
- last_cycle_at: 2026-12-12T02:15:42.312011+00:00
- last_success_at: 2026-12-12T02:15:43.348024+00:00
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
- status: healthy
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-12T02:19:53.816632+00:00
- seconds_since_success: 3.5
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
- updated_at: 2026-12-12T02:19:53.810913+00:00
- starting_cash: 100.0
- cash: 100.05885652
- equity_peak: 100.05885652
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
- last_heartbeat_at: 2026-12-12T02:19:49.999508+00:00
- last_success_at: 2026-12-12T02:19:49.996978+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7812
- history_rows: 327937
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
- closed_trades: 398
- net_pnl_total: -22.4229
- gross_pnl_total: -12.3003
- entry_fees_total: 4.9628
- funding_total: 0.1999
- mean_net_per_trade: -0.05634
- stdev_net_per_trade: 0.38893
- t_stat_mean_net: -2.89
- mean_net_ci95_approx: [-0.09455, -0.01813]
- ci95_lower_above_zero: False
- win_rate_pct: 32.91
- avg_win: 0.3744
- avg_loss: -0.2677
- payoff_ratio: 1.399
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.0
- by_side: LONG: n=199 net=-14.2389 win%=32.2; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=266 net=-66.4204 win%=0.0; take_profit: n=132 net=43.9975 win%=99.2
- by_symbol: MU-USD: n=131 net=-9.4388 win%=34.4; SKHY-USD: n=111 net=-3.3665 win%=35.1; SKHYNIX-USD: n=86 net=-8.5057 win%=25.6; SPCX-USD: n=70 net=-1.1119 win%=35.7
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-10T14:07:25.530176+00:00
- last_capture_at: 2026-12-12T02:19:49.886100+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=9, net_closed_pnl_after_fees_and_funding=1.51034830379741, profit_factor=3.169222895710903868054434200, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=0.51535868525000 pf=3.2783 dd%=0.0569 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=1.09238240733750 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 3: closed=3 net=-0.09739278879009 pf=0.7928 dd%=0.0418 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1540 (failed 0), every 300.0s, 6 events / 160 books in the last round (6.7s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-12T02:19:36.178320+00:00
- complement_buy: observations=63747 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1519
- complement_sell: observations=63747 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1519
- set_buy: observations=2090 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1580 gross>0=19 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=13356 mean_spread=0.0051 mean_fee/share@mid=0.00048 mean_top5_depth_usd=2641.45
- spread[culture_fees]: books=9569 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1700.79
- spread[economics_fees]: books=7276 mean_spread=0.00276 mean_fee/share@mid=0.00046 mean_top5_depth_usd=134751.68
- spread[none]: books=1519 mean_spread=0.0056 mean_fee/share@mid=0.0 mean_top5_depth_usd=29107.04
- spread[politics_elections_fees]: books=22298 mean_spread=0.00197 mean_fee/share@mid=0.00152 mean_top5_depth_usd=8206.25
- spread[politics_fees]: books=1169 mean_spread=0.00353 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1228.22
- spread[sports_fees_v3]: books=7260 mean_spread=0.09255 mean_fee/share@mid=0.00997 mean_top5_depth_usd=144787.7
- spread[tech_fees]: books=758 mean_spread=0.00999 mean_fee/share@mid=0.0091 mean_top5_depth_usd=9948.11
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=233, market_unusable=856455, no_liquidity_on_a_leg=118138, set_augmented_event=8236, set_book_missing_or_unusable=6, set_incomplete_event=978, token_budget=19886
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1043 outcomes={'gap': 331, 'stop': 488, 'open_at_end': 11, 'take': 213} take_rate=0.3039 (zero-edge 0.3333, z=-1.66) gross_mean_bps=-10.658 slippage_bps=5.33 | net bps/trade fee 4bps: mean -23.986 t=-5.48 n=701; fee 5bps: mean -25.986 t=-5.94 n=701
- overall contrarian: trades=1054 outcomes={'gap': 334, 'stop': 507, 'take': 202, 'open_at_end': 11} take_rate=0.2849 (zero-edge 0.3333, z=-2.74) gross_mean_bps=-14.773 slippage_bps=4.46 | net bps/trade fee 4bps: mean -27.235 t=-6.38 n=709; fee 5bps: mean -29.235 t=-6.85 n=709
- category commodity: momentum: n=71 take=0.2535 net@4bps=-33.593 (t=-2.59); contrarian: n=75 take=0.2933 net@4bps=-24.256 (t=-1.87)
- category crypto: momentum: n=327 take=0.2783 net@4bps=-29.529 (t=-4.73); contrarian: n=313 take=0.3355 net@4bps=-14.173 (t=-2.11)
- category equity: momentum: n=287 take=0.3484 net@4bps=-14.718 (t=-2.06); contrarian: n=301 take=0.2392 net@4bps=-39.755 (t=-6.36)
- category index: momentum: n=16 take=0.25 net@4bps=-34.332 (t=-1.28); contrarian: n=20 take=0.15 net@4bps=-54.416 (t=-2.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15535 trades=32 take=0.0833 net=-69.79 (n=12)
  - SILVER-USD [commodity] spread=2.1 slip=0.94 thin=0.0 snaps=15535 trades=62 take=0.35 net=-13.797 (n=40)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15535 trades=38 take=0.1579 net=-52.407 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.13 thin=0.0 snaps=15535 trades=111 take=0.2558 net=-30.404 (n=86)
  - ETH-USD [crypto] spread=0.69 slip=0.4 thin=0.0 snaps=15534 trades=87 take=0.2459 net=-37.655 (n=61)
  - HYPE-USD [crypto] spread=3.49 slip=1.6 thin=0.0 snaps=15534 trades=126 take=0.3267 net=-17.58 (n=101)
  - SOL-USD [crypto] spread=3.72 slip=1.84 thin=0.0 snaps=15534 trades=105 take=0.2658 net=-37.579 (n=79)
  - MU-USD [equity] spread=2.17 slip=1.42 thin=0.0 snaps=15088 trades=114 take=0.3625 net=-11.232 (n=80)
  - SKHY-USD [equity] spread=6.19 slip=3.09 thin=0.0 snaps=15044 trades=120 take=0.3375 net=-16.975 (n=80)
  - SKHYNIX-USD [equity] spread=6.68 slip=3.3 thin=0.0 snaps=14521 trades=115 take=0.3429 net=-21.366 (n=70)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15535 trades=81 take=0.3509 net=-8.279 (n=57)
  - NAS100-USD [index] spread=0.39 slip=0.45 thin=0.0 snaps=15535 trades=38 take=0.2667 net=-30.406 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15535 trades=14 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.331 bps (t=0.98, n=8280); basis slope on next move 0.0083 (t=0.55, n=20110)
- drift 15m: after a momentum signal the signed forward move is mean -0.491 bps (t=-0.63, n=4073); basis slope on next move -0.072 (t=-1.66, n=7213)
- drift 60m: after a momentum signal the signed forward move is mean -0.713 bps (t=-0.29, n=1329); basis slope on next move -0.16609 (t=-1.11, n=1836)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=510 (failed 0), markets scored=101, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-12T02:19:36.194676+00:00
- estimated daily return on the capital tied up (reward only): median 1.375%, best 1887.244%; markets >= 0.5%/day: 72, >= 2%/day: 45
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 8:29 P | pool=500 v=6.5c min=20 capital=$19 reward=$3.75 ret=1326.238% cover=75.048 range=0.4945 over 10.8h n=66
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$5.85 ret=1170.525% cover=117.042 range=0.665 over 21.31h n=129
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=300 v=4.5c min=50 capital=$48 reward=$7.31 ret=749.866% cover=0.336 range=0.31 over 17.81h n=31
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=26 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/12 markets; per day: trading +3.48 USD + reward +8.54 USD = +12.02 USD (median market 0.6403, median return 0.00418)
  - trading alone, markets pooled per day: mean +3.48 USD/day (t=0.75, worst day -39.34, 15 days) on 1599 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 3.87 USD/day = 45% of all reward): trading +4.12 + reward +4.67 = +8.79 USD/day over 11 markets
- touch: net positive in 9/12 markets; per day: trading +2.66 USD + reward +8.54 USD = +11.20 USD (median market 0.2511, median return 0.002134)
  - trading alone, markets pooled per day: mean +2.66 USD/day (t=0.55, worst day -39.34, 15 days) on 1599 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 3.87 USD/day = 45% of all reward): trading +3.30 + reward +4.67 = +7.96 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=0.95 trade=2.544124/2.544124 worst=-14.320837 events=4308 days=14.0 inv_end=400.0
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=3.87 trade=-0.635444/-0.635444 worst=-9.605387 events=105 days=14.0 inv_end=37.3347
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.43 trade=2.607117/2.607117 worst=-16.013235 events=4078 days=14.0 inv_end=338.6804
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.552313/1.552313 worst=-0.038851 events=577 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.44 trade=0.663922/-0.159078 worst=-47.204941 events=4362 days=14.0 inv_end=572.8566
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.48 trade=0.58005/0.58005 worst=0.0 events=64 days=14.0 inv_end=202.0769
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.22 trade=0.0/0.0 worst=0.0 events=770 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.57 trade=-0.477978/-0.477978 worst=-4.619718 events=63 days=14.0 inv_end=355.97
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=65 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.03 trade=-0.040262/-0.040262 worst=-1.458824 events=165 days=14.0 inv_end=20.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
