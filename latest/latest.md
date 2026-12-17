# Paper session (paper only, no orders)

- started: 2026-12-17T02:54:26+00:00
- finished: 2026-12-17T08:24:48.992580+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49962068597

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.2261591179642400000000000
- cash: 960.7098751903392400000000000
- open_positions: 3
- closed_positions: 10
- closed_net_pnl: -1.877370931160759999999999998
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1807
- perf_closed_trades: 10
- perf_winning_trades: 1
- perf_losing_trades: 9
- perf_win_rate_pct: 10.00
- perf_profit_factor: 0.0967
- perf_net_expectancy_per_closed_trade: -0.187737
- perf_net_closed_pnl_after_fees_and_funding: -1.877370931160759999999999998
- perf_total_fees_paid: 0.2494858300
- perf_funding_paid: -0.00336689883924
- perf_out_of_sample_validated: False
- event_counts: CLOSED=10, ENTRY_BLOCKED=11088, FUNDING_SETTLED=29, NO_SIGNAL=969, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10755, max_open_positions=214, spread_too_wide=119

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
- snapshots_inserted_total: 7620
- history_rows: 473984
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
- updated_at: 2026-12-17T08:24:41.268374+00:00
- started_at: 2026-12-17T02:54:28.414285+00:00
- last_cycle_at: 2026-12-17T08:21:39.155628+00:00
- last_success_at: 2026-12-17T08:21:41.261030+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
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
- last_success_at: 2026-12-17T08:24:23.127666+00:00
- seconds_since_success: 25.9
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
- updated_at: 2026-12-17T08:24:23.123689+00:00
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
- last_heartbeat_at: 2026-12-17T08:24:36.831966+00:00
- last_success_at: 2026-12-17T08:24:36.829062+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7620
- history_rows: 473984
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
- closed_trades: 511
- net_pnl_total: -41.2403
- gross_pnl_total: -28.2566
- entry_fees_total: 6.3718
- funding_total: 0.2497
- mean_net_per_trade: -0.08071
- stdev_net_per_trade: 0.65426
- t_stat_mean_net: -2.788
- mean_net_ci95_approx: [-0.13743, -0.02398]
- ci95_lower_above_zero: False
- win_rate_pct: 32.88
- avg_win: 0.3712
- avg_loss: -0.302
- payoff_ratio: 1.229
- max_drawdown_of_closed_sequence: 41.3642
- median_hold_minutes: 45.9
- by_side: LONG: n=262 net=-30.5583 win%=32.4; SHORT: n=249 net=-10.682 win%=33.3
- by_close_reason: stop_loss: n=339 net=-83.8709 win%=0.0; take_profit: n=172 net=42.6306 win%=97.7
- by_symbol: MU-USD: n=168 net=-9.9048 win%=35.1; SKHY-USD: n=144 net=-5.3172 win%=36.1; SKHYNIX-USD: n=110 net=-22.3507 win%=26.4; SPCX-USD: n=89 net=-3.6676 win%=31.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-15T19:25:43.278005+00:00
- last_capture_at: 2026-12-17T08:24:36.663710+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=11, net_closed_pnl_after_fees_and_funding=-2.891814405642559999999999996, profit_factor=0.1063182713088155965047793365, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.7440729129990399999999999967 pf=0.0000 dd%=0.0895 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=6 net=-0.876119439956019999999999999 pf=0.2820 dd%=0.1103 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=-1.27162205268750 pf=0.0000 dd%=0.1395 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3014 (failed 0), every 300.0s, 8 events / 160 books in the last round (9.6s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-17T08:24:30.249155+00:00
- complement_buy: observations=118880 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3915
- complement_sell: observations=118879 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3915
- set_buy: observations=3501 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2972 gross>0=301 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33671 mean_spread=0.00456 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2812.5
- spread[culture_fees]: books=10877 mean_spread=0.00991 mean_fee/share@mid=0.00053 mean_top5_depth_usd=3541.05
- spread[economics_fees]: books=13894 mean_spread=0.00366 mean_fee/share@mid=0.00059 mean_top5_depth_usd=257442.57
- spread[none]: books=3915 mean_spread=0.00851 mean_fee/share@mid=0.0 mean_top5_depth_usd=17331.48
- spread[politics_elections_fees]: books=36683 mean_spread=0.00184 mean_fee/share@mid=0.00164 mean_top5_depth_usd=8308.91
- spread[politics_fees]: books=1460 mean_spread=0.00418 mean_fee/share@mid=0.00046 mean_top5_depth_usd=1684.94
- spread[sports_fees_v3]: books=16687 mean_spread=0.10657 mean_fee/share@mid=0.00909 mean_top5_depth_usd=91169.0
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=815, market_unusable=1573741, no_liquidity_on_a_leg=241676, set_augmented_event=18412, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=41390
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=767 outcomes={'gap': 289, 'stop': 339, 'take': 128, 'open_at_end': 11} take_rate=0.2741 (zero-edge 0.3333, z=-2.72) gross_mean_bps=-15.973 slippage_bps=18.58 | net bps/trade fee 4bps: mean -42.553 t=-3.7 n=467; fee 5bps: mean -44.553 t=-3.87 n=467
- overall contrarian: trades=738 outcomes={'gap': 290, 'stop': 302, 'open_at_end': 11, 'take': 135} take_rate=0.3089 (zero-edge 0.3333, z=-1.08) gross_mean_bps=-9.847 slippage_bps=22.49 | net bps/trade fee 4bps: mean -40.342 t=-3.02 n=437; fee 5bps: mean -42.342 t=-3.17 n=437
- category commodity: momentum: n=44 take=0.1818 net@4bps=-47.218 (t=-3.42); contrarian: n=44 take=0.2727 net@4bps=-25.088 (t=-1.57)
- category crypto: momentum: n=196 take=0.2908 net@4bps=-25.011 (t=-3.01); contrarian: n=204 take=0.3235 net@4bps=-27.128 (t=-2.85)
- category equity: momentum: n=216 take=0.287 net@4bps=-56.126 (t=-2.39); contrarian: n=179 take=0.3073 net@4bps=-59.044 (t=-1.94)
- category index: momentum: n=11 take=0.0909 net@4bps=-69.936 (t=-3.32); contrarian: n=10 take=0.2 net@4bps=-42.241 (t=-1.35)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15533 trades=22 take=0.1429 net=-45.154 (n=7)
  - SILVER-USD [commodity] spread=1.87 slip=0.91 thin=0.0 snaps=15532 trades=43 take=0.16 net=-54.483 (n=25)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15533 trades=30 take=0.25 net=-33.286 (n=12)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15532 trades=65 take=0.3 net=-15.019 (n=40)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15532 trades=59 take=0.2647 net=-28.232 (n=34)
  - HYPE-USD [crypto] spread=3.32 slip=1.58 thin=0.0 snaps=15533 trades=106 take=0.321 net=-24.435 (n=81)
  - SOL-USD [crypto] spread=2.42 slip=1.21 thin=0.0 snaps=15533 trades=67 take=0.2439 net=-33.226 (n=41)
  - MU-USD [equity] spread=2.97 slip=2.4 thin=0.0 snaps=15241 trades=94 take=0.2698 net=-34.463 (n=63)
  - SKHY-USD [equity] spread=6.59 slip=3.28 thin=0.0 snaps=15082 trades=88 take=0.3729 net=-23.338 (n=59)
  - SKHYNIX-USD [equity] spread=6.79 slip=3.36 thin=0.0 snaps=14350 trades=93 take=0.2857 net=-122.173 (n=56)
  - SPCX-USD [equity] spread=0.74 slip=2.04 thin=0.0 snaps=15533 trades=61 take=0.1842 net=-45.617 (n=38)
  - NAS100-USD [index] spread=1.15 slip=0.82 thin=0.0 snaps=15533 trades=26 take=0.1111 net=-65.677 (n=9)
  - SP500-USD [index] spread=1.01 slip=0.84 thin=0.0 snaps=15533 trades=13 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.146 bps (t=0.43, n=5760); basis slope on next move 0.00453 (t=0.28, n=19855)
- drift 15m: after a momentum signal the signed forward move is mean -0.935 bps (t=-1.27, n=2962); basis slope on next move -0.00458 (t=-0.1, n=7169)
- drift 60m: after a momentum signal the signed forward move is mean 3.756 bps (t=1.73, n=1078); basis slope on next move 0.0031 (t=0.02, n=1864)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1258 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-17T08:24:30.213844+00:00
- estimated daily return on the capital tied up (reward only): median 11.464%, best 1227.749%; markets >= 0.5%/day: 122, >= 2%/day: 99
- skipped: book_unavailable=1, one_sided_or_crossed_book=28
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=511.777% cover=150.51 range=0.3105 over 34.96h n=47
  - Senate Votes to Override Trump's Veto of Epstein Files Transparency Ac | pool=1000 v=4.5c min=50 capital=$48 reward=$3.31 ret=479.463% cover=26.493 range=0.34 over 3.17h n=20
  - Congress Overrides Trump's Veto of Epstein Files Transparency Act II? | pool=1000 v=4.5c min=50 capital=$48 reward=$2.21 ret=477.557% cover=17.714 range=0.325 over 3.17h n=20
  - Will the US national average gas price be between $3.3600 and $3.3699  | pool=200 v=4.5c min=20 capital=$19 reward=$33.40 ret=355.811% cover=667.965 range=0.0455 over 14.67h n=81
  - House Votes to Override Trump's Veto of Epstein Files Transparency Act | pool=1000 v=4.5c min=50 capital=$48 reward=$1.58 ret=171.938% cover=12.643 range=0.385 over 3.17h n=20
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 9), quote at 0.5 x max spread
- trade fetch: requests=27 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/9 markets; per day: trading -14.61 USD + reward +63.31 USD = +48.69 USD (median market 0.6069, median return 0.01271)
  - trading alone, markets pooled per day: mean -14.61 USD/day (t=-0.94, worst day -198.62, 15 days) on 1399 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 37.39 USD/day = 59% of all reward): trading +0.82 + reward +25.92 = +26.74 USD/day over 8 markets
- touch: net positive in 8/9 markets; per day: trading -13.01 USD + reward +63.31 USD = +50.29 USD (median market 0.6069, median return 0.01271)
  - trading alone, markets pooled per day: mean -13.01 USD/day (t=-0.87, worst day -198.62, 15 days) on 1399 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 37.39 USD/day = 59% of all reward): trading +0.57 + reward +25.92 = +26.49 USD/day over 8 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=37.39 trade=-15.428505/-13.584239 worst=-140.089671 events=2282 days=14.0 inv_end=547.6477
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=100 reward=23.42 trade=-1.688389/-1.688389 worst=-61.066153 events=1485 days=14.0 inv_end=16.6723
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.14 trade=2.607161/2.607161 worst=-16.427328 events=5738 days=14.0 inv_end=256.466
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.11 trade=1.635492/1.635492 worst=-0.076114 events=580 days=14.0 inv_end=400.0
  - Senate Votes to Override Trump's Veto of Epstein Files Transpa | n=50 reward=3.30 trade=-2.609478/-2.609478 worst=-39.142174 events=42 days=14.0 inv_end=100.0
  - House Votes to Override Trump's Veto of Epstein Files Transpar | n=50 reward=1.66 trade=-1.054085/-1.054085 worst=-15.811276 events=54 days=14.0 inv_end=100.0
  - Will the US federal government take a stake in NVIDIA by March | n=20 reward=0.17 trade=0.238982/0.238982 worst=-4.182362 events=120 days=14.0 inv_end=1.3
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.19 trade=0.0/0.0 worst=0.0 events=2885 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) Q1 revenue be above $33B? | n=50 reward=0.18 trade=-0.026779/-0.026779 worst=-0.207112 events=36 days=14.0 inv_end=50.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.10 trade=0.0/0.0 worst=0.0 events=709 days=14.0 inv_end=0.0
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
