# Paper session (paper only, no orders)

- started: 2026-12-08T19:27:06+00:00
- finished: 2026-12-09T00:57:32.167775+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48141473352

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.50160084718243
- cash: 961.98973456242612
- open_positions: 3
- closed_positions: 2
- closed_net_pnl: -0.51779342057388
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0978
- perf_closed_trades: 2
- perf_winning_trades: 0
- perf_losing_trades: 2
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.258897
- perf_net_closed_pnl_after_fees_and_funding: -0.51779342057388
- perf_total_fees_paid: 0.0499728130
- perf_funding_paid: -0.00040539242612
- perf_out_of_sample_validated: False
- event_counts: CLOSED=2, ENTRY_BLOCKED=2002, FUNDING_SETTLED=3, NO_SIGNAL=123, PAPER_POSITION_OPENED=5
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=1917, max_open_positions=85

### event_paper_portfolio
- equity: 100.05674145
- cash: 96.0
- open_positions: 2
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.05674145
- total_fees: 0.00614
- win_rate_pct: 0.0
- max_drawdown_pct: 0.08476915
- new_entries_halted: False
- circuit_breaker_tripped: False

### event_worker
- worker_state: running
- cycles: 24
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
- snapshots_inserted_total: 2628
- history_rows: 225931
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
- updated_at: 2026-12-09T00:57:26.675627+00:00
- started_at: 2026-12-08T23:01:22.646914+00:00
- last_cycle_at: 2026-12-09T00:56:54.521252+00:00
- last_success_at: 2026-12-09T00:56:56.674477+00:00
- cycles: 24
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
- last_success_at: 2026-12-09T00:57:21.693180+00:00
- seconds_since_success: 10.5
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
- updated_at: 2026-12-09T00:57:21.689387+00:00
- starting_cash: 100.0
- cash: 96.0
- equity_peak: 100.05674145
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
- last_heartbeat_at: 2026-12-09T00:57:31.771016+00:00
- last_success_at: 2026-12-09T00:57:31.769514+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 2628
- history_rows: 225931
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
- closed_trades: 229
- net_pnl_total: -12.5638
- gross_pnl_total: -6.6996
- entry_fees_total: 2.8551
- funding_total: 0.1581
- mean_net_per_trade: -0.05486
- stdev_net_per_trade: 0.44712
- t_stat_mean_net: -1.857
- mean_net_ci95_approx: [-0.11278, 0.00305]
- ci95_lower_above_zero: False
- win_rate_pct: 34.5
- avg_win: 0.3745
- avg_loss: -0.281
- payoff_ratio: 1.333
- max_drawdown_of_closed_sequence: 12.6877
- median_hold_minutes: 57.7
- by_side: SHORT: n=116 net=-2.0798 win%=37.1; LONG: n=113 net=-10.4841 win%=31.9
- by_close_reason: stop_loss: n=149 net=-37.0926 win%=0.0; take_profit: n=80 net=24.5288 win%=98.8
- by_symbol: MU-USD: n=72 net=-6.248 win%=36.1; SKHY-USD: n=67 net=-0.516 win%=38.8; SKHYNIX-USD: n=50 net=-5.4606 win%=24.0; SPCX-USD: n=40 net=-0.3392 win%=37.5
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-07T13:08:52.101723+00:00
- last_capture_at: 2026-12-09T00:57:31.757542+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=9, net_closed_pnl_after_fees_and_funding=0.89863776877191, profit_factor=1.983514426896308014021606798, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=0.803821098897 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 2: closed=3 net=0.42962208700741 pf=2.9537 dd%=0.0033 blocked=insufficient_closed_trades
- fold 3: closed=4 net=-0.33480541713250 pf=0.5174 dd%=0.0391 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 670 (failed 0), every 300.0s, 5 events / 160 books in the last round (7.8s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-09T00:57:10.565633+00:00
- complement_buy: observations=25083 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=257
- complement_sell: observations=25083 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=257
- set_buy: observations=970 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=524 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00060 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=7379 mean_spread=0.00395 mean_fee/share@mid=0.00042 mean_top5_depth_usd=1643.46
- spread[culture_fees]: books=936 mean_spread=0.00556 mean_fee/share@mid=0.00077 mean_top5_depth_usd=281.07
- spread[economics_fees]: books=3067 mean_spread=0.00116 mean_fee/share@mid=0.00012 mean_top5_depth_usd=123471.23
- spread[none]: books=257 mean_spread=0.00495 mean_fee/share@mid=0.0 mean_top5_depth_usd=7237.49
- spread[politics_elections_fees]: books=11177 mean_spread=0.00198 mean_fee/share@mid=0.00172 mean_top5_depth_usd=11112.54
- spread[politics_fees]: books=762 mean_spread=0.00378 mean_fee/share@mid=0.00037 mean_top5_depth_usd=1145.45
- spread[sports_fees_v3]: books=893 mean_spread=0.02296 mean_fee/share@mid=0.0081 mean_top5_depth_usd=119157.4
- spread[tech_fees]: books=70 mean_spread=0.01503 mean_fee/share@mid=0.00877 mean_top5_depth_usd=7385.21
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=167, market_unusable=483645, no_liquidity_on_a_leg=56804, set_augmented_event=2957, set_book_missing_or_unusable=4, set_incomplete_event=549, token_budget=8570
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1322 outcomes={'timeout': 26, 'stop': 693, 'gap': 209, 'take': 382, 'open_at_end': 12} take_rate=0.3553 (zero-edge 0.3333, z=1.53) gross_mean_bps=2.964 slippage_bps=6.05 | net bps/trade fee 4bps: mean -11.087 t=-2.99 n=1101; fee 5bps: mean -13.087 t=-3.53 n=1101
- overall contrarian: trades=1371 outcomes={'timeout': 25, 'gap': 210, 'stop': 768, 'take': 356, 'open_at_end': 12} take_rate=0.3167 (zero-edge 0.3333, z=-1.18) gross_mean_bps=-7.586 slippage_bps=4.72 | net bps/trade fee 4bps: mean -20.305 t=-5.75 n=1149; fee 5bps: mean -22.305 t=-6.31 n=1149
- category commodity: momentum: n=62 take=0.3019 net@4bps=-17.911 (t=-1.32); contrarian: n=61 take=0.2157 net@4bps=-31.925 (t=-2.64)
- category crypto: momentum: n=733 take=0.3547 net@4bps=-11.846 (t=-2.54); contrarian: n=770 take=0.3429 net@4bps=-15.296 (t=-3.39)
- category equity: momentum: n=287 take=0.3777 net@4bps=-5.402 (t=-0.76); contrarian: n=302 take=0.2703 net@4bps=-31.311 (t=-4.91)
- category index: momentum: n=19 take=0.0909 net@4bps=-45.452 (t=-3.09); contrarian: n=16 take=0.1429 net@4bps=-9.276 (t=-0.49)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15518 trades=25 take=0.3077 net=-18.75 (n=15)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15518 trades=43 take=0.3704 net=-8.461 (n=30)
  - WTIOIL-USD [commodity] spread=4.82 slip=2.4 thin=0.0 snaps=15518 trades=27 take=0.1538 net=-33.849 (n=17)
  - BTC-USD [crypto] spread=0.22 slip=0.23 thin=0.0 snaps=15518 trades=199 take=0.3462 net=-10.672 (n=182)
  - ETH-USD [crypto] spread=0.7 slip=0.5 thin=0.0 snaps=15517 trades=156 take=0.3741 net=-7.919 (n=139)
  - HYPE-USD [crypto] spread=4.15 slip=1.94 thin=0.0 snaps=15516 trades=243 take=0.3744 net=-6.764 (n=227)
  - SOL-USD [crypto] spread=4.47 slip=2.17 thin=0.0 snaps=15517 trades=202 take=0.3243 net=-22.185 (n=185)
  - MU-USD [equity] spread=2.16 slip=1.35 thin=0.0 snaps=15262 trades=101 take=0.4359 net=11.008 (n=79)
  - SKHY-USD [equity] spread=6.23 slip=3.07 thin=0.0 snaps=15013 trades=107 take=0.3947 net=-2.679 (n=78)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.17 thin=0.0 snaps=14551 trades=112 take=0.3117 net=-26.71 (n=79)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15517 trades=66 take=0.3617 net=-1.977 (n=51)
  - NAS100-USD [index] spread=0.75 slip=0.49 thin=0.0 snaps=15518 trades=28 take=0.1111 net=-49.53 (n=13)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15517 trades=13 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean -0.052 bps (t=-0.11, n=8902); basis slope on next move 0.03333 (t=1.91, n=20278)
- drift 15m: after a momentum signal the signed forward move is mean -0.944 bps (t=-0.95, n=4041); basis slope on next move 0.01709 (t=0.36, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean 2.802 bps (t=0.88, n=1271); basis slope on next move -0.31737 (t=-1.82, n=1823)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=68 (failed 0), markets scored=50, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-09T00:57:10.543335+00:00
- estimated daily return on the capital tied up (reward only): median 0.697%, best 323.716%; markets >= 0.5%/day: 31, >= 2%/day: 11
- skipped: book_unavailable=1
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=333 v=4.5c min=20 capital=$19 reward=$154.64 ret=306.469% cover=27.614 range=0.22 over 4.17h n=23
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=500 v=6.5c min=200 capital=$187 reward=$500.00 ret=243.993% cover=4.329 range=0.22 over 0.83h n=6
  - Next Israeli government formed by December 11, 2026? | pool=300 v=4.5c min=100 capital=$96 reward=$4.93 ret=94.506% cover=0.137 range=0.36 over 11.13h n=68
  - Next Israeli government formed by December 12, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$0.41 ret=62.797% cover=0.058 range=0.33 over 11.13h n=68
  - Next Israeli government formed by December 10, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$2.00 ret=52.575% cover=0.227 range=0.35 over 11.13h n=68
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=422 v=4.5c min=200 capital=$191 reward=$25.28 ret=27.965% cover=2.58 range=0.0695 over 2.67h n=17
  - Will Lindsay Clancy be the #1 searched person on Google this year? | pool=328 v=4.5c min=200 capital=$191 reward=$31.28 ret=16.306% cover=31.282 range=0.16 over 4.17h n=26
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | pool=287 v=6.5c min=100 capital=$94 reward=$2.59 ret=4.960% cover=0.471 range=0.0375 over 1.67h n=10
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
