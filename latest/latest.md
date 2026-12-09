# Paper session (paper only, no orders)

- started: 2026-12-09T01:05:34+00:00
- finished: 2026-12-09T06:35:55.127906+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48201327661

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.30773611743430
- cash: 974.14029648563430
- open_positions: 2
- closed_positions: 6
- closed_net_pnl: -0.88347423636570
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0701
- perf_closed_trades: 6
- perf_winning_trades: 1
- perf_losing_trades: 5
- perf_win_rate_pct: 16.67
- perf_profit_factor: 0.2792
- perf_net_expectancy_per_closed_trade: -0.147246
- perf_net_closed_pnl_after_fees_and_funding: -0.88347423636570
- perf_total_fees_paid: 0.1496294510
- perf_funding_paid: -0.00415321463430
- perf_out_of_sample_validated: False
- event_counts: CLOSED=6, ENTRY_BLOCKED=5655, FUNDING_SETTLED=12, NO_SIGNAL=497, PAPER_POSITION_OPENED=8
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5544, max_open_positions=111

### event_paper_portfolio
- equity: 100.05033543
- cash: 96.0
- open_positions: 2
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.05033544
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
- markets_loaded_last_cycle: 10
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7652
- history_rows: 233635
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
- updated_at: 2026-12-09T06:35:46.322212+00:00
- started_at: 2026-12-09T01:07:37.945706+00:00
- last_cycle_at: 2026-12-09T06:34:14.665722+00:00
- last_success_at: 2026-12-09T06:34:16.318896+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 10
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
- last_success_at: 2026-12-09T06:35:30.880578+00:00
- seconds_since_success: 24.2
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
- updated_at: 2026-12-09T06:35:30.877751+00:00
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
- last_heartbeat_at: 2026-12-09T06:35:33.569563+00:00
- last_success_at: 2026-12-09T06:35:33.568291+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 12
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 7652
- history_rows: 233635
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 12
- markets_with_verified_fee_schedule: 3
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 235
- net_pnl_total: -13.4473
- gross_pnl_total: -7.4376
- entry_fees_total: 2.9301
- funding_total: 0.154
- mean_net_per_trade: -0.05722
- stdev_net_per_trade: 0.44302
- t_stat_mean_net: -1.98
- mean_net_ci95_approx: [-0.11387, -0.00058]
- ci95_lower_above_zero: False
- win_rate_pct: 34.04
- avg_win: 0.3741
- avg_loss: -0.2798
- payoff_ratio: 1.337
- max_drawdown_of_closed_sequence: 13.9135
- median_hold_minutes: 55.7
- by_side: SHORT: n=119 net=-2.3002 win%=37.0; LONG: n=116 net=-11.1472 win%=31.0
- by_close_reason: stop_loss: n=154 net=-38.3184 win%=0.0; take_profit: n=81 net=24.871 win%=98.8
- by_symbol: MU-USD: n=74 net=-6.6963 win%=35.1; SKHY-USD: n=69 net=-0.4972 win%=39.1; SKHYNIX-USD: n=51 net=-5.694 win%=23.5; SPCX-USD: n=41 net=-0.5598 win%=36.6
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-07T18:41:08.639838+00:00
- last_capture_at: 2026-12-09T06:35:33.556650+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.202085311495949999999999993, profit_factor=0.2405940984735563078644713048, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.4478940993018900000000000000 pf=0.0000 dd%=0.0406 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=-0.0902780528424799999999999995 pf=0.8084 dd%=0.0213 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.6639131593515799999999999931 pf=0.0000 dd%=0.0870 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 737 (failed 0), every 300.0s, 5 events / 160 books in the last round (8.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-09T06:35:36.340986+00:00
- complement_buy: observations=28684 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=276
- complement_sell: observations=28684 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=276
- set_buy: observations=1037 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=591 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00060 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=7456 mean_spread=0.00395 mean_fee/share@mid=0.00042 mean_top5_depth_usd=1628.34
- spread[culture_fees]: books=936 mean_spread=0.00556 mean_fee/share@mid=0.00077 mean_top5_depth_usd=281.07
- spread[economics_fees]: books=3402 mean_spread=0.00116 mean_fee/share@mid=0.00011 mean_top5_depth_usd=124755.55
- spread[none]: books=276 mean_spread=0.00468 mean_fee/share@mid=0.0 mean_top5_depth_usd=7135.37
- spread[politics_elections_fees]: books=14058 mean_spread=0.00198 mean_fee/share@mid=0.00156 mean_top5_depth_usd=9228.7
- spread[politics_fees]: books=1047 mean_spread=0.0036 mean_fee/share@mid=0.00036 mean_top5_depth_usd=1196.54
- spread[sports_fees_v3]: books=897 mean_spread=0.02293 mean_fee/share@mid=0.0081 mean_top5_depth_usd=118651.76
- spread[tech_fees]: books=70 mean_spread=0.01503 mean_fee/share@mid=0.00877 mean_top5_depth_usd=7385.21
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=168, market_unusable=528658, no_liquidity_on_a_leg=60320, set_augmented_event=3724, set_book_missing_or_unusable=4, set_incomplete_event=612, token_budget=10619
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1316 outcomes={'timeout': 24, 'stop': 692, 'gap': 223, 'take': 365, 'open_at_end': 12} take_rate=0.3453 (zero-edge 0.3333, z=0.83) gross_mean_bps=0.638 slippage_bps=5.94 | net bps/trade fee 4bps: mean -13.305 t=-3.57 n=1081; fee 5bps: mean -15.305 t=-4.11 n=1081
- overall contrarian: trades=1350 outcomes={'timeout': 22, 'gap': 226, 'stop': 742, 'take': 348, 'open_at_end': 12} take_rate=0.3193 (zero-edge 0.3333, z=-0.99) gross_mean_bps=-7.058 slippage_bps=4.79 | net bps/trade fee 4bps: mean -19.844 t=-5.52 n=1112; fee 5bps: mean -21.844 t=-6.07 n=1112
- category commodity: momentum: n=62 take=0.2642 net@4bps=-24.916 (t=-1.85); contrarian: n=61 take=0.2453 net@4bps=-27.525 (t=-2.21)
- category crypto: momentum: n=712 take=0.3455 net@4bps=-13.821 (t=-2.93); contrarian: n=739 take=0.3451 net@4bps=-14.703 (t=-3.18)
- category equity: momentum: n=287 take=0.3714 net@4bps=-7.145 (t=-1.01); contrarian: n=296 take=0.2715 net@4bps=-31.665 (t=-4.93)
- category index: momentum: n=20 take=0.0833 net@4bps=-47.378 (t=-3.36); contrarian: n=16 take=0.1429 net@4bps=-9.276 (t=-0.49)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15545 trades=26 take=0.25 net=-25.103 (n=15)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15545 trades=45 take=0.3214 net=-19.128 (n=31)
  - WTIOIL-USD [commodity] spread=4.82 slip=2.41 thin=0.0 snaps=15545 trades=27 take=0.1538 net=-35.954 (n=16)
  - BTC-USD [crypto] spread=0.21 slip=0.19 thin=0.0 snaps=15545 trades=197 take=0.3296 net=-14.19 (n=179)
  - ETH-USD [crypto] spread=0.7 slip=0.49 thin=0.0 snaps=15544 trades=152 take=0.3582 net=-12.034 (n=134)
  - HYPE-USD [crypto] spread=4.12 slip=2.01 thin=0.0 snaps=15543 trades=239 take=0.3694 net=-8.049 (n=222)
  - SOL-USD [crypto] spread=4.41 slip=2.03 thin=0.0 snaps=15544 trades=195 take=0.322 net=-22.039 (n=177)
  - MU-USD [equity] spread=2.17 slip=1.3 thin=0.0 snaps=15019 trades=105 take=0.4125 net=5.686 (n=81)
  - SKHY-USD [equity] spread=6.19 slip=3.04 thin=0.0 snaps=14978 trades=109 take=0.3846 net=-4.972 (n=79)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.22 thin=0.0 snaps=14557 trades=112 take=0.3158 net=-26.885 (n=77)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15545 trades=66 take=0.3696 net=-0.963 (n=50)
  - NAS100-USD [index] spread=0.75 slip=0.52 thin=0.0 snaps=15545 trades=30 take=0.1 net=-51.99 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15545 trades=13 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.06 bps (t=0.13, n=8834); basis slope on next move 0.02654 (t=1.52, n=20264)
- drift 15m: after a momentum signal the signed forward move is mean -1.317 bps (t=-1.34, n=4022); basis slope on next move -0.05762 (t=-1.23, n=7197)
- drift 60m: after a momentum signal the signed forward move is mean 0.674 bps (t=0.21, n=1273); basis slope on next move -0.5118 (t=-2.89, n=1829)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=102 (failed 0), markets scored=50, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-09T06:35:36.330688+00:00
- estimated daily return on the capital tied up (reward only): median 0.666%, best 323.716%; markets >= 0.5%/day: 30, >= 2%/day: 12
- skipped: book_unavailable=1
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=350 v=4.5c min=50 capital=$48 reward=$110.69 ret=220.645% cover=10.062 range=0.31 over 9.81h n=55
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=545 v=6.5c min=200 capital=$187 reward=$48.82 ret=116.499% cover=0.372 range=0.22 over 6.47h n=40
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=484 v=4.5c min=200 capital=$191 reward=$484.00 ret=79.849% cover=39.672 range=0.246 over 7.97h n=43
  - Next Israeli government formed by December 11, 2026? | pool=300 v=4.5c min=100 capital=$96 reward=$11.59 ret=64.835% cover=0.283 range=0.375 over 16.77h n=102
  - Next Israeli government formed by December 12, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$0.57 ret=43.020% cover=0.071 range=0.33 over 16.77h n=102
  - Next Israeli government formed by December 10, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=39.965% cover=0.375 range=0.35 over 16.77h n=102
  - Will Lindsay Clancy be the #1 searched person on Google this year? | pool=481 v=4.5c min=200 capital=$191 reward=$481.00 ret=29.091% cover=68.714 range=0.18 over 9.81h n=60
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | pool=300 v=6.5c min=200 capital=$187 reward=$286.44 ret=18.434% cover=5.324 range=0.2905 over 11.27h n=11
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
