# Paper session (paper only, no orders)

- started: 2026-12-18T15:40:26+00:00
- finished: 2026-12-18T21:10:41.489354+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50327957267

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.71284735254033
- cash: 962.02549198100825
- open_positions: 3
- closed_positions: 10
- closed_net_pnl: -0.57492579899175
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0287
- perf_closed_trades: 10
- perf_winning_trades: 3
- perf_losing_trades: 7
- perf_win_rate_pct: 30.00
- perf_profit_factor: 0.6492
- perf_net_expectancy_per_closed_trade: -0.057493
- perf_net_closed_pnl_after_fees_and_funding: -0.57492579899175
- perf_total_fees_paid: 0.2507120250
- perf_funding_paid: -0.00560622600825
- perf_out_of_sample_validated: False
- event_counts: CLOSED=10, ENTRY_BLOCKED=5490, FUNDING_SETTLED=17, NO_SIGNAL=437, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5346, max_open_positions=144

### event_paper_portfolio
- equity: 99.86720193
- cash: 99.86720193
- open_positions: 0
- closed_trades: 4
- realized_pnl: -0.13279807
- unrealized_pnl: 0.0
- total_fees: 0.04423
- win_rate_pct: 25.0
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
- snapshots_inserted_total: 7578
- history_rows: 459400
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
- updated_at: 2026-12-18T21:10:36.112565+00:00
- started_at: 2026-12-18T15:42:32.430710+00:00
- last_cycle_at: 2026-12-18T21:09:34.062328+00:00
- last_success_at: 2026-12-18T21:09:36.109057+00:00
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
- last_success_at: 2026-12-18T21:10:15.036786+00:00
- seconds_since_success: 26.4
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
- updated_at: 2026-12-18T21:10:15.031595+00:00
- starting_cash: 100.0
- cash: 99.86720193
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
- last_heartbeat_at: 2026-12-18T21:10:12.320006+00:00
- last_success_at: 2026-12-18T21:10:12.316862+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7578
- history_rows: 459400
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
- closed_trades: 549
- net_pnl_total: -43.0866
- gross_pnl_total: -29.1331
- entry_fees_total: 6.8452
- funding_total: 0.2724
- mean_net_per_trade: -0.07848
- stdev_net_per_trade: 0.63885
- t_stat_mean_net: -2.878
- mean_net_ci95_approx: [-0.13192, -0.02504]
- ci95_lower_above_zero: False
- win_rate_pct: 33.33
- avg_win: 0.3703
- avg_loss: -0.3029
- payoff_ratio: 1.223
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.2
- by_side: LONG: n=282 net=-31.2727 win%=33.7; SHORT: n=267 net=-11.814 win%=33.0
- by_close_reason: stop_loss: n=362 net=-91.1215 win%=0.0; take_profit: n=187 net=48.0348 win%=97.9
- by_symbol: MU-USD: n=181 net=-11.525 win%=35.4; SKHY-USD: n=154 net=-6.0725 win%=35.7; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=97 net=-4.4232 win%=30.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-16T23:10:30.267857+00:00
- last_capture_at: 2026-12-18T21:10:12.293668+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=10, net_closed_pnl_after_fees_and_funding=-2.75339491985625, profit_factor=0.2024632814644048297761558522, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.14484101285625 pf=0.7116 dd%=0.0501 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=4 net=-0.8187360210 pf=0.2944 dd%=0.0829 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-1.7898178860 pf=0.0000 dd%=0.1908 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3345 (failed 0), every 300.0s, 6 events / 160 books in the last round (9.5s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-18T21:10:30.489875+00:00
- complement_buy: observations=137398 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4201
- complement_sell: observations=137394 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4201
- set_buy: observations=4058 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3432 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=35997 mean_spread=0.00459 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2901.29
- spread[culture_fees]: books=11831 mean_spread=0.00996 mean_fee/share@mid=0.00055 mean_top5_depth_usd=4723.9
- spread[economics_fees]: books=15740 mean_spread=0.00376 mean_fee/share@mid=0.00059 mean_top5_depth_usd=285256.62
- spread[none]: books=4201 mean_spread=0.00807 mean_fee/share@mid=0.0 mean_top5_depth_usd=16359.98
- spread[politics_elections_fees]: books=46316 mean_spread=0.00173 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7060.09
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=19824 mean_spread=0.1006 mean_fee/share@mid=0.00893 mean_top5_depth_usd=79420.26
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=879, market_unusable=1712745, no_liquidity_on_a_leg=257092, set_augmented_event=20847, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=46519
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=770 outcomes={'stop': 324, 'gap': 288, 'open_at_end': 12, 'take': 146} take_rate=0.3106 (zero-edge 0.3333, z=-1.04) gross_mean_bps=-6.564 slippage_bps=17.94 | net bps/trade fee 4bps: mean -32.501 t=-2.82 n=470; fee 5bps: mean -34.501 t=-2.99 n=470
- overall contrarian: trades=765 outcomes={'gap': 291, 'stop': 325, 'open_at_end': 12, 'take': 137} take_rate=0.2965 (zero-edge 0.3333, z=-1.68) gross_mean_bps=-12.957 slippage_bps=21.2 | net bps/trade fee 4bps: mean -42.156 t=-3.34 n=462; fee 5bps: mean -44.156 t=-3.49 n=462
- category commodity: momentum: n=41 take=0.1463 net@4bps=-54.584 (t=-4.15); contrarian: n=35 take=0.2571 net@4bps=-27.96 (t=-1.59)
- category crypto: momentum: n=211 take=0.3128 net@4bps=-19.195 (t=-2.36); contrarian: n=219 take=0.3151 net@4bps=-28.123 (t=-3.1)
- category equity: momentum: n=208 take=0.351 net@4bps=-39.917 (t=-1.63); contrarian: n=197 take=0.2893 net@4bps=-60.08 (t=-2.17)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=11 take=0.1818 net@4bps=-45.698 (t=-1.6)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15658 trades=23 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.83 slip=0.91 thin=0.0 snaps=15657 trades=44 take=0.1923 net=-45.653 (n=26)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15658 trades=28 take=0.125 net=-63.733 (n=8)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=15657 trades=68 take=0.2857 net=-19.068 (n=42)
  - ETH-USD [crypto] spread=0.7 slip=0.36 thin=0.0 snaps=15657 trades=71 take=0.3478 net=-6.894 (n=46)
  - HYPE-USD [crypto] spread=3.26 slip=1.56 thin=0.0 snaps=15657 trades=106 take=0.3333 net=-21.233 (n=81)
  - SOL-USD [crypto] spread=2.24 slip=1.08 thin=0.0 snaps=15657 trades=68 take=0.2619 net=-28.867 (n=42)
  - MU-USD [equity] spread=2.84 slip=2.24 thin=0.0 snaps=14684 trades=92 take=0.3167 net=-18.698 (n=60)
  - SKHY-USD [equity] spread=6.56 slip=3.21 thin=0.0 snaps=14641 trades=87 take=0.3966 net=-17.95 (n=58)
  - SKHYNIX-USD [equity] spread=6.85 slip=3.38 thin=0.0 snaps=14100 trades=95 take=0.3871 net=-85.866 (n=62)
  - SPCX-USD [equity] spread=0.69 slip=1.39 thin=0.0 snaps=15658 trades=52 take=0.25 net=-29.15 (n=28)
  - NAS100-USD [index] spread=1.14 slip=0.83 thin=0.0 snaps=15658 trades=24 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.12 slip=0.84 thin=0.0 snaps=15658 trades=12 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.416 bps (t=1.22, n=5905); basis slope on next move 0.04487 (t=2.94, n=19866)
- drift 15m: after a momentum signal the signed forward move is mean 0.328 bps (t=0.44, n=3023); basis slope on next move 0.09535 (t=2.2, n=7113)
- drift 60m: after a momentum signal the signed forward move is mean 3.342 bps (t=1.51, n=1084); basis slope on next move 0.10743 (t=0.61, n=1845)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1427 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-18T21:10:30.498380+00:00
- estimated daily return on the capital tied up (reward only): median 11.994%, best 1227.749%; markets >= 0.5%/day: 118, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=44
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "Unaccustomed Earth: Season 1" be the top global Netflix show thi | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=716.793% cover=91.743 range=0.102 over 29.97h n=5
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will Professor X die in Avengers: Doomsday? | pool=200 v=6.5c min=50 capital=$47 reward=$200.00 ret=427.808% cover=1600.0 range=0.1135 over 10.79h n=27
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=37 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 11/12 markets; per day: trading +3.15 USD + reward +64.86 USD = +68.01 USD (median market 0.9657, median return 0.006608)
  - trading alone, markets pooled per day: mean +3.15 USD/day (t=0.29, worst day -95.77, 15 days) on 2051 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 51.58 USD/day = 80% of all reward): trading +7.20 + reward +13.28 = +20.47 USD/day over 11 markets
- touch: net positive in 10/12 markets; per day: trading +1.34 USD + reward +64.86 USD = +66.20 USD (median market 0.9666, median return 0.006608)
  - trading alone, markets pooled per day: mean +1.34 USD/day (t=0.12, worst day -95.77, 15 days) on 2051 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 51.58 USD/day = 80% of all reward): trading +5.36 + reward +13.28 = +18.64 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=51.58 trade=-4.045035/-4.022715 worst=-61.096172 events=2170 days=14.0 inv_end=341.5302
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=9.56 trade=2.495758/2.495758 worst=-104.576641 events=2444 days=14.0 inv_end=282.0985
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.16 trade=5.618737/5.618737 worst=-19.241366 events=5779 days=14.0 inv_end=235.8724
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.638918/1.638918 worst=-0.076114 events=564 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.13 trade=1.528973/1.528973 worst=-8.067101 events=4254 days=14.0 inv_end=18.6742
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | n=100 reward=2.49 trade=-1.418046/-1.416198 worst=-50.475343 events=2191 days=14.0 inv_end=64.7616
  - Will the average Ornn B200 rental price in December 2026 be ab | n=200 reward=0.11 trade=0.752019/0.752019 worst=-25.982146 events=502 days=14.0 inv_end=90.84
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.18 trade=0.44088/-1.39512 worst=-40.663791 events=5789 days=14.0 inv_end=355.6782
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.16 trade=0.33057/0.33057 worst=-4.130883 events=1275 days=14.0 inv_end=200.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.18 trade=0.0/0.0 worst=0.0 events=590 days=14.0 inv_end=0.0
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
