# Paper session (paper only, no orders)

- started: 2026-12-16T03:46:06+00:00
- finished: 2026-12-16T09:16:30.714124+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49712250287

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 984.8558273982808100000000000
- cash: 947.1651684894352100000000000
- open_positions: 3
- closed_positions: 13
- closed_net_pnl: -15.32473939106479000000000000
- halted: False
- halt_reason: None
- peak_drawdown_pct: 1.5395
- perf_closed_trades: 13
- perf_winning_trades: 3
- perf_losing_trades: 10
- perf_win_rate_pct: 23.08
- perf_profit_factor: 0.0650
- perf_net_expectancy_per_closed_trade: -1.178826
- perf_net_closed_pnl_after_fees_and_funding: -15.32473939106479000000000000
- perf_total_fees_paid: 0.3172526045
- perf_funding_paid: 0.00059578656479
- perf_out_of_sample_validated: False
- event_counts: CLOSED=13, ENTRY_BLOCKED=11438, FUNDING_SETTLED=30, NO_SIGNAL=776, PAPER_POSITION_OPENED=16
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10573, max_open_positions=382, spread_too_wide=483

### event_paper_portfolio
- equity: 99.93921197
- cash: 99.93921197
- open_positions: 0
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: 0.0
- total_fees: 0.03682
- win_rate_pct: 33.3333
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
- snapshots_inserted_total: 7924
- history_rows: 462098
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
- updated_at: 2026-12-16T09:16:23.291810+00:00
- started_at: 2026-12-16T03:46:07.887458+00:00
- last_cycle_at: 2026-12-16T09:12:22.213008+00:00
- last_success_at: 2026-12-16T09:12:23.281319+00:00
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
- last_success_at: 2026-12-16T09:16:18.187829+00:00
- seconds_since_success: 12.5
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
- updated_at: 2026-12-16T09:16:18.182188+00:00
- starting_cash: 100.0
- cash: 99.93921197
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
- last_heartbeat_at: 2026-12-16T09:16:08.628696+00:00
- last_success_at: 2026-12-16T09:16:08.625779+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7924
- history_rows: 462098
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
- closed_trades: 488
- net_pnl_total: -41.123
- gross_pnl_total: -28.7422
- entry_fees_total: 6.0852
- funding_total: 0.2211
- mean_net_per_trade: -0.08427
- stdev_net_per_trade: 0.66636
- t_stat_mean_net: -2.794
- mean_net_ci95_approx: [-0.14339, -0.02515]
- ci95_lower_above_zero: False
- win_rate_pct: 32.58
- avg_win: 0.3723
- avg_loss: -0.3049
- payoff_ratio: 1.221
- max_drawdown_of_closed_sequence: 41.2468
- median_hold_minutes: 44.4
- by_side: LONG: n=249 net=-31.7013 win%=31.3; SHORT: n=239 net=-9.4217 win%=33.9
- by_close_reason: stop_loss: n=325 net=-80.5875 win%=0.0; take_profit: n=163 net=39.4645 win%=97.5
- by_symbol: MU-USD: n=160 net=-9.9124 win%=35.0; SKHY-USD: n=138 net=-5.065 win%=36.2; SKHYNIX-USD: n=106 net=-23.055 win%=24.5; SPCX-USD: n=84 net=-3.0905 win%=32.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-14T20:37:12.025680+00:00
- last_capture_at: 2026-12-16T09:16:08.600207+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=9, net_closed_pnl_after_fees_and_funding=-2.115773922590099999999999984, profit_factor=0E+27, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.45101285678125 pf=0.0000 dd%=0.0630 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=4 net=-0.9950195727963499999999999935 pf=0.0000 dd%=0.1144 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.6697414930124999999999999896 pf=0.0000 dd%=0.0704 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2746 (failed 0), every 300.0s, 5 events / 160 books in the last round (5.7s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-16T09:16:09.875599+00:00
- complement_buy: observations=113497 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- complement_sell: observations=113496 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- set_buy: observations=3240 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2711 gross>0=188 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33586 mean_spread=0.00455 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2812.95
- spread[culture_fees]: books=10391 mean_spread=0.01017 mean_fee/share@mid=0.00054 mean_top5_depth_usd=3125.55
- spread[economics_fees]: books=12714 mean_spread=0.00357 mean_fee/share@mid=0.00058 mean_top5_depth_usd=237441.22
- spread[none]: books=3830 mean_spread=0.00861 mean_fee/share@mid=0.0 mean_top5_depth_usd=17705.36
- spread[politics_elections_fees]: books=33437 mean_spread=0.00182 mean_fee/share@mid=0.00155 mean_top5_depth_usd=7918.91
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=16580 mean_spread=0.10685 mean_fee/share@mid=0.00911 mean_top5_depth_usd=91535.94
- spread[tech_fees]: books=1046 mean_spread=0.0097 mean_fee/share@mid=0.00753 mean_top5_depth_usd=18827.9
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=638, market_unusable=1407695, no_liquidity_on_a_leg=210110, set_augmented_event=16619, set_book_missing_or_unusable=6, set_incomplete_event=1023, token_budget=36519
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=785 outcomes={'gap': 292, 'stop': 351, 'take': 131, 'open_at_end': 11} take_rate=0.2718 (zero-edge 0.3333, z=-2.87) gross_mean_bps=-16.719 slippage_bps=18.04 | net bps/trade fee 4bps: mean -42.755 t=-3.82 n=482; fee 5bps: mean -44.755 t=-4.0 n=482
- overall contrarian: trades=756 outcomes={'stop': 308, 'gap': 298, 'take': 139, 'open_at_end': 11} take_rate=0.311 (zero-edge 0.3333, z=-1.0) gross_mean_bps=-9.343 slippage_bps=9.33 | net bps/trade fee 4bps: mean -26.675 t=-4.24 n=447; fee 5bps: mean -28.675 t=-4.56 n=447
- category commodity: momentum: n=49 take=0.2245 net@4bps=-37.214 (t=-2.56); contrarian: n=50 take=0.34 net@4bps=-13.0 (t=-0.8)
- category crypto: momentum: n=201 take=0.2537 net@4bps=-33.801 (t=-4.28); contrarian: n=187 take=0.3316 net@4bps=-21.865 (t=-2.18)
- category equity: momentum: n=219 take=0.3059 net@4bps=-51.597 (t=-2.22); contrarian: n=198 take=0.2929 net@4bps=-33.243 (t=-3.45)
- category index: momentum: n=13 take=0.1538 net@4bps=-53.135 (t=-2.2); contrarian: n=12 take=0.1667 net@4bps=-50.254 (t=-1.86)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15510 trades=21 take=0.1667 net=-47.767 (n=6)
  - SILVER-USD [commodity] spread=1.86 slip=0.91 thin=0.0 snaps=15510 trades=47 take=0.2667 net=-27.67 (n=30)
  - WTIOIL-USD [commodity] spread=4.52 slip=2.23 thin=0.0 snaps=15510 trades=30 take=0.1538 net=-54.369 (n=13)
  - BTC-USD [crypto] spread=0.21 slip=0.13 thin=0.0 snaps=15510 trades=68 take=0.2791 net=-21.209 (n=43)
  - ETH-USD [crypto] spread=0.69 slip=0.35 thin=0.0 snaps=15510 trades=62 take=0.1892 net=-45.443 (n=37)
  - HYPE-USD [crypto] spread=3.26 slip=1.52 thin=0.0 snaps=15510 trades=101 take=0.3158 net=-26.314 (n=76)
  - SOL-USD [crypto] spread=2.45 slip=1.22 thin=0.0 snaps=15510 trades=71 take=0.1778 net=-48.904 (n=45)
  - MU-USD [equity] spread=2.64 slip=2.25 thin=0.0 snaps=15210 trades=96 take=0.2969 net=-29.559 (n=64)
  - SKHY-USD [equity] spread=6.6 slip=3.27 thin=0.0 snaps=15036 trades=91 take=0.3833 net=-21.597 (n=60)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.16 thin=0.0 snaps=14654 trades=96 take=0.2982 net=-115.529 (n=57)
  - SPCX-USD [equity] spread=0.73 slip=1.46 thin=0.0 snaps=15510 trades=61 take=0.2105 net=-40.186 (n=38)
  - NAS100-USD [index] spread=1.14 slip=0.76 thin=0.0 snaps=15510 trades=29 take=0.1667 net=-50.295 (n=12)
  - SP500-USD [index] spread=0.85 slip=0.57 thin=0.0 snaps=15510 trades=12 take=0.0 net=-87.216 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.065 bps (t=0.19, n=6101); basis slope on next move 0.03019 (t=1.92, n=19950)
- drift 15m: after a momentum signal the signed forward move is mean -0.565 bps (t=-0.75, n=3110); basis slope on next move 0.02028 (t=0.45, n=7195)
- drift 60m: after a momentum signal the signed forward move is mean 1.253 bps (t=0.57, n=1103); basis slope on next move -0.05232 (t=-0.3, n=1855)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1122 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-16T09:16:09.899965+00:00
- estimated daily return on the capital tied up (reward only): median 10.339%, best 1069.519%; markets >= 0.5%/day: 118, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=699.557% cover=42.017 range=0.3105 over 10.66h n=31
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
  - Buccaneers vs. Ravens: O/U 44.5 | pool=2742.86 v=2.5c min=1000 capital=$975 reward=$809.02 ret=118.693% cover=1.528 range=0.597 over 2.72h n=17
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 11), quote at 0.5 x max spread
- trade fetch: requests=34 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/11 markets; per day: trading -8.90 USD + reward +217.26 USD = +208.36 USD (median market 1.7216, median return 0.009014)
  - trading alone, markets pooled per day: mean -8.90 USD/day (t=-0.78, worst day -126.75, 15 days) on 2141 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 198.37 USD/day = 91% of all reward): trading +3.86 + reward +18.89 = +22.76 USD/day over 10 markets
- touch: net positive in 9/11 markets; per day: trading -9.15 USD + reward +217.26 USD = +208.12 USD (median market 1.7216, median return 0.009014)
  - trading alone, markets pooled per day: mean -9.15 USD/day (t=-0.81, worst day -126.75, 15 days) on 2141 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 198.37 USD/day = 91% of all reward): trading +3.62 + reward +18.89 = +22.51 USD/day over 10 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=198.37 trade=-12.762626/-12.762626 worst=-152.065377 events=1490 days=14.0 inv_end=188.045
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=10.94 trade=-0.179301/-0.179301 worst=-64.401491 events=801 days=14.0 inv_end=93.4983
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.41 trade=4.460354/4.460354 worst=-21.3678 events=5797 days=14.0 inv_end=102.9224
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.21 trade=4.103272/4.103272 worst=-5.070708 events=5273 days=14.0 inv_end=86.0247
  - Will the average Ornn H200 rental price in December 2026 be ab | n=50 reward=6.03 trade=-4.244145/-4.244145 worst=-21.3773 events=1924 days=14.0 inv_end=71.5091
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.11 trade=1.608149/1.608149 worst=-0.076114 events=581 days=14.0 inv_end=400.0
  - Will Luigi Mangione be sentenced to between 25 and 40 years in | n=50 reward=0.70 trade=0.262795/0.262795 worst=0.0 events=37 days=14.0 inv_end=32.2977
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.15 trade=0.0/0.0 worst=0.0 events=2848 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.14 trade=0.0/0.0 worst=0.0 events=693 days=14.0 inv_end=0.0
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.13 trade=-0.078226/-0.078226 worst=-17.561721 events=2982 days=14.0 inv_end=600.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 4; verdict: collecting (4/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -46.92 USD/day (t=-0.87), net with reward +34.49 USD/day (t=0.64, worst day -126.31); markets net positive 10/10
- touch: trading pooled -47.81 USD/day (t=-0.89), net with reward +33.61 USD/day (t=0.63, worst day -126.31); markets net positive 10/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.0484/-0.0484 events=181
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=-0.0176/-0.0176 events=56
  - Will Anthropic (ANT) guide 2027 revenue above $110B? | reward=0.29 trade=0.0745/0.0745 events=15
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
