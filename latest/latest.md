# Paper session (paper only, no orders)

- started: 2026-12-20T14:08:45+00:00
- finished: 2026-12-20T19:38:52.064597+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50634830457

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3
- 2026-12-20T14:10:56.589615+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261220T141056Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.71471719853020
- cash: 975.0380730100
- open_positions: 2
- closed_positions: 0
- closed_net_pnl: 0
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0542
- perf_closed_trades: 0
- perf_winning_trades: 0
- perf_losing_trades: 0
- perf_win_rate_pct: None
- perf_profit_factor: None
- perf_net_expectancy_per_closed_trade: None
- perf_net_closed_pnl_after_fees_and_funding: 0
- perf_total_fees_paid: 0
- perf_funding_paid: 0
- perf_out_of_sample_validated: False
- event_counts: ENTRY_BLOCKED=11489, FUNDING_SETTLED=10, PAPER_POSITION_OPENED=2
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10585, spread_too_wide=904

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
- markets_loaded_last_cycle: 7
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 12638
- history_rows: 481950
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
- updated_at: 2026-12-20T19:38:33.241710+00:00
- started_at: 2026-12-20T14:10:57.328063+00:00
- last_cycle_at: 2026-12-20T19:26:31.392086+00:00
- last_success_at: 2026-12-20T19:26:33.213024+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 7
- market_universe_discovered_last_cycle: 291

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
- last_success_at: 2026-12-20T19:38:00.078914+00:00
- seconds_since_success: 52.0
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
- updated_at: 2026-12-20T19:38:00.075688+00:00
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
- last_heartbeat_at: 2026-12-20T19:38:37.495387+00:00
- last_success_at: 2026-12-20T19:38:37.492333+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 12638
- history_rows: 481950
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
- closed_trades: 555
- net_pnl_total: -43.3038
- gross_pnl_total: -29.1997
- entry_fees_total: 6.9201
- funding_total: 0.2728
- mean_net_per_trade: -0.07802
- stdev_net_per_trade: 0.63608
- t_stat_mean_net: -2.89
- mean_net_ci95_approx: [-0.13095, -0.0251]
- ci95_lower_above_zero: False
- win_rate_pct: 33.33
- avg_win: 0.3702
- avg_loss: -0.3022
- payoff_ratio: 1.225
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 48.2
- by_side: LONG: n=286 net=-31.0379 win%=33.9; SHORT: n=269 net=-12.2659 win%=32.7
- by_close_reason: stop_loss: n=366 net=-92.0671 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; CRCL-USD: n=2 net=-0.4974 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-19T21:27:32.807852+00:00
- last_capture_at: 2026-12-20T19:38:37.469332+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=3, net_closed_pnl_after_fees_and_funding=-0.6669847306141999999999999954, profit_factor=0E+28, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.2168152991999999999999999994 pf=0.0000 dd%=0.0124 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0117 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=-0.4501694314141999999999999960 pf=0.0000 dd%=0.0459 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 36; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=956 outcomes={'gap': 299, 'stop': 428, 'take': 205, 'open_at_end': 24} take_rate=0.3239 (zero-edge 0.3333, z=-0.51) gross_mean_bps=-5.229 slippage_bps=16.96 | net bps/trade fee 4bps: mean -30.191 t=-3.38 n=633; fee 5bps: mean -32.191 t=-3.61 n=633
- overall contrarian: trades=926 outcomes={'stop': 422, 'gap': 297, 'take': 183, 'open_at_end': 24} take_rate=0.3025 (zero-edge 0.3333, z=-1.61) gross_mean_bps=-11.501 slippage_bps=20.39 | net bps/trade fee 4bps: mean -39.887 t=-4.01 n=605; fee 5bps: mean -41.887 t=-4.21 n=605
- category commodity: momentum: n=32 take=0.125 net@4bps=-59.729 (t=-4.25); contrarian: n=27 take=0.2222 net@4bps=-35.701 (t=-1.84)
- category crypto: momentum: n=444 take=0.3288 net@4bps=-21.585 (t=-3.8); contrarian: n=433 take=0.3233 net@4bps=-27.185 (t=-4.41)
- category equity: momentum: n=149 take=0.3624 net@4bps=-47.703 (t=-1.41); contrarian: n=137 take=0.2628 net@4bps=-79.92 (t=-2.04)
- category index: momentum: n=8 take=0.125 net@4bps=-63.497 (t=-2.16); contrarian: n=8 take=0.125 net@4bps=-55.948 (t=-1.87)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=10726 trades=18 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.83 slip=3.75 thin=0.0 snaps=2868 trades=4 take=None net=None (n=0)
  - SILVER-USD [commodity] spread=1.86 slip=0.93 thin=0.0 snaps=13601 trades=34 take=0.15 net=-56.145 (n=20)
  - WTIOIL-USD [commodity] spread=4.66 slip=2.36 thin=0.0 snaps=10727 trades=22 take=0.1429 net=-59.253 (n=7)
  - ARB-USD [crypto] spread=7.94 slip=3.63 thin=0.0 snaps=2878 trades=25 take=0.35 net=-18.456 (n=20)
  - AVAX-USD [crypto] spread=6.69 slip=3.26 thin=0.0 snaps=2867 trades=8 take=0.0 net=-141.422 (n=2)
  - BTC-USD [crypto] spread=0.22 slip=0.14 thin=0.0 snaps=10727 trades=55 take=0.3514 net=-3.044 (n=37)
  - CASHCAT-USD [crypto] spread=40.18 slip=21.12 thin=0.0 snaps=2878 trades=9 take=0.125 net=-93.184 (n=8)
  - DOGE-USD [crypto] spread=4.44 slip=2.39 thin=0.0 snaps=2878 trades=12 take=0.2857 net=-18.301 (n=7)
  - ENA-USD [crypto] spread=6.94 slip=3.16 thin=0.0 snaps=2878 trades=35 take=0.3871 net=-13.824 (n=31)
  - ETH-USD [crypto] spread=0.71 slip=0.42 thin=0.0 snaps=10727 trades=60 take=0.4286 net=13.191 (n=42)
  - FARTCOIN-USD [crypto] spread=7.35 slip=3.02 thin=0.0 snaps=2878 trades=22 take=0.2353 net=-40.242 (n=17)
  - HYPE-USD [crypto] spread=3.49 slip=1.8 thin=0.0 snaps=10727 trades=79 take=0.377 net=-12.992 (n=61)
  - JUP-USD [crypto] spread=9.15 slip=4.51 thin=0.0 snaps=2878 trades=13 take=0.375 net=-0.995 (n=8)
  - KPEPE-USD [crypto] spread=4.92 slip=2.45 thin=0.0 snaps=2878 trades=13 take=0.125 net=-71.758 (n=8)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=987 trades=5 take=1.0 net=185.296 (n=1)
  - LIT-USD [crypto] spread=6.23 slip=3.08 thin=0.0 snaps=2875 trades=26 take=0.3 net=-26.629 (n=20)
  - MORPHO-USD [crypto] spread=8.13 slip=4.04 thin=0.0 snaps=2875 trades=27 take=0.2381 net=-44.4 (n=21)
  - NEAR-USD [crypto] spread=4.65 slip=2.52 thin=0.0 snaps=2874 trades=17 take=0.4545 net=14.545 (n=11)
  - PONS-USD [crypto] spread=23.15 slip=12.81 thin=0.0 snaps=2870 trades=55 take=0.3673 net=-30.388 (n=49)
  - PRL-USD [crypto] spread=3485.78 slip=1795.48 thin=0.0 snaps=3 trades=0 take=None net=None (n=0)
  - PUMP-USD [crypto] spread=3.5 slip=3.47 thin=0.0 snaps=2878 trades=12 take=0.1429 net=-60.137 (n=7)
  - SOL-USD [crypto] spread=2.25 slip=1.1 thin=0.0 snaps=11158 trades=55 take=0.3714 net=-4.227 (n=35)
  - UNI-USD [crypto] spread=5.3 slip=2.69 thin=0.0 snaps=2868 trades=20 take=0.2308 net=-49.043 (n=13)
  - WLD-USD [crypto] spread=5.72 slip=2.77 thin=0.0 snaps=2877 trades=35 take=0.1333 net=-66.305 (n=30)
  - XRP-USD [crypto] spread=3.73 slip=1.88 thin=0.0 snaps=2876 trades=13 take=0.1429 net=-58.397 (n=7)
  - ZRO-USD [crypto] spread=5.65 slip=2.81 thin=0.0 snaps=2871 trades=16 take=0.5556 net=22.283 (n=9)
  - ANT-USD [equity] spread=5.19 slip=2.37 thin=0.0 snaps=2646 trades=4 take=None net=None (n=0)
  - CRCL-USD [equity] spread=5.37 slip=2.79 thin=0.0 snaps=2179 trades=6 take=0.0 net=-112.126 (n=2)
  - MU-USD [equity] spread=2.77 slip=2.08 thin=0.0 snaps=10534 trades=62 take=0.3 net=-20.737 (n=40)
  - NVDA-USD [equity] spread=4.3 slip=2.15 thin=0.0 snaps=2876 trades=5 take=0.0 net=-93.583 (n=2)
  - SKHY-USD [equity] spread=6.15 slip=3.05 thin=0.0 snaps=9426 trades=57 take=0.425 net=-17.201 (n=40)
  - SKHYNIX-USD [equity] spread=6.95 slip=3.51 thin=0.0 snaps=8885 trades=68 take=0.4222 net=-107.258 (n=45)
  - SPCX-USD [equity] spread=0.68 slip=1.33 thin=0.0 snaps=10873 trades=38 take=0.3 net=-17.61 (n=20)
  - NAS100-USD [index] spread=1.12 slip=0.77 thin=0.0 snaps=10727 trades=17 take=0.1429 net=-59.569 (n=7)
  - SP500-USD [index] spread=1.11 slip=0.82 thin=0.0 snaps=10726 trades=9 take=0.0 net=-90.988 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean -0.229 bps (t=-0.67, n=7682); basis slope on next move 0.01395 (t=0.92, n=20529)
- drift 15m: after a momentum signal the signed forward move is mean -1.75 bps (t=-2.22, n=3668); basis slope on next move 0.05999 (t=1.32, n=7135)
- drift 60m: after a momentum signal the signed forward move is mean -1.463 bps (t=-0.61, n=1273); basis slope on next move 0.04618 (t=0.25, n=1870)
- cells read: 170; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 955; meeting n>=30: 4.
- forward cells: 8 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=274, mean/median=0.07147 / 0.0625 bps per period, simple annualized mean=6.2612%, sign reversals=0.0073; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.07562 t=0.971 n=166, 480m: r=None t=None n=35
- MU-USD#11 [equity]: n=246, mean/median=0.1079 / 0.0625 bps per period, simple annualized mean=9.4517%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=151, 480m: r=None t=None n=34
- SKHY-USD#13 [equity]: n=209, mean/median=0.12718 / 0.0625 bps per period, simple annualized mean=11.1406%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=126, 480m: r=None t=None n=31
- SKHYNIX-USD#14 [equity]: n=164, mean/median=0.2795 / 0.0625 bps per period, simple annualized mean=24.4838%, sign reversals=0.2638; 9bps: 40.559 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 72.105 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.19841 t=-2.064 n=106, 480m: r=-0.40471 t=-2.123 n=25
- NVDA-USD#19: insufficient_sample (27 funding observations; need 30); no rate or annualized estimates shown.
- CRCL-USD#39: insufficient_sample (21 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97: insufficient_sample (14 funding observations; need 30); no rate or annualized estimates shown.
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)
- data: 36 instruments, 2026-12-06T14:11:21.072000+00:00 .. 2026-12-20T19:38:37.397000+00:00 (14.23 days)
- rule (frozen): UTC-aligned non-overlapping windows of [1, 4, 12] h; signal = sign of the previous window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window (>= 3 instruments); round trip [9.0, 16.0] bps
- 1h: 305 windows, 35 instruments, sign flips in 0.5312 of instrument-windows
  - mean |move| 43.56 bps (median 24.92); momentum hit rate 0.4929; a sign rule needs a hit rate of 0.6033 at 9 bps, 0.6837 at 16 bps just to pay the cost
  - momentum: gross -1.86 bps (t=-1.04, n=305); net@9: every window -10.86 bps (t=-6.05, n=305), on flips -6.65 bps (t=-3.69, n=305); net@16: every window -17.86 bps (t=-9.94, n=305), on flips -10.38 bps (t=-5.71, n=305)
  - contrarian: gross +1.86 bps (t=1.04, n=305); net@9: every window -7.14 bps (t=-3.97, n=305), on flips -2.93 bps (t=-1.63, n=305); net@16: every window -14.14 bps (t=-7.87, n=305), on flips -6.66 bps (t=-3.7, n=305)
- 4h: 69 windows, 34 instruments, sign flips in 0.5626 of instrument-windows
  - mean |move| 93.56 bps (median 59.88); momentum hit rate 0.4736; a sign rule needs a hit rate of 0.5481 at 9 bps, 0.5855 at 16 bps just to pay the cost
  - momentum: gross -6.96 bps (t=-0.93, n=69); net@9: every window -15.96 bps (t=-2.12, n=69), on flips -11.96 bps (t=-1.57, n=69); net@16: every window -22.96 bps (t=-3.05, n=69), on flips -15.85 bps (t=-2.06, n=69)
  - contrarian: gross +6.96 bps (t=0.93, n=69); net@9: every window -2.04 bps (t=-0.27, n=69), on flips +1.96 bps (t=0.26, n=69); net@16: every window -9.04 bps (t=-1.2, n=69), on flips -1.92 bps (t=-0.26, n=69)
- 12h: 18 windows, 13 instruments, sign flips in 0.6123 of instrument-windows INSUFFICIENT (< 20 windows; no conclusion)
  - mean |move| 182.18 bps (median 120.47); momentum hit rate 0.4493; a sign rule needs a hit rate of 0.5247 at 9 bps, 0.5439 at 16 bps just to pay the cost
  - momentum: gross -18.90 bps (t=-0.64, n=18); net@9: every window -27.90 bps (t=-0.94, n=18), on flips -24.36 bps (t=-0.83, n=18); net@16: every window -34.90 bps (t=-1.18, n=18), on flips -28.60 bps (t=-0.98, n=18)
  - contrarian: gross +18.90 bps (t=0.64, n=18); net@9: every window +9.90 bps (t=0.34, n=18), on flips +13.44 bps (t=0.45, n=18); net@16: every window +2.90 bps (t=0.1, n=18), on flips +9.20 bps (t=0.31, n=18)
- flagged (|t| >= 3, positive net or any instrument cell): none
- per instrument, gross momentum (the mirror is its negative):
  - 1h SP500-USD [index]: -1.362 bps (t=-0.99, n=277)
  - 1h GOLD-USD [commodity]: -1.477 bps (t=-0.81, n=273)
  - 1h WTIOIL-USD [commodity]: +2.045 bps (t=0.95, n=279)
  - 1h NAS100-USD [index]: -2.1 bps (t=-1.05, n=279)
  - 1h SILVER-USD [commodity]: +4.525 bps (t=1.53, n=303)
  - 1h BTC-USD [crypto]: +1.622 bps (t=0.37, n=279)
  - 1h ETH-USD [crypto]: +0.195 bps (t=0.04, n=279)
  - 1h SOL-USD [crypto]: -6.614 bps (t=-1.55, n=280)
  - 1h SPCX-USD [equity]: -7.796 bps (t=-1.78, n=280)
  - 1h HYPE-USD [crypto]: -1.691 bps (t=-0.32, n=278)
  - 1h MU-USD [equity]: -3.748 bps (t=-0.58, n=272)
  - 1h SKHY-USD [equity]: -1.326 bps (t=-0.25, n=256)
  - 1h SKHYNIX-USD [equity]: -8.645 bps (t=-1.49, n=254)
  - 1h NVDA-USD [equity]: +5.425 bps (t=1.55, n=23)
  - 1h PUMP-USD [crypto]: -17.718 bps (t=-1.57, n=22)
  - 1h XRP-USD [crypto]: +11.019 bps (t=1.58, n=24)
  - 1h LIT-USD [crypto]: -37.651 bps (t=-1.64, n=24)
  - 1h KPEPE-USD [crypto]: -28.009 bps (t=-2.24, n=23)
  - 1h CRCL-USD [equity]: +9.999 bps (t=2.02, n=18)
  - 1h UNI-USD [crypto]: +6.32 bps (t=0.56, n=24)
  - 1h WLD-USD [crypto]: -11.085 bps (t=-0.98, n=24)
  - 1h NEAR-USD [crypto]: -11.18 bps (t=-0.78, n=24)
  - 1h FARTCOIN-USD [crypto]: -0.923 bps (t=-0.07, n=24)
  - 1h DOGE-USD [crypto]: +16.076 bps (t=1.67, n=24)
  - 1h ENA-USD [crypto]: +30.056 bps (t=0.85, n=23)
  - 1h ZRO-USD [crypto]: -9.041 bps (t=-0.62, n=24)
  - 1h PONS-USD [crypto]: +5.519 bps (t=0.15, n=24)
  - 1h CASHCAT-USD [crypto]: -41.864 bps (t=-1.31, n=24)
  - 1h ARB-USD [crypto]: +29.283 bps (t=2.2, n=24)
  - 1h AVAX-USD [crypto]: +6.727 bps (t=0.95, n=24)
  - 1h JUP-USD [crypto]: +15.721 bps (t=1.68, n=24)
  - 1h MORPHO-USD [crypto]: +3.357 bps (t=0.24, n=24)
  - 1h ANT-USD [equity]: +0.194 bps (t=0.03, n=21)
  - 1h H100-USD [commodity]: +14.935 bps (t=2.19, n=22)
  - 4h SP500-USD [index]: -10.187 bps (t=-1.74, n=63)
  - 4h GOLD-USD [commodity]: -1.129 bps (t=-0.17, n=63)
  - 4h WTIOIL-USD [commodity]: +7.732 bps (t=0.85, n=63)
  - 4h NAS100-USD [index]: -10.772 bps (t=-1.34, n=63)
  - 4h SILVER-USD [commodity]: -8.53 bps (t=-0.65, n=70)
  - 4h BTC-USD [crypto]: -0.807 bps (t=-0.04, n=63)
  - 4h ETH-USD [crypto]: +6.796 bps (t=0.32, n=63)
  - 4h SOL-USD [crypto]: +7.911 bps (t=0.44, n=63)
  - 4h SPCX-USD [equity]: -25.282 bps (t=-1.55, n=63)
  - 4h HYPE-USD [crypto]: +0.095 bps (t=0.0, n=63)
  - 4h MU-USD [equity]: +0.702 bps (t=0.02, n=59)
  - 4h SKHY-USD [equity]: -9.483 bps (t=-0.44, n=61)
  - 4h SKHYNIX-USD [equity]: -11.283 bps (t=-0.42, n=53)
- note: Descriptive, in-sample, few days of data, many cells; a flag is a lead to confirm on new data, not evidence of an edge and never approval to trade. Funding is ignored (see the funding study).

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 8; verdict: collecting (8/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -29.29 USD/day (t=-1.12), net with reward +52.13 USD/day (t=2.0, worst day -126.31); markets net positive 7/10
- touch: trading pooled -31.55 USD/day (t=-1.21), net with reward +49.87 USD/day (t=1.92, worst day -126.31); markets net positive 6/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-12.7624/-12.7624 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-12.7624/-12.7624 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.8309/-6.5865 events=471
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.582/-0.582 events=766
  - Will Anthropic (ANT) guide 2027 revenue above $110B? | reward=0.29 trade=-0.3304/-0.3304 events=29
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
