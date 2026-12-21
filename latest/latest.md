# Paper session (paper only, no orders)

- started: 2026-12-21T13:21:57+00:00
- finished: 2026-12-21T18:52:21.364718+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50809062911

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3
- 2026-12-20T14:10:56.589615+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261220T141056Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 996.9389469869704000000000000
- cash: 984.4094108834444200000000000
- open_positions: 1
- closed_positions: 34
- closed_net_pnl: -3.082157180555579999999999999
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3317
- perf_closed_trades: 34
- perf_winning_trades: 9
- perf_losing_trades: 25
- perf_win_rate_pct: 26.47
- perf_profit_factor: 0.5142
- perf_net_expectancy_per_closed_trade: -0.090652
- perf_net_closed_pnl_after_fees_and_funding: -3.082157180555579999999999999
- perf_total_fees_paid: 0.8474796845
- perf_funding_paid: 0.00954449605558
- perf_out_of_sample_validated: False
- event_counts: CLOSED=34, ENTRY_BLOCKED=56797, FUNDING_SETTLED=57, NO_SIGNAL=123, PAPER_POSITION_OPENED=35
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=53598, spread_too_wide=3199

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
- markets_loaded_last_cycle: 10
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 21
- markets_with_fee_schedule: 1
- snapshots_inserted_total: 12466
- history_rows: 499357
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
- updated_at: 2026-12-21T18:51:57.685103+00:00
- started_at: 2026-12-21T13:22:03.148523+00:00
- last_cycle_at: 2026-12-21T18:37:26.575710+00:00
- last_success_at: 2026-12-21T18:37:27.622554+00:00
- cycles: 22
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
- last_success_at: 2026-12-21T18:51:59.366505+00:00
- seconds_since_success: 22.0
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
- updated_at: 2026-12-21T18:51:59.363110+00:00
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
- last_heartbeat_at: 2026-12-21T18:52:07.516405+00:00
- last_success_at: 2026-12-21T18:52:07.512815+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 21
- markets_with_fee_schedule: 1
- snapshots_inserted_total: 12466
- history_rows: 499357
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 21
- markets_with_verified_fee_schedule: 1
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 589
- net_pnl_total: -46.386
- gross_pnl_total: -31.4248
- entry_fees_total: 7.3442
- funding_total: 0.2824
- mean_net_per_trade: -0.07875
- stdev_net_per_trade: 0.62107
- t_stat_mean_net: -3.077
- mean_net_ci95_approx: [-0.12891, -0.0286]
- ci95_lower_above_zero: False
- win_rate_pct: 32.94
- avg_win: 0.3699
- avg_loss: -0.2991
- payoff_ratio: 1.237
- max_drawdown_of_closed_sequence: 46.8198
- median_hold_minutes: 47.5
- by_side: LONG: n=301 net=-33.1549 win%=33.2; SHORT: n=288 net=-13.2312 win%=32.6
- by_close_reason: stop_loss: n=391 net=-98.4115 win%=0.0; take_profit: n=198 net=52.0255 win%=98.0
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; ANT-USD: n=22 net=-2.0884 win%=27.3; NVDA-USD: n=11 net=-0.7519 win%=27.3; CRCL-USD: n=3 net=-0.7393 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-20T19:56:31.416180+00:00
- last_capture_at: 2026-12-21T18:52:07.448010+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=7, net_closed_pnl_after_fees_and_funding=-0.2199534242777699999999999977, profit_factor=0.8238820703747584915081279865, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=0.1680473201319000000000000023 pf=1.7196 dd%=0.0000 blocked=insufficient_closed_trades
- fold 2: closed=2 net=-0.52143168497800 pf=0.0000 dd%=0.0577 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=0.13343094056833 pf=1.2701 dd%=0.0000 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 36; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1011 outcomes={'gap': 311, 'stop': 441, 'take': 233, 'open_at_end': 26} take_rate=0.3457 (zero-edge 0.3333, z=0.68) gross_mean_bps=-0.582 slippage_bps=8.05 | net bps/trade fee 4bps: mean -16.63 t=-3.61 n=674; fee 5bps: mean -18.63 t=-4.04 n=674
- overall contrarian: trades=1019 outcomes={'gap': 310, 'stop': 488, 'take': 195, 'open_at_end': 26} take_rate=0.2855 (zero-edge 0.3333, z=-2.65) gross_mean_bps=-15.466 slippage_bps=17.54 | net bps/trade fee 4bps: mean -41.004 t=-4.72 n=683; fee 5bps: mean -43.004 t=-4.95 n=683
- category commodity: momentum: n=24 take=0.1667 net@4bps=-46.673 (t=-2.61); contrarian: n=19 take=0.1579 net@4bps=-52.926 (t=-2.59)
- category crypto: momentum: n=544 take=0.3382 net@4bps=-19.54 (t=-3.82); contrarian: n=541 take=0.3031 net@4bps=-31.192 (t=-6.17)
- category equity: momentum: n=103 take=0.4272 net@4bps=5.709 (t=0.46); contrarian: n=116 take=0.2328 net@4bps=-84.211 (t=-1.86)
- category index: momentum: n=3 take=0.3333 net@4bps=-15.707 (t=-0.2); contrarian: n=7 take=0.1429 net@4bps=-50.904 (t=-1.5)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=6822 trades=12 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.8 slip=3.67 thin=0.0 snaps=5140 trades=10 take=0.5 net=34.708 (n=2)
  - SILVER-USD [commodity] spread=1.63 slip=0.91 thin=0.0 snaps=11971 trades=24 take=0.25 net=-29.651 (n=12)
  - WTIOIL-USD [commodity] spread=4.59 slip=2.3 thin=0.0 snaps=6822 trades=14 take=0.0 net=-92.02 (n=5)
  - ARB-USD [crypto] spread=7.98 slip=3.67 thin=0.0 snaps=5152 trades=37 take=0.3929 net=-8.255 (n=28)
  - AVAX-USD [crypto] spread=6.81 slip=3.31 thin=0.0 snaps=5136 trades=19 take=0.2222 net=-49.11 (n=9)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=6823 trades=33 take=0.3333 net=-7.027 (n=21)
  - CASHCAT-USD [crypto] spread=33.86 slip=17.3 thin=0.0 snaps=5152 trades=26 take=0.3636 net=-35.932 (n=22)
  - DOGE-USD [crypto] spread=4.58 slip=2.31 thin=0.0 snaps=5152 trades=20 take=0.2727 net=-19.571 (n=11)
  - ENA-USD [crypto] spread=6.62 slip=3.18 thin=0.0 snaps=5152 trades=49 take=0.3659 net=-17.794 (n=41)
  - ETH-USD [crypto] spread=0.7 slip=0.39 thin=0.0 snaps=6823 trades=40 take=0.5357 net=40.46 (n=28)
  - FARTCOIN-USD [crypto] spread=7.37 slip=3.08 thin=0.0 snaps=5152 trades=33 take=0.2917 net=-27.401 (n=24)
  - HYPE-USD [crypto] spread=3.48 slip=1.81 thin=0.0 snaps=6823 trades=46 take=0.2647 net=-29.765 (n=34)
  - JUP-USD [crypto] spread=9.18 slip=4.53 thin=0.0 snaps=5152 trades=22 take=0.3846 net=2.41 (n=13)
  - KPEPE-USD [crypto] spread=7.36 slip=2.51 thin=0.0 snaps=5152 trades=25 take=0.1875 net=-52.795 (n=16)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=1423 trades=9 take=0.5 net=45.186 (n=2)
  - LIT-USD [crypto] spread=6.25 slip=3.07 thin=0.0 snaps=5149 trades=40 take=0.3 net=-27.02 (n=30)
  - MORPHO-USD [crypto] spread=7.59 slip=3.51 thin=0.0 snaps=5149 trades=42 take=0.2812 net=-32.345 (n=32)
  - NEAR-USD [crypto] spread=4.86 slip=2.53 thin=0.0 snaps=5148 trades=32 take=0.3478 net=-11.652 (n=23)
  - PONS-USD [crypto] spread=21.7 slip=12.87 thin=0.0 snaps=5143 trades=88 take=0.359 net=-32.01 (n=78)
  - PRL-USD [crypto] spread=2596.98 slip=1764.39 thin=0.0 snaps=50 trades=0 take=None net=None (n=0)
  - PUMP-USD [crypto] spread=3.62 slip=3.47 thin=0.0 snaps=5152 trades=25 take=0.375 net=-7.759 (n=16)
  - SOL-USD [crypto] spread=2.06 slip=1.02 thin=0.0 snaps=8884 trades=46 take=0.48 net=24.562 (n=25)
  - UNI-USD [crypto] spread=5.21 slip=2.56 thin=0.0 snaps=5140 trades=30 take=0.3158 net=-27.039 (n=19)
  - WLD-USD [crypto] spread=5.68 slip=2.85 thin=0.0 snaps=5151 trades=49 take=0.2 net=-50.439 (n=40)
  - XRP-USD [crypto] spread=2.48 slip=1.41 thin=0.0 snaps=5150 trades=23 take=0.2308 net=-38.589 (n=13)
  - ZRO-USD [crypto] spread=6.05 slip=2.92 thin=0.0 snaps=5144 trades=30 take=0.4737 net=17.874 (n=19)
  - ANT-USD [equity] spread=5.22 slip=2.52 thin=0.0 snaps=4644 trades=24 take=0.3529 net=-26.107 (n=17)
  - CRCL-USD [equity] spread=5.16 slip=2.78 thin=0.0 snaps=2634 trades=9 take=0.0 net=-106.404 (n=3)
  - MU-USD [equity] spread=3.72 slip=2.06 thin=0.0 snaps=6847 trades=37 take=0.3636 net=-8.667 (n=22)
  - NVDA-USD [equity] spread=4.29 slip=2.14 thin=0.0 snaps=5148 trades=18 take=0.2727 net=-26.162 (n=11)
  - SKHY-USD [equity] spread=6.06 slip=3.04 thin=0.0 snaps=5739 trades=29 take=0.5 net=26.798 (n=18)
  - SKHYNIX-USD [equity] spread=6.94 slip=3.55 thin=0.0 snaps=5268 trades=31 take=0.6842 net=68.381 (n=19)
  - SPCX-USD [equity] spread=0.68 slip=1.33 thin=0.0 snaps=6969 trades=25 take=0.3846 net=3.687 (n=13)
  - NAS100-USD [index] spread=1.1 slip=0.79 thin=0.0 snaps=6822 trades=8 take=0.5 net=21.934 (n=2)
  - SP500-USD [index] spread=1.15 slip=0.82 thin=0.0 snaps=6822 trades=6 take=0.0 net=-90.988 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean -0.47 bps (t=-1.44, n=8703); basis slope on next move 0.0234 (t=1.89, n=21070)
- drift 15m: after a momentum signal the signed forward move is mean -1.694 bps (t=-2.2, n=4062); basis slope on next move 0.05746 (t=1.6, n=7236)
- drift 60m: after a momentum signal the signed forward move is mean -3.642 bps (t=-1.52, n=1381); basis slope on next move 0.05017 (t=0.36, n=1908)
- cells read: 170; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 934; meeting n>=30: 6.
- forward cells: 11 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=253, mean/median=0.0612 / 0.0625 bps per period, simple annualized mean=5.3612%, sign reversals=0.0079; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.09057 t=1.114 n=152, 480m: r=None t=None n=32
- MU-USD#11 [equity]: n=226, mean/median=0.07693 / 0.0625 bps per period, simple annualized mean=6.7393%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=137, 480m: r=None t=None n=31
- SKHY-USD#13 [equity]: n=197, mean/median=0.09899 / 0.0625 bps per period, simple annualized mean=8.6712%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=117, 480m: r=None t=None n=28
- SKHYNIX-USD#14 [equity]: n=149, mean/median=0.30366 / 0.0625 bps per period, simple annualized mean=26.6007%, sign reversals=0.2635; 9bps: 30.78 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 54.72 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.20946 t=-2.077 n=96, 480m: r=-0.45745 t=-2.357 n=23
- NVDA-USD#19 [equity]: n=48, mean/median=0.1029 / 0.0625 bps per period, simple annualized mean=9.0137%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=29, 480m: r=None t=None n=5
- CRCL-USD#39: insufficient_sample (26 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97 [equity]: n=35, mean/median=-0.42007 / -0.3772 bps per period, simple annualized mean=-36.798%, sign reversals=0.2353; 9bps: 23.86 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 42.418 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.06338 t=-0.277 n=21, 480m: r=0.32693 t=0.489 n=4
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

## Perps hourly archive (compact, kept beyond the 14-day snapshot retention; read-only source)
- rows: 4888 (36 instruments), 2026-12-06T20:00:00+00:00 .. 2026-12-21T18:00:00+00:00 (14.92 days); added this session: 109; source rows scanned: 17466
- one row per instrument and UTC hour (last snapshot at most 180 s before the boundary); gaps stay gaps

## Perps hour-scale predictability study (H11; archived history, read-only, in-sample)
- data: 35 instruments, 2026-12-06T19:59:53.195000+00:00 .. 2026-12-21T17:59:53.470000+00:00 (14.92 days); source: hourly_archive
- rule (frozen): UTC-aligned non-overlapping windows of [1, 4, 12] h; signal = sign of the previous window's mark return; momentum follows it, contrarian fades it; equal-weighted portfolio per window (>= 3 instruments); round trip [9.0, 16.0] bps
- 1h: 321 windows, 35 instruments, sign flips in 0.5303 of instrument-windows
  - mean |move| 45.51 bps (median 26.84); momentum hit rate 0.4917; a sign rule needs a hit rate of 0.5989 at 9 bps, 0.6758 at 16 bps just to pay the cost
  - momentum: gross -1.80 bps (t=-1.0, n=321); net@9: every window -10.80 bps (t=-6.01, n=321), on flips -6.59 bps (t=-3.64, n=321); net@16: every window -17.80 bps (t=-9.9, n=321), on flips -10.32 bps (t=-5.66, n=321)
  - contrarian: gross +1.80 bps (t=1.0, n=321); net@9: every window -7.20 bps (t=-4.0, n=321), on flips -2.98 bps (t=-1.66, n=321); net@16: every window -14.20 bps (t=-7.89, n=321), on flips -6.71 bps (t=-3.73, n=321)
- 4h: 73 windows, 34 instruments, sign flips in 0.551 of instrument-windows
  - mean |move| 96.61 bps (median 66.78); momentum hit rate 0.4916; a sign rule needs a hit rate of 0.5466 at 9 bps, 0.5828 at 16 bps just to pay the cost
  - momentum: gross -2.61 bps (t=-0.35, n=73); net@9: every window -11.61 bps (t=-1.54, n=73), on flips -7.51 bps (t=-0.99, n=73); net@16: every window -18.61 bps (t=-2.47, n=73), on flips -11.32 bps (t=-1.47, n=73)
  - contrarian: gross +2.61 bps (t=0.35, n=73); net@9: every window -6.39 bps (t=-0.85, n=73), on flips -2.30 bps (t=-0.31, n=73); net@16: every window -13.39 bps (t=-1.78, n=73), on flips -6.11 bps (t=-0.82, n=73)
- 12h: 20 windows, 33 instruments, sign flips in 0.6208 of instrument-windows
  - mean |move| 187.58 bps (median 134.6); momentum hit rate 0.4907; a sign rule needs a hit rate of 0.524 at 9 bps, 0.5426 at 16 bps just to pay the cost
  - momentum: gross -1.49 bps (t=-0.05, n=20); net@9: every window -10.49 bps (t=-0.36, n=20), on flips -7.00 bps (t=-0.24, n=20); net@16: every window -17.49 bps (t=-0.59, n=20), on flips -11.29 bps (t=-0.39, n=20)
  - contrarian: gross +1.49 bps (t=0.05, n=20); net@9: every window -7.51 bps (t=-0.25, n=20), on flips -4.02 bps (t=-0.14, n=20); net@16: every window -14.51 bps (t=-0.49, n=20), on flips -8.31 bps (t=-0.28, n=20)
- flagged (|t| >= 3, positive net or any instrument cell): 
  - 1h H100-USD momentum gross: 18.47 bps t=3.77 (n=44)
- per instrument, gross momentum (the mirror is its negative):
  - 1h SP500-USD [index]: -1.327 bps (t=-0.94, n=271)
  - 1h GOLD-USD [commodity]: -1.398 bps (t=-0.76, n=267)
  - 1h WTIOIL-USD [commodity]: +2.058 bps (t=0.93, n=273)
  - 1h NAS100-USD [index]: -2.129 bps (t=-1.04, n=273)
  - 1h SILVER-USD [commodity]: +5.354 bps (t=1.87, n=320)
  - 1h BTC-USD [crypto]: +1.783 bps (t=0.41, n=273)
  - 1h ETH-USD [crypto]: -0.051 bps (t=-0.01, n=273)
  - 1h SOL-USD [crypto]: -8.044 bps (t=-1.92, n=287)
  - 1h SPCX-USD [equity]: -8.14 bps (t=-1.82, n=274)
  - 1h HYPE-USD [crypto]: -0.754 bps (t=-0.14, n=272)
  - 1h MU-USD [equity]: -3.86 bps (t=-0.58, n=266)
  - 1h SKHY-USD [equity]: -1.78 bps (t=-0.33, n=251)
  - 1h SKHYNIX-USD [equity]: -8.163 bps (t=-1.39, n=248)
  - 1h NVDA-USD [equity]: +5.463 bps (t=0.66, n=45)
  - 1h PUMP-USD [crypto]: -4.872 bps (t=-0.46, n=44)
  - 1h XRP-USD [crypto]: -1.301 bps (t=-0.19, n=46)
  - 1h LIT-USD [crypto]: -26.892 bps (t=-1.96, n=46)
  - 1h KPEPE-USD [crypto]: -21.378 bps (t=-2.4, n=45)
  - 1h CRCL-USD [equity]: +9.472 bps (t=2.01, n=19)
  - 1h UNI-USD [crypto]: +5.205 bps (t=0.57, n=46)
  - 1h WLD-USD [crypto]: -6.328 bps (t=-0.61, n=46)
  - 1h NEAR-USD [crypto]: -6.366 bps (t=-0.55, n=46)
  - 1h FARTCOIN-USD [crypto]: -10.358 bps (t=-1.06, n=46)
  - 1h DOGE-USD [crypto]: +5.339 bps (t=0.64, n=46)
  - 1h ENA-USD [crypto]: +17.141 bps (t=0.83, n=45)
  - 1h ZRO-USD [crypto]: +6.596 bps (t=0.58, n=45)
  - 1h PONS-USD [crypto]: -8.338 bps (t=-0.34, n=46)
  - 1h CASHCAT-USD [crypto]: -23.813 bps (t=-1.19, n=46)
  - 1h ARB-USD [crypto]: +21.655 bps (t=2.14, n=46)
  - 1h AVAX-USD [crypto]: +1.938 bps (t=0.24, n=46)
  - 1h JUP-USD [crypto]: +12.447 bps (t=1.52, n=46)
  - 1h MORPHO-USD [crypto]: -9.791 bps (t=-0.83, n=46)
  - 1h ANT-USD [equity]: +1.85 bps (t=0.1, n=41)
  - 1h H100-USD [commodity]: +18.47 bps (t=3.77, n=44)
  - 4h SP500-USD [index]: -10.305 bps (t=-1.74, n=62)
  - 4h GOLD-USD [commodity]: -1.448 bps (t=-0.21, n=62)
  - 4h WTIOIL-USD [commodity]: +8.985 bps (t=0.98, n=62)
  - 4h NAS100-USD [index]: -10.466 bps (t=-1.28, n=62)
  - 4h SILVER-USD [commodity]: -6.136 bps (t=-0.49, n=75)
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
