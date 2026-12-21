# Paper session (paper only, no orders)

- started: 2026-12-21T07:33:47+00:00
- finished: 2026-12-21T13:04:09.049453+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50751217503

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3
- 2026-12-20T14:10:56.589615+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261220T141056Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 997.78624197640289
- cash: 959.96869631001939
- open_positions: 3
- closed_positions: 16
- closed_net_pnl: -2.57660390748061
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.2470
- perf_closed_trades: 16
- perf_winning_trades: 2
- perf_losing_trades: 14
- perf_win_rate_pct: 12.50
- perf_profit_factor: 0.2080
- perf_net_expectancy_per_closed_trade: -0.161038
- perf_net_closed_pnl_after_fees_and_funding: -2.57660390748061
- perf_total_fees_paid: 0.3994798910
- perf_funding_paid: 0.01809201648061
- perf_out_of_sample_validated: False
- event_counts: CLOSED=16, ENTRY_BLOCKED=45333, FUNDING_SETTLED=48, NO_SIGNAL=123, PAPER_POSITION_OPENED=19
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=42734, spread_too_wide=2599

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 13053
- history_rows: 495076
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
- updated_at: 2026-12-21T13:03:54.119621+00:00
- started_at: 2026-12-21T07:33:48.697439+00:00
- last_cycle_at: 2026-12-21T12:49:22.505351+00:00
- last_success_at: 2026-12-21T12:49:24.080392+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 297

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
- last_success_at: 2026-12-21T13:03:42.160590+00:00
- seconds_since_success: 26.9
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
- updated_at: 2026-12-21T13:03:42.155565+00:00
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
- last_heartbeat_at: 2026-12-21T13:03:57.836619+00:00
- last_success_at: 2026-12-21T13:03:57.833170+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 13053
- history_rows: 495076
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 23
- markets_with_verified_fee_schedule: 3
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 571
- net_pnl_total: -45.8805
- gross_pnl_total: -31.3587
- entry_fees_total: 7.1197
- funding_total: 0.2909
- mean_net_per_trade: -0.08035
- stdev_net_per_trade: 0.62805
- t_stat_mean_net: -3.057
- mean_net_ci95_approx: [-0.13187, -0.02884]
- ci95_lower_above_zero: False
- win_rate_pct: 32.75
- avg_win: 0.3699
- avg_loss: -0.2996
- payoff_ratio: 1.235
- max_drawdown_of_closed_sequence: 46.2372
- median_hold_minutes: 49.8
- by_side: LONG: n=295 net=-31.9716 win%=33.6; SHORT: n=276 net=-13.9088 win%=31.9
- by_close_reason: stop_loss: n=380 net=-95.3204 win%=0.0; take_profit: n=191 net=49.44 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; ANT-USD: n=10 net=-2.3717 win%=0.0; NVDA-USD: n=6 net=-0.2049 win%=33.3; CRCL-USD: n=2 net=-0.4974 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-20T14:16:20.968810+00:00
- last_capture_at: 2026-12-21T13:03:57.755719+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=5, closed_trades=2, net_closed_pnl_after_fees_and_funding=0.1280596350187500000000000018, profit_factor=1.540394039799007023026858847, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0174 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=1 net=0.3650341861562500000000000018 pf=None dd%=0.0306 blocked=insufficient_closed_trades,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=1 net=-0.23697455113750 pf=0.0000 dd%=0.0113 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 36; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=980 outcomes={'gap': 299, 'stop': 434, 'take': 220, 'open_at_end': 27} take_rate=0.3364 (zero-edge 0.3333, z=0.17) gross_mean_bps=-2.301 slippage_bps=7.62 | net bps/trade fee 4bps: mean -17.924 t=-3.87 n=654; fee 5bps: mean -19.924 t=-4.3 n=654
- overall contrarian: trades=979 outcomes={'gap': 298, 'stop': 463, 'take': 191, 'open_at_end': 27} take_rate=0.292 (zero-edge 0.3333, z=-2.24) gross_mean_bps=-13.987 slippage_bps=17.69 | net bps/trade fee 4bps: mean -39.677 t=-4.4 n=654; fee 5bps: mean -41.677 t=-4.62 n=654
- category commodity: momentum: n=28 take=0.1429 net@4bps=-52.811 (t=-3.38); contrarian: n=20 take=0.15 net@4bps=-53.097 (t=-2.76)
- category crypto: momentum: n=531 take=0.3352 net@4bps=-19.639 (t=-3.8); contrarian: n=525 take=0.3143 net@4bps=-28.429 (t=-5.49)
- category equity: momentum: n=91 take=0.4066 net@4bps=3.488 (t=0.27); contrarian: n=102 take=0.2157 net@4bps=-94.171 (t=-1.85)
- category index: momentum: n=4 take=0.25 net@4bps=-33.13 (t=-0.57); contrarian: n=7 take=0.1429 net@4bps=-50.904 (t=-1.5)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=7781 trades=13 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.81 slip=3.75 thin=0.0 snaps=4566 trades=8 take=0.0 net=-71.615 (n=1)
  - SILVER-USD [commodity] spread=1.63 slip=0.93 thin=0.0 snaps=12355 trades=28 take=0.1875 net=-44.526 (n=16)
  - WTIOIL-USD [commodity] spread=4.59 slip=2.35 thin=0.0 snaps=7781 trades=16 take=0.1667 net=-53.505 (n=6)
  - ARB-USD [crypto] spread=7.94 slip=3.66 thin=0.0 snaps=4578 trades=33 take=0.4 net=-7.606 (n=25)
  - AVAX-USD [crypto] spread=6.79 slip=3.28 thin=0.0 snaps=4562 trades=17 take=0.25 net=-43.564 (n=8)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=7782 trades=39 take=0.3077 net=-13.623 (n=26)
  - CASHCAT-USD [crypto] spread=36.03 slip=18.63 thin=0.0 snaps=4578 trades=21 take=0.3333 net=-44.802 (n=18)
  - DOGE-USD [crypto] spread=4.52 slip=2.39 thin=0.0 snaps=4578 trades=19 take=0.2727 net=-19.571 (n=11)
  - ENA-USD [crypto] spread=6.73 slip=3.17 thin=0.0 snaps=4578 trades=47 take=0.375 net=-14.175 (n=40)
  - ETH-USD [crypto] spread=0.7 slip=0.37 thin=0.0 snaps=7782 trades=45 take=0.5 net=32.369 (n=32)
  - FARTCOIN-USD [crypto] spread=7.36 slip=3.06 thin=0.0 snaps=4578 trades=31 take=0.3043 net=-23.066 (n=23)
  - HYPE-USD [crypto] spread=3.48 slip=1.66 thin=0.0 snaps=7782 trades=53 take=0.275 net=-26.547 (n=40)
  - JUP-USD [crypto] spread=9.29 slip=4.53 thin=0.0 snaps=4578 trades=20 take=0.3333 net=-9.819 (n=12)
  - KPEPE-USD [crypto] spread=7.31 slip=2.49 thin=0.0 snaps=4578 trades=24 take=0.1875 net=-52.795 (n=16)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=1423 trades=9 take=0.5 net=45.186 (n=2)
  - LIT-USD [crypto] spread=6.5 slip=3.08 thin=0.0 snaps=4575 trades=35 take=0.3077 net=-25.746 (n=26)
  - MORPHO-USD [crypto] spread=7.8 slip=3.56 thin=0.0 snaps=4575 trades=40 take=0.2581 net=-37.471 (n=31)
  - NEAR-USD [crypto] spread=4.76 slip=2.52 thin=0.0 snaps=4574 trades=28 take=0.35 net=-11.437 (n=20)
  - PONS-USD [crypto] spread=21.14 slip=12.41 thin=0.0 snaps=4569 trades=83 take=0.3784 net=-27.321 (n=74)
  - PRL-USD [crypto] spread=2596.98 slip=1764.39 thin=0.0 snaps=50 trades=0 take=None net=None (n=0)
  - PUMP-USD [crypto] spread=3.6 slip=3.47 thin=0.0 snaps=4578 trades=22 take=0.2857 net=-29.124 (n=14)
  - SOL-USD [crypto] spread=2.17 slip=1.06 thin=0.0 snaps=9285 trades=48 take=0.4444 net=15.517 (n=27)
  - UNI-USD [crypto] spread=5.15 slip=2.61 thin=0.0 snaps=4566 trades=29 take=0.3158 net=-27.039 (n=19)
  - WLD-USD [crypto] spread=5.74 slip=2.85 thin=0.0 snaps=4577 trades=46 take=0.2105 net=-47.736 (n=38)
  - XRP-USD [crypto] spread=2.95 slip=1.48 thin=0.0 snaps=4576 trades=20 take=0.2727 net=-28.79 (n=11)
  - ZRO-USD [crypto] spread=5.9 slip=2.86 thin=0.0 snaps=4570 trades=28 take=0.4444 net=10.913 (n=18)
  - ANT-USD [equity] spread=5.21 slip=2.52 thin=0.0 snaps=4346 trades=12 take=0.0 net=-99.353 (n=5)
  - CRCL-USD [equity] spread=5.32 slip=2.78 thin=0.0 snaps=2504 trades=7 take=0.0 net=-112.126 (n=2)
  - MU-USD [equity] spread=3.48 slip=2.15 thin=0.0 snaps=7806 trades=39 take=0.3478 net=-8.675 (n=23)
  - NVDA-USD [equity] spread=4.29 slip=2.14 thin=0.0 snaps=4574 trades=12 take=0.3333 net=-10.912 (n=6)
  - SKHY-USD [equity] spread=6.07 slip=3.04 thin=0.0 snaps=6697 trades=33 take=0.4286 net=8.536 (n=21)
  - SKHYNIX-USD [equity] spread=6.99 slip=3.5 thin=0.0 snaps=6228 trades=34 take=0.619 net=51.25 (n=21)
  - SPCX-USD [equity] spread=0.68 slip=1.34 thin=0.0 snaps=7928 trades=26 take=0.3846 net=3.685 (n=13)
  - NAS100-USD [index] spread=1.1 slip=0.85 thin=0.0 snaps=7781 trades=9 take=0.3333 net=-13.844 (n=3)
  - SP500-USD [index] spread=1.15 slip=0.82 thin=0.0 snaps=7781 trades=6 take=0.0 net=-90.988 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean -0.202 bps (t=-0.61, n=8291); basis slope on next move 0.02187 (t=1.61, n=20935)
- drift 15m: after a momentum signal the signed forward move is mean -1.127 bps (t=-1.47, n=3917); basis slope on next move 0.05929 (t=1.5, n=7209)
- drift 60m: after a momentum signal the signed forward move is mean -2.417 bps (t=-1.03, n=1343); basis slope on next move -0.01905 (t=-0.12, n=1896)
- cells read: 170; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 942; meeting n>=30: 6.
- forward cells: 11 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=257, mean/median=0.06118 / 0.0625 bps per period, simple annualized mean=5.359%, sign reversals=0.0078; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.07792 t=0.967 n=155, 480m: r=None t=None n=33
- MU-USD#11 [equity]: n=232, mean/median=0.07876 / 0.0625 bps per period, simple annualized mean=6.8994%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=141, 480m: r=None t=None n=32
- SKHY-USD#13 [equity]: n=199, mean/median=0.09931 / 0.0625 bps per period, simple annualized mean=8.7%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=119, 480m: r=None t=None n=29
- SKHYNIX-USD#14 [equity]: n=154, mean/median=0.30777 / 0.0625 bps per period, simple annualized mean=26.9603%, sign reversals=0.2614; 9bps: 33.333 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 59.259 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.2102 t=-2.117 n=99, 480m: r=-0.34672 t=-1.734 n=24
- NVDA-USD#19 [equity]: n=43, mean/median=0.07281 / 0.0625 bps per period, simple annualized mean=6.3783%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=27, 480m: r=None t=None n=5
- CRCL-USD#39: insufficient_sample (25 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97 [equity]: n=32, mean/median=-0.43287 / -0.3833 bps per period, simple annualized mean=-37.919%, sign reversals=0.2581; 9bps: 23.48 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 41.743 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.3772 t=-1.728 n=20, 480m: r=-0.0136 t=-0.014 n=3
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)
- rows: 4779 (36 instruments), 2026-12-06T20:00:00+00:00 .. 2026-12-21T13:00:00+00:00 (14.71 days); added this session: 137; source rows scanned: 18053
- one row per instrument and UTC hour (last snapshot at most 180 s before the boundary); gaps stay gaps

## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)
- data: 35 instruments, 2026-12-06T19:59:53.195000+00:00 .. 2026-12-21T12:59:55.444000+00:00 (14.71 days); source: hourly_archive
- rule (frozen): UTC-aligned non-overlapping windows of [1, 4, 12] h; signal = sign of the previous window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window (>= 3 instruments); round trip [9.0, 16.0] bps
- 1h: 316 windows, 35 instruments, sign flips in 0.5343 of instrument-windows
  - mean |move| 45.26 bps (median 26.62); momentum hit rate 0.4891; a sign rule needs a hit rate of 0.5994 at 9 bps, 0.6767 at 16 bps just to pay the cost
  - momentum: gross -2.11 bps (t=-1.16, n=316); net@9: every window -11.11 bps (t=-6.11, n=316), on flips -6.92 bps (t=-3.79, n=316); net@16: every window -18.11 bps (t=-9.96, n=316), on flips -10.67 bps (t=-5.79, n=316)
  - contrarian: gross +2.11 bps (t=1.16, n=316); net@9: every window -6.89 bps (t=-3.79, n=316), on flips -2.70 bps (t=-1.49, n=316); net@16: every window -13.89 bps (t=-7.64, n=316), on flips -6.45 bps (t=-3.55, n=316)
- 4h: 72 windows, 34 instruments, sign flips in 0.555 of instrument-windows
  - mean |move| 95.48 bps (median 65.63); momentum hit rate 0.4824; a sign rule needs a hit rate of 0.5471 at 9 bps, 0.5838 at 16 bps just to pay the cost
  - momentum: gross -4.59 bps (t=-0.62, n=72); net@9: every window -13.59 bps (t=-1.84, n=72), on flips -9.52 bps (t=-1.28, n=72); net@16: every window -20.59 bps (t=-2.79, n=72), on flips -13.35 bps (t=-1.77, n=72)
  - contrarian: gross +4.59 bps (t=0.62, n=72); net@9: every window -4.41 bps (t=-0.6, n=72), on flips -0.34 bps (t=-0.05, n=72); net@16: every window -11.41 bps (t=-1.55, n=72), on flips -4.17 bps (t=-0.58, n=72)
- 12h: 20 windows, 33 instruments, sign flips in 0.6208 of instrument-windows
  - mean |move| 187.58 bps (median 134.6); momentum hit rate 0.4907; a sign rule needs a hit rate of 0.524 at 9 bps, 0.5426 at 16 bps just to pay the cost
  - momentum: gross -1.49 bps (t=-0.05, n=20); net@9: every window -10.49 bps (t=-0.36, n=20), on flips -7.00 bps (t=-0.24, n=20); net@16: every window -17.49 bps (t=-0.59, n=20), on flips -11.29 bps (t=-0.39, n=20)
  - contrarian: gross +1.49 bps (t=0.05, n=20); net@9: every window -7.51 bps (t=-0.25, n=20), on flips -4.02 bps (t=-0.14, n=20); net@16: every window -14.51 bps (t=-0.49, n=20), on flips -8.31 bps (t=-0.28, n=20)
- flagged (|t| >= 3, positive net or any instrument cell): none
- per instrument, gross momentum (the mirror is its negative):
  - 1h SP500-USD [index]: -1.327 bps (t=-0.94, n=271)
  - 1h GOLD-USD [commodity]: -1.398 bps (t=-0.76, n=267)
  - 1h WTIOIL-USD [commodity]: +2.058 bps (t=0.93, n=273)
  - 1h NAS100-USD [index]: -2.129 bps (t=-1.04, n=273)
  - 1h SILVER-USD [commodity]: +5.064 bps (t=1.75, n=315)
  - 1h BTC-USD [crypto]: +1.783 bps (t=0.41, n=273)
  - 1h ETH-USD [crypto]: -0.051 bps (t=-0.01, n=273)
  - 1h SOL-USD [crypto]: -7.937 bps (t=-1.88, n=284)
  - 1h SPCX-USD [equity]: -8.14 bps (t=-1.82, n=274)
  - 1h HYPE-USD [crypto]: -0.754 bps (t=-0.14, n=272)
  - 1h MU-USD [equity]: -3.86 bps (t=-0.58, n=266)
  - 1h SKHY-USD [equity]: -1.78 bps (t=-0.33, n=251)
  - 1h SKHYNIX-USD [equity]: -8.163 bps (t=-1.39, n=248)
  - 1h NVDA-USD [equity]: +4.97 bps (t=0.7, n=40)
  - 1h PUMP-USD [crypto]: -13.566 bps (t=-1.28, n=39)
  - 1h XRP-USD [crypto]: -0.016 bps (t=-0.0, n=41)
  - 1h LIT-USD [crypto]: -30.609 bps (t=-2.06, n=41)
  - 1h KPEPE-USD [crypto]: -25.003 bps (t=-2.58, n=40)
  - 1h CRCL-USD [equity]: +9.472 bps (t=2.01, n=19)
  - 1h UNI-USD [crypto]: +0.343 bps (t=0.04, n=41)
  - 1h WLD-USD [crypto]: -7.013 bps (t=-0.65, n=41)
  - 1h NEAR-USD [crypto]: -4.726 bps (t=-0.38, n=41)
  - 1h FARTCOIN-USD [crypto]: -12.385 bps (t=-1.21, n=41)
  - 1h DOGE-USD [crypto]: +8.459 bps (t=0.92, n=41)
  - 1h ENA-USD [crypto]: +22.072 bps (t=0.97, n=40)
  - 1h ZRO-USD [crypto]: +4.251 bps (t=0.35, n=41)
  - 1h PONS-USD [crypto]: -11.441 bps (t=-0.42, n=41)
  - 1h CASHCAT-USD [crypto]: -31.735 bps (t=-1.44, n=41)
  - 1h ARB-USD [crypto]: +18.994 bps (t=1.73, n=41)
  - 1h AVAX-USD [crypto]: +2.286 bps (t=0.26, n=41)
  - 1h JUP-USD [crypto]: +13.509 bps (t=1.52, n=41)
  - 1h MORPHO-USD [crypto]: -10.625 bps (t=-0.87, n=41)
  - 1h ANT-USD [equity]: -14.643 bps (t=-2.11, n=38)
  - 1h H100-USD [commodity]: +14.735 bps (t=2.93, n=39)
  - 4h SP500-USD [index]: -10.305 bps (t=-1.74, n=62)
  - 4h GOLD-USD [commodity]: -1.448 bps (t=-0.21, n=62)
  - 4h WTIOIL-USD [commodity]: +8.985 bps (t=0.98, n=62)
  - 4h NAS100-USD [index]: -10.466 bps (t=-1.28, n=62)
  - 4h SILVER-USD [commodity]: -7.917 bps (t=-0.63, n=74)
  - 4h BTC-USD [crypto]: -0.02 bps (t=-0.0, n=62)
  - 4h ETH-USD [crypto]: +8.943 bps (t=0.41, n=62)
  - 4h SOL-USD [crypto]: +8.074 bps (t=0.46, n=65)
  - 4h SPCX-USD [equity]: -25.007 bps (t=-1.48, n=61)
  - 4h HYPE-USD [crypto]: +0.457 bps (t=0.02, n=62)
  - 4h MU-USD [equity]: +2.755 bps (t=0.09, n=58)
  - 4h SKHY-USD [equity]: -7.271 bps (t=-0.34, n=60)
  - 4h SKHYNIX-USD [equity]: -8.602 bps (t=-0.31, n=51)
  - 12h SP500-USD [index]: +6.7 bps (t=0.27, n=18)
  - 12h GOLD-USD [commodity]: -0.213 bps (t=-0.01, n=18)
  - 12h WTIOIL-USD [commodity]: +41.076 bps (t=1.1, n=18)
  - 12h NAS100-USD [index]: +8.058 bps (t=0.25, n=18)
  - 12h SILVER-USD [commodity]: -19.96 bps (t=-0.45, n=22)
  - 12h BTC-USD [crypto]: +23.923 bps (t=0.48, n=18)
  - 12h ETH-USD [crypto]: -59.859 bps (t=-1.26, n=18)
  - 12h SOL-USD [crypto]: -98.73 bps (t=-1.83, n=18)
  - 12h SPCX-USD [equity]: -85.17 bps (t=-1.54, n=18)
  - 12h HYPE-USD [crypto]: -7.811 bps (t=-0.1, n=18)
  - 12h MU-USD [equity]: -99.059 bps (t=-0.8, n=15)
  - 12h SKHY-USD [equity]: +4.751 bps (t=0.05, n=18)
  - 12h SKHYNIX-USD [equity]: +24.932 bps (t=0.23, n=14)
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
