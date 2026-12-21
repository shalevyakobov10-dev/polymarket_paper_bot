# Paper session (paper only, no orders)

- started: 2026-12-21T01:42:51+00:00
- finished: 2026-12-21T07:13:14.990717+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50708682032

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3
- 2026-12-20T14:10:56.589615+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261220T141056Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 997.50576174339978
- cash: 972.57791037519293
- open_positions: 2
- closed_positions: 13
- closed_net_pnl: -2.46878224580707
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.2751
- perf_closed_trades: 13
- perf_winning_trades: 1
- perf_losing_trades: 12
- perf_win_rate_pct: 7.69
- perf_profit_factor: 0.1213
- perf_net_expectancy_per_closed_trade: -0.189906
- perf_net_closed_pnl_after_fees_and_funding: -2.46878224580707
- perf_total_fees_paid: 0.3245196080
- perf_funding_paid: 0.01692063780707
- perf_out_of_sample_validated: False
- event_counts: CLOSED=13, ENTRY_BLOCKED=33765, FUNDING_SETTLED=33, NO_SIGNAL=97, PAPER_POSITION_OPENED=15
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=31582, spread_too_wide=2183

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
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 12549
- history_rows: 490291
- consecutive_failures: 0

### health
- status: healthy
- components: market_data=healthy, news=healthy, resolutions=healthy, gdelt=healthy, model_learning=healthy, event_paper_worker=healthy, market_stream=healthy, perps_market_data=healthy, perps_paper_engine=healthy, perps_paper_backup=healthy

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
- updated_at: 2026-12-21T07:12:57.102746+00:00
- started_at: 2026-12-21T01:42:55.761228+00:00
- last_cycle_at: 2026-12-21T06:58:26.000560+00:00
- last_success_at: 2026-12-21T06:58:27.020029+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 298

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
- status: healthy
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-21T07:13:14.019297+00:00
- seconds_since_success: 1.0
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
- updated_at: 2026-12-21T07:13:14.015001+00:00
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
- last_heartbeat_at: 2026-12-21T07:12:49.371898+00:00
- last_success_at: 2026-12-21T07:12:49.367745+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 22
- markets_with_fee_schedule: 2
- snapshots_inserted_total: 12549
- history_rows: 490291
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
- closed_trades: 568
- net_pnl_total: -45.7726
- gross_pnl_total: -31.327
- entry_fees_total: 7.0822
- funding_total: 0.2898
- mean_net_per_trade: -0.08059
- stdev_net_per_trade: 0.62941
- t_stat_mean_net: -3.051
- mean_net_ci95_approx: [-0.13235, -0.02882]
- ci95_lower_above_zero: False
- win_rate_pct: 32.75
- avg_win: 0.3701
- avg_loss: -0.3
- payoff_ratio: 1.234
- max_drawdown_of_closed_sequence: 46.2372
- median_hold_minutes: 48.9
- by_side: LONG: n=292 net=-31.8638 win%=33.6; SHORT: n=276 net=-13.9088 win%=31.9
- by_close_reason: stop_loss: n=378 net=-94.8766 win%=0.0; take_profit: n=190 net=49.1039 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; ANT-USD: n=10 net=-2.3717 win%=0.0; NVDA-USD: n=3 net=-0.0971 win%=33.3; CRCL-USD: n=2 net=-0.4974 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-20T08:40:42.478972+00:00
- last_capture_at: 2026-12-21T07:12:49.172301+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=4, closed_trades=4, net_closed_pnl_after_fees_and_funding=0.24483390459065, profit_factor=1.504701267513965715848695940, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.23540374021494 pf=0.0000 dd%=0.0235 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=1 net=-0.24970283737826 pf=0.0000 dd%=0.0289 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=0.72994048218385 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 36; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=987 outcomes={'stop': 445, 'gap': 300, 'take': 217, 'open_at_end': 25} take_rate=0.3278 (zero-edge 0.3333, z=-0.3) gross_mean_bps=-4.118 slippage_bps=17.07 | net bps/trade fee 4bps: mean -29.185 t=-3.39 n=662; fee 5bps: mean -31.185 t=-3.62 n=662
- overall contrarian: trades=973 outcomes={'gap': 299, 'stop': 454, 'take': 194, 'open_at_end': 26} take_rate=0.2994 (zero-edge 0.3333, z=-1.83) gross_mean_bps=-12.183 slippage_bps=20.65 | net bps/trade fee 4bps: mean -40.835 t=-4.36 n=648; fee 5bps: mean -42.835 t=-4.57 n=648
- category commodity: momentum: n=32 take=0.125 net@4bps=-57.983 (t=-4.16); contrarian: n=21 take=0.1905 net@4bps=-43.901 (t=-2.14)
- category crypto: momentum: n=505 take=0.3267 net@4bps=-22.444 (t=-4.2); contrarian: n=498 take=0.3273 net@4bps=-26.882 (t=-4.7)
- category equity: momentum: n=117 take=0.4017 net@4bps=-48.105 (t=-1.12); contrarian: n=122 take=0.2131 net@4bps=-96.686 (t=-2.22)
- category index: momentum: n=8 take=0.125 net@4bps=-62.759 (t=-2.14); contrarian: n=7 take=0.1429 net@4bps=-50.904 (t=-1.5)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=8833 trades=15 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.82 slip=3.75 thin=0.0 snaps=3986 trades=7 take=0.0 net=-71.615 (n=1)
  - SILVER-USD [commodity] spread=1.66 slip=0.93 thin=0.0 snaps=12827 trades=33 take=0.15 net=-54.457 (n=20)
  - WTIOIL-USD [commodity] spread=4.6 slip=2.35 thin=0.0 snaps=8833 trades=18 take=0.1667 net=-53.505 (n=6)
  - ARB-USD [crypto] spread=7.95 slip=3.66 thin=0.0 snaps=3998 trades=30 take=0.3913 net=-10.031 (n=23)
  - AVAX-USD [crypto] spread=6.75 slip=3.27 thin=0.0 snaps=3984 trades=15 take=0.1429 net=-69.209 (n=7)
  - BTC-USD [crypto] spread=0.22 slip=0.13 thin=0.0 snaps=8833 trades=42 take=0.2963 net=-15.682 (n=27)
  - CASHCAT-USD [crypto] spread=38.31 slip=19.64 thin=0.0 snaps=3998 trades=13 take=0.2727 net=-60.899 (n=11)
  - DOGE-USD [crypto] spread=4.47 slip=2.28 thin=0.0 snaps=3998 trades=18 take=0.2727 net=-19.571 (n=11)
  - ENA-USD [crypto] spread=6.96 slip=3.18 thin=0.0 snaps=3998 trades=45 take=0.3846 net=-11.94 (n=39)
  - ETH-USD [crypto] spread=0.71 slip=0.36 thin=0.0 snaps=8833 trades=48 take=0.4545 net=19.955 (n=33)
  - FARTCOIN-USD [crypto] spread=7.37 slip=3.04 thin=0.0 snaps=3998 trades=29 take=0.2727 net=-30.213 (n=22)
  - HYPE-USD [crypto] spread=3.53 slip=1.82 thin=0.0 snaps=8834 trades=62 take=0.3191 net=-30.091 (n=47)
  - JUP-USD [crypto] spread=9.29 slip=4.53 thin=0.0 snaps=3998 trades=18 take=0.3636 net=-2.153 (n=11)
  - KPEPE-USD [crypto] spread=7.27 slip=2.48 thin=0.0 snaps=3998 trades=21 take=0.1429 net=-63.389 (n=14)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=987 trades=5 take=1.0 net=185.296 (n=1)
  - LIT-USD [crypto] spread=6.5 slip=3.09 thin=0.0 snaps=3995 trades=33 take=0.32 net=-22.329 (n=25)
  - MORPHO-USD [crypto] spread=7.98 slip=3.58 thin=0.0 snaps=3995 trades=35 take=0.2593 net=-37.068 (n=27)
  - NEAR-USD [crypto] spread=4.71 slip=2.52 thin=0.0 snaps=3994 trades=26 take=0.3684 net=-6.765 (n=19)
  - PONS-USD [crypto] spread=21.3 slip=12.17 thin=0.0 snaps=3989 trades=75 take=0.3731 net=-29.088 (n=67)
  - PRL-USD [crypto] spread=3485.78 slip=1795.48 thin=0.0 snaps=3 trades=0 take=None net=None (n=0)
  - PUMP-USD [crypto] spread=3.53 slip=3.47 thin=0.0 snaps=3998 trades=20 take=0.2308 net=-44.672 (n=13)
  - SOL-USD [crypto] spread=2.19 slip=1.16 thin=0.0 snaps=10270 trades=51 take=0.4 net=4.132 (n=30)
  - UNI-USD [crypto] spread=5.25 slip=2.68 thin=0.0 snaps=3986 trades=26 take=0.2941 net=-32.751 (n=17)
  - WLD-USD [crypto] spread=5.71 slip=2.84 thin=0.0 snaps=3997 trades=42 take=0.2 net=-49.849 (n=35)
  - XRP-USD [crypto] spread=3.42 slip=1.71 thin=0.0 snaps=3996 trades=18 take=0.2 net=-45.89 (n=10)
  - ZRO-USD [crypto] spread=5.88 slip=2.83 thin=0.0 snaps=3990 trades=25 take=0.4375 net=9.686 (n=16)
  - ANT-USD [equity] spread=5.22 slip=2.47 thin=0.0 snaps=3766 trades=11 take=0.0 net=-99.353 (n=5)
  - CRCL-USD [equity] spread=5.37 slip=2.79 thin=0.0 snaps=2179 trades=6 take=0.0 net=-112.126 (n=2)
  - MU-USD [equity] spread=3.97 slip=2.22 thin=0.0 snaps=8644 trades=47 take=0.3571 net=-7.621 (n=28)
  - NVDA-USD [equity] spread=4.29 slip=2.14 thin=0.0 snaps=3994 trades=9 take=0.5 net=30.454 (n=4)
  - SKHY-USD [equity] spread=6.09 slip=3.05 thin=0.0 snaps=7540 trades=43 take=0.4483 net=-19.629 (n=29)
  - SKHYNIX-USD [equity] spread=7.0 slip=3.47 thin=0.0 snaps=7081 trades=49 take=0.5 net=-120.747 (n=34)
  - SPCX-USD [equity] spread=1.98 slip=1.36 thin=0.0 snaps=8981 trades=30 take=0.3333 net=-9.403 (n=15)
  - NAS100-USD [index] spread=1.12 slip=0.79 thin=0.0 snaps=8833 trades=13 take=0.1667 net=-54.235 (n=6)
  - SP500-USD [index] spread=1.15 slip=0.82 thin=0.0 snaps=8833 trades=9 take=0.0 net=-88.33 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean -0.125 bps (t=-0.37, n=8120); basis slope on next move 0.02301 (t=1.69, n=20788)
- drift 15m: after a momentum signal the signed forward move is mean -0.795 bps (t=-1.02, n=3837); basis slope on next move 0.05994 (t=1.51, n=7208)
- drift 60m: after a momentum signal the signed forward move is mean -2.391 bps (t=-1.01, n=1321); basis slope on next move 0.08782 (t=0.57, n=1889)
- cells read: 170; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 945; meeting n>=30: 5.
- forward cells: 9 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=263, mean/median=0.06121 / 0.0625 bps per period, simple annualized mean=5.3616%, sign reversals=0.0076; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.07699 t=0.968 n=159, 480m: r=0.1717 t=0.986 n=34
- MU-USD#11 [equity]: n=237, mean/median=0.0825 / 0.0625 bps per period, simple annualized mean=7.2267%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=145, 480m: r=None t=None n=33
- SKHY-USD#13 [equity]: n=203, mean/median=0.10098 / 0.0625 bps per period, simple annualized mean=8.846%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=122, 480m: r=None t=None n=30
- SKHYNIX-USD#14 [equity]: n=157, mean/median=0.30308 / 0.0625 bps per period, simple annualized mean=26.5498%, sign reversals=0.2564; 9bps: 40.395 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 71.813 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.2138 t=-2.178 n=101, 480m: r=-0.46599 t=-2.47 n=24
- NVDA-USD#19 [equity]: n=38, mean/median=0.0625 / 0.0625 bps per period, simple annualized mean=5.475%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=24, 480m: r=None t=None n=4
- CRCL-USD#39: insufficient_sample (21 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97: insufficient_sample (26 funding observations; need 30); no rate or annualized estimates shown.
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)
- rows: 4642 (35 instruments), 2026-12-06T20:00:00+00:00 .. 2026-12-21T07:00:00+00:00 (14.46 days); added this session: 132; source rows scanned: 17549
- one row per instrument and UTC hour (last snapshot at most 180 s before the boundary); gaps stay gaps

## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)
- data: 35 instruments, 2026-12-06T19:59:53.195000+00:00 .. 2026-12-21T06:59:35.705000+00:00 (14.46 days); source: hourly_archive
- rule (frozen): UTC-aligned non-overlapping windows of [1, 4, 12] h; signal = sign of the previous window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window (>= 3 instruments); round trip [9.0, 16.0] bps
- 1h: 310 windows, 35 instruments, sign flips in 0.535 of instrument-windows
  - mean |move| 44.95 bps (median 26.34); momentum hit rate 0.4877; a sign rule needs a hit rate of 0.6001 at 9 bps, 0.678 at 16 bps just to pay the cost
  - momentum: gross -2.26 bps (t=-1.23, n=310); net@9: every window -11.26 bps (t=-6.11, n=310), on flips -7.08 bps (t=-3.82, n=310); net@16: every window -18.26 bps (t=-9.92, n=310), on flips -10.83 bps (t=-5.8, n=310)
  - contrarian: gross +2.26 bps (t=1.23, n=310); net@9: every window -6.74 bps (t=-3.66, n=310), on flips -2.55 bps (t=-1.39, n=310); net@16: every window -13.74 bps (t=-7.46, n=310), on flips -6.30 bps (t=-3.42, n=310)
- 4h: 70 windows, 34 instruments, sign flips in 0.5668 of instrument-windows
  - mean |move| 94.69 bps (median 64.12); momentum hit rate 0.477; a sign rule needs a hit rate of 0.5475 at 9 bps, 0.5845 at 16 bps just to pay the cost
  - momentum: gross -5.89 bps (t=-0.78, n=70); net@9: every window -14.89 bps (t=-1.98, n=70), on flips -10.89 bps (t=-1.43, n=70); net@16: every window -21.89 bps (t=-2.91, n=70), on flips -14.77 bps (t=-1.93, n=70)
  - contrarian: gross +5.89 bps (t=0.78, n=70); net@9: every window -3.10 bps (t=-0.41, n=70), on flips +0.90 bps (t=0.12, n=70); net@16: every window -10.11 bps (t=-1.34, n=70), on flips -2.98 bps (t=-0.4, n=70)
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
  - 1h SILVER-USD [commodity]: +5.033 bps (t=1.71, n=309)
  - 1h BTC-USD [crypto]: +1.783 bps (t=0.41, n=273)
  - 1h ETH-USD [crypto]: -0.051 bps (t=-0.01, n=273)
  - 1h SOL-USD [crypto]: -7.976 bps (t=-1.87, n=282)
  - 1h SPCX-USD [equity]: -8.14 bps (t=-1.82, n=274)
  - 1h HYPE-USD [crypto]: -0.754 bps (t=-0.14, n=272)
  - 1h MU-USD [equity]: -3.86 bps (t=-0.58, n=266)
  - 1h SKHY-USD [equity]: -1.78 bps (t=-0.33, n=251)
  - 1h SKHYNIX-USD [equity]: -8.163 bps (t=-1.39, n=248)
  - 1h NVDA-USD [equity]: +5.632 bps (t=0.74, n=34)
  - 1h PUMP-USD [crypto]: -17.141 bps (t=-1.57, n=33)
  - 1h XRP-USD [crypto]: +5.623 bps (t=0.73, n=35)
  - 1h LIT-USD [crypto]: -33.191 bps (t=-1.95, n=35)
  - 1h KPEPE-USD [crypto]: -19.789 bps (t=-2.04, n=34)
  - 1h CRCL-USD [equity]: +10.158 bps (t=1.93, n=17)
  - 1h UNI-USD [crypto]: +4.021 bps (t=0.4, n=35)
  - 1h WLD-USD [crypto]: -9.754 bps (t=-0.82, n=35)
  - 1h NEAR-USD [crypto]: -7.817 bps (t=-0.56, n=35)
  - 1h FARTCOIN-USD [crypto]: -10.697 bps (t=-0.98, n=35)
  - 1h DOGE-USD [crypto]: +8.987 bps (t=0.92, n=35)
  - 1h ENA-USD [crypto]: +17.728 bps (t=0.67, n=34)
  - 1h ZRO-USD [crypto]: -4.816 bps (t=-0.36, n=35)
  - 1h PONS-USD [crypto]: -24.77 bps (t=-0.84, n=35)
  - 1h CASHCAT-USD [crypto]: -47.769 bps (t=-2.03, n=35)
  - 1h ARB-USD [crypto]: +17.659 bps (t=1.44, n=35)
  - 1h AVAX-USD [crypto]: -2.2 bps (t=-0.29, n=35)
  - 1h JUP-USD [crypto]: +9.868 bps (t=1.04, n=35)
  - 1h MORPHO-USD [crypto]: +1.061 bps (t=0.08, n=35)
  - 1h ANT-USD [equity]: -11.667 bps (t=-1.59, n=32)
  - 1h H100-USD [commodity]: +14.668 bps (t=2.87, n=33)
  - 4h SP500-USD [index]: -10.305 bps (t=-1.74, n=62)
  - 4h GOLD-USD [commodity]: -1.448 bps (t=-0.21, n=62)
  - 4h WTIOIL-USD [commodity]: +8.985 bps (t=0.98, n=62)
  - 4h NAS100-USD [index]: -10.466 bps (t=-1.28, n=62)
  - 4h SILVER-USD [commodity]: -9.307 bps (t=-0.73, n=72)
  - 4h BTC-USD [crypto]: -0.02 bps (t=-0.0, n=62)
  - 4h ETH-USD [crypto]: +8.943 bps (t=0.41, n=62)
  - 4h SOL-USD [crypto]: +8.765 bps (t=0.5, n=64)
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
