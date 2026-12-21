# Paper session (paper only, no orders)

- started: 2026-12-20T19:55:28+00:00
- finished: 2026-12-21T01:25:47.971687+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50671596257

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3
- 2026-12-20T14:10:56.589615+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261220T141056Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.86771567818125
- cash: 973.76498132574375
- open_positions: 2
- closed_positions: 5
- closed_net_pnl: -1.22589953925625
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1389
- perf_closed_trades: 5
- perf_winning_trades: 0
- perf_losing_trades: 5
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.245180
- perf_net_closed_pnl_after_fees_and_funding: -1.22589953925625
- perf_total_fees_paid: 0.1247706050
- perf_funding_paid: 0.01827893425625
- perf_out_of_sample_validated: False
- event_counts: CLOSED=5, ENTRY_BLOCKED=22360, FUNDING_SETTLED=21, NO_SIGNAL=70, PAPER_POSITION_OPENED=7
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=20764, spread_too_wide=1596

### event_paper_portfolio
- equity: 99.86720193
- cash: 99.86720193
- open_positions: 0
- closed_trades: 4
- realized_pnl: -0.13279807
- unrealized_pnl: 0.0
- total_fees: 0.04423
- win_rate_pct: 25.0
- max_drawdown_pct: 0.21274734
- new_entries_halted: True
- circuit_breaker_tripped: True

### event_worker
- worker_state: running
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- markets_loaded_last_cycle: 9
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 11965
- history_rows: 485883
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
- updated_at: 2026-12-21T01:25:41.379937+00:00
- started_at: 2026-12-20T19:55:29.544697+00:00
- last_cycle_at: 2026-12-21T01:11:09.563968+00:00
- last_success_at: 2026-12-21T01:11:11.201182+00:00
- cycles: 22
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
- last_success_at: 2026-12-21T01:25:34.775591+00:00
- seconds_since_success: 13.2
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
- updated_at: 2026-12-21T01:25:34.770998+00:00
- starting_cash: 100.0
- cash: 99.86720193
- equity_peak: 100.05885652
- max_drawdown_usd: 0.21287256
- max_drawdown_pct: 0.21274734
- circuit_breaker_tripped: True
- circuit_breaker_reason: max_portfolio_drawdown_reached
- circuit_breaker_at: 2026-12-17T22:18:40.830646+00:00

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
- last_heartbeat_at: 2026-12-21T01:25:20.035031+00:00
- last_success_at: 2026-12-21T01:25:20.031845+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 11965
- history_rows: 485883
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 22
- markets_with_verified_fee_schedule: 2
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 560
- net_pnl_total: -44.5297
- gross_pnl_total: -30.2825
- entry_fees_total: 6.9825
- funding_total: 0.2911
- mean_net_per_trade: -0.07952
- stdev_net_per_trade: 0.63343
- t_stat_mean_net: -2.971
- mean_net_ci95_approx: [-0.13198, -0.02705]
- ci95_lower_above_zero: False
- win_rate_pct: 33.04
- avg_win: 0.3702
- avg_loss: -0.3014
- payoff_ratio: 1.228
- max_drawdown_of_closed_sequence: 44.6536
- median_hold_minutes: 48.5
- by_side: LONG: n=288 net=-31.5321 win%=33.7; SHORT: n=272 net=-12.9976 win%=32.4
- by_close_reason: stop_loss: n=371 net=-93.293 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; ANT-USD: n=4 net=-1.0066 win%=0.0; CRCL-USD: n=2 net=-0.4974 win%=0.0; NVDA-USD: n=1 net=-0.2193 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-20T02:56:25.529826+00:00
- last_capture_at: 2026-12-21T01:25:19.981848+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=4, closed_trades=2, net_closed_pnl_after_fees_and_funding=-0.49239804179246, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0009 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=1 net=-0.24269520441420 pf=0.0000 dd%=0.0137 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=1 net=-0.24970283737826 pf=0.0000 dd%=0.0289 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 36; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1010 outcomes={'gap': 303, 'stop': 464, 'take': 218, 'open_at_end': 25} take_rate=0.3196 (zero-edge 0.3333, z=-0.76) gross_mean_bps=-6.056 slippage_bps=16.5 | net bps/trade fee 4bps: mean -30.553 t=-3.64 n=682; fee 5bps: mean -32.553 t=-3.88 n=682
- overall contrarian: trades=976 outcomes={'stop': 446, 'gap': 301, 'take': 204, 'open_at_end': 25} take_rate=0.3138 (zero-edge 0.3333, z=-1.05) gross_mean_bps=-8.989 slippage_bps=20.35 | net bps/trade fee 4bps: mean -37.338 t=-3.98 n=650; fee 5bps: mean -39.338 t=-4.19 n=650
- category commodity: momentum: n=33 take=0.1212 net@4bps=-60.309 (t=-4.42); contrarian: n=26 take=0.2692 net@4bps=-24.631 (t=-1.17)
- category crypto: momentum: n=497 take=0.328 net@4bps=-21.619 (t=-4.0); contrarian: n=487 take=0.3368 net@4bps=-24.787 (t=-4.23)
- category equity: momentum: n=144 take=0.3472 net@4bps=-52.742 (t=-1.51); contrarian: n=129 take=0.2481 net@4bps=-86.131 (t=-2.08)
- category index: momentum: n=8 take=0.125 net@4bps=-63.497 (t=-2.16); contrarian: n=8 take=0.125 net@4bps=-55.948 (t=-1.87)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=9801 trades=16 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.82 slip=3.75 thin=0.0 snaps=3414 trades=6 take=0.0 net=-71.615 (n=1)
  - SILVER-USD [commodity] spread=1.86 slip=0.93 thin=0.0 snaps=13223 trades=34 take=0.15 net=-56.507 (n=20)
  - WTIOIL-USD [commodity] spread=4.64 slip=2.36 thin=0.0 snaps=9801 trades=20 take=0.1429 net=-59.253 (n=7)
  - ARB-USD [crypto] spread=7.94 slip=3.64 thin=0.0 snaps=3426 trades=29 take=0.3913 net=-10.031 (n=23)
  - AVAX-USD [crypto] spread=6.69 slip=3.26 thin=0.0 snaps=3412 trades=12 take=0.2 net=-57.616 (n=5)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=9801 trades=47 take=0.3333 net=-8.167 (n=30)
  - CASHCAT-USD [crypto] spread=39.86 slip=20.6 thin=0.0 snaps=3426 trades=11 take=0.2 net=-78.967 (n=10)
  - DOGE-USD [crypto] spread=4.43 slip=2.25 thin=0.0 snaps=3426 trades=17 take=0.2727 net=-19.571 (n=11)
  - ENA-USD [crypto] spread=6.97 slip=3.17 thin=0.0 snaps=3426 trades=41 take=0.3889 net=-11.28 (n=36)
  - ETH-USD [crypto] spread=0.71 slip=0.41 thin=0.0 snaps=9801 trades=57 take=0.425 net=12.447 (n=40)
  - FARTCOIN-USD [crypto] spread=7.36 slip=3.03 thin=0.0 snaps=3426 trades=25 take=0.2632 net=-32.715 (n=19)
  - HYPE-USD [crypto] spread=3.49 slip=1.75 thin=0.0 snaps=9802 trades=72 take=0.3455 net=-21.121 (n=55)
  - JUP-USD [crypto] spread=9.32 slip=4.53 thin=0.0 snaps=3426 trades=17 take=0.3636 net=-2.153 (n=11)
  - KPEPE-USD [crypto] spread=7.22 slip=2.46 thin=0.0 snaps=3426 trades=17 take=0.1818 net=-54.466 (n=11)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=987 trades=5 take=1.0 net=185.296 (n=1)
  - LIT-USD [crypto] spread=6.5 slip=3.09 thin=0.0 snaps=3423 trades=31 take=0.2917 net=-29.293 (n=24)
  - MORPHO-USD [crypto] spread=8.08 slip=4.0 thin=0.0 snaps=3423 trades=31 take=0.2917 net=-29.99 (n=24)
  - NEAR-USD [crypto] spread=4.66 slip=2.52 thin=0.0 snaps=3422 trades=24 take=0.3529 net=-10.114 (n=17)
  - PONS-USD [crypto] spread=22.06 slip=12.45 thin=0.0 snaps=3417 trades=67 take=0.35 net=-34.563 (n=60)
  - PRL-USD [crypto] spread=3485.78 slip=1795.48 thin=0.0 snaps=3 trades=0 take=None net=None (n=0)
  - PUMP-USD [crypto] spread=3.5 slip=3.47 thin=0.0 snaps=3426 trades=17 take=0.1818 net=-57.315 (n=11)
  - SOL-USD [crypto] spread=2.25 slip=1.16 thin=0.0 snaps=10701 trades=58 take=0.3784 net=-1.19 (n=37)
  - UNI-USD [crypto] spread=5.38 slip=2.7 thin=0.0 snaps=3414 trades=22 take=0.2857 net=-35.775 (n=14)
  - WLD-USD [crypto] spread=5.71 slip=2.82 thin=0.0 snaps=3425 trades=40 take=0.1765 net=-55.521 (n=34)
  - XRP-USD [crypto] spread=3.78 slip=1.87 thin=0.0 snaps=3424 trades=15 take=0.25 net=-33.776 (n=8)
  - ZRO-USD [crypto] spread=5.69 slip=2.82 thin=0.0 snaps=3418 trades=24 take=0.4375 net=9.686 (n=16)
  - ANT-USD [equity] spread=5.2 slip=2.4 thin=0.0 snaps=3194 trades=9 take=0.0 net=-100.183 (n=4)
  - CRCL-USD [equity] spread=5.37 slip=2.79 thin=0.0 snaps=2179 trades=6 take=0.0 net=-112.126 (n=2)
  - MU-USD [equity] spread=3.35 slip=1.99 thin=0.0 snaps=9610 trades=60 take=0.3077 net=-18.868 (n=39)
  - NVDA-USD [equity] spread=4.3 slip=2.14 thin=0.0 snaps=3422 trades=6 take=0.0 net=-93.583 (n=2)
  - SKHY-USD [equity] spread=6.1 slip=3.05 thin=0.0 snaps=8500 trades=53 take=0.4054 net=-23.315 (n=37)
  - SKHYNIX-USD [equity] spread=6.96 slip=3.53 thin=0.0 snaps=8025 trades=60 take=0.4146 net=-119.928 (n=41)
  - SPCX-USD [equity] spread=0.68 slip=1.35 thin=0.0 snaps=9948 trades=36 take=0.3158 net=-14.059 (n=19)
  - NAS100-USD [index] spread=1.12 slip=0.85 thin=0.0 snaps=9801 trades=16 take=0.1429 net=-59.569 (n=7)
  - SP500-USD [index] spread=1.14 slip=0.82 thin=0.0 snaps=9801 trades=9 take=0.0 net=-90.988 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean -0.105 bps (t=-0.31, n=7973); basis slope on next move 0.01707 (t=1.23, n=20643)
- drift 15m: after a momentum signal the signed forward move is mean -1.148 bps (t=-1.45, n=3784); basis slope on next move 0.05366 (t=1.34, n=7189)
- drift 60m: after a momentum signal the signed forward move is mean -1.545 bps (t=-0.64, n=1305); basis slope on next move 0.02306 (t=0.15, n=1877)
- cells read: 170; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 951; meeting n>=30: 5.
- forward cells: 9 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=269, mean/median=0.06738 / 0.0625 bps per period, simple annualized mean=5.9027%, sign reversals=0.0075; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.07608 t=0.965 n=162, 480m: r=None t=None n=34
- MU-USD#11 [equity]: n=241, mean/median=0.08585 / 0.0625 bps per period, simple annualized mean=7.5202%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=147, 480m: r=None t=None n=33
- SKHY-USD#13 [equity]: n=207, mean/median=0.10084 / 0.0625 bps per period, simple annualized mean=8.8336%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=124, 480m: r=None t=None n=30
- SKHYNIX-USD#14 [equity]: n=161, mean/median=0.28292 / 0.0625 bps per period, simple annualized mean=24.7835%, sign reversals=0.2562; 9bps: 40.395 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 71.813 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.19734 t=-2.023 n=103, 480m: r=-0.32813 t=-1.666 n=25
- NVDA-USD#19 [equity]: n=32, mean/median=0.0625 / 0.0625 bps per period, simple annualized mean=5.475%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=20, 480m: r=None t=None n=3
- CRCL-USD#39: insufficient_sample (21 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97: insufficient_sample (20 funding observations; need 30); no rate or annualized estimates shown.
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)
- rows: 4510 (35 instruments), 2026-12-06T20:00:00+00:00 .. 2026-12-21T01:00:00+00:00 (14.21 days); added this session: 4510; source rows scanned: 485883
- one row per instrument and UTC hour (last snapshot at most 180 s before the boundary); gaps stay gaps

## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)
- data: 35 instruments, 2026-12-06T19:59:53.195000+00:00 .. 2026-12-21T00:59:59.939000+00:00 (14.21 days); source: hourly_archive
- rule (frozen): UTC-aligned non-overlapping windows of [1, 4, 12] h; signal = sign of the previous window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window (>= 3 instruments); round trip [9.0, 16.0] bps
- 1h: 304 windows, 35 instruments, sign flips in 0.5283 of instrument-windows
  - mean |move| 44.55 bps (median 25.65); momentum hit rate 0.4939; a sign rule needs a hit rate of 0.601 at 9 bps, 0.6796 at 16 bps just to pay the cost
  - momentum: gross -1.75 bps (t=-0.95, n=304); net@9: every window -10.74 bps (t=-5.82, n=304), on flips -6.53 bps (t=-3.52, n=304); net@16: every window -17.75 bps (t=-9.62, n=304), on flips -10.24 bps (t=-5.49, n=304)
  - contrarian: gross +1.75 bps (t=0.95, n=304); net@9: every window -7.25 bps (t=-3.93, n=304), on flips -3.04 bps (t=-1.65, n=304); net@16: every window -14.26 bps (t=-7.73, n=304), on flips -6.75 bps (t=-3.65, n=304)
- 4h: 69 windows, 34 instruments, sign flips in 0.5662 of instrument-windows
  - mean |move| 94.77 bps (median 63.12); momentum hit rate 0.469; a sign rule needs a hit rate of 0.5475 at 9 bps, 0.5844 at 16 bps just to pay the cost
  - momentum: gross -7.16 bps (t=-0.95, n=69); net@9: every window -16.16 bps (t=-2.15, n=69), on flips -12.15 bps (t=-1.6, n=69); net@16: every window -23.16 bps (t=-3.08, n=69), on flips -16.03 bps (t=-2.09, n=69)
  - contrarian: gross +7.16 bps (t=0.95, n=69); net@9: every window -1.84 bps (t=-0.24, n=69), on flips +2.17 bps (t=0.29, n=69); net@16: every window -8.84 bps (t=-1.18, n=69), on flips -1.71 bps (t=-0.23, n=69)
- 12h: 19 windows, 33 instruments, sign flips in 0.6411 of instrument-windows INSUFFICIENT (< 20 windows; no conclusion)
  - mean |move| 180.79 bps (median 123.5); momentum hit rate 0.4637; a sign rule needs a hit rate of 0.5249 at 9 bps, 0.5442 at 16 bps just to pay the cost
  - momentum: gross -13.20 bps (t=-0.46, n=19); net@9: every window -22.20 bps (t=-0.78, n=19), on flips -18.82 bps (t=-0.66, n=19); net@16: every window -29.20 bps (t=-1.02, n=19), on flips -23.19 bps (t=-0.82, n=19)
  - contrarian: gross +13.20 bps (t=0.46, n=19); net@9: every window +4.20 bps (t=0.15, n=19), on flips +7.58 bps (t=0.26, n=19); net@16: every window -2.80 bps (t=-0.1, n=19), on flips +3.21 bps (t=0.11, n=19)
- flagged (|t| >= 3, positive net or any instrument cell): none
- per instrument, gross momentum (the mirror is its negative):
  - 1h SP500-USD [index]: -1.327 bps (t=-0.94, n=271)
  - 1h GOLD-USD [commodity]: -1.398 bps (t=-0.76, n=267)
  - 1h WTIOIL-USD [commodity]: +2.058 bps (t=0.93, n=273)
  - 1h NAS100-USD [index]: -2.129 bps (t=-1.04, n=273)
  - 1h SILVER-USD [commodity]: +5.136 bps (t=1.73, n=303)
  - 1h BTC-USD [crypto]: +1.783 bps (t=0.41, n=273)
  - 1h ETH-USD [crypto]: -0.051 bps (t=-0.01, n=273)
  - 1h SOL-USD [crypto]: -7.349 bps (t=-1.7, n=276)
  - 1h SPCX-USD [equity]: -8.14 bps (t=-1.82, n=274)
  - 1h HYPE-USD [crypto]: -0.754 bps (t=-0.14, n=272)
  - 1h MU-USD [equity]: -3.86 bps (t=-0.58, n=266)
  - 1h SKHY-USD [equity]: -1.78 bps (t=-0.33, n=251)
  - 1h SKHYNIX-USD [equity]: -8.163 bps (t=-1.39, n=248)
  - 1h NVDA-USD [equity]: +4.467 bps (t=0.91, n=28)
  - 1h PUMP-USD [crypto]: -14.057 bps (t=-1.13, n=27)
  - 1h XRP-USD [crypto]: +13.158 bps (t=1.64, n=29)
  - 1h LIT-USD [crypto]: -29.198 bps (t=-1.46, n=29)
  - 1h KPEPE-USD [crypto]: -19.932 bps (t=-1.72, n=28)
  - 1h CRCL-USD [equity]: +10.158 bps (t=1.93, n=17)
  - 1h UNI-USD [crypto]: +10.47 bps (t=0.97, n=29)
  - 1h WLD-USD [crypto]: -5.615 bps (t=-0.44, n=29)
  - 1h NEAR-USD [crypto]: -7.43 bps (t=-0.5, n=29)
  - 1h FARTCOIN-USD [crypto]: -2.764 bps (t=-0.23, n=29)
  - 1h DOGE-USD [crypto]: +16.622 bps (t=1.64, n=29)
  - 1h ENA-USD [crypto]: +26.671 bps (t=0.85, n=28)
  - 1h ZRO-USD [crypto]: +0.017 bps (t=0.0, n=29)
  - 1h PONS-USD [crypto]: -20.482 bps (t=-0.63, n=29)
  - 1h CASHCAT-USD [crypto]: -37.754 bps (t=-1.38, n=29)
  - 1h ARB-USD [crypto]: +25.929 bps (t=1.87, n=29)
  - 1h AVAX-USD [crypto]: +5.119 bps (t=0.68, n=29)
  - 1h JUP-USD [crypto]: +17.081 bps (t=1.67, n=29)
  - 1h MORPHO-USD [crypto]: +4.158 bps (t=0.31, n=29)
  - 1h ANT-USD [equity]: -1.615 bps (t=-0.25, n=26)
  - 1h H100-USD [commodity]: +12.867 bps (t=2.11, n=27)
  - 4h SP500-USD [index]: -10.305 bps (t=-1.74, n=62)
  - 4h GOLD-USD [commodity]: -1.448 bps (t=-0.21, n=62)
  - 4h WTIOIL-USD [commodity]: +8.985 bps (t=0.98, n=62)
  - 4h NAS100-USD [index]: -10.466 bps (t=-1.28, n=62)
  - 4h SILVER-USD [commodity]: -8.649 bps (t=-0.67, n=71)
  - 4h BTC-USD [crypto]: -0.02 bps (t=-0.0, n=62)
  - 4h ETH-USD [crypto]: +8.943 bps (t=0.41, n=62)
  - 4h SOL-USD [crypto]: +7.584 bps (t=0.42, n=63)
  - 4h SPCX-USD [equity]: -25.007 bps (t=-1.48, n=61)
  - 4h HYPE-USD [crypto]: +0.457 bps (t=0.02, n=62)
  - 4h MU-USD [equity]: +2.755 bps (t=0.09, n=58)
  - 4h SKHY-USD [equity]: -7.271 bps (t=-0.34, n=60)
  - 4h SKHYNIX-USD [equity]: -8.602 bps (t=-0.31, n=51)
- note: Descriptive, in-sample, few days of data, many cells; a flag is a lead to confirm on new data, not evidence of an edge and never approval to trade. Funding is ignored (see the funding study).

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 9; verdict: collecting (9/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -24.48 USD/day (t=-1.04), net with reward +56.94 USD/day (t=2.43, worst day -126.31); markets net positive 8/10
- touch: trading pooled -26.36 USD/day (t=-1.12), net with reward +55.06 USD/day (t=2.34, worst day -126.31); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-11.3443/-11.3443 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-11.3443/-11.3443 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-4.9295/-5.5885 events=505
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.4842/-0.4842 events=807
  - Will the average Ornn B300 rental price in January 2027 be abo | reward=0.91 trade=-0.2325/-1.4658 events=94
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
