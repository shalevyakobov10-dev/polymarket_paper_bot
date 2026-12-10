# Paper session (paper only, no orders)

- started: 2026-12-10T05:15:41+00:00
- finished: 2026-12-10T10:46:02.435357+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48477900621

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 997.3412933415947800000000000
- cash: 959.5738123567197800000000000
- open_positions: 3
- closed_positions: 72
- closed_net_pnl: -3.024982301780220000000000003
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.2668
- perf_closed_trades: 72
- perf_winning_trades: 24
- perf_losing_trades: 48
- perf_win_rate_pct: 33.33
- perf_profit_factor: 0.7508
- perf_net_expectancy_per_closed_trade: -0.042014
- perf_net_closed_pnl_after_fees_and_funding: -3.024982301780220000000000003
- perf_total_fees_paid: 1.7964501795
- perf_funding_paid: -0.00467287771978
- perf_out_of_sample_validated: False
- event_counts: CLOSED=72, ENTRY_BLOCKED=34147, FUNDING_SETTLED=96, NO_SIGNAL=2488, PAPER_POSITION_OPENED=75
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=33032, max_open_positions=1105, spread_too_wide=10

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
- snapshots_inserted_total: 8040
- history_rows: 273257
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
- updated_at: 2026-12-10T10:45:44.844077+00:00
- started_at: 2026-12-10T05:15:44.093149+00:00
- last_cycle_at: 2026-12-10T10:41:43.916612+00:00
- last_success_at: 2026-12-10T10:41:44.835438+00:00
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
- last_success_at: 2026-12-10T10:45:31.930428+00:00
- seconds_since_success: 30.5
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
- updated_at: 2026-12-10T10:45:31.927762+00:00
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
- last_heartbeat_at: 2026-12-10T10:45:49.493072+00:00
- last_success_at: 2026-12-10T10:45:49.491404+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8040
- history_rows: 273257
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
- closed_trades: 301
- net_pnl_total: -15.5888
- gross_pnl_total: -7.9328
- entry_fees_total: 3.753
- funding_total: 0.1534
- mean_net_per_trade: -0.05179
- stdev_net_per_trade: 0.41682
- t_stat_mean_net: -2.156
- mean_net_ci95_approx: [-0.09888, -0.0047]
- ci95_lower_above_zero: False
- win_rate_pct: 34.22
- avg_win: 0.3757
- avg_loss: -0.2742
- payoff_ratio: 1.37
- max_drawdown_of_closed_sequence: 17.3106
- median_hold_minutes: 45.0
- by_side: SHORT: n=152 net=-4.3887 win%=35.5; LONG: n=149 net=-11.2001 win%=32.9
- by_close_reason: stop_loss: n=197 net=-49.2298 win%=0.0; take_profit: n=104 net=33.6409 win%=99.0
- by_symbol: MU-USD: n=99 net=-6.7123 win%=36.4; SKHY-USD: n=86 net=-0.9999 win%=38.4; SKHYNIX-USD: n=68 net=-6.9992 win%=25.0; SPCX-USD: n=48 net=-0.8774 win%=35.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-08T22:59:32.193609+00:00
- last_capture_at: 2026-12-10T10:45:49.457910+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=6, net_closed_pnl_after_fees_and_funding=-1.543102306332140000000000011, profit_factor=0E+27, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.29037790258750 pf=0.0000 dd%=0.0352 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.8231905589071400000000000106 pf=0.0000 dd%=0.1114 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=-0.42953384483750 pf=0.0000 dd%=0.0639 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1071 (failed 0), every 300.0s, 4 events / 160 books in the last round (5.7s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-10T10:45:46.101888+00:00
- complement_buy: observations=46788 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=606
- complement_sell: observations=46788 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=606
- set_buy: observations=1598 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=1092 gross>0=4 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=9199 mean_spread=0.00476 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2011.84
- spread[culture_fees]: books=8489 mean_spread=0.00998 mean_fee/share@mid=0.00046 mean_top5_depth_usd=1713.57
- spread[economics_fees]: books=4986 mean_spread=0.00184 mean_fee/share@mid=0.00025 mean_top5_depth_usd=129212.12
- spread[none]: books=606 mean_spread=0.00418 mean_fee/share@mid=0.0 mean_top5_depth_usd=6400.83
- spread[politics_elections_fees]: books=19289 mean_spread=0.00193 mean_fee/share@mid=0.0014 mean_top5_depth_usd=7321.95
- spread[politics_fees]: books=1143 mean_spread=0.00351 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1219.18
- spread[sports_fees_v3]: books=2168 mean_spread=0.04179 mean_fee/share@mid=0.00869 mean_top5_depth_usd=161638.31
- spread[tech_fees]: books=366 mean_spread=0.0108 mean_fee/share@mid=0.00951 mean_top5_depth_usd=11108.69
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=185, market_unusable=602132, no_liquidity_on_a_leg=77230, set_augmented_event=5152, set_book_missing_or_unusable=4, set_incomplete_event=690, token_budget=13230
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1233 outcomes={'stop': 611, 'gap': 288, 'timeout': 11, 'take': 311, 'open_at_end': 12} take_rate=0.3373 (zero-edge 0.3333, z=0.26) gross_mean_bps=-1.905 slippage_bps=6.07 | net bps/trade fee 4bps: mean -15.975 t=-3.98 n=933; fee 5bps: mean -17.975 t=-4.48 n=933
- overall contrarian: trades=1278 outcomes={'gap': 288, 'timeout': 11, 'stop': 655, 'take': 312, 'open_at_end': 12} take_rate=0.3226 (zero-edge 0.3333, z=-0.7) gross_mean_bps=-6.361 slippage_bps=4.6 | net bps/trade fee 4bps: mean -18.964 t=-4.91 n=978; fee 5bps: mean -20.964 t=-5.43 n=978
- category commodity: momentum: n=58 take=0.2593 net@4bps=-30.804 (t=-2.1); contrarian: n=60 take=0.2321 net@4bps=-33.06 (t=-2.47)
- category crypto: momentum: n=584 take=0.3425 net@4bps=-15.012 (t=-2.89); contrarian: n=613 take=0.3589 net@4bps=-11.367 (t=-2.23)
- category equity: momentum: n=272 take=0.3558 net@4bps=-11.783 (t=-1.61); contrarian: n=288 take=0.2702 net@4bps=-31.515 (t=-4.76)
- category index: momentum: n=19 take=0.1176 net@4bps=-60.337 (t=-3.41); contrarian: n=17 take=0.1538 net@4bps=-30.554 (t=-1.38)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15548 trades=28 take=0.0833 net=-73.372 (n=12)
  - SILVER-USD [commodity] spread=2.17 slip=1.08 thin=0.0 snaps=15548 trades=52 take=0.3871 net=-5.956 (n=33)
  - WTIOIL-USD [commodity] spread=4.78 slip=2.41 thin=0.0 snaps=15548 trades=29 take=0.0909 net=-54.585 (n=13)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15548 trades=170 take=0.3265 net=-14.147 (n=147)
  - ETH-USD [crypto] spread=0.7 slip=0.48 thin=0.0 snaps=15547 trades=148 take=0.352 net=-13.958 (n=125)
  - HYPE-USD [crypto] spread=3.93 slip=1.85 thin=0.0 snaps=15546 trades=190 take=0.375 net=-7.15 (n=168)
  - SOL-USD [crypto] spread=4.17 slip=1.95 thin=0.0 snaps=15547 trades=167 take=0.3125 net=-25.982 (n=144)
  - MU-USD [equity] spread=2.18 slip=1.36 thin=0.0 snaps=15025 trades=99 take=0.3857 net=0.116 (n=71)
  - SKHY-USD [equity] spread=6.15 slip=3.05 thin=0.0 snaps=14941 trades=115 take=0.3553 net=-11.541 (n=77)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.23 thin=0.0 snaps=14559 trades=117 take=0.2895 net=-35.365 (n=77)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15547 trades=68 take=0.4222 net=8.481 (n=47)
  - NAS100-USD [index] spread=0.75 slip=0.49 thin=0.0 snaps=15548 trades=36 take=0.1429 net=-58.594 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15548 trades=14 take=0.0 net=-66.874 (n=4)
- drift 5m: after a momentum signal the signed forward move is mean 0.237 bps (t=0.53, n=8383); basis slope on next move 0.01444 (t=0.96, n=20194)
- drift 15m: after a momentum signal the signed forward move is mean -0.843 bps (t=-0.9, n=3948); basis slope on next move -0.05842 (t=-1.4, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean -5.326 bps (t=-1.71, n=1265); basis slope on next move -0.28248 (t=-1.85, n=1829)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=272 (failed 0), markets scored=76, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-10T10:45:46.117765+00:00
- estimated daily return on the capital tied up (reward only): median 1.176%, best 1887.244%; markets >= 0.5%/day: 49, >= 2%/day: 29
- skipped: book_unavailable=1, one_sided_or_crossed_book=3
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=69.767 range=0.001 over 0.17h n=2
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$1.92 ret=1539.012% cover=38.413 range=0.55 over 11.63h n=71
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=292 v=6.5c min=200 capital=$187 reward=$292.00 ret=98.129% cover=5.899 range=0.523 over 22.51h n=134
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=296 v=4.5c min=200 capital=$191 reward=$296.00 ret=83.214% cover=46.25 range=0.574 over 9.75h n=49
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=300 v=6.5c min=50 capital=$47 reward=$51.59 ret=73.138% cover=51.591 range=0.1 over 0.64h n=5
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
