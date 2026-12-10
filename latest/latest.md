# Paper session (paper only, no orders)

- started: 2026-12-09T23:36:13+00:00
- finished: 2026-12-10T05:06:37.521766+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48431796906

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 996.6702484709010300000000000
- cash: 959.4715232082510300000000000
- open_positions: 3
- closed_positions: 70
- closed_net_pnl: -3.143754416748970000000000003
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3339
- perf_closed_trades: 70
- perf_winning_trades: 23
- perf_losing_trades: 47
- perf_win_rate_pct: 32.86
- perf_profit_factor: 0.7359
- perf_net_expectancy_per_closed_trade: -0.044911
- perf_net_closed_pnl_after_fees_and_funding: -3.143754416748970000000000003
- perf_total_fees_paid: 1.7467983730
- perf_funding_paid: -0.00436195625103
- perf_out_of_sample_validated: False
- event_counts: CLOSED=70, ENTRY_BLOCKED=28467, FUNDING_SETTLED=81, NO_SIGNAL=1980, PAPER_POSITION_OPENED=73
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=27461, max_open_positions=996, spread_too_wide=10

### event_paper_portfolio
- equity: 100.05885652
- cash: 100.05885652
- open_positions: 0
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: 0.0
- total_fees: 0.00909
- win_rate_pct: 50.0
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
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7900
- history_rows: 265217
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
- updated_at: 2026-12-10T05:06:27.088099+00:00
- started_at: 2026-12-09T23:36:15.381315+00:00
- last_cycle_at: 2026-12-10T05:02:25.929327+00:00
- last_success_at: 2026-12-10T05:02:27.076243+00:00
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
- last_success_at: 2026-12-10T05:06:29.848037+00:00
- seconds_since_success: 7.7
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
- updated_at: 2026-12-10T05:06:29.842529+00:00
- starting_cash: 100.0
- cash: 100.05885652
- equity_peak: 100.05885652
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
- last_heartbeat_at: 2026-12-10T05:06:09.085874+00:00
- last_success_at: 2026-12-10T05:06:09.083821+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7900
- history_rows: 265217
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
- closed_trades: 299
- net_pnl_total: -15.7076
- gross_pnl_total: -8.1009
- entry_fees_total: 3.728
- funding_total: 0.1537
- mean_net_per_trade: -0.05253
- stdev_net_per_trade: 0.41743
- t_stat_mean_net: -2.176
- mean_net_ci95_approx: [-0.09985, -0.00522]
- ci95_lower_above_zero: False
- win_rate_pct: 34.11
- avg_win: 0.3759
- avg_loss: -0.2744
- payoff_ratio: 1.37
- max_drawdown_of_closed_sequence: 17.3106
- median_hold_minutes: 44.7
- by_side: SHORT: n=151 net=-4.7416 win%=35.1; LONG: n=148 net=-10.966 win%=33.1
- by_close_reason: stop_loss: n=196 net=-48.9957 win%=0.0; take_profit: n=103 net=33.2881 win%=99.0
- by_symbol: MU-USD: n=98 net=-6.4783 win%=36.7; SKHY-USD: n=85 net=-1.3527 win%=37.6; SKHYNIX-USD: n=68 net=-6.9992 win%=25.0; SPCX-USD: n=48 net=-0.8774 win%=35.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-08T17:11:17.881743+00:00
- last_capture_at: 2026-12-10T05:06:09.033225+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=8, net_closed_pnl_after_fees_and_funding=0.4531595056562499999999999982, profit_factor=1.379706645872845531157375724, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.2223794761500000000000000008 pf=0.0000 dd%=0.0396 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=0.45744113808125 pf=2.4999 dd%=0.0023 blocked=insufficient_closed_trades
- fold 3: closed=4 net=0.2180978437249999999999999990 pf=1.3274 dd%=0.0578 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1004 (failed 0), every 300.0s, 3 events / 160 books in the last round (6.2s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-10T05:06:16.264657+00:00
- complement_buy: observations=42622 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=458
- complement_sell: observations=42622 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=458
- set_buy: observations=1520 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=1014 gross>0=4 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=9199 mean_spread=0.00476 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2011.84
- spread[culture_fees]: books=5139 mean_spread=0.01066 mean_fee/share@mid=0.00054 mean_top5_depth_usd=1528.27
- spread[economics_fees]: books=4651 mean_spread=0.00162 mean_fee/share@mid=0.00021 mean_top5_depth_usd=121710.99
- spread[none]: books=458 mean_spread=0.00432 mean_fee/share@mid=0.0 mean_top5_depth_usd=6926.7
- spread[politics_elections_fees]: books=19289 mean_spread=0.00193 mean_fee/share@mid=0.0014 mean_top5_depth_usd=7321.95
- spread[politics_fees]: books=1143 mean_spread=0.00351 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1219.18
- spread[sports_fees_v3]: books=1895 mean_spread=0.03724 mean_fee/share@mid=0.00834 mean_top5_depth_usd=166311.26
- spread[tech_fees]: books=306 mean_spread=0.01133 mean_fee/share@mid=0.00973 mean_top5_depth_usd=12152.08
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=185, market_unusable=595215, no_liquidity_on_a_leg=74996, set_augmented_event=4981, set_book_missing_or_unusable=4, set_incomplete_event=676, token_budget=12980
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1265 outcomes={'stop': 646, 'gap': 276, 'timeout': 14, 'open_at_end': 13, 'take': 316} take_rate=0.3285 (zero-edge 0.3333, z=-0.32) gross_mean_bps=-3.929 slippage_bps=6.19 | net bps/trade fee 4bps: mean -18.116 t=-4.66 n=976; fee 5bps: mean -20.116 t=-5.18 n=976
- overall contrarian: trades=1291 outcomes={'gap': 277, 'timeout': 13, 'stop': 664, 'take': 324, 'open_at_end': 13} take_rate=0.3279 (zero-edge 0.3333, z=-0.36) gross_mean_bps=-5.164 slippage_bps=4.51 | net bps/trade fee 4bps: mean -17.67 t=-4.62 n=1001; fee 5bps: mean -19.67 t=-5.14 n=1001
- category commodity: momentum: n=61 take=0.25 net@4bps=-32.78 (t=-2.4); contrarian: n=61 take=0.2679 net@4bps=-23.886 (t=-1.77)
- category crypto: momentum: n=615 take=0.3333 net@4bps=-17.236 (t=-3.43); contrarian: n=637 take=0.3642 net@4bps=-9.926 (t=-1.98)
- category equity: momentum: n=280 take=0.3467 net@4bps=-14.254 (t=-2.0); contrarian: n=285 take=0.266 net@4bps=-32.685 (t=-4.94)
- category index: momentum: n=20 take=0.1176 net@4bps=-54.516 (t=-3.07); contrarian: n=18 take=0.1538 net@4bps=-32.922 (t=-1.56)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15550 trades=28 take=0.0833 net=-67.859 (n=13)
  - SILVER-USD [commodity] spread=2.17 slip=0.88 thin=0.0 snaps=15550 trades=51 take=0.3548 net=-14.161 (n=33)
  - WTIOIL-USD [commodity] spread=4.79 slip=2.43 thin=0.0 snaps=15550 trades=30 take=0.1538 net=-43.342 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15550 trades=175 take=0.3137 net=-17.55 (n=153)
  - ETH-USD [crypto] spread=0.7 slip=0.5 thin=0.0 snaps=15549 trades=145 take=0.3415 net=-16.995 (n=123)
  - HYPE-USD [crypto] spread=3.99 slip=1.73 thin=0.0 snaps=15548 trades=205 take=0.3696 net=-8.182 (n=184)
  - SOL-USD [crypto] spread=4.19 slip=1.99 thin=0.0 snaps=15549 trades=177 take=0.3032 net=-27.863 (n=155)
  - MU-USD [equity] spread=2.18 slip=1.44 thin=0.0 snaps=15019 trades=101 take=0.3889 net=0.361 (n=73)
  - SKHY-USD [equity] spread=6.17 slip=3.04 thin=0.0 snaps=14943 trades=119 take=0.321 net=-20.168 (n=82)
  - SKHYNIX-USD [equity] spread=6.68 slip=3.21 thin=0.0 snaps=14543 trades=116 take=0.2895 net=-35.878 (n=77)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15549 trades=68 take=0.4222 net=8.309 (n=48)
  - NAS100-USD [index] spread=0.75 slip=0.51 thin=0.0 snaps=15550 trades=36 take=0.1429 net=-51.426 (n=16)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15550 trades=14 take=0.0 net=-66.874 (n=4)
- drift 5m: after a momentum signal the signed forward move is mean 0.165 bps (t=0.37, n=8520); basis slope on next move 0.01466 (t=0.94, n=20214)
- drift 15m: after a momentum signal the signed forward move is mean -0.996 bps (t=-1.04, n=3976); basis slope on next move -0.07804 (t=-1.86, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean -1.047 bps (t=-0.34, n=1265); basis slope on next move -0.36984 (t=-2.67, n=1831)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=238 (failed 0), markets scored=74, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-10T05:06:16.267306+00:00
- estimated daily return on the capital tied up (reward only): median 1.153%, best 1960.602%; markets >= 0.5%/day: 47, >= 2%/day: 32
- skipped: book_unavailable=1, one_sided_or_crossed_book=3
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$365.41 ret=1960.602% cover=7308.108 range=0.37 over 5.97h n=37
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=69.767 range=0.001 over 0.17h n=2
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=292 v=6.5c min=200 capital=$187 reward=$292.00 ret=98.129% cover=5.899 range=0.523 over 22.51h n=134
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=296 v=4.5c min=200 capital=$191 reward=$296.00 ret=83.214% cover=46.25 range=0.574 over 9.75h n=49
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=300 v=6.5c min=50 capital=$47 reward=$51.59 ret=73.138% cover=51.591 range=0.1 over 0.64h n=5
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
