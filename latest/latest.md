# Paper session (paper only, no orders)

- started: 2026-12-10T16:32:38+00:00
- finished: 2026-12-10T22:03:01.597395+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48593582312

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 994.6820907207401700000000000
- cash: 957.0010438737131600000000000
- open_positions: 3
- closed_positions: 113
- closed_net_pnl: -5.495151788286840000000000012
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.5327
- perf_closed_trades: 113
- perf_winning_trades: 36
- perf_losing_trades: 77
- perf_win_rate_pct: 31.86
- perf_profit_factor: 0.7131
- perf_net_expectancy_per_closed_trade: -0.048630
- perf_net_closed_pnl_after_fees_and_funding: -5.495151788286840000000000012
- perf_total_fees_paid: 2.8187306910
- perf_funding_paid: 0.02198709728684
- perf_out_of_sample_validated: False
- event_counts: CLOSED=113, ENTRY_BLOCKED=45458, FUNDING_SETTLED=132, NO_SIGNAL=3226, PAPER_POSITION_OPENED=116
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=43908, max_open_positions=1532, spread_too_wide=18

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
- markets_loaded_last_cycle: 4
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7758
- history_rows: 288954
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
- updated_at: 2026-12-10T22:02:44.772078+00:00
- started_at: 2026-12-10T16:32:43.455062+00:00
- last_cycle_at: 2026-12-10T21:59:42.961608+00:00
- last_success_at: 2026-12-10T21:59:44.761399+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 4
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
- last_success_at: 2026-12-10T22:02:50.355512+00:00
- seconds_since_success: 11.2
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
- updated_at: 2026-12-10T22:02:50.344641+00:00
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
- last_heartbeat_at: 2026-12-10T22:02:47.095053+00:00
- last_success_at: 2026-12-10T22:02:47.093257+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7758
- history_rows: 288954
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
- closed_trades: 342
- net_pnl_total: -18.059
- gross_pnl_total: -9.354
- entry_fees_total: 4.2645
- funding_total: 0.1801
- mean_net_per_trade: -0.0528
- stdev_net_per_trade: 0.40345
- t_stat_mean_net: -2.42
- mean_net_ci95_approx: [-0.09556, -0.01004]
- ci95_lower_above_zero: False
- win_rate_pct: 33.63
- avg_win: 0.376
- avg_loss: -0.2701
- payoff_ratio: 1.392
- max_drawdown_of_closed_sequence: 18.1829
- median_hold_minutes: 43.7
- by_side: SHORT: n=174 net=-4.8453 win%=35.6; LONG: n=168 net=-13.2137 win%=31.5
- by_close_reason: stop_loss: n=226 net=-56.2491 win%=0.0; take_profit: n=116 net=38.1901 win%=99.1
- by_symbol: MU-USD: n=115 net=-8.2391 win%=34.8; SKHY-USD: n=94 net=-1.6544 win%=37.2; SKHYNIX-USD: n=75 net=-6.8661 win%=26.7; SPCX-USD: n=58 net=-1.2994 win%=34.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-09T10:27:57.087003+00:00
- last_capture_at: 2026-12-10T22:02:47.033488+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=17, closed_trades=17, net_closed_pnl_after_fees_and_funding=-0.691713857645670000000000000, profit_factor=0.7548056670606995654527251143, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=10 net=-0.091237920876320000000000000 pf=0.9400 dd%=0.1181 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=0.44409524372500 pf=2.7349 dd%=0.0536 blocked=insufficient_closed_trades
- fold 3: closed=4 net=-1.04457118049435 pf=0.0000 dd%=0.1045 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1205 (failed 0), every 300.0s, 5 events / 160 books in the last round (7.9s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-10T22:02:45.137453+00:00
- complement_buy: observations=50546 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=856
- complement_sell: observations=50546 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=856
- set_buy: observations=1755 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1245 gross>0=6 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=9259 mean_spread=0.00479 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2017.72
- spread[culture_fees]: books=9447 mean_spread=0.01008 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1705.46
- spread[economics_fees]: books=5601 mean_spread=0.00218 mean_fee/share@mid=0.00033 mean_top5_depth_usd=123445.69
- spread[none]: books=856 mean_spread=0.00372 mean_fee/share@mid=0.0 mean_top5_depth_usd=10150.12
- spread[politics_elections_fees]: books=20132 mean_spread=0.00193 mean_fee/share@mid=0.00144 mean_top5_depth_usd=7720.16
- spread[politics_fees]: books=1161 mean_spread=0.00347 mean_fee/share@mid=0.00034 mean_top5_depth_usd=1228.08
- spread[sports_fees_v3]: books=2870 mean_spread=0.05731 mean_fee/share@mid=0.00903 mean_top5_depth_usd=127983.73
- spread[tech_fees]: books=678 mean_spread=0.01004 mean_fee/share@mid=0.00911 mean_top5_depth_usd=10551.39
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=190, market_unusable=641545, no_liquidity_on_a_leg=90954, set_augmented_event=5863, set_book_missing_or_unusable=4, set_incomplete_event=764, token_budget=14583
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1168 outcomes={'timeout': 8, 'gap': 301, 'stop': 568, 'open_at_end': 9, 'take': 282} take_rate=0.3318 (zero-edge 0.3333, z=-0.1) gross_mean_bps=-3.808 slippage_bps=5.86 | net bps/trade fee 4bps: mean -17.67 t=-4.26 n=858; fee 5bps: mean -19.67 t=-4.74 n=858
- overall contrarian: trades=1221 outcomes={'timeout': 7, 'gap': 301, 'stop': 618, 'take': 282, 'open_at_end': 13} take_rate=0.3133 (zero-edge 0.3333, z=-1.27) gross_mean_bps=-8.309 slippage_bps=5.12 | net bps/trade fee 4bps: mean -21.431 t=-5.38 n=907; fee 5bps: mean -23.431 t=-5.88 n=907
- category commodity: momentum: n=57 take=0.2727 net@4bps=-30.533 (t=-2.06); contrarian: n=60 take=0.2632 net@4bps=-28.862 (t=-2.07)
- category crypto: momentum: n=533 take=0.3246 net@4bps=-19.706 (t=-3.69); contrarian: n=543 take=0.361 net@4bps=-10.259 (t=-1.88)
- category equity: momentum: n=252 take=0.3669 net@4bps=-9.04 (t=-1.18); contrarian: n=285 take=0.2403 net@4bps=-39.607 (t=-6.2)
- category index: momentum: n=16 take=0.2143 net@4bps=-39.929 (t=-1.64); contrarian: n=19 take=0.1765 net@4bps=-44.592 (t=-2.13)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15549 trades=27 take=0.0909 net=-68.593 (n=11)
  - SILVER-USD [commodity] spread=2.17 slip=1.08 thin=0.0 snaps=15549 trades=51 take=0.4194 net=-0.558 (n=32)
  - WTIOIL-USD [commodity] spread=4.76 slip=2.4 thin=0.0 snaps=15549 trades=30 take=0.0769 net=-69.144 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15550 trades=153 take=0.3101 net=-18.295 (n=129)
  - ETH-USD [crypto] spread=0.7 slip=0.47 thin=0.0 snaps=15549 trades=142 take=0.322 net=-20.666 (n=118)
  - HYPE-USD [crypto] spread=3.86 slip=1.75 thin=0.0 snaps=15548 trades=182 take=0.3585 net=-11.489 (n=159)
  - SOL-USD [crypto] spread=4.12 slip=1.84 thin=0.0 snaps=15549 trades=151 take=0.2992 net=-30.535 (n=127)
  - MU-USD [equity] spread=2.17 slip=1.35 thin=0.0 snaps=15017 trades=99 take=0.3971 net=1.731 (n=69)
  - SKHY-USD [equity] spread=6.13 slip=3.06 thin=0.0 snaps=14936 trades=111 take=0.338 net=-16.736 (n=72)
  - SKHYNIX-USD [equity] spread=6.68 slip=3.28 thin=0.0 snaps=14557 trades=108 take=0.3333 net=-21.708 (n=67)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15549 trades=66 take=0.4186 net=5.952 (n=44)
  - NAS100-USD [index] spread=0.75 slip=0.53 thin=0.0 snaps=15549 trades=35 take=0.2308 net=-39.917 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15549 trades=13 take=0.0 net=-40.011 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.359 bps (t=0.81, n=8244); basis slope on next move 0.02364 (t=1.56, n=20143)
- drift 15m: after a momentum signal the signed forward move is mean -0.744 bps (t=-0.81, n=3937); basis slope on next move -0.06121 (t=-1.55, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean -3.006 bps (t=-1.04, n=1265); basis slope on next move -0.21107 (t=-1.46, n=1829)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=340 (failed 0), markets scored=91, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-10T22:02:45.138543+00:00
- estimated daily return on the capital tied up (reward only): median 1.327%, best 2056.889%; markets >= 0.5%/day: 65, >= 2%/day: 41
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$500.00 ret=2056.889% cover=10000.0 range=0.27 over 4.17h n=26
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Gadi Eisenkot announced resignation or removal by December 31, 2027? | pool=500 v=6.5c min=20 capital=$19 reward=$0.88 ret=603.163% cover=17.576 range=0.365 over 1.33h n=9
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 7), quote at 0.5 x max spread
- trade fetch: requests=22 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 6/7 markets; per day: trading +8.75 USD + reward +8.24 USD = +16.99 USD (median market 1.8314, median return 0.009589)
  - trading alone, markets pooled per day: mean +8.75 USD/day (t=2.39, worst day -5.75, 15 days) on 1422 USD tied up
  - without the biggest reward estimate (Will the Fed increase interest rates by 25 bps after the Jan: 2.76 USD/day = 34% of all reward): trading +5.17 + reward +5.48 = +10.65 USD/day over 6 markets
- touch: net positive in 6/7 markets; per day: trading +7.93 USD + reward +8.24 USD = +16.17 USD (median market 1.8314, median return 0.009589)
  - trading alone, markets pooled per day: mean +7.93 USD/day (t=2.09, worst day -15.52, 15 days) on 1422 USD tied up
  - without the biggest reward estimate (Will the Fed increase interest rates by 25 bps after the Jan: 2.76 USD/day = 34% of all reward): trading +5.17 + reward +5.48 = +10.65 USD/day over 6 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=500.00 trade=0.0/0.0 worst=0.0 events=7 days=14.0 inv_end=0.0
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at lea | n=100 reward=2.73 trade=4.054447/4.054447 worst=-0.848867 events=952 days=14.0 inv_end=111.887
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=2.76 trade=3.579404/2.756404 worst=-17.665889 events=3606 days=14.0 inv_end=422.8566
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=1.99 trade=0.06393/0.06393 worst=-16.013235 events=3593 days=14.0 inv_end=502.2504
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.24 trade=1.587207/1.587207 worst=0.0 events=570 days=14.0 inv_end=400.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=1.42 trade=0.0/0.0 worst=0.0 events=1 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by September 30 | n=20 reward=0.95 trade=0.0/0.0 worst=0.0 events=4 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.77 trade=0.044533/0.044533 worst=0.0 events=4 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.20 trade=0.0/0.0 worst=0.0 events=774 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.14 trade=0.0/0.0 worst=0.0 events=2760 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.
