# Paper session (paper only, no orders)

- started: 2026-12-08T13:49:18+00:00
- finished: 2026-12-08T19:19:38.490716+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48073992165

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 996.9072033896207200000000000
- cash: 959.0536323061048700000000000
- open_positions: 3
- closed_positions: 80
- closed_net_pnl: -3.574583243895130000000000015
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.5101
- perf_closed_trades: 80
- perf_winning_trades: 26
- perf_losing_trades: 54
- perf_win_rate_pct: 32.50
- perf_profit_factor: 0.7330
- perf_net_expectancy_per_closed_trade: -0.044682
- perf_net_closed_pnl_after_fees_and_funding: -3.574583243895130000000000015
- perf_total_fees_paid: 1.9933095710
- perf_funding_paid: 0.02573167289513
- perf_out_of_sample_validated: False
- event_counts: CLOSED=80, ENTRY_BLOCKED=53963, FUNDING_SETTLED=158, NO_SIGNAL=3888, PAPER_POSITION_OPENED=83
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=51098, instrument_or_position_notional_constraint=1, max_open_positions=1708, open_position_market_data_incomplete=1080, spread_too_wide=76

### event_paper_portfolio
- equity: 100.05236971
- cash: 96.0
- open_positions: 2
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.05236972
- total_fees: 0.00614
- win_rate_pct: 0.0
- max_drawdown_pct: 0.08476915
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
- snapshots_inserted_total: 7758
- history_rows: 218242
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
- updated_at: 2026-12-08T19:19:21.318534+00:00
- started_at: 2026-12-08T13:49:20.705936+00:00
- last_cycle_at: 2026-12-08T19:15:48.773511+00:00
- last_success_at: 2026-12-08T19:15:51.305169+00:00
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
- last_success_at: 2026-12-08T19:19:20.041066+00:00
- seconds_since_success: 18.4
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
- updated_at: 2026-12-08T19:19:20.038276+00:00
- starting_cash: 100.0
- cash: 96.0
- equity_peak: 100.05245051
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
- last_heartbeat_at: 2026-12-08T19:19:23.255447+00:00
- last_success_at: 2026-12-08T19:19:23.254052+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7758
- history_rows: 218242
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
- closed_trades: 222
- net_pnl_total: -11.5405
- gross_pnl_total: -5.85
- entry_fees_total: 2.7678
- funding_total: 0.159
- mean_net_per_trade: -0.05198
- stdev_net_per_trade: 0.45224
- t_stat_mean_net: -1.713
- mean_net_ci95_approx: [-0.11147, 0.00751]
- ci95_lower_above_zero: False
- win_rate_pct: 35.14
- avg_win: 0.3744
- avg_loss: -0.283
- payoff_ratio: 1.323
- max_drawdown_of_closed_sequence: 11.6848
- median_hold_minutes: 57.8
- by_side: SHORT: n=114 net=-1.597 win%=37.7; LONG: n=108 net=-9.9435 win%=32.4
- by_close_reason: stop_loss: n=143 net=-35.6916 win%=0.0; take_profit: n=79 net=24.1511 win%=98.7
- by_symbol: MU-USD: n=70 net=-5.7979 win%=37.1; SKHY-USD: n=66 net=-0.2583 win%=39.4; SKHYNIX-USD: n=48 net=-4.9754 win%=25.0; SPCX-USD: n=38 net=-0.5089 win%=36.8
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-07T07:40:59.632057+00:00
- last_capture_at: 2026-12-08T19:19:23.201151+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.99690361977284, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.79765882675912 pf=0.0000 dd%=0.1197 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.66938686823428 pf=0.0000 dd%=0.1011 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=-0.52985792477944 pf=0.0000 dd%=0.0629 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 603 (failed 0), every 300.0s, 8 events / 160 books in the last round (7.5s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-08T19:19:22.286063+00:00
- complement_buy: observations=21334 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=239
- complement_sell: observations=21334 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=239
- set_buy: observations=773 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=376 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00043 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00043 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=7370 mean_spread=0.00395 mean_fee/share@mid=0.00042 mean_top5_depth_usd=1643.29
- spread[culture_fees]: books=936 mean_spread=0.00556 mean_fee/share@mid=0.00077 mean_top5_depth_usd=281.07
- spread[economics_fees]: books=2779 mean_spread=0.00116 mean_fee/share@mid=0.00012 mean_top5_depth_usd=122934.24
- spread[none]: books=239 mean_spread=0.00525 mean_fee/share@mid=0.0 mean_top5_depth_usd=7352.76
- spread[politics_elections_fees]: books=8328 mean_spread=0.00196 mean_fee/share@mid=0.00197 mean_top5_depth_usd=14225.76
- spread[politics_fees]: books=526 mean_spread=0.00401 mean_fee/share@mid=0.00037 mean_top5_depth_usd=1209.67
- spread[sports_fees_v3]: books=544 mean_spread=0.0314 mean_fee/share@mid=0.00794 mean_top5_depth_usd=94415.43
- spread[tech_fees]: books=70 mean_spread=0.01503 mean_fee/share@mid=0.00877 mean_top5_depth_usd=7385.21
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=166, market_unusable=454158, no_liquidity_on_a_leg=53541, set_augmented_event=2371, set_book_missing_or_unusable=4, set_incomplete_event=517, token_budget=7176
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1324 outcomes={'timeout': 30, 'stop': 699, 'gap': 192, 'open_at_end': 13, 'take': 390} take_rate=0.3581 (zero-edge 0.3333, z=1.74) gross_mean_bps=4.049 slippage_bps=6.07 | net bps/trade fee 4bps: mean -10.025 t=-2.73 n=1119; fee 5bps: mean -12.025 t=-3.27 n=1119
- overall contrarian: trades=1383 outcomes={'timeout': 28, 'gap': 193, 'open_at_end': 13, 'stop': 785, 'take': 364} take_rate=0.3168 (zero-edge 0.3333, z=-1.19) gross_mean_bps=-7.266 slippage_bps=4.55 | net bps/trade fee 4bps: mean -19.814 t=-5.68 n=1177; fee 5bps: mean -21.814 t=-6.26 n=1177
- category commodity: momentum: n=68 take=0.2632 net@4bps=-21.474 (t=-1.71); contrarian: n=61 take=0.1961 net@4bps=-34.171 (t=-2.83)
- category crypto: momentum: n=732 take=0.3603 net@4bps=-10.196 (t=-2.18); contrarian: n=781 take=0.3423 net@4bps=-15.144 (t=-3.38)
- category equity: momentum: n=299 take=0.3814 net@4bps=-5.016 (t=-0.72); contrarian: n=317 take=0.2774 net@4bps=-28.951 (t=-4.61)
- category index: momentum: n=20 take=0.0909 net@4bps=-39.7 (t=-2.63); contrarian: n=18 take=0.125 net@4bps=-12.898 (t=-0.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15509 trades=27 take=0.2 net=-30.09 (n=18)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15509 trades=44 take=0.3793 net=-6.359 (n=32)
  - WTIOIL-USD [commodity] spread=4.86 slip=2.45 thin=0.0 snaps=15509 trades=27 take=0.0769 net=-39.731 (n=18)
  - BTC-USD [crypto] spread=0.22 slip=0.21 thin=0.0 snaps=15509 trades=197 take=0.35 net=-9.701 (n=181)
  - ETH-USD [crypto] spread=0.7 slip=0.49 thin=0.0 snaps=15508 trades=158 take=0.3662 net=-10.07 (n=142)
  - HYPE-USD [crypto] spread=4.14 slip=1.92 thin=0.0 snaps=15508 trades=244 take=0.3843 net=-4.291 (n=229)
  - SOL-USD [crypto] spread=4.52 slip=2.23 thin=0.0 snaps=15508 trades=196 take=0.3352 net=-18.306 (n=180)
  - MU-USD [equity] spread=2.16 slip=1.36 thin=0.0 snaps=15300 trades=104 take=0.4096 net=4.476 (n=84)
  - SKHY-USD [equity] spread=6.26 slip=3.07 thin=0.0 snaps=15011 trades=109 take=0.4198 net=3.347 (n=82)
  - SKHYNIX-USD [equity] spread=6.65 slip=3.36 thin=0.0 snaps=14602 trades=114 take=0.3133 net=-27.09 (n=84)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15509 trades=63 take=0.3864 net=2.558 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.53 thin=0.0 snaps=15509 trades=28 take=0.1111 net=-41.021 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15509 trades=13 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.104 bps (t=0.23, n=8941); basis slope on next move 0.03192 (t=1.84, n=20288)
- drift 15m: after a momentum signal the signed forward move is mean -0.687 bps (t=-0.69, n=4053); basis slope on next move -0.05084 (t=-1.14, n=7201)
- drift 60m: after a momentum signal the signed forward move is mean -2.583 bps (t=-0.79, n=1276); basis slope on next move -0.27065 (t=-1.74, n=1822)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=34 (failed 0), markets scored=45, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-08T19:19:22.281653+00:00
- estimated daily return on the capital tied up (reward only): median 0.576%, best 314.136%; markets >= 0.5%/day: 25, >= 2%/day: 6
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Next Israeli government formed by December 11, 2026? | pool=300 v=4.5c min=100 capital=$96 reward=$28.51 ret=94.986% cover=9.505 range=0.175 over 5.5h n=34
  - Next Israeli government formed by December 12, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.48 ret=51.948% cover=3.865 range=0.13 over 5.5h n=34
  - Next Israeli government formed by December 10, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$6.54 ret=50.248% cover=1.521 range=0.055 over 5.5h n=34
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | pool=287 v=6.5c min=100 capital=$94 reward=$2.59 ret=4.960% cover=0.471 range=0.0375 over 1.67h n=10
  - Will the average Ornn H200 rental price in December 2026 be above $6.2 | pool=285 v=4.5c min=50 capital=$48 reward=$0.98 ret=2.031% cover=0.28 range=0.04 over 5.5h n=34
  - Will TIME’s 2026 Person of the Year fall under Democrats / Midterms? | pool=559 v=3.5c min=200 capital=$193 reward=$1.73 ret=1.693% cover=0.867 range=0.015 over 5.5h n=34
  - Will the average Ornn H200 rental price in January 2027 be above $6.00 | pool=285 v=4.5c min=50 capital=$48 reward=$0.55 ret=1.634% cover=0.111 range=0.025 over 5.5h n=34
  - Will the average Ornn H200 rental price in December 2026 be above $6.5 | pool=285 v=4.5c min=50 capital=$48 reward=$0.38 ret=1.493% cover=0.153 range=0.03 over 5.5h n=34
  - Will the average Ornn H200 rental price in December 2026 be above $6.0 | pool=285 v=4.5c min=50 capital=$48 reward=$0.43 ret=1.483% cover=0.072 range=0.01 over 5.5h n=34
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
