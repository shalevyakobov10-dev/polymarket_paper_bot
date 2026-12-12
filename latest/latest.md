# Paper session (paper only, no orders)

- started: 2026-12-12T13:55:07+00:00
- finished: 2026-12-12T19:25:32.629760+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48982119995

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.5992254291096700000000000
- cash: 952.9298962817909200000000000
- open_positions: 3
- closed_positions: 171
- closed_net_pnl: -9.722502927709080000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9410
- perf_closed_trades: 171
- perf_winning_trades: 53
- perf_losing_trades: 118
- perf_win_rate_pct: 30.99
- perf_profit_factor: 0.6709
- perf_net_expectancy_per_closed_trade: -0.056857
- perf_net_closed_pnl_after_fees_and_funding: -9.722502927709080000000000006
- perf_total_fees_paid: 4.2659806165
- perf_funding_paid: 0.04477531120908
- perf_out_of_sample_validated: False
- event_counts: CLOSED=171, ENTRY_BLOCKED=89910, FUNDING_SETTLED=262, NO_SIGNAL=7176, PAPER_POSITION_OPENED=174
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=87522, max_open_positions=2369, spread_too_wide=19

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
- markets_loaded_last_cycle: 6
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7676
- history_rows: 351590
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
- updated_at: 2026-12-12T19:25:25.101994+00:00
- started_at: 2026-12-12T13:55:08.514999+00:00
- last_cycle_at: 2026-12-12T19:21:53.136191+00:00
- last_success_at: 2026-12-12T19:21:55.093132+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 6
- market_universe_discovered_last_cycle: 299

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
- last_success_at: 2026-12-12T19:25:29.647175+00:00
- seconds_since_success: 3.0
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
- updated_at: 2026-12-12T19:25:29.641844+00:00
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
- last_heartbeat_at: 2026-12-12T19:25:15.345208+00:00
- last_success_at: 2026-12-12T19:25:15.341700+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7676
- history_rows: 351590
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
- closed_trades: 400
- net_pnl_total: -22.2864
- gross_pnl_total: -12.1113
- entry_fees_total: 4.9875
- funding_total: 0.2029
- mean_net_per_trade: -0.05572
- stdev_net_per_trade: 0.38858
- t_stat_mean_net: -2.868
- mean_net_ci95_approx: [-0.0938, -0.01763]
- ci95_lower_above_zero: False
- win_rate_pct: 33.0
- avg_win: 0.3743
- avg_loss: -0.2675
- payoff_ratio: 1.399
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.1
- by_side: LONG: n=201 net=-14.1023 win%=32.3; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=267 net=-66.637 win%=0.0; take_profit: n=133 net=44.3507 win%=99.2
- by_symbol: MU-USD: n=131 net=-9.4388 win%=34.4; SKHY-USD: n=111 net=-3.3665 win%=35.1; SKHYNIX-USD: n=86 net=-8.5057 win%=25.6; SPCX-USD: n=72 net=-0.9753 win%=36.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-11T07:22:43.641153+00:00
- last_capture_at: 2026-12-12T19:25:15.179091+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=3, net_closed_pnl_after_fees_and_funding=-0.6743206088170900000000000017, profit_factor=0E+28, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.6743206088170900000000000017 pf=0.0000 dd%=0.1322 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=0 net=0 pf=None dd%=0.0279 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=0 net=0 pf=None dd%=0.0118 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1741 (failed 0), every 300.0s, 10 events / 160 books in the last round (7.6s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-12T19:25:10.319567+00:00
- complement_buy: observations=73640 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1744
- complement_sell: observations=73640 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1744
- set_buy: observations=2271 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1761 gross>0=21 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=17678 mean_spread=0.00504 mean_fee/share@mid=0.00045 mean_top5_depth_usd=2842.63
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=8106 mean_spread=0.00296 mean_fee/share@mid=0.00049 mean_top5_depth_usd=150863.73
- spread[none]: books=1744 mean_spread=0.00736 mean_fee/share@mid=0.0 mean_top5_depth_usd=25777.69
- spread[politics_elections_fees]: books=25005 mean_spread=0.00188 mean_fee/share@mid=0.00147 mean_top5_depth_usd=7560.42
- spread[politics_fees]: books=1205 mean_spread=0.00384 mean_fee/share@mid=0.00038 mean_top5_depth_usd=1232.34
- spread[sports_fees_v3]: books=8997 mean_spread=0.0975 mean_fee/share@mid=0.00994 mean_top5_depth_usd=130507.27
- spread[tech_fees]: books=758 mean_spread=0.00999 mean_fee/share@mid=0.0091 mean_top5_depth_usd=9948.11
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=333, market_unusable=935994, no_liquidity_on_a_leg=130216, set_augmented_event=9680, set_book_missing_or_unusable=6, set_incomplete_event=978, token_budget=22491
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=995 outcomes={'gap': 331, 'stop': 458, 'take': 199, 'open_at_end': 7} take_rate=0.3029 (zero-edge 0.3333, z=-1.66) gross_mean_bps=-10.614 slippage_bps=8.01 | net bps/trade fee 4bps: mean -26.625 t=-5.29 n=657; fee 5bps: mean -28.625 t=-5.69 n=657
- overall contrarian: trades=999 outcomes={'gap': 334, 'stop': 474, 'take': 184, 'open_at_end': 7} take_rate=0.2796 (zero-edge 0.3333, z=-2.92) gross_mean_bps=-16.222 slippage_bps=4.93 | net bps/trade fee 4bps: mean -29.156 t=-6.51 n=658; fee 5bps: mean -31.156 t=-6.96 n=658
- category commodity: momentum: n=71 take=0.2535 net@4bps=-33.593 (t=-2.59); contrarian: n=75 take=0.2933 net@4bps=-24.256 (t=-1.87)
- category crypto: momentum: n=284 take=0.2711 net@4bps=-31.228 (t=-4.65); contrarian: n=265 take=0.3283 net@4bps=-15.52 (t=-2.16)
- category equity: momentum: n=286 take=0.3497 net@4bps=-19.893 (t=-2.27); contrarian: n=298 take=0.2416 net@4bps=-40.819 (t=-6.18)
- category index: momentum: n=16 take=0.25 net@4bps=-34.332 (t=-1.28); contrarian: n=20 take=0.15 net@4bps=-54.416 (t=-2.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15482 trades=32 take=0.0833 net=-69.79 (n=12)
  - SILVER-USD [commodity] spread=2.05 slip=0.91 thin=0.0 snaps=15482 trades=62 take=0.35 net=-13.797 (n=40)
  - WTIOIL-USD [commodity] spread=4.42 slip=2.33 thin=0.0 snaps=15482 trades=38 take=0.1579 net=-52.407 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.13 thin=0.0 snaps=15482 trades=93 take=0.2647 net=-28.661 (n=68)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15481 trades=78 take=0.2692 net=-29.376 (n=52)
  - HYPE-USD [crypto] spread=3.36 slip=1.64 thin=0.0 snaps=15480 trades=117 take=0.3043 net=-23.578 (n=92)
  - SOL-USD [crypto] spread=3.38 slip=1.53 thin=0.0 snaps=15481 trades=98 take=0.2361 net=-44.765 (n=72)
  - MU-USD [equity] spread=2.21 slip=1.66 thin=0.0 snaps=15108 trades=113 take=0.3625 net=-11.38 (n=80)
  - SKHY-USD [equity] spread=6.23 slip=3.1 thin=0.0 snaps=15218 trades=119 take=0.35 net=-33.868 (n=80)
  - SKHYNIX-USD [equity] spread=6.71 slip=3.22 thin=0.0 snaps=14859 trades=111 take=0.3382 net=-22.175 (n=68)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15481 trades=83 take=0.3448 net=-9.682 (n=58)
  - NAS100-USD [index] spread=0.39 slip=0.41 thin=0.0 snaps=15482 trades=37 take=0.2667 net=-30.406 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15482 trades=14 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.198 bps (t=0.58, n=7854); basis slope on next move 0.0114 (t=0.72, n=20077)
- drift 15m: after a momentum signal the signed forward move is mean -0.915 bps (t=-1.18, n=3914); basis slope on next move -0.05441 (t=-1.21, n=7226)
- drift 60m: after a momentum signal the signed forward move is mean -0.928 bps (t=-0.39, n=1297); basis slope on next move -0.24096 (t=-1.37, n=1841)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=612 (failed 0), markets scored=139, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-12T19:25:10.355119+00:00
- estimated daily return on the capital tied up (reward only): median 8.298%, best 1887.244%; markets >= 0.5%/day: 110, >= 2%/day: 83
- skipped: book_unavailable=1, one_sided_or_crossed_book=16
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 8:29 P | pool=500 v=6.5c min=20 capital=$19 reward=$2.85 ret=1269.361% cover=56.993 range=0.497 over 11.32h n=69
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$5.85 ret=1170.525% cover=117.042 range=0.665 over 21.31h n=129
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=289 v=4.5c min=20 capital=$19 reward=$10.25 ret=456.295% cover=6.289 range=0.359 over 35.57h n=53
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 11), quote at 0.5 x max spread
- trade fetch: requests=26 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/11 markets; per day: trading -147.25 USD + reward +12983.46 USD = +12836.21 USD (median market 1.0547, median return 0.005465)
  - trading alone, markets pooled per day: mean -147.25 USD/day (t=-0.97, worst day -2266.31, 15 days) on 3940 USD tied up
  - without the biggest reward estimate (Will Manchester City FC win on 2026-12-12?: 6300.00 USD/day = 48% of all reward): trading -75.22 + reward +6683.46 = +6608.24 USD/day over 10 markets
- touch: net positive in 9/11 markets; per day: trading -148.07 USD + reward +12983.46 USD = +12835.38 USD (median market 0.695, median return 0.003639)
  - trading alone, markets pooled per day: mean -148.07 USD/day (t=-0.98, worst day -2266.31, 15 days) on 3940 USD tied up
  - without the biggest reward estimate (Will Manchester City FC win on 2026-12-12?: 6300.00 USD/day = 48% of all reward): trading -76.05 + reward +6683.46 = +6607.41 USD/day over 10 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Manchester City FC vs. Chelsea FC end in a draw? | n=1000 reward=6300.00 trade=-11.860581/-11.860581 worst=-177.908708 events=1407 days=14.0 inv_end=114.4583
  - Will Manchester City FC win on 2026-12-12? | n=1000 reward=6300.00 trade=-72.027154/-72.027154 worst=-1079.008799 events=2711 days=14.0 inv_end=2085.8229
  - Will Chelsea FC win on 2026-12-12? | n=1000 reward=380.17 trade=-66.701495/-66.701495 worst=-1003.611904 events=3196 days=14.0 inv_end=2056.1974
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.32 trade=2.580758/2.580758 worst=-16.013235 events=4248 days=14.0 inv_end=338.6804
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.14 trade=1.591001/1.591001 worst=0.0 events=592 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.67 trade=0.389737/-0.433263 worst=-47.204941 events=4475 days=14.0 inv_end=572.8566
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=1.89 trade=-1.194155/-1.194155 worst=-15.962034 events=99 days=14.0 inv_end=362.5638
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.25 trade=0.0/0.0 worst=0.0 events=768 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=66 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.01 trade=-0.023665/-0.023665 worst=-1.458824 events=183 days=14.0 inv_end=20.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
