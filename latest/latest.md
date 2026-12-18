# Paper session (paper only, no orders)

- started: 2026-12-18T04:02:44+00:00
- finished: 2026-12-18T09:32:56.445110+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50221130991

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1000.0048197520
- cash: 962.4902797520
- open_positions: 3
- closed_positions: 0
- closed_net_pnl: 0
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0114
- perf_closed_trades: 0
- perf_winning_trades: 0
- perf_losing_trades: 0
- perf_win_rate_pct: None
- perf_profit_factor: None
- perf_net_expectancy_per_closed_trade: None
- perf_net_closed_pnl_after_fees_and_funding: 0
- perf_total_fees_paid: 0
- perf_funding_paid: 0
- perf_out_of_sample_validated: False
- event_counts: ENTRY_BLOCKED=5546, NO_SIGNAL=601, PAPER_POSITION_OPENED=3
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5535, max_open_positions=11

### event_paper_portfolio
- equity: 99.86295633
- cash: 97.93921197
- open_positions: 1
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: -0.07625564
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
- snapshots_inserted_total: 6315
- history_rows: 468137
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
- updated_at: 2026-12-18T09:32:39.096745+00:00
- started_at: 2026-12-18T04:04:50.210507+00:00
- last_cycle_at: 2026-12-18T09:31:07.259045+00:00
- last_success_at: 2026-12-18T09:31:09.092235+00:00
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
- last_success_at: 2026-12-18T09:32:15.930975+00:00
- seconds_since_success: 40.5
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
- updated_at: 2026-12-18T09:32:15.925444+00:00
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
- last_heartbeat_at: 2026-12-18T09:32:45.895955+00:00
- last_success_at: 2026-12-18T09:32:45.892353+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 6315
- history_rows: 468137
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
- closed_trades: 537
- net_pnl_total: -40.9541
- gross_pnl_total: -27.2949
- entry_fees_total: 6.6955
- funding_total: 0.278
- mean_net_per_trade: -0.07626
- stdev_net_per_trade: 0.64283
- t_stat_mean_net: -2.749
- mean_net_ci95_approx: [-0.13064, -0.02189]
- ci95_lower_above_zero: False
- win_rate_pct: 33.52
- avg_win: 0.3706
- avg_loss: -0.3016
- payoff_ratio: 1.229
- max_drawdown_of_closed_sequence: 42.389
- median_hold_minutes: 47.0
- by_side: LONG: n=276 net=-30.5623 win%=33.3; SHORT: n=261 net=-10.3918 win%=33.7
- by_close_reason: stop_loss: n=353 net=-87.9248 win%=0.0; take_profit: n=184 net=46.9707 win%=97.8
- by_symbol: MU-USD: n=177 net=-10.7572 win%=35.0; SKHY-USD: n=153 net=-5.849 win%=35.9; SKHYNIX-USD: n=116 net=-20.8109 win%=29.3; SPCX-USD: n=91 net=-3.537 win%=31.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-16T17:36:03.213756+00:00
- last_capture_at: 2026-12-18T09:32:45.873095+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=12, closed_trades=12, net_closed_pnl_after_fees_and_funding=0.9211642331308400000000000039, profit_factor=1.628710282376418078583726921, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.22588365660864 pf=0.0000 dd%=0.0279 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=5 net=0.1796215769144800000000000039 pf=1.2610 dd%=0.0891 blocked=insufficient_closed_trades
- fold 3: closed=6 net=0.96742631282500 pf=2.7559 dd%=0.0921 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3278 (failed 0), every 300.0s, 8 events / 160 books in the last round (6.3s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-18T09:32:48.191940+00:00
- complement_buy: observations=134026 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4172
- complement_sell: observations=134025 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4172
- set_buy: observations=3976 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3350 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=35710 mean_spread=0.00458 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2898.24
- spread[culture_fees]: books=11802 mean_spread=0.00992 mean_fee/share@mid=0.00055 mean_top5_depth_usd=4728.23
- spread[economics_fees]: books=15405 mean_spread=0.00375 mean_fee/share@mid=0.00059 mean_top5_depth_usd=283626.51
- spread[none]: books=4172 mean_spread=0.00811 mean_fee/share@mid=0.0 mean_top5_depth_usd=16453.03
- spread[politics_elections_fees]: books=46316 mean_spread=0.00173 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7060.09
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=17135 mean_spread=0.10439 mean_fee/share@mid=0.00906 mean_top5_depth_usd=89270.77
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=875, market_unusable=1696876, no_liquidity_on_a_leg=253211, set_augmented_event=20558, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=45758
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=746 outcomes={'stop': 316, 'gap': 284, 'open_at_end': 11, 'take': 135} take_rate=0.2993 (zero-edge 0.3333, z=-1.53) gross_mean_bps=-9.256 slippage_bps=18.67 | net bps/trade fee 4bps: mean -35.928 t=-3.01 n=451; fee 5bps: mean -37.928 t=-3.18 n=451
- overall contrarian: trades=737 outcomes={'gap': 287, 'stop': 303, 'open_at_end': 11, 'take': 136} take_rate=0.3098 (zero-edge 0.3333, z=-1.05) gross_mean_bps=-9.985 slippage_bps=22.01 | net bps/trade fee 4bps: mean -39.995 t=-3.01 n=439; fee 5bps: mean -41.995 t=-3.16 n=439
- category commodity: momentum: n=39 take=0.1282 net@4bps=-58.913 (t=-4.6); contrarian: n=32 take=0.2812 net@4bps=-22.352 (t=-1.18)
- category crypto: momentum: n=200 take=0.31 net@4bps=-20.34 (t=-2.43); contrarian: n=212 take=0.3255 net@4bps=-25.642 (t=-2.75)
- category equity: momentum: n=202 take=0.3317 net@4bps=-45.313 (t=-1.8); contrarian: n=185 take=0.3027 net@4bps=-59.396 (t=-2.02)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=10 take=0.2 net@4bps=-41.839 (t=-1.34)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15646 trades=22 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.84 slip=0.91 thin=0.0 snaps=15646 trades=42 take=0.1667 net=-51.943 (n=24)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15646 trades=27 take=0.125 net=-63.733 (n=8)
  - BTC-USD [crypto] spread=0.22 slip=0.13 thin=0.0 snaps=15646 trades=65 take=0.2821 net=-20.519 (n=39)
  - ETH-USD [crypto] spread=0.7 slip=0.36 thin=0.0 snaps=15646 trades=68 take=0.3488 net=-7.159 (n=43)
  - HYPE-USD [crypto] spread=3.28 slip=1.51 thin=0.0 snaps=15646 trades=104 take=0.3418 net=-19.526 (n=79)
  - SOL-USD [crypto] spread=2.26 slip=1.08 thin=0.0 snaps=15646 trades=65 take=0.2308 net=-36.342 (n=39)
  - MU-USD [equity] spread=3.75 slip=2.46 thin=0.0 snaps=14810 trades=89 take=0.2931 net=-24.188 (n=58)
  - SKHY-USD [equity] spread=6.59 slip=3.26 thin=0.0 snaps=14634 trades=87 take=0.386 net=-20.66 (n=57)
  - SKHYNIX-USD [equity] spread=6.84 slip=3.18 thin=0.0 snaps=14096 trades=94 take=0.377 net=-89.393 (n=61)
  - SPCX-USD [equity] spread=1.36 slip=2.01 thin=0.0 snaps=15646 trades=49 take=0.1923 net=-43.07 (n=26)
  - NAS100-USD [index] spread=1.15 slip=0.8 thin=0.0 snaps=15646 trades=23 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.13 slip=0.84 thin=0.0 snaps=15646 trades=11 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.461 bps (t=1.32, n=5686); basis slope on next move 0.04191 (t=2.76, n=19854)
- drift 15m: after a momentum signal the signed forward move is mean -0.079 bps (t=-0.1, n=2926); basis slope on next move 0.09232 (t=2.14, n=7119)
- drift 60m: after a momentum signal the signed forward move is mean 2.291 bps (t=1.04, n=1061); basis slope on next move -0.05302 (t=-0.32, n=1848)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1393 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-18T09:32:48.205320+00:00
- estimated daily return on the capital tied up (reward only): median 13.674%, best 1227.749%; markets >= 0.5%/day: 119, >= 2%/day: 94
- skipped: book_unavailable=1, one_sided_or_crossed_book=34
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will Professor X die in Avengers: Doomsday? | pool=200 v=6.5c min=50 capital=$47 reward=$200.00 ret=427.808% cover=1600.0 range=0.004 over 0.5h n=4
  - Will "Collect & Praise: Season 1" be the top global Netflix show this  | pool=200 v=6.5c min=20 capital=$19 reward=$75.09 ret=401.557% cover=1501.822 range=0.0 over 0.0h n=1
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=39 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 11/12 markets; per day: trading -1.61 USD + reward +413.45 USD = +411.84 USD (median market 1.6781, median return 0.008785)
  - trading alone, markets pooled per day: mean -1.61 USD/day (t=-0.13, worst day -140.31, 15 days) on 2000 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 297.49 USD/day = 72% of all reward): trading +4.65 + reward +115.96 = +120.60 USD/day over 11 markets
- touch: net positive in 11/12 markets; per day: trading -2.04 USD + reward +413.45 USD = +411.41 USD (median market 1.6781, median return 0.008785)
  - trading alone, markets pooled per day: mean -2.04 USD/day (t=-0.16, worst day -140.31, 15 days) on 2000 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 297.49 USD/day = 72% of all reward): trading +4.40 + reward +115.96 = +120.36 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=297.49 trade=-6.258768/-6.438122 worst=-61.096172 events=1895 days=14.0 inv_end=141.6581
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=75.92 trade=-4.260202/-4.260202 worst=-115.48762 events=2178 days=14.0 inv_end=434.2189
  - Will Loki die in Avengers: Doomsday? | n=100 reward=25.52 trade=6.029755/6.029755 worst=-9.681201 events=1463 days=14.0 inv_end=218.3559
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | n=100 reward=10.15 trade=1.732435/1.733984 worst=-36.691639 events=2247 days=14.0 inv_end=12.8657
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.15 trade=3.964449/3.964449 worst=-14.173167 events=5799 days=14.0 inv_end=72.9624
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.637113/1.637113 worst=-0.076114 events=564 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.06 trade=1.535769/1.535769 worst=-8.067101 events=4570 days=14.0 inv_end=18.6742
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.18 trade=0.0/0.0 worst=0.0 events=577 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=200 reward=0.07 trade=0.0/0.0 worst=0.0 events=2694 days=14.0 inv_end=0.0
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=100 reward=3.53 trade=-3.497354/-3.497354 worst=-47.452363 events=3110 days=14.0 inv_end=210.8924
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
