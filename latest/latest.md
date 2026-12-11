# Paper session (paper only, no orders)

- started: 2026-12-10T22:11:18+00:00
- finished: 2026-12-11T03:41:42.287790+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48659097148

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 993.8680795948419900000000000
- cash: 956.4770905948419900000000000
- open_positions: 3
- closed_positions: 126
- closed_net_pnl: -6.162780599158010000000000012
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.6141
- perf_closed_trades: 126
- perf_winning_trades: 40
- perf_losing_trades: 86
- perf_win_rate_pct: 31.75
- perf_profit_factor: 0.7115
- perf_net_expectancy_per_closed_trade: -0.048911
- perf_net_closed_pnl_after_fees_and_funding: -6.162780599158010000000000012
- perf_total_fees_paid: 3.1429057500
- perf_funding_paid: 0.01781084915801
- perf_out_of_sample_validated: False
- event_counts: CLOSED=126, ENTRY_BLOCKED=50930, FUNDING_SETTLED=147, NO_SIGNAL=3601, PAPER_POSITION_OPENED=129
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=49182, max_open_positions=1730, spread_too_wide=18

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
- snapshots_inserted_total: 7582
- history_rows: 296536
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
- updated_at: 2026-12-11T03:41:28.525889+00:00
- started_at: 2026-12-10T22:11:20.224289+00:00
- last_cycle_at: 2026-12-11T03:38:56.481747+00:00
- last_success_at: 2026-12-11T03:38:58.517434+00:00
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
- last_success_at: 2026-12-11T03:41:00.449932+00:00
- seconds_since_success: 41.8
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
- updated_at: 2026-12-11T03:41:00.445971+00:00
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
- last_heartbeat_at: 2026-12-11T03:41:20.786085+00:00
- last_success_at: 2026-12-11T03:41:20.783617+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7582
- history_rows: 296536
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
- closed_trades: 355
- net_pnl_total: -18.7266
- gross_pnl_total: -9.7016
- entry_fees_total: 4.4268
- funding_total: 0.1759
- mean_net_per_trade: -0.05275
- stdev_net_per_trade: 0.3999
- t_stat_mean_net: -2.485
- mean_net_ci95_approx: [-0.09435, -0.01115]
- ci95_lower_above_zero: False
- win_rate_pct: 33.52
- avg_win: 0.3763
- avg_loss: -0.2691
- payoff_ratio: 1.398
- max_drawdown_of_closed_sequence: 18.8505
- median_hold_minutes: 43.9
- by_side: SHORT: n=184 net=-4.7754 win%=35.9; LONG: n=171 net=-13.9512 win%=31.0
- by_close_reason: stop_loss: n=235 net=-58.4524 win%=0.0; take_profit: n=120 net=39.7258 win%=99.2
- by_symbol: MU-USD: n=118 net=-8.3605 win%=34.7; SKHY-USD: n=99 net=-1.5727 win%=37.4; SKHYNIX-USD: n=78 net=-7.6128 win%=25.6; SPCX-USD: n=60 net=-1.1807 win%=35.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-09T15:50:51.046207+00:00
- last_capture_at: 2026-12-11T03:41:20.710151+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.304317252161790000000000000, profit_factor=0.2151409930206779880158371647, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.46927896333054 pf=0.0000 dd%=0.0647 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=-0.6996638845687500000000000000 pf=0.0000 dd%=0.0700 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.13537440426250 pf=0.7254 dd%=0.0349 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1272 (failed 0), every 300.0s, 7 events / 160 books in the last round (9.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-11T03:41:22.884895+00:00
- complement_buy: observations=52649 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1183
- complement_sell: observations=52649 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1183
- set_buy: observations=1822 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1312 gross>0=6 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=9283 mean_spread=0.00481 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2025.73
- spread[culture_fees]: books=9447 mean_spread=0.01008 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1705.46
- spread[economics_fees]: books=5936 mean_spread=0.00232 mean_fee/share@mid=0.00036 mean_top5_depth_usd=126081.05
- spread[none]: books=1183 mean_spread=0.00441 mean_fee/share@mid=0.0 mean_top5_depth_usd=29740.95
- spread[politics_elections_fees]: books=21098 mean_spread=0.00196 mean_fee/share@mid=0.00148 mean_top5_depth_usd=8028.4
- spread[politics_fees]: books=1161 mean_spread=0.00347 mean_fee/share@mid=0.00034 mean_top5_depth_usd=1228.08
- spread[sports_fees_v3]: books=3281 mean_spread=0.06097 mean_fee/share@mid=0.0093 mean_top5_depth_usd=130275.4
- spread[tech_fees]: books=718 mean_spread=0.01005 mean_fee/share@mid=0.00912 mean_top5_depth_usd=10225.9
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=217, market_unusable=694822, no_liquidity_on_a_leg=97486, set_augmented_event=6247, set_book_missing_or_unusable=6, set_incomplete_event=820, token_budget=15813
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1132 outcomes={'gap': 310, 'stop': 547, 'open_at_end': 13, 'take': 261, 'timeout': 1} take_rate=0.323 (zero-edge 0.3333, z=-0.62) gross_mean_bps=-5.708 slippage_bps=6.03 | net bps/trade fee 4bps: mean -19.737 t=-4.7 n=809; fee 5bps: mean -21.737 t=-5.17 n=809
- overall contrarian: trades=1142 outcomes={'gap': 314, 'stop': 573, 'take': 241, 'open_at_end': 13, 'timeout': 1} take_rate=0.2961 (zero-edge 0.3333, z=-2.26) gross_mean_bps=-12.548 slippage_bps=4.49 | net bps/trade fee 4bps: mean -25.04 t=-6.16 n=815; fee 5bps: mean -27.04 t=-6.65 n=815
- category commodity: momentum: n=57 take=0.2632 net@4bps=-31.923 (t=-2.14); contrarian: n=60 take=0.2667 net@4bps=-30.653 (t=-2.15)
- category crypto: momentum: n=469 take=0.3177 net@4bps=-21.301 (t=-3.84); contrarian: n=458 take=0.3384 net@4bps=-14.74 (t=-2.6)
- category equity: momentum: n=268 take=0.3521 net@4bps=-12.882 (t=-1.74); contrarian: n=280 take=0.2401 net@4bps=-39.254 (t=-6.08)
- category index: momentum: n=15 take=0.2 net@4bps=-47.019 (t=-1.82); contrarian: n=17 take=0.1765 net@4bps=-48.607 (t=-2.1)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15548 trades=27 take=0.1 net=-66.583 (n=10)
  - SILVER-USD [commodity] spread=2.17 slip=1.08 thin=0.0 snaps=15548 trades=54 take=0.3824 net=-6.867 (n=34)
  - WTIOIL-USD [commodity] spread=4.72 slip=2.38 thin=0.0 snaps=15548 trades=30 take=0.0769 net=-70.792 (n=13)
  - BTC-USD [crypto] spread=0.21 slip=0.18 thin=0.0 snaps=15548 trades=139 take=0.2982 net=-22.471 (n=114)
  - ETH-USD [crypto] spread=0.7 slip=0.46 thin=0.0 snaps=15547 trades=126 take=0.3267 net=-17.734 (n=101)
  - HYPE-USD [crypto] spread=3.78 slip=1.76 thin=0.0 snaps=15546 trades=165 take=0.3475 net=-13.986 (n=141)
  - SOL-USD [crypto] spread=4.05 slip=1.98 thin=0.0 snaps=15547 trades=138 take=0.292 net=-32.435 (n=113)
  - MU-USD [equity] spread=2.17 slip=1.38 thin=0.0 snaps=15011 trades=106 take=0.3649 net=-8.291 (n=74)
  - SKHY-USD [equity] spread=6.14 slip=3.09 thin=0.0 snaps=14959 trades=115 take=0.3158 net=-22.528 (n=76)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.29 thin=0.0 snaps=14555 trades=115 take=0.3333 net=-20.471 (n=73)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15547 trades=68 take=0.4222 net=8.172 (n=45)
  - NAS100-USD [index] spread=0.75 slip=0.46 thin=0.0 snaps=15548 trades=36 take=0.2143 net=-43.718 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15548 trades=13 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.252 bps (t=0.63, n=8234); basis slope on next move 0.01947 (t=1.37, n=20178)
- drift 15m: after a momentum signal the signed forward move is mean -0.554 bps (t=-0.63, n=3944); basis slope on next move -0.05115 (t=-1.23, n=7209)
- drift 60m: after a momentum signal the signed forward move is mean -6.758 bps (t=-2.3, n=1266); basis slope on next move -0.27725 (t=-1.89, n=1832)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=374 (failed 0), markets scored=96, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-11T03:41:22.871599+00:00
- estimated daily return on the capital tied up (reward only): median 1.269%, best 1887.244%; markets >= 0.5%/day: 67, >= 2%/day: 41
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$500.00 ret=1752.924% cover=10000.0 range=0.43 over 9.81h n=60
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 10), quote at 0.5 x max spread
- trade fetch: requests=23 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 10/10 markets; per day: trading -54.32 USD + reward +667.89 USD = +613.57 USD (median market 1.4515, median return 0.009091)
  - trading alone, markets pooled per day: mean -54.32 USD/day (t=-0.89, worst day -905.14, 15 days) on 3316 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 500.00 USD/day = 75% of all reward): trading -54.20 + reward +167.89 = +113.69 USD/day over 9 markets
- touch: net positive in 10/10 markets; per day: trading -59.49 USD + reward +667.89 USD = +608.40 USD (median market 1.4515, median return 0.007864)
  - trading alone, markets pooled per day: mean -59.49 USD/day (t=-0.91, worst day -970.34, 15 days) on 3316 USD tied up
  - without the biggest reward estimate (Will Kai Cenat finish his Marvel movie marathon by December : 500.00 USD/day = 75% of all reward): trading -59.36 + reward +167.89 = +108.52 USD/day over 9 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Kai Cenat finish his Marvel movie marathon by December 11 | n=20 reward=500.00 trade=-0.123929/-0.123929 worst=-2.655303 events=57 days=14.0 inv_end=20.0
  - Spread: Vikings (-4.5) | n=1000 reward=131.22 trade=-36.534532/-36.534532 worst=-548.426218 events=588 days=14.0 inv_end=1951.3752
  - Vikings vs. Patriots | n=1000 reward=34.72 trade=-23.545057/-27.891463 worst=-364.341862 events=1987 days=14.0 inv_end=2356.9038
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.45 trade=3.225159/2.402159 worst=-17.665889 events=3719 days=14.0 inv_end=372.8566
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.28 trade=1.520702/1.520702 worst=0.0 events=574 days=14.0 inv_end=400.0
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.49 trade=0.60823/0.60823 worst=-8.926555 events=2882 days=14.0 inv_end=600.0
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.24 trade=0.581272/0.581272 worst=-16.013235 events=3704 days=14.0 inv_end=497.2504
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.18 trade=0.0/0.0 worst=0.0 events=776 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.21 trade=-0.051011/-0.051011 worst=-1.458824 events=62 days=14.0 inv_end=20.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.09 trade=0.0/0.0 worst=0.0 events=2824 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- selected now; left out: {'pool_out_of_range': 45, 'low_volume': 247, 'volatile_or_unknown_day_change': 149, 'beyond_prefilter_cap': 99, 'ends_soon': 18, 'mid_out_of_range': 9, 'not_in_top': 23}
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
