# Paper session (paper only, no orders)

- started: 2026-12-13T12:42:52+00:00
- finished: 2026-12-13T18:13:17.481446+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49110460856

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.5036348213081700000000000
- cash: 953.3821909018971700000000000
- open_positions: 3
- closed_positions: 174
- closed_net_pnl: -9.216543696602830000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9505
- perf_closed_trades: 174
- perf_winning_trades: 55
- perf_losing_trades: 119
- perf_win_rate_pct: 31.61
- perf_profit_factor: 0.6904
- perf_net_expectancy_per_closed_trade: -0.052969
- perf_net_closed_pnl_after_fees_and_funding: -9.216543696602830000000000006
- perf_total_fees_paid: 4.3410929650
- perf_funding_paid: 0.05526673160283
- perf_out_of_sample_validated: False
- event_counts: CLOSED=174, ENTRY_BLOCKED=111819, FUNDING_SETTLED=330, NO_SIGNAL=9588, PAPER_POSITION_OPENED=177
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=109414, max_open_positions=2386, spread_too_wide=19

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
- snapshots_inserted_total: 7904
- history_rows: 383120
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
- updated_at: 2026-12-13T18:13:16.015560+00:00
- started_at: 2026-12-13T12:42:56.362847+00:00
- last_cycle_at: 2026-12-13T18:09:44.127760+00:00
- last_success_at: 2026-12-13T18:09:45.943370+00:00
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
- last_success_at: 2026-12-13T18:13:00.306615+00:00
- seconds_since_success: 17.2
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
- updated_at: 2026-12-13T18:13:00.302543+00:00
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
- last_heartbeat_at: 2026-12-13T18:13:09.681784+00:00
- last_success_at: 2026-12-13T18:13:09.678618+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7904
- history_rows: 383120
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
- closed_trades: 403
- net_pnl_total: -21.7804
- gross_pnl_total: -11.5197
- entry_fees_total: 5.0249
- funding_total: 0.2134
- mean_net_per_trade: -0.05405
- stdev_net_per_trade: 0.38838
- t_stat_mean_net: -2.794
- mean_net_ci95_approx: [-0.09196, -0.01613]
- ci95_lower_above_zero: False
- win_rate_pct: 33.25
- avg_win: 0.3742
- avg_loss: -0.2674
- payoff_ratio: 1.4
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.5
- by_side: LONG: n=204 net=-13.5963 win%=32.8; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=268 net=-66.866 win%=0.0; take_profit: n=135 net=45.0856 win%=99.3
- by_symbol: MU-USD: n=133 net=-9.2682 win%=34.6; SKHY-USD: n=112 net=-3.0312 win%=35.7; SKHYNIX-USD: n=86 net=-8.5057 win%=25.6; SPCX-USD: n=72 net=-0.9753 win%=36.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-12T06:06:28.908082+00:00
- last_capture_at: 2026-12-13T18:13:09.549978+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=5, closed_trades=0, net_closed_pnl_after_fees_and_funding=0, profit_factor=None, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0106 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0199 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=0 net=0 pf=None dd%=0.0159 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2009 (failed 0), every 300.0s, 10 events / 160 books in the last round (8.3s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-13T18:12:58.025561+00:00
- complement_buy: observations=85306 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2175
- complement_sell: observations=85305 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2175
- set_buy: observations=2495 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1985 gross>0=21 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=19577 mean_spread=0.00492 mean_fee/share@mid=0.00044 mean_top5_depth_usd=2830.37
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=9116 mean_spread=0.00315 mean_fee/share@mid=0.00052 mean_top5_depth_usd=185195.08
- spread[none]: books=2175 mean_spread=0.00971 mean_fee/share@mid=0.0 mean_top5_depth_usd=21307.76
- spread[politics_elections_fees]: books=30069 mean_spread=0.00178 mean_fee/share@mid=0.00141 mean_top5_depth_usd=6772.23
- spread[politics_fees]: books=1298 mean_spread=0.00408 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1256.38
- spread[sports_fees_v3]: books=12121 mean_spread=0.12053 mean_fee/share@mid=0.01013 mean_top5_depth_usd=118894.59
- spread[tech_fees]: books=802 mean_spread=0.00968 mean_fee/share@mid=0.00878 mean_top5_depth_usd=10171.65
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=386, market_unusable=1053658, no_liquidity_on_a_leg=149411, set_augmented_event=11470, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=26070
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=840 outcomes={'gap': 309, 'stop': 374, 'take': 152, 'open_at_end': 5} take_rate=0.289 (zero-edge 0.3333, z=-2.16) gross_mean_bps=-14.172 slippage_bps=4.65 | net bps/trade fee 4bps: mean -26.824 t=-5.42 n=526; fee 5bps: mean -28.824 t=-5.83 n=526
- overall contrarian: trades=844 outcomes={'gap': 309, 'stop': 381, 'take': 148, 'open_at_end': 6} take_rate=0.2798 (zero-edge 0.3333, z=-2.61) gross_mean_bps=-15.43 slippage_bps=4.0 | net bps/trade fee 4bps: mean -27.431 t=-5.61 n=529; fee 5bps: mean -29.431 t=-6.02 n=529
- category commodity: momentum: n=58 take=0.2759 net@4bps=-28.936 (t=-1.93); contrarian: n=69 take=0.2754 net@4bps=-29.293 (t=-2.2)
- category crypto: momentum: n=231 take=0.2597 net@4bps=-31.957 (t=-4.45); contrarian: n=212 take=0.3208 net@4bps=-16.671 (t=-2.08)
- category equity: momentum: n=222 take=0.3243 net@4bps=-20.677 (t=-2.6); contrarian: n=229 take=0.2533 net@4bps=-34.734 (t=-4.76)
- category index: momentum: n=15 take=0.2667 net@4bps=-30.568 (t=-1.08); contrarian: n=19 take=0.1579 net@4bps=-52.691 (t=-2.53)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15480 trades=26 take=0.1111 net=-65.049 (n=9)
  - SILVER-USD [commodity] spread=1.99 slip=0.91 thin=0.0 snaps=15479 trades=53 take=0.3714 net=-9.103 (n=35)
  - WTIOIL-USD [commodity] spread=4.32 slip=2.22 thin=0.0 snaps=15480 trades=31 take=0.1429 net=-55.305 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.12 thin=0.0 snaps=15479 trades=75 take=0.28 net=-24.202 (n=50)
  - ETH-USD [crypto] spread=0.69 slip=0.35 thin=0.0 snaps=15478 trades=71 take=0.1957 net=-46.148 (n=46)
  - HYPE-USD [crypto] spread=3.25 slip=1.52 thin=0.0 snaps=15479 trades=100 take=0.3243 net=-16.465 (n=74)
  - SOL-USD [crypto] spread=3.02 slip=1.39 thin=0.0 snaps=15478 trades=87 take=0.2131 net=-46.404 (n=61)
  - MU-USD [equity] spread=2.46 slip=2.08 thin=0.0 snaps=15109 trades=99 take=0.3182 net=-23.118 (n=66)
  - SKHY-USD [equity] spread=6.37 slip=3.12 thin=0.0 snaps=15125 trades=102 take=0.3231 net=-20.464 (n=65)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.27 thin=0.0 snaps=14972 trades=88 take=0.36 net=-16.855 (n=50)
  - SPCX-USD [equity] spread=0.76 slip=1.44 thin=0.0 snaps=15481 trades=64 take=0.2927 net=-21.749 (n=41)
  - NAS100-USD [index] spread=0.75 slip=0.57 thin=0.0 snaps=15480 trades=33 take=0.2857 net=-26.093 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15480 trades=11 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.13 bps (t=0.37, n=6570); basis slope on next move 0.03069 (t=1.99, n=20002)
- drift 15m: after a momentum signal the signed forward move is mean -1.169 bps (t=-1.48, n=3364); basis slope on next move -0.02446 (t=-0.55, n=7225)
- drift 60m: after a momentum signal the signed forward move is mean 0.204 bps (t=0.09, n=1148); basis slope on next move -0.17819 (t=-1.05, n=1853)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=748 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-13T18:12:58.038052+00:00
- estimated daily return on the capital tied up (reward only): median 7.786%, best 1570.681%; markets >= 0.5%/day: 116, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=19
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat's Marvel marathon peak viewers be between 150,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=18.204 range=0.0 over 0.0h n=1
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=289 v=4.5c min=20 capital=$19 reward=$10.25 ret=456.295% cover=6.289 range=0.359 over 35.57h n=53
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Sunderland AFC vs. Nottingham Forest FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$5400.00 ret=242.071% cover=9.31 range=0.3595 over 1.0h n=7
  - Liverpool FC vs. Leeds United FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$71.03 ret=234.689% cover=0.139 range=0.5745 over 1.5h n=10
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=12 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 12/12 markets; per day: trading -15.09 USD + reward +13124.97 USD = +13109.88 USD (median market 307.1194, median return 0.314995)
  - trading alone, markets pooled per day: mean -15.09 USD/day (t=-1.0, worst day -187.36, 15 days) on 11700 USD tied up
  - without the biggest reward estimate (Spread: Chiefs (-2.5): 4114.29 USD/day = 31% of all reward): trading -19.15 + reward +9010.69 = +8991.54 USD/day over 11 markets
- touch: net positive in 12/12 markets; per day: trading -13.47 USD + reward +13124.97 USD = +13111.51 USD (median market 307.1194, median return 0.314995)
  - trading alone, markets pooled per day: mean -13.47 USD/day (t=-0.96, worst day -167.72, 15 days) on 11700 USD tied up
  - without the biggest reward estimate (Spread: Chiefs (-2.5): 4114.29 USD/day = 31% of all reward): trading -17.52 + reward +9010.69 = +8993.17 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Spread: Chiefs (-2.5) | n=1000 reward=4114.29 trade=4.055874/4.055874 worst=-8.178964 events=218 days=14.0 inv_end=54.2003
  - Spread: Eagles (-2.5) | n=1000 reward=4114.29 trade=-0.787215/-0.668814 worst=-29.333827 events=173 days=14.0 inv_end=601.018
  - Spread: Texans (-3.5) | n=1000 reward=2286.66 trade=0.250101/0.250101 worst=-0.044615 events=99 days=14.0 inv_end=232.6257
  - Chiefs vs. Bengals | n=1000 reward=964.02 trade=-2.434298/-2.434298 worst=-39.65696 events=490 days=14.0 inv_end=2192.7349
  - Saints vs. Panthers | n=1000 reward=540.16 trade=-6.936841/-5.428289 worst=-103.587605 events=208 days=14.0 inv_end=1062.025
  - Colts vs. Eagles | n=1000 reward=376.78 trade=-1.785305/-1.785305 worst=-20.327132 events=221 days=14.0 inv_end=2527.7019
  - Bears vs. Dolphins | n=1000 reward=239.24 trade=-0.001199/-0.001199 worst=-4.894328 events=299 days=14.0 inv_end=1017.6408
  - Falcons vs. Browns | n=1000 reward=209.37 trade=-3.367897/-3.367897 worst=-44.399275 events=378 days=14.0 inv_end=1466.5944
  - Texans vs. Commanders | n=1000 reward=99.60 trade=-2.93904/-2.93904 worst=-48.295188 events=175 days=14.0 inv_end=529.5545
  - Broncos vs. Jets | n=1000 reward=78.46 trade=5.365285/5.365285 worst=-14.065848 events=510 days=14.0 inv_end=506.1066
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 1; verdict: collecting (1/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -207.79 USD/day (t=None), net with reward -126.37 USD/day (t=None, worst day -126.37); markets net positive 7/10
- touch: trading pooled -207.67 USD/day (t=None), net with reward -126.26 USD/day (t=None, worst day -126.26); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=9/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-102.0991/-102.0991 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-102.0991/-102.0991 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.2588/-5.2588 events=60
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=0.0/0.0 events=21
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=0.0/0.1142 events=10
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
