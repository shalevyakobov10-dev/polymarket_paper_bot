# Paper session (paper only, no orders)

- started: 2026-12-18T09:54:15+00:00
- finished: 2026-12-18T15:24:34.803357+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50269414895

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.4383009385317200000000000
- cash: 961.0167124435375000000000000
- open_positions: 3
- closed_positions: 9
- closed_net_pnl: -1.495379598962500000000000005
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1909
- perf_closed_trades: 9
- perf_winning_trades: 1
- perf_losing_trades: 8
- perf_win_rate_pct: 11.11
- perf_profit_factor: 0.2198
- perf_net_expectancy_per_closed_trade: -0.166153
- perf_net_closed_pnl_after_fees_and_funding: -1.495379598962500000000000005
- perf_total_fees_paid: 0.2233217240
- perf_funding_paid: 0.00109387496250
- perf_out_of_sample_validated: False
- event_counts: CLOSED=9, ENTRY_BLOCKED=11226, FUNDING_SETTLED=18, NO_SIGNAL=1102, PAPER_POSITION_OPENED=12
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=11106, max_open_positions=118, spread_too_wide=2

### event_paper_portfolio
- equity: 99.86932473
- cash: 97.93921197
- open_positions: 1
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: -0.06988724
- total_fees: 0.03903
- win_rate_pct: 33.3333
- max_drawdown_pct: 0.21274734
- new_entries_halted: True
- circuit_breaker_tripped: True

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
- snapshots_inserted_total: 8034
- history_rows: 467951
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
- updated_at: 2026-12-18T15:24:20.999295+00:00
- started_at: 2026-12-18T09:54:17.137578+00:00
- last_cycle_at: 2026-12-18T15:21:48.498643+00:00
- last_success_at: 2026-12-18T15:21:50.994160+00:00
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
- last_success_at: 2026-12-18T15:24:24.736460+00:00
- seconds_since_success: 10.1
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
- updated_at: 2026-12-18T15:24:24.733266+00:00
- starting_cash: 100.0
- cash: 97.93921197
- equity_peak: 100.05885652
- max_drawdown_usd: 0.21287256
- max_drawdown_pct: 0.21274734
- circuit_breaker_tripped: True
- circuit_breaker_reason: max_portfolio_drawdown_reached
- circuit_breaker_at: 2026-12-17T22:18:40.830646+00:00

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
- last_heartbeat_at: 2026-12-18T15:24:12.513973+00:00
- last_success_at: 2026-12-18T15:24:12.511294+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8034
- history_rows: 467951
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
- closed_trades: 546
- net_pnl_total: -42.4495
- gross_pnl_total: -28.5658
- entry_fees_total: 6.8074
- funding_total: 0.2791
- mean_net_per_trade: -0.07775
- stdev_net_per_trade: 0.63817
- t_stat_mean_net: -2.847
- mean_net_ci95_approx: [-0.13128, -0.02422]
- ci95_lower_above_zero: False
- win_rate_pct: 33.15
- avg_win: 0.3708
- avg_loss: -0.3002
- payoff_ratio: 1.235
- max_drawdown_of_closed_sequence: 42.5734
- median_hold_minutes: 47.1
- by_side: LONG: n=282 net=-31.9895 win%=32.6; SHORT: n=264 net=-10.46 win%=33.7
- by_close_reason: stop_loss: n=361 net=-89.8416 win%=0.0; take_profit: n=185 net=47.392 win%=97.8
- by_symbol: MU-USD: n=180 net=-10.8286 win%=35.0; SKHY-USD: n=156 net=-6.5087 win%=35.3; SKHYNIX-USD: n=118 net=-21.3353 win%=28.8; SPCX-USD: n=92 net=-3.777 win%=31.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-16T23:28:06.914954+00:00
- last_capture_at: 2026-12-18T15:24:12.495021+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.77448722057930, profit_factor=0.1614319250124875173034255893, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.67028798562930 pf=0.0000 dd%=0.0710 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=2 net=-0.4078920645 pf=0.4558 dd%=0.0639 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=3 net=-0.69630717045000 pf=0.0000 dd%=0.1011 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3345 (failed 0), every 300.0s, 7 events / 160 books in the last round (8.9s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-18T15:24:19.213509+00:00
- complement_buy: observations=138008 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4209
- complement_sell: observations=138007 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4209
- set_buy: observations=4087 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3461 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=38914 mean_spread=0.00453 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2901.09
- spread[culture_fees]: books=12016 mean_spread=0.00998 mean_fee/share@mid=0.00056 mean_top5_depth_usd=4654.7
- spread[economics_fees]: books=15740 mean_spread=0.00376 mean_fee/share@mid=0.00059 mean_top5_depth_usd=287486.49
- spread[none]: books=4209 mean_spread=0.00805 mean_fee/share@mid=0.0 mean_top5_depth_usd=16351.28
- spread[politics_elections_fees]: books=46316 mean_spread=0.00173 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7060.09
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=17327 mean_spread=0.10366 mean_fee/share@mid=0.00906 mean_top5_depth_usd=88324.7
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=875, market_unusable=1716441, no_liquidity_on_a_leg=255721, set_augmented_event=20890, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=46339
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=775 outcomes={'stop': 336, 'gap': 288, 'open_at_end': 13, 'take': 138} take_rate=0.2911 (zero-edge 0.3333, z=-1.95) gross_mean_bps=-11.334 slippage_bps=17.86 | net bps/trade fee 4bps: mean -37.196 t=-3.26 n=474; fee 5bps: mean -39.196 t=-3.44 n=474
- overall contrarian: trades=768 outcomes={'gap': 291, 'stop': 314, 'open_at_end': 13, 'take': 150} take_rate=0.3233 (zero-edge 0.3333, z=-0.46) gross_mean_bps=-6.643 slippage_bps=21.3 | net bps/trade fee 4bps: mean -35.94 t=-2.84 n=464; fee 5bps: mean -37.94 t=-3.0 n=464
- category commodity: momentum: n=41 take=0.122 net@4bps=-60.411 (t=-4.94); contrarian: n=33 take=0.303 net@4bps=-17.482 (t=-0.92)
- category crypto: momentum: n=211 take=0.2986 net@4bps=-23.155 (t=-2.87); contrarian: n=225 take=0.3511 net@4bps=-19.292 (t=-2.11)
- category equity: momentum: n=212 take=0.3255 net@4bps=-45.207 (t=-1.88); contrarian: n=196 take=0.301 net@4bps=-57.859 (t=-2.08)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=10 take=0.2 net@4bps=-41.839 (t=-1.34)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15647 trades=23 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.85 slip=0.91 thin=0.0 snaps=15647 trades=44 take=0.16 net=-53.712 (n=25)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.3 thin=0.0 snaps=15647 trades=29 take=0.1111 net=-65.885 (n=9)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=15647 trades=70 take=0.2727 net=-23.592 (n=44)
  - ETH-USD [crypto] spread=0.7 slip=0.41 thin=0.0 snaps=15647 trades=69 take=0.3636 net=-2.735 (n=44)
  - HYPE-USD [crypto] spread=3.25 slip=1.5 thin=0.0 snaps=15647 trades=105 take=0.325 net=-24.083 (n=80)
  - SOL-USD [crypto] spread=2.25 slip=1.08 thin=0.0 snaps=15647 trades=69 take=0.2093 net=-41.875 (n=43)
  - MU-USD [equity] spread=2.82 slip=2.31 thin=0.0 snaps=14811 trades=97 take=0.2879 net=-24.731 (n=66)
  - SKHY-USD [equity] spread=6.55 slip=3.18 thin=0.0 snaps=14635 trades=87 take=0.3793 net=-22.222 (n=58)
  - SKHYNIX-USD [equity] spread=6.86 slip=3.21 thin=0.0 snaps=14084 trades=95 take=0.377 net=-89.393 (n=61)
  - SPCX-USD [equity] spread=0.69 slip=1.38 thin=0.0 snaps=15647 trades=51 take=0.1852 net=-44.808 (n=27)
  - NAS100-USD [index] spread=1.14 slip=0.85 thin=0.0 snaps=15647 trades=24 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.12 slip=0.72 thin=0.0 snaps=15647 trades=12 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.378 bps (t=1.08, n=5908); basis slope on next move 0.03724 (t=2.41, n=19854)
- drift 15m: after a momentum signal the signed forward move is mean 0.023 bps (t=0.03, n=3020); basis slope on next move 0.07658 (t=1.74, n=7097)
- drift 60m: after a momentum signal the signed forward move is mean 2.292 bps (t=1.02, n=1087); basis slope on next move 0.13757 (t=0.8, n=1859)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1427 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-18T15:24:19.236948+00:00
- estimated daily return on the capital tied up (reward only): median 11.651%, best 1227.749%; markets >= 0.5%/day: 118, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=39
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will the US national average gas price be between $3.3600 and $3.3699  | pool=196 v=4.5c min=20 capital=$19 reward=$196.00 ret=1026.178% cover=3920.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will Professor X die in Avengers: Doomsday? | pool=200 v=6.5c min=50 capital=$47 reward=$200.00 ret=425.374% cover=58.394 range=0.078 over 6.36h n=19
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=37 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 10/12 markets; per day: trading +2.58 USD + reward +34.33 USD = +36.91 USD (median market 1.7616, median return 0.009223)
  - trading alone, markets pooled per day: mean +2.58 USD/day (t=0.21, worst day -135.14, 15 days) on 1856 USD tied up
  - without the biggest reward estimate (Will Luigi Mangione be sentenced to between 25 and 40 years : 12.62 USD/day = 37% of all reward): trading +2.47 + reward +21.71 = +24.19 USD/day over 11 markets
- touch: net positive in 10/12 markets; per day: trading +0.74 USD + reward +34.33 USD = +35.08 USD (median market 1.7616, median return 0.009223)
  - trading alone, markets pooled per day: mean +0.74 USD/day (t=0.06, worst day -135.14, 15 days) on 1856 USD tied up
  - without the biggest reward estimate (Will Luigi Mangione be sentenced to between 25 and 40 years : 12.62 USD/day = 37% of all reward): trading +0.64 + reward +21.71 = +22.35 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Luigi Mangione be sentenced to between 25 and 40 years in | n=50 reward=12.62 trade=0.103783/0.103783 worst=-3.293575 events=338 days=14.0 inv_end=22.7023
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=11.12 trade=-2.287106/-2.287106 worst=-115.48762 events=2278 days=14.0 inv_end=395.7062
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.58 trade=5.587589/5.587589 worst=-19.241366 events=5751 days=14.0 inv_end=235.8724
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | n=100 reward=3.84 trade=-0.126805/-0.125083 worst=-35.914235 events=2186 days=14.0 inv_end=89.6806
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=100 reward=2.14 trade=1.50769/1.50769 worst=-33.319482 events=1236 days=14.0 inv_end=33.5004
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.14 trade=1.631705/1.631705 worst=-0.076114 events=564 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.22 trade=1.531931/1.531931 worst=-8.067101 events=4358 days=14.0 inv_end=18.6742
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.21 trade=0.337509/0.337509 worst=-4.130883 events=1265 days=14.0 inv_end=200.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.29 trade=0.0/0.0 worst=0.0 events=586 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=200 reward=0.08 trade=0.0/0.0 worst=0.0 events=2660 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 6; verdict: collecting (6/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -37.15 USD/day (t=-1.06), net with reward +44.27 USD/day (t=1.27, worst day -126.31); markets net positive 9/10
- touch: trading pooled -40.08 USD/day (t=-1.15), net with reward +41.34 USD/day (t=1.19, worst day -126.31); markets net positive 8/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-17.0165/-17.0165 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-17.0165/-17.0165 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-8.4102/-9.4584 events=374
  - Will the average Ornn B300 rental price in January 2027 be abo | reward=0.91 trade=-0.1707/-2.0207 events=90
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=0.0176/0.0176 events=584
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
