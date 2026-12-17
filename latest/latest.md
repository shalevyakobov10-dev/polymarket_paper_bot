# Paper session (paper only, no orders)

- started: 2026-12-17T08:42:12+00:00
- finished: 2026-12-17T14:12:41.087881+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50011923523

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 997.8978326134856300000000000
- cash: 960.3951239654658300000000000
- open_positions: 3
- closed_positions: 16
- closed_net_pnl: -2.264886347534169999999999992
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.2135
- perf_closed_trades: 16
- perf_winning_trades: 3
- perf_losing_trades: 13
- perf_win_rate_pct: 18.75
- perf_profit_factor: 0.2811
- perf_net_expectancy_per_closed_trade: -0.141555
- perf_net_closed_pnl_after_fees_and_funding: -2.264886347534169999999999992
- perf_total_fees_paid: 0.3995210035
- perf_funding_paid: -0.00185965596583
- perf_out_of_sample_validated: False
- event_counts: CLOSED=16, ENTRY_BLOCKED=16667, FUNDING_SETTLED=47, NO_SIGNAL=1444, PAPER_POSITION_OPENED=19
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=16208, max_open_positions=339, spread_too_wide=120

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
- snapshots_inserted_total: 7878
- history_rows: 473595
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
- updated_at: 2026-12-17T14:12:13.887305+00:00
- started_at: 2026-12-17T08:42:18.904825+00:00
- last_cycle_at: 2026-12-17T14:08:42.666882+00:00
- last_success_at: 2026-12-17T14:08:43.878510+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 9
- market_universe_discovered_last_cycle: 297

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
- last_success_at: 2026-12-17T14:12:35.518358+00:00
- seconds_since_success: 5.6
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
- updated_at: 2026-12-17T14:12:35.514306+00:00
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
- last_heartbeat_at: 2026-12-17T14:12:26.460005+00:00
- last_success_at: 2026-12-17T14:12:26.455231+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7878
- history_rows: 473595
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
- closed_trades: 517
- net_pnl_total: -41.6278
- gross_pnl_total: -28.4926
- entry_fees_total: 6.4467
- funding_total: 0.2512
- mean_net_per_trade: -0.08052
- stdev_net_per_trade: 0.65119
- t_stat_mean_net: -2.811
- mean_net_ci95_approx: [-0.13665, -0.02438]
- ci95_lower_above_zero: False
- win_rate_pct: 32.88
- avg_win: 0.3709
- avg_loss: -0.3017
- payoff_ratio: 1.229
- max_drawdown_of_closed_sequence: 41.7517
- median_hold_minutes: 46.1
- by_side: LONG: n=266 net=-30.481 win%=32.7; SHORT: n=251 net=-11.1468 win%=33.1
- by_close_reason: stop_loss: n=343 net=-84.9431 win%=0.0; take_profit: n=174 net=43.3153 win%=97.7
- by_symbol: MU-USD: n=171 net=-10.1703 win%=35.1; SKHY-USD: n=147 net=-5.4392 win%=36.1; SKHYNIX-USD: n=110 net=-22.3507 win%=26.4; SPCX-USD: n=89 net=-3.6676 win%=31.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-16T01:25:48.322898+00:00
- last_capture_at: 2026-12-17T14:12:26.414801+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=5, net_closed_pnl_after_fees_and_funding=0.7694317540734999999999999996, profit_factor=2.711127025118438774410442913, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=0.63993141643750 pf=3.7408 dd%=0.0132 blocked=insufficient_closed_trades
- fold 2: closed=1 net=-0.2161799970000000000000000004 pf=0.0000 dd%=0.0340 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=1 net=0.34568033463600 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3081 (failed 0), every 300.0s, 6 events / 160 books in the last round (6.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-17T14:12:21.910400+00:00
- complement_buy: observations=122596 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3936
- complement_sell: observations=122595 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3936
- set_buy: observations=3584 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3048 gross>0=301 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33825 mean_spread=0.00457 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2861.13
- spread[culture_fees]: books=11011 mean_spread=0.0098 mean_fee/share@mid=0.00053 mean_top5_depth_usd=4269.86
- spread[economics_fees]: books=14229 mean_spread=0.00368 mean_fee/share@mid=0.00059 mean_top5_depth_usd=262414.35
- spread[none]: books=3936 mean_spread=0.00847 mean_fee/share@mid=0.0 mean_top5_depth_usd=17248.69
- spread[politics_elections_fees]: books=39296 mean_spread=0.00179 mean_fee/share@mid=0.0016 mean_top5_depth_usd=7917.53
- spread[politics_fees]: books=1760 mean_spread=0.00456 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2554.32
- spread[sports_fees_v3]: books=16846 mean_spread=0.10577 mean_fee/share@mid=0.00909 mean_top5_depth_usd=90519.97
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=819, market_unusable=1603727, no_liquidity_on_a_leg=244849, set_augmented_event=18993, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=42666
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=755 outcomes={'gap': 286, 'stop': 331, 'open_at_end': 12, 'take': 126} take_rate=0.2757 (zero-edge 0.3333, z=-2.61) gross_mean_bps=-15.873 slippage_bps=18.81 | net bps/trade fee 4bps: mean -42.686 t=-3.64 n=457; fee 5bps: mean -44.686 t=-3.81 n=457
- overall contrarian: trades=727 outcomes={'gap': 290, 'stop': 286, 'open_at_end': 12, 'take': 139} take_rate=0.3271 (zero-edge 0.3333, z=-0.27) gross_mean_bps=-5.536 slippage_bps=22.93 | net bps/trade fee 4bps: mean -36.462 t=-2.65 n=425; fee 5bps: mean -38.462 t=-2.8 n=425
- category commodity: momentum: n=36 take=0.1389 net@4bps=-56.623 (t=-4.1); contrarian: n=39 take=0.3333 net@4bps=-10.772 (t=-0.6)
- category crypto: momentum: n=198 take=0.298 net@4bps=-23.58 (t=-2.84); contrarian: n=202 take=0.3366 net@4bps=-23.709 (t=-2.45)
- category equity: momentum: n=212 take=0.2877 net@4bps=-56.75 (t=-2.37); contrarian: n=175 take=0.32 net@4bps=-56.851 (t=-1.83)
- category index: momentum: n=11 take=0.0909 net@4bps=-69.936 (t=-3.32); contrarian: n=9 take=0.2222 net@4bps=-37.557 (t=-1.09)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15525 trades=21 take=0.0 net=-76.649 (n=6)
  - SILVER-USD [commodity] spread=1.87 slip=0.91 thin=0.0 snaps=15525 trades=41 take=0.1739 net=-50.433 (n=23)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.33 thin=0.0 snaps=15525 trades=25 take=0.1429 net=-59.797 (n=7)
  - BTC-USD [crypto] spread=0.21 slip=0.13 thin=0.0 snaps=15525 trades=65 take=0.3 net=-15.524 (n=40)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15525 trades=61 take=0.3056 net=-18.286 (n=36)
  - HYPE-USD [crypto] spread=3.34 slip=1.62 thin=0.0 snaps=15525 trades=108 take=0.3133 net=-26.483 (n=83)
  - SOL-USD [crypto] spread=2.42 slip=1.11 thin=0.0 snaps=15525 trades=65 take=0.2564 net=-30.551 (n=39)
  - MU-USD [equity] spread=4.18 slip=2.48 thin=0.0 snaps=15255 trades=95 take=0.2769 net=-33.388 (n=65)
  - SKHY-USD [equity] spread=6.61 slip=3.24 thin=0.0 snaps=15075 trades=86 take=0.3571 net=-28.336 (n=56)
  - SKHYNIX-USD [equity] spread=6.83 slip=3.37 thin=0.0 snaps=14419 trades=92 take=0.2982 net=-117.504 (n=57)
  - SPCX-USD [equity] spread=3.46 slip=2.06 thin=0.0 snaps=15525 trades=57 take=0.1765 net=-46.36 (n=34)
  - NAS100-USD [index] spread=1.15 slip=0.87 thin=0.0 snaps=15526 trades=26 take=0.1111 net=-65.677 (n=9)
  - SP500-USD [index] spread=1.13 slip=0.85 thin=0.0 snaps=15525 trades=13 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.12 bps (t=0.35, n=5678); basis slope on next move 0.00089 (t=0.06, n=19851)
- drift 15m: after a momentum signal the signed forward move is mean -0.486 bps (t=-0.66, n=2921); basis slope on next move -0.00756 (t=-0.17, n=7147)
- drift 60m: after a momentum signal the signed forward move is mean 3.025 bps (t=1.39, n=1069); basis slope on next move -0.06153 (t=-0.37, n=1862)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1292 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-17T14:12:21.930510+00:00
- estimated daily return on the capital tied up (reward only): median 11.994%, best 1227.749%; markets >= 0.5%/day: 122, >= 2%/day: 99
- skipped: book_unavailable=1, one_sided_or_crossed_book=29
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will "Collect & Praise: Season 1" be the top global Netflix show this  | pool=200 v=6.5c min=20 capital=$19 reward=$75.09 ret=401.557% cover=1501.822 range=0.0 over 0.0h n=1
  - Will the US national average gas price be between $3.3600 and $3.3699  | pool=200 v=4.5c min=20 capital=$19 reward=$36.59 ret=347.927% cover=731.814 range=0.0455 over 15.47h n=85
  - Will "Unaccustomed Earth: Season 1" be the top global Netflix show thi | pool=200 v=6.5c min=20 capital=$19 reward=$63.45 ret=339.284% cover=1268.924 range=0.0 over 0.0h n=1
  - Will MrBeast's next video get between 30 and 35 million views on day 1 | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=100.0 range=0.3205 over 0.5h n=4
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=29 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 10/12 markets; per day: trading -20.96 USD + reward +189.12 USD = +168.16 USD (median market 3.1885, median return 0.02408)
  - trading alone, markets pooled per day: mean -20.96 USD/day (t=-1.14, worst day -213.18, 15 days) on 1761 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 77.64 USD/day = 41% of all reward): trading -20.31 + reward +111.47 = +91.16 USD/day over 11 markets
- touch: net positive in 10/12 markets; per day: trading -19.26 USD + reward +189.12 USD = +169.86 USD (median market 3.1885, median return 0.02408)
  - trading alone, markets pooled per day: mean -19.26 USD/day (t=-1.13, worst day -187.33, 15 days) on 1761 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 77.64 USD/day = 41% of all reward): trading -18.62 + reward +111.47 = +92.86 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=100 reward=77.64 trade=-0.642276/-0.642276 worst=-61.066153 events=1646 days=14.0 inv_end=49.3768
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=54.65 trade=-13.742276/-12.157928 worst=-140.089671 events=2492 days=14.0 inv_end=240.876
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=26.35 trade=-3.418679/-3.183518 worst=-64.401491 events=1047 days=14.0 inv_end=277.0775
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=100 reward=15.81 trade=-0.778339/-0.778339 worst=-12.692348 events=1488 days=14.0 inv_end=6.6629
  - Congress Overrides Trump's Veto of Epstein Files Transparency  | n=50 reward=9.33 trade=-2.459633/-2.459633 worst=-36.894494 events=118 days=14.0 inv_end=50.0
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.33 trade=4.293206/4.293206 worst=-21.024099 events=5781 days=14.0 inv_end=422.826
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.637036/1.637036 worst=-0.076114 events=580 days=14.0 inv_end=400.0
  - Senate Votes to Override Trump's Veto of Epstein Files Transpa | n=50 reward=4.01 trade=-2.859269/-2.859269 worst=-42.889032 events=105 days=14.0 inv_end=100.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.16 trade=0.0/0.0 worst=0.0 events=2868 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.15 trade=0.0/0.0 worst=0.0 events=710 days=14.0 inv_end=0.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 5; verdict: collecting (5/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -44.77 USD/day (t=-1.07), net with reward +36.65 USD/day (t=0.88, worst day -126.31); markets net positive 7/10
- touch: trading pooled -47.99 USD/day (t=-1.16), net with reward +33.43 USD/day (t=0.81, worst day -126.31); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-20.4198/-20.4198 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-20.4198/-20.4198 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.6077/-6.5786 events=314
  - Will the average Ornn B300 rental price in January 2027 be abo | reward=0.91 trade=-1.3856/-3.6056 events=86
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serb | reward=1.68 trade=-1.3507/-1.3507 events=107
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
