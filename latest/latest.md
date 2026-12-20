# Paper session (paper only, no orders)

- started: 2026-12-20T08:23:01+00:00
- finished: 2026-12-20T13:53:19.807621+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50600672046

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3
- 2026-12-19T09:06:59.977151+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261219T090659Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.5142762734932000000000000
- cash: 961.8917923746618200000000000
- open_positions: 3
- closed_positions: 3
- closed_net_pnl: -0.6727525683381799999999999994
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0667
- perf_closed_trades: 3
- perf_winning_trades: 0
- perf_losing_trades: 3
- perf_win_rate_pct: 0.00
- perf_profit_factor: 0.0000
- perf_net_expectancy_per_closed_trade: -0.224251
- perf_net_closed_pnl_after_fees_and_funding: -0.6727525683381799999999999994
- perf_total_fees_paid: 0.0750246050
- perf_funding_paid: -0.00225003666182
- perf_out_of_sample_validated: False
- event_counts: CLOSED=3, ENTRY_BLOCKED=49953, FUNDING_SETTLED=65, NO_SIGNAL=2013, PAPER_POSITION_OPENED=6
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=45943, max_open_positions=30, spread_too_wide=3980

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
- markets_loaded_last_cycle: 6
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 13471
- history_rows: 477110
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
- updated_at: 2026-12-20T13:53:07.189532+00:00
- started_at: 2026-12-20T08:23:04.074417+00:00
- last_cycle_at: 2026-12-20T13:38:35.789996+00:00
- last_success_at: 2026-12-20T13:38:37.158962+00:00
- cycles: 22
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 6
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
- status: degraded
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-20T13:53:02.775019+00:00
- seconds_since_success: 17.0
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
- updated_at: 2026-12-20T13:53:02.771388+00:00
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
- last_heartbeat_at: 2026-12-20T13:52:47.233619+00:00
- last_success_at: 2026-12-20T13:52:47.230731+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 23
- markets_with_fee_schedule: 3
- snapshots_inserted_total: 13471
- history_rows: 477110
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
- closed_trades: 554
- net_pnl_total: -43.031
- gross_pnl_total: -28.9517
- entry_fees_total: 6.9076
- funding_total: 0.2728
- mean_net_per_trade: -0.07767
- stdev_net_per_trade: 0.6366
- t_stat_mean_net: -2.872
- mean_net_ci95_approx: [-0.13068, -0.02466]
- ci95_lower_above_zero: False
- win_rate_pct: 33.39
- avg_win: 0.3702
- avg_loss: -0.3022
- payoff_ratio: 1.225
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.8
- by_side: LONG: n=285 net=-30.7651 win%=34.0; SHORT: n=269 net=-12.2659 win%=32.7
- by_close_reason: stop_loss: n=365 net=-91.7942 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=182 net=-11.7458 win%=35.2; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=99 net=-4.2709 win%=31.3; CRCL-USD: n=1 net=-0.2245 win%=0.0
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-19T15:44:51.102961+00:00
- last_capture_at: 2026-12-20T13:53:20.499710+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=5, closed_trades=1, net_closed_pnl_after_fees_and_funding=-0.36221835470000, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0084 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0099 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=1 net=-0.36221835470000 pf=0.0000 dd%=0.0383 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 35; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=948 outcomes={'gap': 299, 'stop': 426, 'take': 198, 'open_at_end': 25} take_rate=0.3173 (zero-edge 0.3333, z=-0.85) gross_mean_bps=-6.315 slippage_bps=16.77 | net bps/trade fee 4bps: mean -31.08 t=-3.44 n=624; fee 5bps: mean -33.08 t=-3.66 n=624
- overall contrarian: trades=936 outcomes={'gap': 299, 'stop': 430, 'take': 183, 'open_at_end': 24} take_rate=0.2985 (zero-edge 0.3333, z=-1.83) gross_mean_bps=-12.871 slippage_bps=19.42 | net bps/trade fee 4bps: mean -40.291 t=-4.1 n=613; fee 5bps: mean -42.291 t=-4.3 n=613
- category commodity: momentum: n=35 take=0.1143 net@4bps=-62.536 (t=-4.84); contrarian: n=30 take=0.2333 net@4bps=-33.448 (t=-1.8)
- category crypto: momentum: n=404 take=0.3243 net@4bps=-21.619 (t=-3.6); contrarian: n=408 take=0.3235 net@4bps=-26.612 (t=-4.16)
- category equity: momentum: n=176 take=0.3523 net@4bps=-44.753 (t=-1.55); contrarian: n=166 take=0.259 net@4bps=-73.993 (t=-2.28)
- category index: momentum: n=9 take=0.1111 net@4bps=-66.031 (t=-2.53); contrarian: n=9 take=0.1111 net@4bps=-61.553 (t=-2.29)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=11710 trades=18 take=0.0 net=-74.732 (n=5)
  - H100-USD [commodity] spread=3.84 slip=3.77 thin=0.0 snaps=2291 trades=3 take=None net=None (n=0)
  - SILVER-USD [commodity] spread=1.86 slip=0.93 thin=0.0 snaps=14006 trades=38 take=0.1364 net=-59.328 (n=22)
  - WTIOIL-USD [commodity] spread=4.63 slip=2.35 thin=0.0 snaps=11710 trades=25 take=0.125 net=-63.733 (n=8)
  - ARB-USD [crypto] spread=7.91 slip=3.62 thin=0.0 snaps=2299 trades=19 take=0.3333 net=-24.139 (n=15)
  - AVAX-USD [crypto] spread=6.66 slip=3.26 thin=0.0 snaps=2290 trades=7 take=0.0 net=-141.422 (n=2)
  - BTC-USD [crypto] spread=0.22 slip=0.13 thin=0.0 snaps=11711 trades=58 take=0.3421 net=-6.044 (n=38)
  - CASHCAT-USD [crypto] spread=41.83 slip=21.19 thin=0.0 snaps=2299 trades=6 take=0.0 net=-120.749 (n=5)
  - DOGE-USD [crypto] spread=4.41 slip=2.39 thin=0.0 snaps=2299 trades=8 take=0.25 net=-26.453 (n=4)
  - ENA-USD [crypto] spread=6.83 slip=3.13 thin=0.0 snaps=2299 trades=31 take=0.4286 net=-4.901 (n=28)
  - ETH-USD [crypto] spread=0.71 slip=0.42 thin=0.0 snaps=11711 trades=65 take=0.4444 net=17.686 (n=45)
  - FARTCOIN-USD [crypto] spread=7.33 slip=2.98 thin=0.0 snaps=2299 trades=18 take=0.2857 net=-27.112 (n=14)
  - HYPE-USD [crypto] spread=3.49 slip=1.75 thin=0.0 snaps=11711 trades=92 take=0.3014 net=-28.942 (n=73)
  - JUP-USD [crypto] spread=9.41 slip=4.5 thin=0.0 snaps=2299 trades=8 take=0.5 net=32.801 (n=4)
  - KPEPE-USD [crypto] spread=4.9 slip=2.44 thin=0.0 snaps=2299 trades=10 take=0.1667 net=-63.078 (n=6)
  - LINK-USD [crypto] spread=7.58 slip=3.79 thin=0.0 snaps=846 trades=4 take=1.0 net=185.296 (n=1)
  - LIT-USD [crypto] spread=6.08 slip=2.94 thin=0.0 snaps=2296 trades=18 take=0.0769 net=-76.524 (n=13)
  - MORPHO-USD [crypto] spread=8.22 slip=4.06 thin=0.0 snaps=2296 trades=24 take=0.2105 net=-51.061 (n=19)
  - NEAR-USD [crypto] spread=4.64 slip=2.52 thin=0.0 snaps=2295 trades=13 take=0.5 net=24.653 (n=8)
  - PONS-USD [crypto] spread=23.6 slip=12.63 thin=0.0 snaps=2292 trades=43 take=0.3947 net=-22.938 (n=38)
  - PUMP-USD [crypto] spread=3.49 slip=3.46 thin=0.0 snaps=2299 trades=10 take=0.1667 net=-54.353 (n=6)
  - SOL-USD [crypto] spread=2.31 slip=1.09 thin=0.0 snaps=11711 trades=56 take=0.4167 net=8.9 (n=36)
  - UNI-USD [crypto] spread=5.4 slip=2.87 thin=0.0 snaps=2291 trades=17 take=0.1818 net=-61.55 (n=11)
  - WLD-USD [crypto] spread=5.74 slip=2.75 thin=0.0 snaps=2298 trades=30 take=0.1154 net=-70.76 (n=26)
  - XRP-USD [crypto] spread=3.54 slip=1.85 thin=0.0 snaps=2297 trades=10 take=0.2 net=-48.218 (n=5)
  - ZRO-USD [crypto] spread=5.63 slip=2.8 thin=0.0 snaps=2292 trades=13 take=0.5714 net=21.237 (n=7)
  - ANT-USD [equity] spread=5.19 slip=2.36 thin=0.0 snaps=2068 trades=3 take=None net=None (n=0)
  - CRCL-USD [equity] spread=5.37 slip=2.79 thin=0.0 snaps=2178 trades=6 take=0.0 net=-112.126 (n=2)
  - MU-USD [equity] spread=2.61 slip=1.98 thin=0.0 snaps=11513 trades=71 take=0.2979 net=-21.367 (n=47)
  - NVDA-USD [equity] spread=4.97 slip=2.14 thin=0.0 snaps=2297 trades=3 take=0.0 net=-95.766 (n=1)
  - SKHY-USD [equity] spread=6.16 slip=3.06 thin=0.0 snaps=10402 trades=70 take=0.3654 net=-26.648 (n=52)
  - SKHYNIX-USD [equity] spread=6.91 slip=3.39 thin=0.0 snaps=9819 trades=80 take=0.4259 net=-89.106 (n=54)
  - SPCX-USD [equity] spread=0.68 slip=1.34 thin=0.0 snaps=11857 trades=40 take=0.3 net=-17.744 (n=20)
  - NAS100-USD [index] spread=1.14 slip=0.73 thin=0.0 snaps=11710 trades=20 take=0.125 net=-62.911 (n=8)
  - SP500-USD [index] spread=1.1 slip=0.72 thin=0.0 snaps=11710 trades=11 take=0.0 net=-90.988 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.379 bps (t=1.11, n=7403); basis slope on next move 0.01862 (t=1.16, n=20391)
- drift 15m: after a momentum signal the signed forward move is mean -0.669 bps (t=-0.86, n=3589); basis slope on next move 0.0569 (t=1.21, n=7118)
- drift 60m: after a momentum signal the signed forward move is mean 1.048 bps (t=0.44, n=1255); basis slope on next move -0.10642 (t=-0.59, n=1857)
- cells read: 166; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## Perps funding carry and directionality study (read-only)
- scope: public published settlements and archived Mark Price; funding rows follow the worker's bounded discovered-market sample, not the full venue universe.
- instruments: 7; unconflicted funding observations: 956; meeting n>=30: 4.
- forward cells: 8 with at least 5 non-overlapping samples out of 14 reported cells; t statistics are descriptive and not multiplicity-adjusted.
- SPCX-USD#9 [equity]: n=278, mean/median=0.0724 / 0.0625 bps per period, simple annualized mean=6.3425%, sign reversals=0.0072; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=0.07607 t=0.986 n=169, 480m: r=0.16028 t=0.947 n=36
- MU-USD#11 [equity]: n=250, mean/median=0.11294 / 0.0625 bps per period, simple annualized mean=9.8933%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=154, 480m: r=None t=None n=35
- SKHY-USD#13 [equity]: n=213, mean/median=0.14379 / 0.0625 bps per period, simple annualized mean=12.5959%, sign reversals=0.0; 9bps: 144.0 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 256.0 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=None t=None n=128, 480m: r=None t=None n=31
- SKHYNIX-USD#14 [equity]: n=166, mean/median=0.29617 / 0.0625 bps per period, simple annualized mean=25.9446%, sign reversals=0.2667; 9bps: 38.265 periods at median |funding|; 0.0% of periods cover one cost; 16bps: 68.027 periods at median |funding|; 0.0% of periods cover one cost; forward sign-vs-mark: 60m: r=-0.20191 t=-2.112 n=107, 480m: r=-0.31005 t=-1.598 n=26
- NVDA-USD#19: insufficient_sample (21 funding observations; need 30); no rate or annualized estimates shown.
- CRCL-USD#39: insufficient_sample (20 funding observations; need 30); no rate or annualized estimates shown.
- ANT-USD#97: insufficient_sample (8 funding observations; need 30); no rate or annualized estimates shown.
- interpretation: Funding coverage reflects the worker's bounded discovered-market sample, not a complete point-in-time census of the venue's Perps universe. Annualized rates are simple estimates using instrument metadata when available, otherwise the median observed settlement interval; they are not compounded returns and do not include price PnL, execution costs, margin, liquidation or capital constraints. Cost coverage uses absolute funding and assumes the receiving side can be held for that period; it is a gross threshold comparison, not net profitability. Predictive samples use the newest settlement in each receipt batch, start only when the funding row was actually received, use non-overlapping windows, and mark-to-mark returns. t statistics are descriptive only; no multiple-testing adjustment is applied and no result is a validated trading edge.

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
