# Paper session (paper only, no orders)

- started: 2026-12-14T00:06:48+00:00
- finished: 2026-12-14T05:37:14.000749+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49182471141

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.4561632065507500000000000
- cash: 961.8136656631007500000000000
- open_positions: 3
- closed_positions: 8
- closed_net_pnl: -0.6653027888992500000000000088
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0544
- perf_closed_trades: 8
- perf_winning_trades: 2
- perf_losing_trades: 6
- perf_win_rate_pct: 25.00
- perf_profit_factor: 0.5255
- perf_net_expectancy_per_closed_trade: -0.083163
- perf_net_closed_pnl_after_fees_and_funding: -0.6653027888992500000000000088
- perf_total_fees_paid: 0.1992317275
- perf_funding_paid: -0.00129993860075
- perf_out_of_sample_validated: False
- event_counts: CLOSED=8, ENTRY_BLOCKED=5576, FUNDING_SETTLED=15, NO_SIGNAL=363, PAPER_POSITION_OPENED=11
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5355, max_open_positions=221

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
- snapshots_inserted_total: 7633
- history_rows: 398745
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
- updated_at: 2026-12-14T05:37:02.873814+00:00
- started_at: 2026-12-14T00:08:55.385765+00:00
- last_cycle_at: 2026-12-14T05:35:31.401622+00:00
- last_success_at: 2026-12-14T05:35:32.870100+00:00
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
- last_success_at: 2026-12-14T05:36:19.983384+00:00
- seconds_since_success: 54.0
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
- updated_at: 2026-12-14T05:36:19.980483+00:00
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
- last_heartbeat_at: 2026-12-14T05:36:46.998458+00:00
- last_success_at: 2026-12-14T05:36:46.996297+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7633
- history_rows: 398745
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
- closed_trades: 413
- net_pnl_total: -22.9128
- gross_pnl_total: -12.3955
- entry_fees_total: 5.1496
- funding_total: 0.2213
- mean_net_per_trade: -0.05548
- stdev_net_per_trade: 0.38558
- t_stat_mean_net: -2.924
- mean_net_ci95_approx: [-0.09267, -0.01829]
- ci95_lower_above_zero: False
- win_rate_pct: 32.93
- avg_win: 0.3741
- avg_loss: -0.2664
- payoff_ratio: 1.404
- max_drawdown_of_closed_sequence: 23.7735
- median_hold_minutes: 44.5
- by_side: LONG: n=209 net=-14.7678 win%=32.1; SHORT: n=204 net=-8.1451 win%=33.8
- by_close_reason: stop_loss: n=276 net=-68.7353 win%=0.0; take_profit: n=137 net=45.8224 win%=99.3
- by_symbol: MU-USD: n=136 net=-9.3452 win%=34.6; SKHY-USD: n=115 net=-3.1505 win%=35.7; SKHYNIX-USD: n=88 net=-8.9966 win%=25.0; SPCX-USD: n=74 net=-1.4205 win%=35.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-12T17:21:39.868577+00:00
- last_capture_at: 2026-12-14T05:36:46.983755+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=4, net_closed_pnl_after_fees_and_funding=-0.94859284830000, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.44584726830000 pf=0.0000 dd%=0.0648 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0208 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=-0.5027455800 pf=0.0000 dd%=0.0740 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2143 (failed 0), every 300.0s, 6 events / 160 books in the last round (8.2s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-14T05:36:53.522822+00:00
- complement_buy: observations=89418 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2682
- complement_sell: observations=89417 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2682
- set_buy: observations=2614 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2104 gross>0=51 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=21233 mean_spread=0.0048 mean_fee/share@mid=0.00043 mean_top5_depth_usd=2809.51
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=9696 mean_spread=0.00323 mean_fee/share@mid=0.00054 mean_top5_depth_usd=210195.55
- spread[none]: books=2682 mean_spread=0.0097 mean_fee/share@mid=0.0 mean_top5_depth_usd=19540.0
- spread[politics_elections_fees]: books=30758 mean_spread=0.00179 mean_fee/share@mid=0.00144 mean_top5_depth_usd=7039.55
- spread[politics_fees]: books=1322 mean_spread=0.00404 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1360.16
- spread[sports_fees_v3]: books=12709 mean_spread=0.1237 mean_fee/share@mid=0.01004 mean_top5_depth_usd=114642.92
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=539, market_unusable=1171315, no_liquidity_on_a_leg=162139, set_augmented_event=12747, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=28927
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=814 outcomes={'gap': 298, 'stop': 359, 'take': 145, 'open_at_end': 12} take_rate=0.2877 (zero-edge 0.3333, z=-2.17) gross_mean_bps=-14.606 slippage_bps=4.37 | net bps/trade fee 4bps: mean -26.972 t=-5.33 n=504; fee 5bps: mean -28.972 t=-5.73 n=504
- overall contrarian: trades=814 outcomes={'gap': 299, 'stop': 358, 'take': 145, 'open_at_end': 12} take_rate=0.2883 (zero-edge 0.3333, z=-2.14) gross_mean_bps=-13.534 slippage_bps=4.08 | net bps/trade fee 4bps: mean -25.612 t=-5.07 n=503; fee 5bps: mean -27.612 t=-5.46 n=503
- category commodity: momentum: n=56 take=0.2857 net@4bps=-26.706 (t=-1.73); contrarian: n=68 take=0.2941 net@4bps=-24.924 (t=-1.82)
- category crypto: momentum: n=217 take=0.2581 net@4bps=-32.277 (t=-4.35); contrarian: n=197 take=0.3198 net@4bps=-17.089 (t=-2.05)
- category equity: momentum: n=216 take=0.3194 net@4bps=-21.463 (t=-2.67); contrarian: n=219 take=0.2694 net@4bps=-31.143 (t=-4.12)
- category index: momentum: n=15 take=0.2667 net@4bps=-30.568 (t=-1.08); contrarian: n=19 take=0.1579 net@4bps=-52.691 (t=-2.53)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15491 trades=26 take=0.1111 net=-65.096 (n=9)
  - SILVER-USD [commodity] spread=1.98 slip=0.91 thin=0.0 snaps=15490 trades=51 take=0.3939 net=-4.103 (n=33)
  - WTIOIL-USD [commodity] spread=4.31 slip=2.22 thin=0.0 snaps=15491 trades=31 take=0.1429 net=-55.305 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.12 thin=0.0 snaps=15490 trades=75 take=0.28 net=-23.214 (n=50)
  - ETH-USD [crypto] spread=0.69 slip=0.34 thin=0.0 snaps=15489 trades=68 take=0.2093 net=-43.403 (n=43)
  - HYPE-USD [crypto] spread=3.21 slip=1.51 thin=0.0 snaps=15489 trades=94 take=0.3088 net=-20.207 (n=68)
  - SOL-USD [crypto] spread=2.87 slip=1.33 thin=0.0 snaps=15489 trades=82 take=0.2143 net=-46.48 (n=56)
  - MU-USD [equity] spread=2.58 slip=2.21 thin=0.0 snaps=15089 trades=101 take=0.3284 net=-19.984 (n=67)
  - SKHY-USD [equity] spread=6.47 slip=3.17 thin=0.0 snaps=15147 trades=94 take=0.322 net=-20.327 (n=59)
  - SKHYNIX-USD [equity] spread=6.77 slip=3.33 thin=0.0 snaps=14863 trades=85 take=0.3265 net=-24.894 (n=49)
  - SPCX-USD [equity] spread=0.75 slip=1.5 thin=0.0 snaps=15490 trades=64 take=0.2927 net=-21.414 (n=41)
  - NAS100-USD [index] spread=0.76 slip=0.62 thin=0.0 snaps=15491 trades=32 take=0.2857 net=-26.093 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.42 thin=0.0 snaps=15491 trades=11 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.147 bps (t=0.41, n=6287); basis slope on next move 0.02974 (t=1.95, n=19980)
- drift 15m: after a momentum signal the signed forward move is mean -0.873 bps (t=-1.09, n=3239); basis slope on next move -0.02214 (t=-0.52, n=7218)
- drift 60m: after a momentum signal the signed forward move is mean 0.071 bps (t=0.03, n=1113); basis slope on next move -0.13872 (t=-0.83, n=1853)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=816 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-14T05:36:53.486915+00:00
- estimated daily return on the capital tied up (reward only): median 18.573%, best 1570.681%; markets >= 0.5%/day: 122, >= 2%/day: 105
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
- trade fetch: requests=33 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 7/12 markets; per day: trading -2.84 USD + reward +5.54 USD = +2.71 USD (median market 0.515, median return 0.002691)
  - trading alone, markets pooled per day: mean -2.84 USD/day (t=-0.47, worst day -58.02, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $140B?: 1.28 USD/day = 23% of all reward): trading -4.25 + reward +4.26 = +0.01 USD/day over 11 markets
- touch: net positive in 7/12 markets; per day: trading -3.66 USD + reward +5.54 USD = +1.88 USD (median market 0.1071, median return 0.000558)
  - trading alone, markets pooled per day: mean -3.66 USD/day (t=-0.58, worst day -58.02, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $140B?: 1.28 USD/day = 23% of all reward): trading -5.08 + reward +4.26 = -0.81 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.32 trade=2.964958/2.964958 worst=-15.330005 events=4796 days=14.0 inv_end=343.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=1.28 trade=1.417103/1.417103 worst=-0.828866 events=152 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.52 trade=1.412633/1.412633 worst=-0.216889 events=101 days=14.0 inv_end=101.7922
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.11 trade=1.607349/1.607349 worst=-0.029508 events=553 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.12 trade=0.798212/-0.024788 worst=-47.204941 events=4939 days=14.0 inv_end=572.8566
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.09 trade=0.819275/0.819275 worst=-5.070708 events=5131 days=14.0 inv_end=86.0247
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.12 trade=0.0/0.0 worst=0.0 events=739 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.69 trade=-1.004874/-1.004874 worst=-12.380664 events=96 days=14.0 inv_end=96.83
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.35 trade=-0.816944/-0.816944 worst=-15.962034 events=186 days=14.0 inv_end=144.3538
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=0.75 trade=-1.399582/-1.399582 worst=-27.903797 events=5070 days=14.0 inv_end=193.31
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 2; verdict: collecting (2/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -106.14 USD/day (t=None), net with reward -24.72 USD/day (t=None, worst day -126.31); markets net positive 7/10
- touch: trading pooled -106.14 USD/day (t=None), net with reward -24.72 USD/day (t=None, worst day -126.31); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-51.0495/-51.0495 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-51.0495/-51.0495 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.2909/-5.2909 events=92
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=-0.0833/-0.0833 events=56
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=0.0/0.0 events=38
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
