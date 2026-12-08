# Paper session (paper only, no orders)

- started: 2026-12-07T20:59:03+00:00
- finished: 2026-12-08T02:29:24.039925+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/47916979524

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T07:46:13.805571+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T074613Z-funding_history_gap.sqlite3
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.5110761878325200000000000
- cash: 961.0834133311387700000000000
- open_positions: 3
- closed_positions: 58
- closed_net_pnl: -1.492063032361230000000000007
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3501
- perf_closed_trades: 58
- perf_winning_trades: 21
- perf_losing_trades: 37
- perf_win_rate_pct: 36.21
- perf_profit_factor: 0.8432
- perf_net_expectancy_per_closed_trade: -0.025725
- perf_net_closed_pnl_after_fees_and_funding: -1.492063032361230000000000007
- perf_total_fees_paid: 1.4449080665
- perf_funding_paid: 0.01513996586123
- perf_out_of_sample_validated: False
- event_counts: CLOSED=58, ENTRY_BLOCKED=36974, FUNDING_SETTLED=107, NO_SIGNAL=2633, PAPER_POSITION_OPENED=61
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=35205, max_open_positions=1221, open_position_market_data_incomplete=480, spread_too_wide=68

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7915
- history_rows: 194623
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
- updated_at: 2026-12-08T02:29:07.510378+00:00
- started_at: 2026-12-07T20:59:06.277601+00:00
- last_cycle_at: 2026-12-08T02:26:04.580933+00:00
- last_success_at: 2026-12-08T02:26:07.503158+00:00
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
- last_success_at: 2026-12-08T02:29:14.759831+00:00
- seconds_since_success: 9.3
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
- updated_at: 2026-12-08T02:29:14.754418+00:00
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
- last_heartbeat_at: 2026-12-08T02:29:17.726098+00:00
- last_success_at: 2026-12-08T02:29:17.724530+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7915
- history_rows: 194623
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
- closed_trades: 200
- net_pnl_total: -9.458
- gross_pnl_total: -4.3264
- entry_fees_total: 2.4938
- funding_total: 0.1484
- mean_net_per_trade: -0.04729
- stdev_net_per_trade: 0.46924
- t_stat_mean_net: -1.425
- mean_net_ci95_approx: [-0.11232, 0.01774]
- ci95_lower_above_zero: False
- win_rate_pct: 36.5
- avg_win: 0.3755
- avg_loss: -0.2903
- payoff_ratio: 1.293
- max_drawdown_of_closed_sequence: 9.5819
- median_hold_minutes: 58.6
- by_side: SHORT: n=103 net=-0.2492 win%=39.8; LONG: n=97 net=-9.2088 win%=33.0
- by_close_reason: stop_loss: n=126 net=-31.8168 win%=0.0; take_profit: n=74 net=22.3588 win%=98.6
- by_symbol: MU-USD: n=63 net=-5.2931 win%=38.1; SKHY-USD: n=60 net=0.4737 win%=41.7; SKHYNIX-USD: n=44 net=-4.0645 win%=27.3; SPCX-USD: n=33 net=-0.5742 win%=36.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-06T14:59:01.704769+00:00
- last_capture_at: 2026-12-08T02:29:17.583724+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=10, net_closed_pnl_after_fees_and_funding=-2.567637893468870000000000002, profit_factor=0E+27, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=7 net=-1.730117123718870000000000002 pf=0.0000 dd%=0.1941 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=1 net=-0.2792154750 pf=0.0000 dd%=0.0407 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=-0.55830529475000 pf=0.0000 dd%=0.0752 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 402 (failed 0), every 300.0s, 5 events / 158 books in the last round (7.8s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-08T02:29:07.530774+00:00
- complement_buy: observations=12567 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=174
- complement_sell: observations=12567 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=174
- set_buy: observations=482 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00115 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=278 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00051 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
  - closest: set_sell net=-0.00051 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Russia military action against an EU country by December 31, 2026?
- spread[crypto_fees_v2]: books=5242 mean_spread=0.00437 mean_fee/share@mid=0.00042 mean_top5_depth_usd=1491.61
- spread[culture_fees]: books=623 mean_spread=0.00477 mean_fee/share@mid=0.00081 mean_top5_depth_usd=264.35
- spread[economics_fees]: books=1932 mean_spread=0.00113 mean_fee/share@mid=0.00012 mean_top5_depth_usd=111870.94
- spread[none]: books=174 mean_spread=0.0048 mean_fee/share@mid=0.0 mean_top5_depth_usd=5291.39
- spread[politics_elections_fees]: books=3610 mean_spread=0.00196 mean_fee/share@mid=0.00252 mean_top5_depth_usd=20416.18
- spread[politics_fees]: books=203 mean_spread=0.00291 mean_fee/share@mid=0.00016 mean_top5_depth_usd=1511.49
- spread[sports_fees_v3]: books=217 mean_spread=0.02702 mean_fee/share@mid=0.00536 mean_top5_depth_usd=29147.76
- spread[tech_fees]: books=70 mean_spread=0.01503 mean_fee/share@mid=0.00877 mean_top5_depth_usd=7385.21
- spread[zero_fees]: books=496 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=5995.73
- skipped: book_missing_or_unusable=145, market_unusable=322092, no_liquidity_on_a_leg=38878, set_augmented_event=1335, set_book_missing_or_unusable=4, set_incomplete_event=290, token_budget=4730
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1294 outcomes={'timeout': 29, 'stop': 697, 'gap': 175, 'take': 381, 'open_at_end': 12} take_rate=0.3534 (zero-edge 0.3333, z=1.4) gross_mean_bps=2.846 slippage_bps=8.33 | net bps/trade fee 4bps: mean -13.482 t=-3.29 n=1107; fee 5bps: mean -15.482 t=-3.78 n=1107
- overall contrarian: trades=1349 outcomes={'timeout': 29, 'gap': 178, 'stop': 766, 'take': 364, 'open_at_end': 12} take_rate=0.3221 (zero-edge 0.3333, z=-0.8) gross_mean_bps=-6.02 slippage_bps=5.19 | net bps/trade fee 4bps: mean -19.207 t=-5.43 n=1159; fee 5bps: mean -21.207 t=-5.99 n=1159
- category commodity: momentum: n=72 take=0.2295 net@4bps=-25.434 (t=-2.18); contrarian: n=65 take=0.2222 net@4bps=-28.786 (t=-2.42)
- category crypto: momentum: n=719 take=0.3556 net@4bps=-12.341 (t=-2.61); contrarian: n=765 take=0.3429 net@4bps=-15.274 (t=-3.37)
- category equity: momentum: n=296 take=0.3841 net@4bps=-11.232 (t=-1.16); contrarian: n=309 take=0.2947 net@4bps=-26.837 (t=-4.1)
- category index: momentum: n=20 take=0.0909 net@4bps=-44.749 (t=-3.2); contrarian: n=20 take=0.1 net@4bps=-20.61 (t=-1.24)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15130 trades=27 take=0.1875 net=-32.951 (n=19)
  - SILVER-USD [commodity] spread=2.19 slip=1.08 thin=0.0 snaps=15130 trades=42 take=0.3571 net=-4.638 (n=31)
  - WTIOIL-USD [commodity] spread=4.87 slip=2.41 thin=0.0 snaps=15130 trades=30 take=0.0588 net=-48.246 (n=22)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15130 trades=192 take=0.3466 net=-10.699 (n=177)
  - ETH-USD [crypto] spread=0.69 slip=0.48 thin=0.0 snaps=15130 trades=153 take=0.3623 net=-11.349 (n=138)
  - HYPE-USD [crypto] spread=4.17 slip=2.0 thin=0.0 snaps=15129 trades=238 take=0.3795 net=-7.568 (n=224)
  - SOL-USD [crypto] spread=4.62 slip=2.2 thin=0.0 snaps=15130 trades=195 take=0.3296 net=-20.658 (n=180)
  - MU-USD [equity] spread=2.18 slip=1.33 thin=0.0 snaps=14733 trades=98 take=0.4359 net=-15.823 (n=79)
  - SKHY-USD [equity] spread=6.36 slip=3.04 thin=0.0 snaps=14463 trades=104 take=0.4375 net=7.95 (n=81)
  - SKHYNIX-USD [equity] spread=6.58 slip=3.22 thin=0.0 snaps=14128 trades=112 take=0.2976 net=-30.839 (n=85)
  - SPCX-USD [equity] spread=0.76 slip=0.75 thin=0.0 snaps=15130 trades=64 take=0.3617 net=-1.909 (n=51)
  - NAS100-USD [index] spread=0.75 slip=0.48 thin=0.0 snaps=15130 trades=27 take=0.1111 net=-48.234 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.4 thin=0.0 snaps=15130 trades=12 take=0.0 net=-36.618 (n=6)
- drift 5m: after a momentum signal the signed forward move is mean 0.23 bps (t=0.49, n=8547); basis slope on next move 0.02876 (t=1.65, n=19724)
- drift 15m: after a momentum signal the signed forward move is mean -0.689 bps (t=-0.67, n=3880); basis slope on next move -0.07554 (t=-1.66, n=6987)
- drift 60m: after a momentum signal the signed forward move is mean -2.338 bps (t=-0.69, n=1216); basis slope on next move -0.45251 (t=-2.51, n=1763)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.
