# Paper session (paper only, no orders)

- started: 2026-12-09T06:42:14+00:00
- finished: 2026-12-09T12:12:40.217655+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48245575790

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.97223566774112
- cash: 961.19611141218706
- open_positions: 3
- closed_positions: 8
- closed_net_pnl: -1.33007721281294
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1037
- perf_closed_trades: 8
- perf_winning_trades: 1
- perf_losing_trades: 7
- perf_win_rate_pct: 12.50
- perf_profit_factor: 0.2047
- perf_net_expectancy_per_closed_trade: -0.166260
- perf_net_closed_pnl_after_fees_and_funding: -1.33007721281294
- perf_total_fees_paid: 0.1995433235
- perf_funding_paid: -0.00214111068706
- perf_out_of_sample_validated: False
- event_counts: CLOSED=8, ENTRY_BLOCKED=11187, FUNDING_SETTLED=30, NO_SIGNAL=982, PAPER_POSITION_OPENED=11
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10960, max_open_positions=225, spread_too_wide=2

### event_paper_portfolio
- equity: 100.0525213
- cash: 96.0
- open_positions: 2
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.0525213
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
- markets_loaded_last_cycle: 7
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7794
- history_rows: 241429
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
- updated_at: 2026-12-09T12:12:15.922721+00:00
- started_at: 2026-12-09T06:42:23.593463+00:00
- last_cycle_at: 2026-12-09T12:08:44.760535+00:00
- last_success_at: 2026-12-09T12:08:45.914390+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 7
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
- last_success_at: 2026-12-09T12:11:51.659838+00:00
- seconds_since_success: 48.6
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
- updated_at: 2026-12-09T12:11:51.656091+00:00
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
- last_heartbeat_at: 2026-12-09T12:12:08.562695+00:00
- last_success_at: 2026-12-09T12:12:08.561539+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7794
- history_rows: 241429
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
- closed_trades: 237
- net_pnl_total: -13.8939
- gross_pnl_total: -7.8322
- entry_fees_total: 2.955
- funding_total: 0.156
- mean_net_per_trade: -0.05862
- stdev_net_per_trade: 0.44141
- t_stat_mean_net: -2.045
- mean_net_ci95_approx: [-0.11482, -0.00243]
- ci95_lower_above_zero: False
- win_rate_pct: 33.76
- avg_win: 0.3741
- avg_loss: -0.2791
- payoff_ratio: 1.34
- max_drawdown_of_closed_sequence: 14.0178
- median_hold_minutes: 55.7
- by_side: SHORT: n=120 net=-2.5304 win%=36.7; LONG: n=117 net=-11.3635 win%=30.8
- by_close_reason: stop_loss: n=156 net=-38.765 win%=0.0; take_profit: n=81 net=24.871 win%=98.8
- by_symbol: MU-USD: n=76 net=-7.1429 win%=34.2; SKHY-USD: n=69 net=-0.4972 win%=39.1; SKHYNIX-USD: n=51 net=-5.694 win%=23.5; SPCX-USD: n=41 net=-0.5598 win%=36.6
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-08T00:16:28.961693+00:00
- last_capture_at: 2026-12-09T12:12:41.448242+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=-1.32839138314834, profit_factor=0.2139453360527225957130688357, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.52985792477944 pf=0.0000 dd%=0.0629 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=4 net=-0.33720947203720 pf=0.5174 dd%=0.0355 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=-0.46132398633170 pf=0.0000 dd%=0.0577 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 804 (failed 0), every 300.0s, 4 events / 159 books in the last round (6.6s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-09T12:12:25.061739+00:00
- complement_buy: observations=32511 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=287
- complement_sell: observations=32511 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=287
- set_buy: observations=1165 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=719 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00060 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=7546 mean_spread=0.00399 mean_fee/share@mid=0.00042 mean_top5_depth_usd=1672.66
- spread[culture_fees]: books=991 mean_spread=0.00574 mean_fee/share@mid=0.0008 mean_top5_depth_usd=308.59
- spread[economics_fees]: books=3737 mean_spread=0.00116 mean_fee/share@mid=0.00011 mean_top5_depth_usd=127946.55
- spread[none]: books=287 mean_spread=0.00454 mean_fee/share@mid=0.0 mean_top5_depth_usd=7064.1
- spread[politics_elections_fees]: books=16939 mean_spread=0.00196 mean_fee/share@mid=0.00145 mean_top5_depth_usd=8004.76
- spread[politics_fees]: books=1139 mean_spread=0.00352 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1220.46
- spread[sports_fees_v3]: books=1104 mean_spread=0.02082 mean_fee/share@mid=0.00857 mean_top5_depth_usd=140353.15
- spread[tech_fees]: books=226 mean_spread=0.01174 mean_fee/share@mid=0.00979 mean_top5_depth_usd=14669.79
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=173, market_unusable=559354, no_liquidity_on_a_leg=63344, set_augmented_event=4328, set_book_missing_or_unusable=4, set_incomplete_event=650, token_budget=11821
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1277 outcomes={'timeout': 22, 'stop': 666, 'gap': 236, 'take': 341, 'open_at_end': 12} take_rate=0.3386 (zero-edge 0.3333, z=0.36) gross_mean_bps=-1.0 slippage_bps=6.15 | net bps/trade fee 4bps: mean -15.154 t=-3.98 n=1029; fee 5bps: mean -17.154 t=-4.51 n=1029
- overall contrarian: trades=1293 outcomes={'stop': 693, 'timeout': 19, 'gap': 238, 'take': 332, 'open_at_end': 11} take_rate=0.3239 (zero-edge 0.3333, z=-0.64) gross_mean_bps=-5.51 slippage_bps=4.77 | net bps/trade fee 4bps: mean -18.283 t=-4.9 n=1044; fee 5bps: mean -20.283 t=-5.43 n=1044
- category commodity: momentum: n=53 take=0.25 net@4bps=-27.023 (t=-1.89); contrarian: n=54 take=0.2128 net@4bps=-34.036 (t=-2.65)
- category crypto: momentum: n=678 take=0.3348 net@4bps=-17.129 (t=-3.56); contrarian: n=695 take=0.3583 net@4bps=-11.033 (t=-2.29)
- category equity: momentum: n=279 take=0.375 net@4bps=-6.005 (t=-0.84); contrarian: n=281 take=0.2609 net@4bps=-33.47 (t=-5.12)
- category index: momentum: n=19 take=0.0769 net@4bps=-45.928 (t=-2.82); contrarian: n=14 take=0.1429 net@4bps=-12.561 (t=-0.58)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15546 trades=24 take=0.2222 net=-25.225 (n=12)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15547 trades=41 take=0.3478 net=-13.695 (n=26)
  - WTIOIL-USD [commodity] spread=4.84 slip=2.49 thin=0.0 snaps=15547 trades=27 take=0.0833 net=-51.564 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.21 thin=0.0 snaps=15547 trades=190 take=0.3158 net=-17.276 (n=171)
  - ETH-USD [crypto] spread=0.7 slip=0.49 thin=0.0 snaps=15546 trades=150 take=0.3511 net=-14.625 (n=131)
  - HYPE-USD [crypto] spread=4.06 slip=1.83 thin=0.0 snaps=15545 trades=227 take=0.3636 net=-9.923 (n=209)
  - SOL-USD [crypto] spread=4.4 slip=2.07 thin=0.0 snaps=15546 trades=186 take=0.3054 net=-27.962 (n=167)
  - MU-USD [equity] spread=2.17 slip=1.31 thin=0.0 snaps=15025 trades=99 take=0.4324 net=11.463 (n=75)
  - SKHY-USD [equity] spread=6.2 slip=3.07 thin=0.0 snaps=14952 trades=111 take=0.3896 net=-4.204 (n=78)
  - SKHYNIX-USD [equity] spread=6.68 slip=3.24 thin=0.0 snaps=14560 trades=114 take=0.3247 net=-24.281 (n=78)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15546 trades=65 take=0.3409 net=-6.526 (n=48)
  - NAS100-USD [index] spread=0.75 slip=0.49 thin=0.0 snaps=15547 trades=31 take=0.0909 net=-54.945 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15546 trades=12 take=0.0 net=-20.68 (n=5)
- drift 5m: after a momentum signal the signed forward move is mean -0.057 bps (t=-0.13, n=8625); basis slope on next move 0.02358 (t=1.36, n=20269)
- drift 15m: after a momentum signal the signed forward move is mean -1.53 bps (t=-1.58, n=3959); basis slope on next move -0.0656 (t=-1.49, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean -5.916 bps (t=-1.84, n=1260); basis slope on next move -0.39668 (t=-2.24, n=1829)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=136 (failed 0), markets scored=50, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-09T12:12:25.060805+00:00
- estimated daily return on the capital tied up (reward only): median 0.688%, best 323.716%; markets >= 0.5%/day: 30, >= 2%/day: 12
- skipped: book_unavailable=1, one_sided_or_crossed_book=1
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=454 v=6.5c min=200 capital=$187 reward=$34.62 ret=102.805% cover=0.269 range=0.22 over 12.09h n=74
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=296 v=4.5c min=200 capital=$191 reward=$296.00 ret=83.214% cover=46.25 range=0.574 over 9.75h n=49
  - Next Israeli government formed by December 11, 2026? | pool=300 v=4.5c min=100 capital=$96 reward=$9.24 ret=50.867% cover=0.377 range=0.415 over 22.38h n=136
  - Will Lindsay Clancy be the #1 searched person on Google this year? | pool=379 v=4.5c min=200 capital=$191 reward=$18.08 ret=36.464% cover=4.52 range=0.18 over 11.09h n=68
  - Next Israeli government formed by December 10, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$2.47 ret=34.349% cover=0.457 range=0.415 over 22.38h n=136
  - Next Israeli government formed by December 12, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$2.24 ret=33.775% cover=0.488 range=0.33 over 22.38h n=136
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | pool=295 v=6.5c min=200 capital=$187 reward=$117.94 ret=22.154% cover=1.675 range=0.2905 over 18.72h n=12
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
