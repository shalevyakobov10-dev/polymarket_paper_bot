# Paper session (paper only, no orders)

- started: 2026-12-11T03:50:43+00:00
- finished: 2026-12-11T09:21:07.649093+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48708598672

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 991.2234865886096900000000000
- cash: 953.9158240886096900000000000
- open_positions: 3
- closed_positions: 137
- closed_net_pnl: -8.682161761890310000000000012
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.8786
- perf_closed_trades: 137
- perf_winning_trades: 40
- perf_losing_trades: 97
- perf_win_rate_pct: 29.20
- perf_profit_factor: 0.6364
- perf_net_expectancy_per_closed_trade: -0.063373
- perf_net_closed_pnl_after_fees_and_funding: -8.682161761890310000000000012
- perf_total_fees_paid: 3.4167836330
- perf_funding_paid: 0.02293412889031
- perf_out_of_sample_validated: False
- event_counts: CLOSED=137, ENTRY_BLOCKED=56531, FUNDING_SETTLED=163, NO_SIGNAL=4089, PAPER_POSITION_OPENED=140
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=54672, max_open_positions=1841, spread_too_wide=18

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7885
- history_rows: 304421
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
- updated_at: 2026-12-11T09:20:55.975196+00:00
- started_at: 2026-12-11T03:50:45.468917+00:00
- last_cycle_at: 2026-12-11T09:16:55.014974+00:00
- last_success_at: 2026-12-11T09:16:55.962981+00:00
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
- last_success_at: 2026-12-11T09:20:54.452218+00:00
- seconds_since_success: 13.2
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
- updated_at: 2026-12-11T09:20:54.446866+00:00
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
- last_heartbeat_at: 2026-12-11T09:20:45.497544+00:00
- last_success_at: 2026-12-11T09:20:45.495346+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7885
- history_rows: 304421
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
- closed_trades: 366
- net_pnl_total: -21.246
- gross_pnl_total: -11.942
- entry_fees_total: 4.5638
- funding_total: 0.181
- mean_net_per_trade: -0.05805
- stdev_net_per_trade: 0.39498
- t_stat_mean_net: -2.812
- mean_net_ci95_approx: [-0.09852, -0.01758]
- ci95_lower_above_zero: False
- win_rate_pct: 32.51
- avg_win: 0.3763
- avg_loss: -0.2673
- payoff_ratio: 1.408
- max_drawdown_of_closed_sequence: 21.3699
- median_hold_minutes: 44.6
- by_side: SHORT: n=189 net=-5.8941 win%=34.9; LONG: n=177 net=-15.3519 win%=29.9
- by_close_reason: stop_loss: n=246 net=-60.9718 win%=0.0; take_profit: n=120 net=39.7258 win%=99.2
- by_symbol: MU-USD: n=121 net=-9.06 win%=33.9; SKHY-USD: n=103 net=-2.4803 win%=35.9; SKHYNIX-USD: n=80 net=-8.0709 win%=25.0; SPCX-USD: n=62 net=-1.6348 win%=33.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-09T21:27:08.899923+00:00
- last_capture_at: 2026-12-11T09:20:45.406220+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=11, net_closed_pnl_after_fees_and_funding=-0.8599554853179499999999999953, profit_factor=0.5510453607540962217777786491, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.8109467518312499999999999945 pf=0.0000 dd%=0.1095 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=6 net=-0.1806211809242000000000000008 pf=0.7935 dd%=0.0350 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=0.13161244743750 pf=1.5730 dd%=0.0000 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1339 (failed 0), every 300.0s, 4 events / 160 books in the last round (6.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-11T09:20:46.965342+00:00
- complement_buy: observations=55241 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1275
- complement_sell: observations=55241 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1275
- set_buy: observations=1889 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1379 gross>0=8 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=9283 mean_spread=0.00481 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2025.73
- spread[culture_fees]: books=9447 mean_spread=0.01008 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1705.46
- spread[economics_fees]: books=6271 mean_spread=0.00245 mean_fee/share@mid=0.00039 mean_top5_depth_usd=132028.06
- spread[none]: books=1275 mean_spread=0.0046 mean_fee/share@mid=0.0 mean_top5_depth_usd=30925.0
- spread[politics_elections_fees]: books=22103 mean_spread=0.00196 mean_fee/share@mid=0.00151 mean_top5_depth_usd=8196.03
- spread[politics_fees]: books=1161 mean_spread=0.00347 mean_fee/share@mid=0.00034 mean_top5_depth_usd=1228.08
- spread[sports_fees_v3]: books=4437 mean_spread=0.06648 mean_fee/share@mid=0.0097 mean_top5_depth_usd=134349.59
- spread[tech_fees]: books=722 mean_spread=0.01006 mean_fee/share@mid=0.00912 mean_top5_depth_usd=10189.47
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=231, market_unusable=764264, no_liquidity_on_a_leg=102994, set_augmented_event=6568, set_book_missing_or_unusable=6, set_incomplete_event=866, token_budget=16501
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1128 outcomes={'gap': 325, 'stop': 536, 'take': 255, 'open_at_end': 12} take_rate=0.3224 (zero-edge 0.3333, z=-0.65) gross_mean_bps=-6.27 slippage_bps=5.75 | net bps/trade fee 4bps: mean -20.024 t=-4.71 n=791; fee 5bps: mean -22.024 t=-5.18 n=791
- overall contrarian: trades=1150 outcomes={'gap': 329, 'stop': 573, 'take': 236, 'open_at_end': 12} take_rate=0.2917 (zero-edge 0.3333, z=-2.51) gross_mean_bps=-13.274 slippage_bps=4.69 | net bps/trade fee 4bps: mean -25.965 t=-6.35 n=809; fee 5bps: mean -27.965 t=-6.83 n=809
- category commodity: momentum: n=61 take=0.2787 net@4bps=-28.047 (t=-1.93); contrarian: n=67 take=0.2687 net@4bps=-29.863 (t=-2.22)
- category crypto: momentum: n=453 take=0.3113 net@4bps=-23.052 (t=-4.08); contrarian: n=443 take=0.3318 net@4bps=-16.079 (t=-2.77)
- category equity: momentum: n=262 take=0.3588 net@4bps=-11.374 (t=-1.52); contrarian: n=282 take=0.2411 net@4bps=-39.205 (t=-6.08)
- category index: momentum: n=15 take=0.2 net@4bps=-47.019 (t=-1.82); contrarian: n=17 take=0.1765 net@4bps=-48.607 (t=-2.1)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15551 trades=29 take=0.0909 net=-68.232 (n=11)
  - SILVER-USD [commodity] spread=2.17 slip=0.9 thin=0.0 snaps=15551 trades=57 take=0.3889 net=-5.151 (n=36)
  - WTIOIL-USD [commodity] spread=4.69 slip=2.42 thin=0.0 snaps=15551 trades=31 take=0.1429 net=-55.349 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.15 thin=0.0 snaps=15551 trades=138 take=0.2946 net=-23.921 (n=112)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15550 trades=125 take=0.3333 net=-16.138 (n=99)
  - HYPE-USD [crypto] spread=3.69 slip=1.75 thin=0.0 snaps=15550 trades=156 take=0.3435 net=-15.042 (n=131)
  - SOL-USD [crypto] spread=3.97 slip=1.84 thin=0.0 snaps=15551 trades=137 take=0.2703 net=-37.795 (n=111)
  - MU-USD [equity] spread=2.17 slip=1.38 thin=0.0 snaps=15015 trades=105 take=0.375 net=-4.614 (n=72)
  - SKHY-USD [equity] spread=6.17 slip=3.09 thin=0.0 snaps=14949 trades=116 take=0.32 net=-21.54 (n=75)
  - SKHYNIX-USD [equity] spread=6.66 slip=3.27 thin=0.0 snaps=14528 trades=115 take=0.3429 net=-19.828 (n=70)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15551 trades=69 take=0.4222 net=7.903 (n=45)
  - NAS100-USD [index] spread=0.75 slip=0.47 thin=0.0 snaps=15551 trades=37 take=0.2143 net=-43.718 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15551 trades=13 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.339 bps (t=0.87, n=8274); basis slope on next move 0.02311 (t=1.57, n=20152)
- drift 15m: after a momentum signal the signed forward move is mean -0.6 bps (t=-0.7, n=4002); basis slope on next move -0.03658 (t=-0.88, n=7218)
- drift 60m: after a momentum signal the signed forward move is mean -2.553 bps (t=-0.92, n=1287); basis slope on next move -0.30627 (t=-2.18, n=1831)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=408 (failed 0), markets scored=98, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-11T09:20:46.996169+00:00
- estimated daily return on the capital tied up (reward only): median 1.368%, best 1887.244%; markets >= 0.5%/day: 69, >= 2%/day: 42
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$16.49 ret=1597.239% cover=329.89 range=0.61 over 15.47h n=94
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$9.30 ret=1206.292% cover=0.679 range=0.23 over 1.83h n=12
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 10), quote at 0.5 x max spread
- trade fetch: requests=25 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/10 markets; per day: trading +3.50 USD + reward +20.85 USD = +24.35 USD (median market 0.575, median return 0.00285)
  - trading alone, markets pooled per day: mean +3.50 USD/day (t=0.99, worst day -25.14, 15 days) on 1479 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 14.79 USD/day = 71% of all reward): trading +4.07 + reward +6.06 = +10.13 USD/day over 9 markets
- touch: net positive in 8/10 markets; per day: trading +2.68 USD + reward +20.85 USD = +23.52 USD (median market 0.575, median return 0.00285)
  - trading alone, markets pooled per day: mean +2.68 USD/day (t=0.7, worst day -27.55, 15 days) on 1479 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 14.79 USD/day = 71% of all reward): trading +3.25 + reward +6.06 = +9.31 USD/day over 9 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=14.79 trade=-0.5697/-0.5697 worst=-5.890197 events=168 days=14.0 inv_end=22.0216
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=1.83 trade=2.258992/2.258992 worst=-9.187102 events=3964 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.35 trade=3.345867/2.522867 worst=-17.665889 events=3770 days=14.0 inv_end=372.8566
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.24 trade=1.52485/1.52485 worst=0.0 events=565 days=14.0 inv_end=400.0
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.33 trade=0.570318/0.570318 worst=-16.013235 events=3754 days=14.0 inv_end=497.2504
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.65 trade=0.102153/0.102153 worst=0.0 events=7 days=14.0 inv_end=200.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.25 trade=0.0/0.0 worst=0.0 events=2893 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.20 trade=0.0/0.0 worst=0.0 events=772 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.04 trade=-0.023583/-0.023583 worst=-1.458824 events=78 days=14.0 inv_end=20.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.0/0.053333 worst=0.0 events=38 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
