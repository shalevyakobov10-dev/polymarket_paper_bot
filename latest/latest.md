# Paper session (paper only, no orders)

- started: 2026-12-10T10:52:39+00:00
- finished: 2026-12-10T16:23:03.729043+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48529262378

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 996.1677194976944600000000000
- cash: 958.7628170698716400000000000
- open_positions: 3
- closed_positions: 98
- closed_net_pnl: -3.781728393628360000000000003
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3841
- perf_closed_trades: 98
- perf_winning_trades: 33
- perf_losing_trades: 65
- perf_win_rate_pct: 33.67
- perf_profit_factor: 0.7695
- perf_net_expectancy_per_closed_trade: -0.038589
- perf_net_closed_pnl_after_fees_and_funding: -3.781728393628360000000000003
- perf_total_fees_paid: 2.4452904370
- perf_funding_paid: 0.00387995662836
- perf_out_of_sample_validated: False
- event_counts: CLOSED=98, ENTRY_BLOCKED=39889, FUNDING_SETTLED=114, NO_SIGNAL=2830, PAPER_POSITION_OPENED=101
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=38526, max_open_positions=1345, spread_too_wide=18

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
- snapshots_inserted_total: 7939
- history_rows: 281196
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
- updated_at: 2026-12-10T16:23:00.434817+00:00
- started_at: 2026-12-10T10:52:40.981736+00:00
- last_cycle_at: 2026-12-10T16:18:59.077669+00:00
- last_success_at: 2026-12-10T16:19:00.424345+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 10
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
- last_success_at: 2026-12-10T16:22:58.593634+00:00
- seconds_since_success: 5.1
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
- updated_at: 2026-12-10T16:22:58.588261+00:00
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
- last_heartbeat_at: 2026-12-10T16:22:50.982733+00:00
- last_success_at: 2026-12-10T16:22:50.980768+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7939
- history_rows: 281196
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
- closed_trades: 327
- net_pnl_total: -16.3456
- gross_pnl_total: -8.0321
- entry_fees_total: 4.0774
- funding_total: 0.162
- mean_net_per_trade: -0.04999
- stdev_net_per_trade: 0.40942
- t_stat_mean_net: -2.208
- mean_net_ci95_approx: [-0.09436, -0.00561]
- ci95_lower_above_zero: False
- win_rate_pct: 34.25
- avg_win: 0.3768
- avg_loss: -0.2723
- payoff_ratio: 1.384
- max_drawdown_of_closed_sequence: 17.8203
- median_hold_minutes: 43.6
- by_side: SHORT: n=166 net=-4.777 win%=35.5; LONG: n=161 net=-11.5686 win%=32.9
- by_close_reason: stop_loss: n=214 net=-53.4958 win%=0.0; take_profit: n=113 net=37.1503 win%=99.1
- by_symbol: MU-USD: n=108 net=-7.2415 win%=36.1; SKHY-USD: n=92 net=-1.7681 win%=37.0; SKHYNIX-USD: n=73 net=-6.9319 win%=26.0; SPCX-USD: n=54 net=-0.404 win%=37.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-09T04:51:41.133215+00:00
- last_capture_at: 2026-12-10T16:22:50.920094+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=16, closed_trades=16, net_closed_pnl_after_fees_and_funding=-0.9496634814372499999999999940, profit_factor=0.6546422173948167530104155976, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.71716486308100 pf=0.0000 dd%=0.0996 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=10 net=0.5784481334750000000000000005 pf=1.4735 dd%=0.0000 blocked=insufficient_closed_trades
- fold 3: closed=3 net=-0.8109467518312499999999999945 pf=0.0000 dd%=0.1095 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1138 (failed 0), every 300.0s, 8 events / 160 books in the last round (6.2s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-10T16:22:42.505677+00:00
- complement_buy: observations=48837 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=751
- complement_sell: observations=48837 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=751
- set_buy: observations=1674 gross>0=2 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1167 gross>0=6 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=9233 mean_spread=0.00477 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2017.14
- spread[culture_fees]: books=9447 mean_spread=0.01008 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1705.46
- spread[economics_fees]: books=5266 mean_spread=0.002 mean_fee/share@mid=0.00029 mean_top5_depth_usd=127049.67
- spread[none]: books=751 mean_spread=0.00401 mean_fee/share@mid=0.0 mean_top5_depth_usd=7701.91
- spread[politics_elections_fees]: books=19289 mean_spread=0.00193 mean_fee/share@mid=0.0014 mean_top5_depth_usd=7321.95
- spread[politics_fees]: books=1157 mean_spread=0.00348 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1226.1
- spread[sports_fees_v3]: books=2662 mean_spread=0.06005 mean_fee/share@mid=0.00907 mean_top5_depth_usd=136835.35
- spread[tech_fees]: books=490 mean_spread=0.01024 mean_fee/share@mid=0.00922 mean_top5_depth_usd=13172.77
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=188, market_unusable=619224, no_liquidity_on_a_leg=83707, set_augmented_event=5473, set_book_missing_or_unusable=4, set_incomplete_event=723, token_budget=13892
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1213 outcomes={'timeout': 10, 'gap': 287, 'stop': 603, 'open_at_end': 13, 'take': 300} take_rate=0.3322 (zero-edge 0.3333, z=-0.07) gross_mean_bps=-3.031 slippage_bps=5.79 | net bps/trade fee 4bps: mean -16.826 t=-4.17 n=913; fee 5bps: mean -18.826 t=-4.66 n=913
- overall contrarian: trades=1264 outcomes={'timeout': 9, 'gap': 287, 'stop': 655, 'take': 300, 'open_at_end': 13} take_rate=0.3141 (zero-edge 0.3333, z=-1.26) gross_mean_bps=-8.772 slippage_bps=4.92 | net bps/trade fee 4bps: mean -21.689 t=-5.61 n=964; fee 5bps: mean -23.689 t=-6.13 n=964
- category commodity: momentum: n=56 take=0.2264 net@4bps=-38.002 (t=-2.67); contrarian: n=59 take=0.2593 net@4bps=-29.795 (t=-2.16)
- category crypto: momentum: n=577 take=0.338 net@4bps=-15.981 (t=-3.07); contrarian: n=597 take=0.3534 net@4bps=-12.874 (t=-2.49)
- category equity: momentum: n=264 take=0.3514 net@4bps=-12.239 (t=-1.66); contrarian: n=290 take=0.25 net@4bps=-37.217 (t=-5.81)
- category index: momentum: n=16 take=0.1429 net@4bps=-48.85 (t=-2.17); contrarian: n=18 take=0.1875 net@4bps=-37.344 (t=-1.63)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15548 trades=26 take=0.0 net=-74.597 (n=10)
  - SILVER-USD [commodity] spread=2.17 slip=1.08 thin=0.0 snaps=15548 trades=51 take=0.3548 net=-15.206 (n=32)
  - WTIOIL-USD [commodity] spread=4.78 slip=2.4 thin=0.0 snaps=15548 trades=30 take=0.0769 net=-63.967 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15548 trades=169 take=0.3151 net=-16.685 (n=146)
  - ETH-USD [crypto] spread=0.7 slip=0.51 thin=0.0 snaps=15547 trades=148 take=0.344 net=-15.499 (n=125)
  - HYPE-USD [crypto] spread=3.91 slip=1.85 thin=0.0 snaps=15547 trades=187 take=0.3758 net=-6.941 (n=165)
  - SOL-USD [crypto] spread=4.13 slip=1.87 thin=0.0 snaps=15547 trades=164 take=0.3121 net=-26.257 (n=141)
  - MU-USD [equity] spread=2.18 slip=1.36 thin=0.0 snaps=15026 trades=98 take=0.3768 net=-3.637 (n=70)
  - SKHY-USD [equity] spread=6.14 slip=3.08 thin=0.0 snaps=14937 trades=114 take=0.32 net=-21.213 (n=76)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.3 thin=0.0 snaps=14560 trades=109 take=0.3382 net=-21.249 (n=69)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15548 trades=70 take=0.383 net=2.08 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.49 thin=0.0 snaps=15548 trades=35 take=0.1538 net=-49.07 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15548 trades=12 take=0.0 net=-47.312 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.563 bps (t=1.24, n=8299); basis slope on next move 0.01579 (t=1.02, n=20181)
- drift 15m: after a momentum signal the signed forward move is mean -1.263 bps (t=-1.27, n=3924); basis slope on next move -0.04957 (t=-1.18, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean 0.169 bps (t=0.06, n=1256); basis slope on next move -0.4325 (t=-2.7, n=1829)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=306 (failed 0), markets scored=85, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-10T16:22:42.484533+00:00
- estimated daily return on the capital tied up (reward only): median 1.203%, best 1887.244%; markets >= 0.5%/day: 59, >= 2%/day: 34
- skipped: book_unavailable=1, one_sided_or_crossed_book=10
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Sam Altman be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=283.019 range=0.0045 over 0.17h n=2
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1257.209% cover=104.895 range=0.159 over 10.27h n=6
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=292 v=6.5c min=200 capital=$187 reward=$292.00 ret=98.129% cover=5.899 range=0.523 over 22.51h n=134
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 8), quote at 0.5 x max spread
- trade fetch: requests=27 errors=0 truncated markets=0 markets with trades=11/12
- strict: net positive in 7/8 markets; per day: trading +5.38 USD + reward +8.93 USD = +14.31 USD (median market 1.0888, median return 0.0057)
  - trading alone, markets pooled per day: mean +5.38 USD/day (t=1.74, worst day -14.81, 15 days) on 1711 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $160B?: 4.35 USD/day = 49% of all reward): trading +4.98 + reward +4.58 = +9.57 USD/day over 7 markets
- touch: net positive in 7/8 markets; per day: trading +4.59 USD + reward +8.93 USD = +13.52 USD (median market 1.0888, median return 0.0057)
  - trading alone, markets pooled per day: mean +4.59 USD/day (t=1.46, worst day -14.81, 15 days) on 1711 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $160B?: 4.35 USD/day = 49% of all reward): trading +4.20 + reward +4.58 = +8.78 USD/day over 7 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=4.35 trade=0.394164/0.394164 worst=0.0 events=52 days=14.0 inv_end=202.0769
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=1.95 trade=2.310252/2.310252 worst=-16.013235 events=3250 days=14.0 inv_end=102.2504
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=1.51 trade=2.086124/1.299716 worst=-17.665889 events=3262 days=14.0 inv_end=78.1266
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.36 trade=1.480862/1.480862 worst=0.0 events=570 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.72 trade=0.0/0.0 worst=0.0 events=0 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.82 trade=-0.119328/-0.103398 worst=-0.989925 events=46 days=14.0 inv_end=180.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.34 trade=0.0/0.0 worst=0.0 events=800 days=14.0 inv_end=0.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.15 trade=-0.01123/-0.01123 worst=-11.093698 events=5284 days=14.0 inv_end=86.0247
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.14 trade=0.0/0.0 worst=0.0 events=2753 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.71 trade=-0.991975/-0.991975 worst=-12.380664 events=30 days=14.0 inv_end=131.05
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.
