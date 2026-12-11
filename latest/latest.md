# Paper session (paper only, no orders)

- started: 2026-12-11T09:31:30+00:00
- finished: 2026-12-11T15:01:52.252623+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48754464858

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.1681274472726700000000000
- cash: 952.7535185609095100000000000
- open_positions: 3
- closed_positions: 154
- closed_net_pnl: -9.747587006090490000000000013
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9841
- perf_closed_trades: 154
- perf_winning_trades: 46
- perf_losing_trades: 108
- perf_win_rate_pct: 29.87
- perf_profit_factor: 0.6401
- perf_net_expectancy_per_closed_trade: -0.063296
- perf_net_closed_pnl_after_fees_and_funding: -9.747587006090490000000000013
- perf_total_fees_paid: 3.8410487935
- perf_funding_paid: 0.02740721259049
- perf_out_of_sample_validated: False
- event_counts: CLOSED=154, ENTRY_BLOCKED=62083, FUNDING_SETTLED=179, NO_SIGNAL=4500, PAPER_POSITION_OPENED=157
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=60054, max_open_positions=2010, spread_too_wide=19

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
- markets_loaded_last_cycle: 9
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7669
- history_rows: 312090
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
- updated_at: 2026-12-11T15:01:42.876333+00:00
- started_at: 2026-12-11T09:31:35.163177+00:00
- last_cycle_at: 2026-12-11T14:58:11.475198+00:00
- last_success_at: 2026-12-11T14:58:12.869316+00:00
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
- last_success_at: 2026-12-11T15:01:02.679176+00:00
- seconds_since_success: 49.6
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
- updated_at: 2026-12-11T15:01:02.676539+00:00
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
- last_heartbeat_at: 2026-12-11T15:01:38.905625+00:00
- last_success_at: 2026-12-11T15:01:38.903688+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7669
- history_rows: 312090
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
- closed_trades: 383
- net_pnl_total: -22.3114
- gross_pnl_total: -12.5787
- entry_fees_total: 4.7757
- funding_total: 0.1855
- mean_net_per_trade: -0.05825
- stdev_net_per_trade: 0.3919
- t_stat_mean_net: -2.909
- mean_net_ci95_approx: [-0.0975, -0.01901]
- ci95_lower_above_zero: False
- win_rate_pct: 32.64
- avg_win: 0.3753
- avg_loss: -0.2683
- payoff_ratio: 1.399
- max_drawdown_of_closed_sequence: 22.4353
- median_hold_minutes: 44.1
- by_side: SHORT: n=194 net=-6.8602 win%=34.5; LONG: n=189 net=-15.4512 win%=30.7
- by_close_reason: stop_loss: n=257 net=-64.1745 win%=0.0; take_profit: n=126 net=41.8631 win%=99.2
- by_symbol: MU-USD: n=127 net=-9.7177 win%=33.9; SKHY-USD: n=108 net=-3.097 win%=35.2; SKHYNIX-USD: n=83 net=-8.3234 win%=25.3; SPCX-USD: n=65 net=-1.1734 win%=35.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-10T02:55:14.573489+00:00
- last_capture_at: 2026-12-11T15:01:38.850533+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.94871683440579, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=4 net=-1.03054615706829 pf=0.0000 dd%=0.1323 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=1 net=-0.21890998800000 pf=0.0000 dd%=0.0403 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.69926068933750 pf=0.0000 dd%=0.0802 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1406 (failed 0), every 300.0s, 4 events / 160 books in the last round (7.9s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-11T15:01:37.099066+00:00
- complement_buy: observations=58108 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1354
- complement_sell: observations=58108 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1354
- set_buy: observations=1956 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1446 gross>0=8 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=10288 mean_spread=0.00498 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2335.3
- spread[culture_fees]: books=9543 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1696.07
- spread[economics_fees]: books=6606 mean_spread=0.00256 mean_fee/share@mid=0.00042 mean_top5_depth_usd=135899.27
- spread[none]: books=1354 mean_spread=0.00472 mean_fee/share@mid=0.0 mean_top5_depth_usd=31203.89
- spread[politics_elections_fees]: books=22298 mean_spread=0.00197 mean_fee/share@mid=0.00152 mean_top5_depth_usd=8206.25
- spread[politics_fees]: books=1161 mean_spread=0.00347 mean_fee/share@mid=0.00034 mean_top5_depth_usd=1228.08
- spread[sports_fees_v3]: books=5594 mean_spread=0.08157 mean_fee/share@mid=0.00995 mean_top5_depth_usd=123972.22
- spread[tech_fees]: books=722 mean_spread=0.01006 mean_fee/share@mid=0.00912 mean_top5_depth_usd=10189.47
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=231, market_unusable=795601, no_liquidity_on_a_leg=107980, set_augmented_event=7111, set_book_missing_or_unusable=6, set_incomplete_event=931, token_budget=17510
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1063 outcomes={'gap': 325, 'stop': 497, 'open_at_end': 13, 'take': 228} take_rate=0.3145 (zero-edge 0.3333, z=-1.08) gross_mean_bps=-7.925 slippage_bps=5.41 | net bps/trade fee 4bps: mean -21.335 t=-4.89 n=725; fee 5bps: mean -23.335 t=-5.35 n=725
- overall contrarian: trades=1095 outcomes={'gap': 330, 'stop': 542, 'take': 211, 'open_at_end': 12} take_rate=0.2802 (zero-edge 0.3333, z=-3.09) gross_mean_bps=-16.138 slippage_bps=4.72 | net bps/trade fee 4bps: mean -28.857 t=-6.96 n=753; fee 5bps: mean -30.857 t=-7.45 n=753
- category commodity: momentum: n=68 take=0.2647 net@4bps=-31.241 (t=-2.31); contrarian: n=73 take=0.274 net@4bps=-28.811 (t=-2.23)
- category crypto: momentum: n=365 take=0.3068 net@4bps=-22.121 (t=-3.63); contrarian: n=370 take=0.3108 net@4bps=-21.411 (t=-3.5)
- category equity: momentum: n=277 take=0.343 net@4bps=-16.513 (t=-2.27); contrarian: n=292 take=0.25 net@4bps=-36.963 (t=-5.73)
- category index: momentum: n=15 take=0.2 net@4bps=-46.356 (t=-1.8); contrarian: n=18 take=0.1667 net@4bps=-50.595 (t=-2.31)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15555 trades=30 take=0.0909 net=-68.232 (n=11)
  - SILVER-USD [commodity] spread=2.16 slip=1.08 thin=0.0 snaps=15556 trades=60 take=0.359 net=-11.908 (n=39)
  - WTIOIL-USD [commodity] spread=4.67 slip=2.35 thin=0.0 snaps=15556 trades=36 take=0.1667 net=-50.525 (n=18)
  - BTC-USD [crypto] spread=0.21 slip=0.16 thin=0.0 snaps=15556 trades=118 take=0.2717 net=-25.976 (n=92)
  - ETH-USD [crypto] spread=0.69 slip=0.4 thin=0.0 snaps=15555 trades=101 take=0.3067 net=-21.253 (n=75)
  - HYPE-USD [crypto] spread=3.59 slip=1.69 thin=0.0 snaps=15554 trades=135 take=0.3636 net=-8.422 (n=110)
  - SOL-USD [crypto] spread=3.87 slip=1.86 thin=0.0 snaps=15555 trades=114 take=0.2727 net=-35.954 (n=88)
  - MU-USD [equity] spread=2.16 slip=1.39 thin=0.0 snaps=14997 trades=109 take=0.36 net=-12.23 (n=75)
  - SKHY-USD [equity] spread=6.19 slip=3.07 thin=0.0 snaps=14963 trades=119 take=0.3291 net=-19.143 (n=79)
  - SKHYNIX-USD [equity] spread=6.68 slip=3.24 thin=0.0 snaps=14487 trades=118 take=0.3288 net=-24.51 (n=73)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15555 trades=74 take=0.36 net=-7.108 (n=50)
  - NAS100-USD [index] spread=0.74 slip=0.44 thin=0.0 snaps=15556 trades=36 take=0.2143 net=-43.008 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15555 trades=13 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.449 bps (t=1.26, n=8274); basis slope on next move 0.02277 (t=1.54, n=20143)
- drift 15m: after a momentum signal the signed forward move is mean -0.404 bps (t=-0.5, n=4024); basis slope on next move -0.06513 (t=-1.53, n=7217)
- drift 60m: after a momentum signal the signed forward move is mean -2.051 bps (t=-0.78, n=1297); basis slope on next move -0.20606 (t=-1.37, n=1832)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=442 (failed 0), markets scored=98, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-11T15:01:37.109629+00:00
- estimated daily return on the capital tied up (reward only): median 1.364%, best 1887.244%; markets >= 0.5%/day: 69, >= 2%/day: 42
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$2.91 ret=1179.425% cover=58.244 range=0.66 over 21.15h n=128
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=774.352% cover=44.118 range=0.295 over 6.35h n=30
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 11), quote at 0.5 x max spread
- trade fetch: requests=26 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/11 markets; per day: trading +5.49 USD + reward +7.83 USD = +13.31 USD (median market 1.3161, median return 0.006891)
  - trading alone, markets pooled per day: mean +5.49 USD/day (t=1.61, worst day -25.14, 15 days) on 1670 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 3.25 USD/day = 42% of all reward): trading +6.04 + reward +4.58 = +10.62 USD/day over 10 markets
- touch: net positive in 9/11 markets; per day: trading +4.66 USD + reward +7.83 USD = +12.49 USD (median market 1.3161, median return 0.006891)
  - trading alone, markets pooled per day: mean +4.66 USD/day (t=1.24, worst day -27.55, 15 days) on 1670 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 3.25 USD/day = 42% of all reward): trading +5.21 + reward +4.58 = +9.79 USD/day over 10 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=0.71 trade=3.160795/3.160795 worst=0.0 events=4094 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.49 trade=3.03934/2.21634 worst=-17.665889 events=3832 days=14.0 inv_end=372.8566
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=3.25 trade=-0.549528/-0.549528 worst=-5.587616 events=222 days=14.0 inv_end=22.1816
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.16 trade=1.551429/1.551429 worst=0.0 events=565 days=14.0 inv_end=400.0
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.84 trade=0.794998/0.794998 worst=-16.013235 events=3826 days=14.0 inv_end=497.2504
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.74 trade=0.58005/0.58005 worst=0.0 events=64 days=14.0 inv_end=202.0769
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.19 trade=0.0/0.0 worst=0.0 events=2901 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.16 trade=0.0/0.0 worst=0.0 events=776 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.13 trade=-0.038098/-0.038098 worst=-1.458824 events=101 days=14.0 inv_end=20.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.0/0.053333 worst=0.0 events=41 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
