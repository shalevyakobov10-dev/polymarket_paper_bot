# Paper session (paper only, no orders)

- started: 2026-12-13T18:26:18+00:00
- finished: 2026-12-13T23:56:39.232056+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49146480650

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.3878000921804700000000000
- cash: 965.3075253312429700000000000
- open_positions: 2
- closed_positions: 176
- closed_net_pnl: -9.683673351257030000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9621
- perf_closed_trades: 176
- perf_winning_trades: 55
- perf_losing_trades: 121
- perf_win_rate_pct: 31.25
- perf_profit_factor: 0.6798
- perf_net_expectancy_per_closed_trade: -0.055021
- perf_net_closed_pnl_after_fees_and_funding: -9.683673351257030000000000006
- perf_total_fees_paid: 4.3906439110
- perf_funding_paid: 0.06448144025703
- perf_out_of_sample_validated: False
- event_counts: CLOSED=176, ENTRY_BLOCKED=117408, FUNDING_SETTLED=344, NO_SIGNAL=10188, PAPER_POSITION_OPENED=178
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=114985, max_open_positions=2404, spread_too_wide=19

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
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7944
- history_rows: 391064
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
- updated_at: 2026-12-13T23:56:29.618207+00:00
- started_at: 2026-12-13T18:26:20.459680+00:00
- last_cycle_at: 2026-12-13T23:52:28.229797+00:00
- last_success_at: 2026-12-13T23:52:29.608548+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 294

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
- last_success_at: 2026-12-13T23:56:24.360391+00:00
- seconds_since_success: 14.9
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
- updated_at: 2026-12-13T23:56:24.357087+00:00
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
- last_heartbeat_at: 2026-12-13T23:56:31.914499+00:00
- last_success_at: 2026-12-13T23:56:31.911924+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7944
- history_rows: 391064
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 12
- markets_with_verified_fee_schedule: 3
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 405
- net_pnl_total: -22.2475
- gross_pnl_total: -11.9281
- entry_fees_total: 5.0497
- funding_total: 0.2226
- mean_net_per_trade: -0.05493
- stdev_net_per_trade: 0.38762
- t_stat_mean_net: -2.852
- mean_net_ci95_approx: [-0.09268, -0.01718]
- ci95_lower_above_zero: False
- win_rate_pct: 33.09
- avg_win: 0.3742
- avg_loss: -0.2671
- payoff_ratio: 1.401
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.7
- by_side: LONG: n=206 net=-14.0635 win%=32.5; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=270 net=-67.3332 win%=0.0; take_profit: n=135 net=45.0856 win%=99.3
- by_symbol: MU-USD: n=133 net=-9.2682 win%=34.6; SKHY-USD: n=112 net=-3.0312 win%=35.7; SKHYNIX-USD: n=87 net=-8.742 win%=25.3; SPCX-USD: n=73 net=-1.2062 win%=35.6
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-12T11:46:58.398908+00:00
- last_capture_at: 2026-12-13T23:56:31.817704+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=4, net_closed_pnl_after_fees_and_funding=-1.06708831664375, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.61807630798125 pf=0.0000 dd%=0.0775 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=2 net=-0.44901200866250 pf=0.0000 dd%=0.0449 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=0 net=0 pf=None dd%=0.0031 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2076 (failed 0), every 300.0s, 13 events / 156 books in the last round (6.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-13T23:56:22.834242+00:00
- complement_buy: observations=87709 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2368
- complement_sell: observations=87708 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2368
- set_buy: observations=2556 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2046 gross>0=22 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=20889 mean_spread=0.00481 mean_fee/share@mid=0.00044 mean_top5_depth_usd=2835.05
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=9406 mean_spread=0.00319 mean_fee/share@mid=0.00053 mean_top5_depth_usd=196552.68
- spread[none]: books=2368 mean_spread=0.0098 mean_fee/share@mid=0.0 mean_top5_depth_usd=20074.94
- spread[politics_elections_fees]: books=30069 mean_spread=0.00178 mean_fee/share@mid=0.00141 mean_top5_depth_usd=6772.23
- spread[politics_fees]: books=1316 mean_spread=0.00405 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1358.28
- spread[sports_fees_v3]: books=12647 mean_spread=0.12408 mean_fee/share@mid=0.01007 mean_top5_depth_usd=115162.28
- spread[tech_fees]: books=866 mean_spread=0.00962 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9844.88
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=518, market_unusable=1126287, no_liquidity_on_a_leg=154983, set_augmented_event=12115, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=27474
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=820 outcomes={'gap': 300, 'stop': 358, 'take': 150, 'open_at_end': 12} take_rate=0.2953 (zero-edge 0.3333, z=-1.82) gross_mean_bps=-12.799 slippage_bps=4.53 | net bps/trade fee 4bps: mean -25.333 t=-4.99 n=508; fee 5bps: mean -27.333 t=-5.39 n=508
- overall contrarian: trades=828 outcomes={'gap': 301, 'stop': 374, 'take': 141, 'open_at_end': 12} take_rate=0.2738 (zero-edge 0.3333, z=-2.87) gross_mean_bps=-16.987 slippage_bps=4.12 | net bps/trade fee 4bps: mean -29.106 t=-5.91 n=515; fee 5bps: mean -31.106 t=-6.31 n=515
- category commodity: momentum: n=58 take=0.2759 net@4bps=-29.289 (t=-1.95); contrarian: n=66 take=0.2879 net@4bps=-26.461 (t=-1.91)
- category crypto: momentum: n=222 take=0.2568 net@4bps=-32.585 (t=-4.46); contrarian: n=200 take=0.315 net@4bps=-18.279 (t=-2.21)
- category equity: momentum: n=213 take=0.3427 net@4bps=-16.33 (t=-1.98); contrarian: n=230 take=0.2435 net@4bps=-37.332 (t=-5.22)
- category index: momentum: n=15 take=0.2667 net@4bps=-30.568 (t=-1.08); contrarian: n=19 take=0.1579 net@4bps=-52.691 (t=-2.53)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15487 trades=25 take=0.125 net=-62.654 (n=8)
  - SILVER-USD [commodity] spread=1.99 slip=0.91 thin=0.0 snaps=15486 trades=54 take=0.3611 net=-11.757 (n=36)
  - WTIOIL-USD [commodity] spread=4.31 slip=2.21 thin=0.0 snaps=15487 trades=31 take=0.1429 net=-55.305 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15486 trades=74 take=0.2857 net=-22.411 (n=49)
  - ETH-USD [crypto] spread=0.69 slip=0.34 thin=0.0 snaps=15485 trades=68 take=0.2093 net=-43.043 (n=43)
  - HYPE-USD [crypto] spread=3.2 slip=1.52 thin=0.0 snaps=15485 trades=98 take=0.3056 net=-20.695 (n=72)
  - SOL-USD [crypto] spread=2.95 slip=1.35 thin=0.0 snaps=15485 trades=84 take=0.2069 net=-48.188 (n=58)
  - MU-USD [equity] spread=2.58 slip=2.22 thin=0.0 snaps=15116 trades=96 take=0.3492 net=-16.135 (n=63)
  - SKHY-USD [equity] spread=6.41 slip=3.13 thin=0.0 snaps=15147 trades=98 take=0.3387 net=-16.421 (n=62)
  - SKHYNIX-USD [equity] spread=6.77 slip=3.36 thin=0.0 snaps=14876 trades=86 take=0.3673 net=-14.937 (n=49)
  - SPCX-USD [equity] spread=0.76 slip=1.5 thin=0.0 snaps=15486 trades=62 take=0.3077 net=-18.247 (n=39)
  - NAS100-USD [index] spread=0.76 slip=0.67 thin=0.0 snaps=15487 trades=33 take=0.2857 net=-26.093 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15487 trades=11 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.114 bps (t=0.32, n=6349); basis slope on next move 0.03184 (t=2.07, n=19994)
- drift 15m: after a momentum signal the signed forward move is mean -1.185 bps (t=-1.46, n=3252); basis slope on next move -0.03106 (t=-0.73, n=7219)
- drift 60m: after a momentum signal the signed forward move is mean -1.527 bps (t=-0.64, n=1114); basis slope on next move -0.16845 (t=-1.02, n=1841)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=782 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-13T23:56:22.838486+00:00
- estimated daily return on the capital tied up (reward only): median 18.573%, best 1570.681%; markets >= 0.5%/day: 121, >= 2%/day: 104
- skipped: book_unavailable=1, one_sided_or_crossed_book=23
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat's Marvel marathon peak viewers be between 150,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=18.204 range=0.0 over 0.0h n=1
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=289 v=4.5c min=20 capital=$19 reward=$10.25 ret=456.295% cover=6.289 range=0.359 over 35.57h n=53
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Sunderland AFC vs. Nottingham Forest FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$5400.00 ret=242.071% cover=9.31 range=0.3595 over 1.0h n=7
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Brighton & Hove Albion FC vs. Everton FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$126.97 ret=132.266% cover=2.116 range=0.285 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=20 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -79.38 USD + reward +4691.73 USD = +4612.34 USD (median market 1.8043, median return 0.009447)
  - trading alone, markets pooled per day: mean -79.38 USD/day (t=-1.02, worst day -1165.64, 15 days) on 5432 USD tied up
  - without the biggest reward estimate (Spread: 49ers (-5.5): 3703.39 USD/day = 79% of all reward): trading -75.37 + reward +988.33 = +912.97 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -80.20 USD + reward +4691.73 USD = +4611.52 USD (median market 1.8043, median return 0.009447)
  - trading alone, markets pooled per day: mean -80.20 USD/day (t=-1.03, worst day -1165.64, 15 days) on 5432 USD tied up
  - without the biggest reward estimate (Spread: 49ers (-5.5): 3703.39 USD/day = 79% of all reward): trading -76.19 + reward +988.33 = +912.14 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Spread: 49ers (-5.5) | n=1000 reward=3703.39 trade=-4.015475/-4.015475 worst=-59.701137 events=431 days=14.0 inv_end=2004.8564
  - Spread: Seahawks (-9.5) | n=1000 reward=539.55 trade=-60.51679/-60.51679 worst=-866.249216 events=336 days=14.0 inv_end=2134.4959
  - Rams vs. 49ers: O/U 46.5 | n=1000 reward=445.38 trade=-17.716265/-17.716265 worst=-268.56071 events=283 days=14.0 inv_end=2061.0484
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.13 trade=3.122101/3.122101 worst=-15.330005 events=4631 days=14.0 inv_end=343.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=1.11 trade=1.472361/1.472361 worst=0.0 events=150 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.45 trade=1.427092/1.427092 worst=0.0 events=100 days=14.0 inv_end=101.7922
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.609316/1.609316 worst=0.0 events=551 days=14.0 inv_end=400.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.16 trade=0.0/0.0 worst=0.0 events=735 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.68 trade=-1.004874/-1.004874 worst=-12.380664 events=96 days=14.0 inv_end=96.83
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.16 trade=-0.533026/-1.356026 worst=-47.204941 events=4797 days=14.0 inv_end=572.8566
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
