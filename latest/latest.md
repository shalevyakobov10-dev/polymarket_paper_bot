# Paper session (paper only, no orders)

- started: 2026-12-11T15:11:19+00:00
- finished: 2026-12-11T20:41:40.280133+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48809771505

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.3269953382286700000000000
- cash: 952.7656857660164200000000000
- open_positions: 3
- closed_positions: 166
- closed_net_pnl: -9.738385763983580000000000010
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9682
- perf_closed_trades: 166
- perf_winning_trades: 51
- perf_losing_trades: 115
- perf_win_rate_pct: 30.72
- perf_profit_factor: 0.6627
- perf_net_expectancy_per_closed_trade: -0.058665
- perf_net_closed_pnl_after_fees_and_funding: -9.738385763983580000000000010
- perf_total_fees_paid: 4.1411767295
- perf_funding_paid: 0.02859003448358
- perf_out_of_sample_validated: False
- event_counts: CLOSED=166, ENTRY_BLOCKED=67939, FUNDING_SETTLED=194, NO_SIGNAL=4822, PAPER_POSITION_OPENED=169
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=65625, max_open_positions=2295, spread_too_wide=19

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
- markets_loaded_last_cycle: 10
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8035
- history_rows: 320125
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
- updated_at: 2026-12-11T20:41:29.851201+00:00
- started_at: 2026-12-11T15:11:21.527793+00:00
- last_cycle_at: 2026-12-11T20:38:27.493436+00:00
- last_success_at: 2026-12-11T20:38:29.844470+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 10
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
- last_success_at: 2026-12-11T20:41:09.159136+00:00
- seconds_since_success: 31.1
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
- updated_at: 2026-12-11T20:41:09.156455+00:00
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
- last_heartbeat_at: 2026-12-11T20:41:38.375458+00:00
- last_success_at: 2026-12-11T20:41:38.373475+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8035
- history_rows: 320125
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
- closed_trades: 395
- net_pnl_total: -22.3022
- gross_pnl_total: -12.2682
- entry_fees_total: 4.9253
- funding_total: 0.1867
- mean_net_per_trade: -0.05646
- stdev_net_per_trade: 0.38973
- t_stat_mean_net: -2.879
- mean_net_ci95_approx: [-0.0949, -0.01803]
- ci95_lower_above_zero: False
- win_rate_pct: 32.91
- avg_win: 0.3748
- avg_loss: -0.268
- payoff_ratio: 1.398
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 43.9
- by_side: LONG: n=198 net=-14.5714 win%=31.8; SHORT: n=197 net=-7.7309 win%=34.0
- by_close_reason: stop_loss: n=264 net=-65.9672 win%=0.0; take_profit: n=131 net=43.665 win%=99.2
- by_symbol: MU-USD: n=130 net=-9.2192 win%=34.6; SKHY-USD: n=111 net=-3.3665 win%=35.1; SKHYNIX-USD: n=85 net=-8.8382 win%=24.7; SPCX-USD: n=69 net=-0.8783 win%=36.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-10T08:37:10.326870+00:00
- last_capture_at: 2026-12-11T20:41:38.306635+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=9, net_closed_pnl_after_fees_and_funding=-1.297673757502550000000000004, profit_factor=0.3578482395787882779395677130, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.7572415990062500000000000048 pf=0.0000 dd%=0.1146 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.69305403117130 pf=0.0000 dd%=0.0890 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=0.1526218726750000000000000005 pf=1.2675 dd%=0.0275 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1473 (failed 0), every 300.0s, 8 events / 160 books in the last round (8.7s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-11T20:41:23.420139+00:00
- complement_buy: observations=60092 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1394
- complement_sell: observations=60092 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1394
- set_buy: observations=2023 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1513 gross>0=16 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=11326 mean_spread=0.00513 mean_fee/share@mid=0.00049 mean_top5_depth_usd=2548.66
- spread[culture_fees]: books=9569 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1700.79
- spread[economics_fees]: books=6941 mean_spread=0.00266 mean_fee/share@mid=0.00044 mean_top5_depth_usd=132497.96
- spread[none]: books=1394 mean_spread=0.00492 mean_fee/share@mid=0.0 mean_top5_depth_usd=30528.29
- spread[politics_elections_fees]: books=22298 mean_spread=0.00197 mean_fee/share@mid=0.00152 mean_top5_depth_usd=8206.25
- spread[politics_fees]: books=1161 mean_spread=0.00347 mean_fee/share@mid=0.00034 mean_top5_depth_usd=1228.08
- spread[sports_fees_v3]: books=6103 mean_spread=0.08732 mean_fee/share@mid=0.00997 mean_top5_depth_usd=121180.91
- spread[tech_fees]: books=758 mean_spread=0.00999 mean_fee/share@mid=0.0091 mean_top5_depth_usd=9948.11
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=231, market_unusable=828247, no_liquidity_on_a_leg=114732, set_augmented_event=7689, set_book_missing_or_unusable=6, set_incomplete_event=978, token_budget=18771
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1052 outcomes={'gap': 328, 'stop': 494, 'open_at_end': 12, 'take': 218} take_rate=0.3062 (zero-edge 0.3333, z=-1.54) gross_mean_bps=-9.978 slippage_bps=5.33 | net bps/trade fee 4bps: mean -23.309 t=-5.36 n=712; fee 5bps: mean -25.309 t=-5.82 n=712
- overall contrarian: trades=1073 outcomes={'gap': 330, 'stop': 526, 'take': 204, 'open_at_end': 13} take_rate=0.2795 (zero-edge 0.3333, z=-3.09) gross_mean_bps=-16.058 slippage_bps=4.3 | net bps/trade fee 4bps: mean -28.358 t=-6.79 n=730; fee 5bps: mean -30.358 t=-7.26 n=730
- category commodity: momentum: n=71 take=0.2535 net@4bps=-33.593 (t=-2.59); contrarian: n=75 take=0.2933 net@4bps=-24.256 (t=-1.87)
- category crypto: momentum: n=342 take=0.2836 net@4bps=-27.844 (t=-4.54); contrarian: n=337 take=0.3205 net@4bps=-17.606 (t=-2.75)
- category equity: momentum: n=283 take=0.3498 net@4bps=-14.626 (t=-2.03); contrarian: n=298 take=0.2383 net@4bps=-39.801 (t=-6.34)
- category index: momentum: n=16 take=0.25 net@4bps=-34.332 (t=-1.28); contrarian: n=20 take=0.15 net@4bps=-54.416 (t=-2.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15538 trades=32 take=0.0833 net=-69.79 (n=12)
  - SILVER-USD [commodity] spread=2.16 slip=0.92 thin=0.0 snaps=15538 trades=61 take=0.35 net=-13.797 (n=40)
  - WTIOIL-USD [commodity] spread=4.66 slip=2.37 thin=0.0 snaps=15538 trades=38 take=0.1579 net=-52.407 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.19 thin=0.0 snaps=15538 trades=114 take=0.2472 net=-32.113 (n=89)
  - ETH-USD [crypto] spread=0.69 slip=0.42 thin=0.0 snaps=15537 trades=92 take=0.2576 net=-33.406 (n=66)
  - HYPE-USD [crypto] spread=3.53 slip=1.56 thin=0.0 snaps=15536 trades=127 take=0.3529 net=-11.6 (n=102)
  - SOL-USD [crypto] spread=3.84 slip=1.83 thin=0.0 snaps=15537 trades=111 take=0.2588 net=-38.548 (n=85)
  - MU-USD [equity] spread=2.16 slip=1.48 thin=0.0 snaps=15091 trades=113 take=0.3671 net=-10.234 (n=79)
  - SKHY-USD [equity] spread=6.19 slip=3.07 thin=0.0 snaps=15047 trades=120 take=0.3375 net=-16.975 (n=80)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.27 thin=0.0 snaps=14487 trades=116 take=0.338 net=-22.467 (n=71)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15537 trades=78 take=0.3585 net=-7.122 (n=53)
  - NAS100-USD [index] spread=0.39 slip=0.45 thin=0.0 snaps=15538 trades=37 take=0.2667 net=-30.406 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15538 trades=13 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.362 bps (t=1.06, n=8363); basis slope on next move 0.01038 (t=0.69, n=20130)
- drift 15m: after a momentum signal the signed forward move is mean -0.796 bps (t=-1.02, n=4086); basis slope on next move -0.07926 (t=-1.86, n=7212)
- drift 60m: after a momentum signal the signed forward move is mean -1.285 bps (t=-0.51, n=1323); basis slope on next move -0.1853 (t=-1.25, n=1835)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=476 (failed 0), markets scored=101, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-11T20:41:23.458675+00:00
- estimated daily return on the capital tied up (reward only): median 1.375%, best 1887.244%; markets >= 0.5%/day: 72, >= 2%/day: 45
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 8:29 P | pool=500 v=6.5c min=20 capital=$19 reward=$22.75 ret=1627.925% cover=454.9 range=0.42 over 5.17h n=32
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$5.85 ret=1170.525% cover=117.042 range=0.665 over 21.31h n=129
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=774.352% cover=44.118 range=0.295 over 6.35h n=30
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 10), quote at 0.5 x max spread
- trade fetch: requests=28 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/10 markets; per day: trading +3.34 USD + reward +6.45 USD = +9.79 USD (median market 0.6395, median return 0.006896)
  - trading alone, markets pooled per day: mean +3.34 USD/day (t=0.83, worst day -26.13, 15 days) on 1651 USD tied up
  - without the biggest reward estimate (Will there be no change in Fed interest rates after the Janu: 2.06 USD/day = 32% of all reward): trading +1.00 + reward +4.39 = +5.38 USD/day over 9 markets
- touch: net positive in 8/10 markets; per day: trading +2.51 USD + reward +6.45 USD = +8.96 USD (median market 0.6395, median return 0.006217)
  - trading alone, markets pooled per day: mean +2.51 USD/day (t=0.59, worst day -27.55, 15 days) on 1651 USD tied up
  - without the biggest reward estimate (Will there be no change in Fed interest rates after the Janu: 2.06 USD/day = 32% of all reward): trading +0.17 + reward +4.39 = +4.56 USD/day over 9 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=30.76 trade=-0.447386/-0.447386 worst=-6.710797 events=39 days=14.0 inv_end=46.639
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=2.06 trade=2.337562/2.337562 worst=-16.013235 events=4045 days=14.0 inv_end=338.6804
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=0.71 trade=1.910645/1.910645 worst=-14.412307 events=4233 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=1.29 trade=0.893197/0.070197 worst=-42.994058 events=4328 days=14.0 inv_end=572.8566
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.14 trade=1.463981/1.463981 worst=-0.836668 events=572 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.45 trade=0.58005/0.58005 worst=0.0 events=64 days=14.0 inv_end=202.0769
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.25 trade=0.0/0.0 worst=0.0 events=2953 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.22 trade=-0.008005/-0.008005 worst=-1.458824 events=142 days=14.0 inv_end=20.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.19 trade=0.0/0.0 worst=0.0 events=775 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=49 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
