# Paper session (paper only, no orders)

- started: 2026-12-15T04:40:15+00:00
- finished: 2026-12-15T10:10:39.303457+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49464471220

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.4729041010221100000000000
- cash: 961.1703488578721100000000000
- open_positions: 3
- closed_positions: 23
- closed_net_pnl: -1.379501405127890000000000008
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1556
- perf_closed_trades: 23
- perf_winning_trades: 7
- perf_losing_trades: 16
- perf_win_rate_pct: 30.43
- perf_profit_factor: 0.6483
- perf_net_expectancy_per_closed_trade: -0.059978
- perf_net_closed_pnl_after_fees_and_funding: -1.379501405127890000000000008
- perf_total_fees_paid: 0.5735127075
- perf_funding_paid: -0.00168230237211
- perf_out_of_sample_validated: False
- event_counts: CLOSED=23, ENTRY_BLOCKED=16941, FUNDING_SETTLED=50, NO_SIGNAL=1233, PAPER_POSITION_OPENED=26
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=16379, max_open_positions=561, spread_too_wide=1

### event_paper_portfolio
- equity: 99.9182537
- cash: 98.05885652
- open_positions: 1
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: -0.14060282
- total_fees: 0.02135
- win_rate_pct: 50.0
- max_drawdown_pct: 0.14052011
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
- snapshots_inserted_total: 7873
- history_rows: 438168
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
- updated_at: 2026-12-15T10:10:34.946997+00:00
- started_at: 2026-12-15T04:40:16.537781+00:00
- last_cycle_at: 2026-12-15T10:06:33.501176+00:00
- last_success_at: 2026-12-15T10:06:34.935487+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 9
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
- last_success_at: 2026-12-15T10:10:23.886476+00:00
- seconds_since_success: 15.4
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
- updated_at: 2026-12-15T10:10:23.878486+00:00
- starting_cash: 100.0
- cash: 98.05885652
- equity_peak: 100.05885652
- max_drawdown_usd: 0.14060282
- max_drawdown_pct: 0.14052011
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
- last_heartbeat_at: 2026-12-15T10:10:28.957558+00:00
- last_success_at: 2026-12-15T10:10:28.954247+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7873
- history_rows: 438168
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
- closed_trades: 451
- net_pnl_total: -22.9694
- gross_pnl_total: -11.5052
- entry_fees_total: 5.6236
- funding_total: 0.2198
- mean_net_per_trade: -0.05093
- stdev_net_per_trade: 0.37912
- t_stat_mean_net: -2.853
- mean_net_ci95_approx: [-0.08592, -0.01594]
- ci95_lower_above_zero: False
- win_rate_pct: 33.48
- avg_win: 0.373
- avg_loss: -0.2643
- payoff_ratio: 1.411
- max_drawdown_of_closed_sequence: 23.7735
- median_hold_minutes: 44.2
- by_side: LONG: n=228 net=-14.5338 win%=32.9; SHORT: n=223 net=-8.4356 win%=34.1
- by_close_reason: stop_loss: n=299 net=-74.2327 win%=0.0; take_profit: n=152 net=51.2634 win%=99.3
- by_symbol: MU-USD: n=148 net=-8.454 win%=35.8; SKHY-USD: n=126 net=-2.1798 win%=37.3; SKHYNIX-USD: n=98 net=-10.3696 win%=24.5; SPCX-USD: n=79 net=-1.966 win%=34.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-13T21:53:43.264069+00:00
- last_capture_at: 2026-12-15T10:10:28.922137+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=9, net_closed_pnl_after_fees_and_funding=-1.53229954927320, profit_factor=0.1933370226219163187416929643, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.08658982199195 pf=0.8092 dd%=0.0325 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.76076414628750 pf=0.0000 dd%=0.1395 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.68494558099375 pf=0.0000 dd%=0.0685 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2478 (failed 0), every 300.0s, 7 events / 160 books in the last round (6.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-15T10:10:18.339912+00:00
- complement_buy: observations=101858 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3715
- complement_sell: observations=101857 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3715
- set_buy: observations=2971 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2443 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=27691 mean_spread=0.00458 mean_fee/share@mid=0.00045 mean_top5_depth_usd=2781.58
- spread[culture_fees]: books=10137 mean_spread=0.01025 mean_fee/share@mid=0.00054 mean_top5_depth_usd=2567.29
- spread[economics_fees]: books=11374 mean_spread=0.00344 mean_fee/share@mid=0.00056 mean_top5_depth_usd=229208.33
- spread[none]: books=3715 mean_spread=0.00873 mean_fee/share@mid=0.0 mean_top5_depth_usd=18241.33
- spread[politics_elections_fees]: books=32513 mean_spread=0.00181 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7641.22
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=13645 mean_spread=0.1194 mean_fee/share@mid=0.00986 mean_top5_depth_usd=109225.55
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=581, market_unusable=1330623, no_liquidity_on_a_leg=190683, set_augmented_event=15118, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=33501
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=829 outcomes={'gap': 294, 'stop': 363, 'take': 161, 'open_at_end': 11} take_rate=0.3073 (zero-edge 0.3333, z=-1.27) gross_mean_bps=-9.22 slippage_bps=4.12 | net bps/trade fee 4bps: mean -21.337 t=-4.25 n=524; fee 5bps: mean -23.337 t=-4.65 n=524
- overall contrarian: trades=850 outcomes={'stop': 381, 'gap': 299, 'take': 159, 'open_at_end': 11} take_rate=0.2944 (zero-edge 0.3333, z=-1.92) gross_mean_bps=-13.148 slippage_bps=4.63 | net bps/trade fee 4bps: mean -25.779 t=-5.26 n=540; fee 5bps: mean -27.779 t=-5.67 n=540
- category commodity: momentum: n=60 take=0.2833 net@4bps=-23.899 (t=-1.67); contrarian: n=68 take=0.2941 net@4bps=-24.107 (t=-1.77)
- category crypto: momentum: n=208 take=0.274 net@4bps=-25.881 (t=-3.38); contrarian: n=205 take=0.322 net@4bps=-19.581 (t=-2.39)
- category equity: momentum: n=240 take=0.3458 net@4bps=-15.884 (t=-2.05); contrarian: n=245 take=0.2816 net@4bps=-29.433 (t=-4.07)
- category index: momentum: n=16 take=0.25 net@4bps=-34.447 (t=-1.29); contrarian: n=22 take=0.1818 net@4bps=-48.01 (t=-2.38)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15465 trades=24 take=0.1 net=-66.867 (n=10)
  - SILVER-USD [commodity] spread=1.85 slip=0.88 thin=0.0 snaps=15465 trades=52 take=0.4 net=2.974 (n=35)
  - WTIOIL-USD [commodity] spread=4.4 slip=2.33 thin=0.0 snaps=15465 trades=32 take=0.1333 net=-57.958 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15465 trades=72 take=0.3191 net=-12.051 (n=47)
  - ETH-USD [crypto] spread=0.68 slip=0.4 thin=0.0 snaps=15465 trades=63 take=0.2368 net=-33.373 (n=38)
  - HYPE-USD [crypto] spread=3.26 slip=1.53 thin=0.0 snaps=15465 trades=100 take=0.2933 net=-23.214 (n=75)
  - SOL-USD [crypto] spread=2.62 slip=1.23 thin=0.0 snaps=15465 trades=74 take=0.2292 net=-37.659 (n=48)
  - MU-USD [equity] spread=2.49 slip=2.12 thin=0.0 snaps=15373 trades=106 take=0.3243 net=-22.111 (n=74)
  - SKHY-USD [equity] spread=6.57 slip=3.16 thin=0.0 snaps=15182 trades=100 take=0.3788 net=-7.813 (n=66)
  - SKHYNIX-USD [equity] spread=6.75 slip=3.16 thin=0.0 snaps=14795 trades=98 take=0.3729 net=-13.625 (n=59)
  - SPCX-USD [equity] spread=0.73 slip=1.46 thin=0.0 snaps=15465 trades=64 take=0.2927 net=-20.888 (n=41)
  - NAS100-USD [index] spread=1.12 slip=0.67 thin=0.0 snaps=15465 trades=31 take=0.2857 net=-26.479 (n=14)
  - SP500-USD [index] spread=0.71 slip=0.43 thin=0.0 snaps=15465 trades=13 take=0.0 net=-90.221 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.356 bps (t=0.97, n=6339); basis slope on next move 0.04624 (t=3.19, n=19975)
- drift 15m: after a momentum signal the signed forward move is mean -0.355 bps (t=-0.43, n=3238); basis slope on next move 0.02154 (t=0.5, n=7220)
- drift 60m: after a momentum signal the signed forward move is mean 3.99 bps (t=1.61, n=1110); basis slope on next move 0.07166 (t=0.47, n=1855)
- cells read: 78; flagged (|t|>=3): drift/5m/basis_slope: t=3.19, mean=0.04624, n=19975
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=986 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-15T10:10:18.348614+00:00
- estimated daily return on the capital tied up (reward only): median 18.223%, best 324.788%; markets >= 0.5%/day: 121, >= 2%/day: 102
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Sunderland AFC vs. Nottingham Forest FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$5400.00 ret=242.071% cover=9.31 range=0.3595 over 1.0h n=7
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Brighton & Hove Albion FC vs. Everton FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$126.97 ret=132.266% cover=2.116 range=0.285 over 1.33h n=9
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
  - Spread: Nottingham Forest FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$131.80 ret=127.023% cover=0.806 range=0.4245 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=37 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 7/12 markets; per day: trading -9.77 USD + reward +7.64 USD = -2.13 USD (median market 0.5079, median return 0.002659)
  - trading alone, markets pooled per day: mean -9.77 USD/day (t=-0.93, worst day -105.24, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 2.34 USD/day = 31% of all reward): trading -1.30 + reward +5.30 = +4.00 USD/day over 11 markets
- touch: net positive in 7/12 markets; per day: trading -10.59 USD + reward +7.64 USD = -2.95 USD (median market 0.5079, median return 0.002659)
  - trading alone, markets pooled per day: mean -10.59 USD/day (t=-1.01, worst day -105.24, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 2.34 USD/day = 31% of all reward): trading -2.12 + reward +5.30 = +3.17 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=1.72 trade=3.159813/3.159813 worst=-15.330005 events=5485 days=14.0 inv_end=343.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.62 trade=1.423766/1.423766 worst=-0.72893 events=166 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.41 trade=1.438425/1.438425 worst=-0.28287 events=111 days=14.0 inv_end=297.07
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.09 trade=1.605178/1.605178 worst=-0.076114 events=583 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.07 trade=1.32217/1.32217 worst=-7.832792 events=186 days=14.0 inv_end=344.9862
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.08 trade=0.829629/0.829629 worst=-5.070708 events=5171 days=14.0 inv_end=86.0247
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.10 trade=0.0/0.0 worst=0.0 events=687 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.19 trade=-0.300087/-0.300087 worst=-4.003436 events=98 days=14.0 inv_end=4.81
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.40 trade=-0.591782/-1.414782 worst=-47.204941 events=5489 days=14.0 inv_end=172.8566
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.38 trade=-0.99589/-0.99589 worst=-6.44535 events=105 days=14.0 inv_end=555.97
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 3; verdict: collecting (3/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -65.13 USD/day (t=-0.91), net with reward +16.28 USD/day (t=0.23, worst day -126.31); markets net positive 8/10
- touch: trading pooled -65.70 USD/day (t=-0.92), net with reward +15.71 USD/day (t=0.22, worst day -126.31); markets net positive 8/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-34.033/-34.033 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-34.033/-34.033 events=395
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=-0.2599/-0.2599 events=105
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.2216/-0.2216 events=92
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=-0.0055/-0.0055 events=44
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
