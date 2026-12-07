# Paper session (paper only, no orders)

- started: 2026-12-07T15:21:10+00:00
- finished: 2026-12-07T20:51:32.505684+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47852707295

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.7208935064197600000000000
- cash: 962.0673861828698400000000000
- open_positions: 3
- closed_positions: 49
- closed_net_pnl: -0.532131197630160000000000007
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.2293
- perf_closed_trades: 49
- perf_winning_trades: 19
- perf_losing_trades: 30
- perf_win_rate_pct: 38.78
- perf_profit_factor: 0.9318
- perf_net_expectancy_per_closed_trade: -0.010860
- perf_net_closed_pnl_after_fees_and_funding: -0.532131197630160000000000007
- perf_total_fees_paid: 1.2201270740
- perf_funding_paid: 0.02409012363016
- perf_out_of_sample_validated: False
- event_counts: CLOSED=49, ENTRY_BLOCKED=31271, FUNDING_SETTLED=89, NO_SIGNAL=2245, PAPER_POSITION_OPENED=52
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=29715, max_open_positions=1008, open_position_market_data_incomplete=480, spread_too_wide=68

### event_paper_portfolio
- equity: 100.0
- cash: 100.0
- open_positions: 0
- closed_trades: 0
- realized_pnl: 0.0
- unrealized_pnl: 0.0
- total_fees: 0.0
- win_rate_pct: 0.0
- max_drawdown_pct: 0.0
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
- snapshots_inserted_total: 7784
- history_rows: 186708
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
- updated_at: 2026-12-07T20:51:06.124386+00:00
- started_at: 2026-12-07T15:21:13.260263+00:00
- last_cycle_at: 2026-12-07T20:48:04.352361+00:00
- last_success_at: 2026-12-07T20:48:06.116979+00:00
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
- last_success_at: 2026-12-07T20:51:10.570631+00:00
- seconds_since_success: 21.9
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
- updated_at: 2026-12-07T20:51:10.567426+00:00
- starting_cash: 100.0
- cash: 100.0
- equity_peak: 100.0
- max_drawdown_usd: 0.0
- max_drawdown_pct: 0.0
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
- last_heartbeat_at: 2026-12-07T20:51:04.863957+00:00
- last_success_at: 2026-12-07T20:51:04.862735+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7784
- history_rows: 186708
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
- closed_trades: 191
- net_pnl_total: -8.4981
- gross_pnl_total: -3.5823
- entry_fees_total: 2.3815
- funding_total: 0.1574
- mean_net_per_trade: -0.04449
- stdev_net_per_trade: 0.47673
- t_stat_mean_net: -1.29
- mean_net_ci95_approx: [-0.1121, 0.02312]
- ci95_lower_above_zero: False
- win_rate_pct: 37.17
- avg_win: 0.3755
- avg_loss: -0.293
- payoff_ratio: 1.282
- max_drawdown_of_closed_sequence: 9.0923
- median_hold_minutes: 58.7
- by_side: SHORT: n=100 net=0.5341 win%=41.0; LONG: n=91 net=-9.0322 win%=33.0
- by_close_reason: stop_loss: n=119 net=-30.1049 win%=0.0; take_profit: n=72 net=21.6068 win%=98.6
- by_symbol: MU-USD: n=60 net=-5.1938 win%=38.3; SKHY-USD: n=57 net=0.6202 win%=42.1; SKHYNIX-USD: n=41 net=-3.3502 win%=29.3; SPCX-USD: n=33 net=-0.5742 win%=36.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-06T09:04:40.679301+00:00
- last_capture_at: 2026-12-07T20:51:04.826010+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=10, net_closed_pnl_after_fees_and_funding=-3.097556759020520000000000011, profit_factor=0.3485067708629518658211242552, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-3.60921423416824 pf=0.0000 dd%=0.3970 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=4 net=-0.9171241324213000000000000003 pf=0.0000 dd%=0.1082 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=5 net=1.428781607569019999999999989 pf=7.2608 dd%=0.0000 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 335 (failed 0), every 300.0s, 8 events / 160 books in the last round (8.2s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-07T20:51:15.102903+00:00
- complement_buy: observations=9772 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- complement_sell: observations=9772 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=109
- set_buy: observations=414 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=269 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00051 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00051 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=3340 mean_spread=0.00472 mean_fee/share@mid=0.00047 mean_top5_depth_usd=1946.32
- spread[culture_fees]: books=419 mean_spread=0.00448 mean_fee/share@mid=0.00076 mean_top5_depth_usd=331.4
- spread[economics_fees]: books=1610 mean_spread=0.00111 mean_fee/share@mid=0.00012 mean_top5_depth_usd=99682.71
- spread[none]: books=109 mean_spread=0.00371 mean_fee/share@mid=0.0 mean_top5_depth_usd=2600.36
- spread[politics_elections_fees]: books=3445 mean_spread=0.00197 mean_fee/share@mid=0.00253 mean_top5_depth_usd=20304.75
- spread[politics_fees]: books=203 mean_spread=0.00291 mean_fee/share@mid=0.00016 mean_top5_depth_usd=1511.49
- spread[sports_fees_v3]: books=206 mean_spread=0.02069 mean_fee/share@mid=0.00529 mean_top5_depth_usd=29521.37
- spread[tech_fees]: books=44 mean_spread=0.01652 mean_fee/share@mid=0.00858 mean_top5_depth_usd=6474.7
- spread[zero_fees]: books=396 mean_spread=0.01429 mean_fee/share@mid=0.0 mean_top5_depth_usd=4708.08
- skipped: book_missing_or_unusable=128, market_unusable=289105, no_liquidity_on_a_leg=33723, set_augmented_event=1074, set_book_missing_or_unusable=3, set_incomplete_event=213, token_budget=3697
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1253 outcomes={'timeout': 29, 'stop': 676, 'gap': 161, 'open_at_end': 12, 'take': 375} take_rate=0.3568 (zero-edge 0.3333, z=1.61) gross_mean_bps=3.594 slippage_bps=8.38 | net bps/trade fee 4bps: mean -12.783 t=-3.06 n=1080; fee 5bps: mean -14.783 t=-3.54 n=1080
- overall contrarian: trades=1308 outcomes={'timeout': 29, 'gap': 163, 'open_at_end': 13, 'stop': 748, 'take': 355} take_rate=0.3218 (zero-edge 0.3333, z=-0.81) gross_mean_bps=-6.126 slippage_bps=5.21 | net bps/trade fee 4bps: mean -19.339 t=-5.4 n=1132; fee 5bps: mean -21.339 t=-5.96 n=1132
- category commodity: momentum: n=71 take=0.2333 net@4bps=-24.606 (t=-2.08); contrarian: n=64 take=0.2264 net@4bps=-27.761 (t=-2.31)
- category crypto: momentum: n=710 take=0.3588 net@4bps=-11.674 (t=-2.44); contrarian: n=755 take=0.3435 net@4bps=-15.231 (t=-3.33)
- category equity: momentum: n=279 take=0.3897 net@4bps=-10.305 (t=-1.01); contrarian: n=293 take=0.2902 net@4bps=-27.996 (t=-4.19)
- category index: momentum: n=20 take=0.0909 net@4bps=-44.749 (t=-3.2); contrarian: n=20 take=0.1 net@4bps=-20.61 (t=-1.24)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=14520 trades=25 take=0.2 net=-30.103 (n=18)
  - SILVER-USD [commodity] spread=2.21 slip=1.08 thin=0.0 snaps=14520 trades=41 take=0.3571 net=-4.638 (n=31)
  - WTIOIL-USD [commodity] spread=4.91 slip=2.41 thin=0.0 snaps=14520 trades=29 take=0.0588 net=-48.246 (n=22)
  - BTC-USD [crypto] spread=0.22 slip=0.17 thin=0.0 snaps=14520 trades=190 take=0.3486 net=-10.178 (n=176)
  - ETH-USD [crypto] spread=0.69 slip=0.48 thin=0.0 snaps=14520 trades=149 take=0.3704 net=-9.711 (n=135)
  - HYPE-USD [crypto] spread=4.21 slip=2.03 thin=0.0 snaps=14519 trades=235 take=0.3784 net=-7.846 (n=222)
  - SOL-USD [crypto] spread=4.61 slip=2.21 thin=0.0 snaps=14520 trades=191 take=0.3352 net=-19.462 (n=177)
  - MU-USD [equity] spread=2.18 slip=1.34 thin=0.0 snaps=14123 trades=92 take=0.4521 net=-13.883 (n=74)
  - SKHY-USD [equity] spread=6.35 slip=3.04 thin=0.0 snaps=13861 trades=95 take=0.4384 net=8.574 (n=74)
  - SKHYNIX-USD [equity] spread=6.58 slip=3.22 thin=0.0 snaps=13525 trades=106 take=0.3 net=-30.619 (n=81)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=14520 trades=62 take=0.3696 net=-0.041 (n=50)
  - NAS100-USD [index] spread=0.75 slip=0.5 thin=0.0 snaps=14520 trades=26 take=0.1111 net=-48.234 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=14520 trades=12 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.175 bps (t=0.36, n=8226); basis slope on next move 0.02926 (t=1.65, n=18933)
- drift 15m: after a momentum signal the signed forward move is mean -0.739 bps (t=-0.7, n=3721); basis slope on next move -0.07783 (t=-1.69, n=6701)
- drift 60m: after a momentum signal the signed forward move is mean -1.633 bps (t=-0.47, n=1163); basis slope on next move -0.37638 (t=-2.04, n=1688)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.
