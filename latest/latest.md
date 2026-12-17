# Paper session (paper only, no orders)

- started: 2026-12-16T21:08:44+00:00
- finished: 2026-12-17T02:39:10.241766+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49903922667

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.2690473391250000000000000
- cash: 961.0730825470312500000000000
- open_positions: 3
- closed_positions: 8
- closed_net_pnl: -1.432474967468749999999999994
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1764
- perf_closed_trades: 8
- perf_winning_trades: 1
- perf_losing_trades: 7
- perf_win_rate_pct: 12.50
- perf_profit_factor: 0.1230
- perf_net_expectancy_per_closed_trade: -0.179059
- perf_net_closed_pnl_after_fees_and_funding: -1.432474967468749999999999994
- perf_total_fees_paid: 0.1993323715
- perf_funding_paid: -0.00032040403125
- perf_out_of_sample_validated: False
- event_counts: CLOSED=8, ENTRY_BLOCKED=5547, FUNDING_SETTLED=15, NO_SIGNAL=382, PAPER_POSITION_OPENED=11
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5238, max_open_positions=190, spread_too_wide=119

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7706
- history_rows: 474450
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
- updated_at: 2026-12-17T02:38:41.353342+00:00
- started_at: 2026-12-16T21:10:53.293471+00:00
- last_cycle_at: 2026-12-17T02:37:39.301888+00:00
- last_success_at: 2026-12-17T02:37:41.346361+00:00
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
- last_success_at: 2026-12-17T02:39:00.009386+00:00
- seconds_since_success: 10.2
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
- updated_at: 2026-12-17T02:39:00.006619+00:00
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
- last_heartbeat_at: 2026-12-17T02:38:46.915919+00:00
- last_success_at: 2026-12-17T02:38:46.914096+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7706
- history_rows: 474450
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
- closed_trades: 509
- net_pnl_total: -40.7954
- gross_pnl_total: -27.8588
- entry_fees_total: 6.3468
- funding_total: 0.2527
- mean_net_per_trade: -0.08015
- stdev_net_per_trade: 0.65548
- t_stat_mean_net: -2.759
- mean_net_ci95_approx: [-0.13709, -0.0232]
- ci95_lower_above_zero: False
- win_rate_pct: 33.01
- avg_win: 0.3712
- avg_loss: -0.3025
- payoff_ratio: 1.227
- max_drawdown_of_closed_sequence: 41.2468
- median_hold_minutes: 45.9
- by_side: LONG: n=262 net=-30.5583 win%=32.4; SHORT: n=247 net=-10.2371 win%=33.6
- by_close_reason: stop_loss: n=337 net=-83.426 win%=0.0; take_profit: n=172 net=42.6306 win%=97.7
- by_symbol: MU-USD: n=168 net=-9.9048 win%=35.1; SKHY-USD: n=143 net=-5.0903 win%=36.4; SKHYNIX-USD: n=110 net=-22.3507 win%=26.4; SPCX-USD: n=88 net=-3.4496 win%=31.8
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-15T13:48:21.650647+00:00
- last_capture_at: 2026-12-17T02:38:46.900686+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=15, closed_trades=14, net_closed_pnl_after_fees_and_funding=0.2862741825825399999999999898, profit_factor=1.151049515211790464135855197, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=7 net=-0.4419171295499999999999999996 pf=0.6204 dd%=0.0442 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.1244186587474600000000000106 pf=0.7407 dd%=0.0174 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=4 net=0.852609970880 pf=4.3954 dd%=0.0108 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2947 (failed 0), every 300.0s, 3 events / 160 books in the last round (7.8s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-17T02:38:51.594823+00:00
- complement_buy: observations=117525 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3866
- complement_sell: observations=117524 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3866
- set_buy: observations=3441 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2912 gross>0=279 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33657 mean_spread=0.00456 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2810.19
- spread[culture_fees]: books=10765 mean_spread=0.00998 mean_fee/share@mid=0.00054 mean_top5_depth_usd=3434.78
- spread[economics_fees]: books=13624 mean_spread=0.00364 mean_fee/share@mid=0.00059 mean_top5_depth_usd=247537.36
- spread[none]: books=3866 mean_spread=0.00855 mean_fee/share@mid=0.0 mean_top5_depth_usd=17543.32
- spread[politics_elections_fees]: books=35826 mean_spread=0.00183 mean_fee/share@mid=0.00162 mean_top5_depth_usd=8249.5
- spread[politics_fees]: books=1415 mean_spread=0.00411 mean_fee/share@mid=0.00046 mean_top5_depth_usd=1518.62
- spread[sports_fees_v3]: books=16679 mean_spread=0.10651 mean_fee/share@mid=0.00909 mean_top5_depth_usd=91206.13
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=741, market_unusable=1479130, no_liquidity_on_a_leg=233854, set_augmented_event=17833, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=39949
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=788 outcomes={'gap': 292, 'stop': 356, 'open_at_end': 13, 'take': 127} take_rate=0.2629 (zero-edge 0.3333, z=-3.28) gross_mean_bps=-18.606 slippage_bps=18.04 | net bps/trade fee 4bps: mean -44.65 t=-4.01 n=483; fee 5bps: mean -46.65 t=-4.19 n=483
- overall contrarian: trades=749 outcomes={'gap': 295, 'stop': 300, 'open_at_end': 12, 'take': 142} take_rate=0.3213 (zero-edge 0.3333, z=-0.54) gross_mean_bps=-6.83 slippage_bps=22.36 | net bps/trade fee 4bps: mean -37.191 t=-2.81 n=442; fee 5bps: mean -39.191 t=-2.96 n=442
- category commodity: momentum: n=44 take=0.1591 net@4bps=-52.38 (t=-4.0); contrarian: n=44 take=0.3182 net@4bps=-14.638 (t=-0.87)
- category crypto: momentum: n=209 take=0.2727 net@4bps=-29.066 (t=-3.69); contrarian: n=202 take=0.3267 net@4bps=-26.533 (t=-2.75)
- category equity: momentum: n=219 take=0.2831 net@4bps=-56.699 (t=-2.45); contrarian: n=186 take=0.3226 net@4bps=-53.83 (t=-1.83)
- category index: momentum: n=11 take=0.0909 net@4bps=-69.936 (t=-3.32); contrarian: n=10 take=0.2 net@4bps=-42.241 (t=-1.35)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15508 trades=22 take=0.0 net=-77.803 (n=7)
  - SILVER-USD [commodity] spread=1.86 slip=0.91 thin=0.0 snaps=15507 trades=44 take=0.1538 net=-56.046 (n=26)
  - WTIOIL-USD [commodity] spread=4.52 slip=2.25 thin=0.0 snaps=15508 trades=29 take=0.2727 net=-27.536 (n=11)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15507 trades=70 take=0.2667 net=-23.473 (n=45)
  - ETH-USD [crypto] spread=0.69 slip=0.4 thin=0.0 snaps=15507 trades=61 take=0.25 net=-31.761 (n=36)
  - HYPE-USD [crypto] spread=3.31 slip=1.61 thin=0.0 snaps=15508 trades=108 take=0.3133 net=-25.983 (n=83)
  - SOL-USD [crypto] spread=2.43 slip=1.21 thin=0.0 snaps=15508 trades=71 take=0.2222 net=-38.187 (n=45)
  - MU-USD [equity] spread=2.7 slip=2.21 thin=0.0 snaps=15212 trades=98 take=0.2576 net=-37.015 (n=66)
  - SKHY-USD [equity] spread=6.59 slip=3.27 thin=0.0 snaps=15037 trades=88 take=0.386 net=-21.168 (n=57)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.32 thin=0.0 snaps=14673 trades=96 take=0.2759 net=-121.277 (n=58)
  - SPCX-USD [equity] spread=0.73 slip=2.02 thin=0.0 snaps=15509 trades=61 take=0.1842 net=-45.617 (n=38)
  - NAS100-USD [index] spread=1.14 slip=0.8 thin=0.0 snaps=15508 trades=27 take=0.1111 net=-65.677 (n=9)
  - SP500-USD [index] spread=0.99 slip=0.7 thin=0.0 snaps=15508 trades=13 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.164 bps (t=0.49, n=5928); basis slope on next move 0.0053 (t=0.32, n=19888)
- drift 15m: after a momentum signal the signed forward move is mean -1.119 bps (t=-1.53, n=3032); basis slope on next move -0.0007 (t=-0.02, n=7169)
- drift 60m: after a momentum signal the signed forward move is mean 2.737 bps (t=1.27, n=1094); basis slope on next move -0.16252 (t=-0.94, n=1855)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1224 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-17T02:38:51.590377+00:00
- estimated daily return on the capital tied up (reward only): median 10.609%, best 1227.749%; markets >= 0.5%/day: 123, >= 2%/day: 99
- skipped: book_unavailable=1, one_sided_or_crossed_book=27
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=699.557% cover=42.017 range=0.3105 over 10.66h n=31
  - Will the US national average gas price be between $3.3600 and $3.3699  | pool=200 v=4.5c min=20 capital=$19 reward=$59.34 ret=296.570% cover=1186.744 range=0.0455 over 8.91h n=48
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
  - Buccaneers vs. Ravens: O/U 44.5 | pool=2742.86 v=2.5c min=1000 capital=$975 reward=$809.02 ret=118.693% cover=1.528 range=0.597 over 2.72h n=17
  - Bears vs. Dolphins: O/U 38.5 | pool=2742.86 v=2.5c min=1000 capital=$975 reward=$2742.86 ret=110.596% cover=7.619 range=0.425 over 4.56h n=26
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 10), quote at 0.5 x max spread
- trade fetch: requests=35 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/10 markets; per day: trading -9.53 USD + reward +23.73 USD = +14.21 USD (median market 0.5403, median return 0.003177)
  - trading alone, markets pooled per day: mean -9.53 USD/day (t=-0.54, worst day -239.69, 15 days) on 1823 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 19.57 USD/day = 82% of all reward): trading +0.40 + reward +4.16 = +4.56 USD/day over 9 markets
- touch: net positive in 8/10 markets; per day: trading -9.77 USD + reward +23.73 USD = +13.96 USD (median market 0.5403, median return 0.003177)
  - trading alone, markets pooled per day: mean -9.77 USD/day (t=-0.56, worst day -239.69, 15 days) on 1823 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 19.57 USD/day = 82% of all reward): trading +0.15 + reward +4.16 = +4.32 USD/day over 9 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=19.57 trade=-9.925489/-9.925489 worst=-140.089671 events=2007 days=14.0 inv_end=144.4121
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.27 trade=4.340956/4.340956 worst=-20.526707 events=5698 days=14.0 inv_end=426.466
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.633032/1.633032 worst=-0.076114 events=580 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.10 trade=0.725585/0.725585 worst=-5.070708 events=5197 days=14.0 inv_end=86.0247
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.09 trade=0.487567/0.487567 worst=-17.561721 events=2922 days=14.0 inv_end=600.0
  - Will the US federal government take a stake in NVIDIA by March | n=20 reward=0.27 trade=0.23861/0.23861 worst=-4.182362 events=112 days=14.0 inv_end=1.3
  - Will Anthropic (ANT) 2027 revenue be above $220B? | n=50 reward=0.18 trade=0.195902/0.195902 worst=0.0 events=16 days=14.0 inv_end=50.0
  - Will Anthropic (ANT) Q1 revenue be above $33B? | n=50 reward=0.31 trade=-0.026779/-0.026779 worst=-0.207112 events=36 days=14.0 inv_end=50.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.15 trade=0.0/0.0 worst=0.0 events=708 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.13 trade=0.0/0.0 worst=0.0 events=2876 days=14.0 inv_end=0.0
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
