# Paper session (paper only, no orders)

- started: 2026-12-09T17:57:43+00:00
- finished: 2026-12-09T23:27:54.850178+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48367683812

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 995.5687102083622500000000000
- cash: 958.3051230964622500000000000
- open_positions: 3
- closed_positions: 57
- closed_net_pnl: -4.378213019037750000000000002
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.4440
- perf_closed_trades: 57
- perf_winning_trades: 16
- perf_losing_trades: 41
- perf_win_rate_pct: 28.07
- perf_profit_factor: 0.5835
- perf_net_expectancy_per_closed_trade: -0.076811
- perf_net_closed_pnl_after_fees_and_funding: -4.378213019037750000000000002
- perf_total_fees_paid: 1.4230410790
- perf_funding_paid: -0.00524405996225
- perf_out_of_sample_validated: False
- event_counts: CLOSED=57, ENTRY_BLOCKED=22731, FUNDING_SETTLED=63, NO_SIGNAL=1629, PAPER_POSITION_OPENED=60
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=21971, max_open_positions=750, spread_too_wide=10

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
- snapshots_inserted_total: 7915
- history_rows: 257317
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
- updated_at: 2026-12-09T23:27:32.927923+00:00
- started_at: 2026-12-09T17:57:45.185171+00:00
- last_cycle_at: 2026-12-09T23:24:01.821502+00:00
- last_success_at: 2026-12-09T23:24:02.918544+00:00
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
- last_success_at: 2026-12-09T23:27:16.870715+00:00
- seconds_since_success: 38.0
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
- updated_at: 2026-12-09T23:27:16.865148+00:00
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
- last_heartbeat_at: 2026-12-09T23:27:52.109412+00:00
- last_success_at: 2026-12-09T23:27:52.106686+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7915
- history_rows: 257317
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
- closed_trades: 286
- net_pnl_total: -16.9421
- gross_pnl_total: -9.66
- entry_fees_total: 3.5659
- funding_total: 0.1529
- mean_net_per_trade: -0.05924
- stdev_net_per_trade: 0.42066
- t_stat_mean_net: -2.381
- mean_net_ci95_approx: [-0.10799, -0.01048]
- ci95_lower_above_zero: False
- win_rate_pct: 33.22
- avg_win: 0.376
- avg_loss: -0.2757
- payoff_ratio: 1.364
- max_drawdown_of_closed_sequence: 17.1174
- median_hold_minutes: 44.5
- by_side: LONG: n=144 net=-11.1971 win%=32.6; SHORT: n=142 net=-5.745 win%=33.8
- by_close_reason: stop_loss: n=190 net=-47.6053 win%=0.0; take_profit: n=96 net=30.6633 win%=99.0
- by_symbol: MU-USD: n=94 net=-6.8458 win%=36.2; SKHY-USD: n=82 net=-1.8297 win%=36.6; SKHYNIX-USD: n=65 net=-7.4411 win%=23.1; SPCX-USD: n=45 net=-0.8255 win%=35.6
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-08T11:28:45.597371+00:00
- last_capture_at: 2026-12-09T23:27:52.043162+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=7, net_closed_pnl_after_fees_and_funding=0.2117586831359100000000000063, profit_factor=1.231778501152891184539220910, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.1059768332078399999999999931 pf=0.7630 dd%=0.0799 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=1 net=-0.2254825920 pf=0.0000 dd%=0.0225 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=0.5432181083437499999999999994 pf=3.2534 dd%=0.0275 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 937 (failed 0), every 300.0s, 4 events / 160 books in the last round (6.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-09T23:27:46.092295+00:00
- complement_buy: observations=38620 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=295
- complement_sell: observations=38620 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=295
- set_buy: observations=1444 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=947 gross>0=4 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=9098 mean_spread=0.00477 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2033.43
- spread[culture_fees]: books=1756 mean_spread=0.01113 mean_fee/share@mid=0.00062 mean_top5_depth_usd=1028.3
- spread[economics_fees]: books=4316 mean_spread=0.00138 mean_fee/share@mid=0.00015 mean_top5_depth_usd=122754.73
- spread[none]: books=295 mean_spread=0.00446 mean_fee/share@mid=0.0 mean_top5_depth_usd=6951.3
- spread[politics_elections_fees]: books=19289 mean_spread=0.00193 mean_fee/share@mid=0.0014 mean_top5_depth_usd=7321.95
- spread[politics_fees]: books=1139 mean_spread=0.00352 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1220.46
- spread[sports_fees_v3]: books=1895 mean_spread=0.03724 mean_fee/share@mid=0.00834 mean_top5_depth_usd=166311.26
- spread[tech_fees]: books=290 mean_spread=0.01094 mean_fee/share@mid=0.00974 mean_top5_depth_usd=12512.23
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=185, market_unusable=587815, no_liquidity_on_a_leg=72399, set_augmented_event=4799, set_book_missing_or_unusable=4, set_incomplete_event=667, token_budget=12701
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1281 outcomes={'timeout': 15, 'stop': 657, 'gap': 262, 'open_at_end': 13, 'take': 334} take_rate=0.337 (zero-edge 0.3333, z=0.25) gross_mean_bps=-1.682 slippage_bps=6.2 | net bps/trade fee 4bps: mean -15.883 t=-4.13 n=1006; fee 5bps: mean -17.883 t=-4.65 n=1006
- overall contrarian: trades=1312 outcomes={'timeout': 16, 'gap': 263, 'stop': 696, 'take': 325, 'open_at_end': 12} take_rate=0.3183 (zero-edge 0.3333, z=-1.02) gross_mean_bps=-7.282 slippage_bps=4.65 | net bps/trade fee 4bps: mean -19.931 t=-5.35 n=1037; fee 5bps: mean -21.931 t=-5.89 n=1037
- category commodity: momentum: n=62 take=0.2632 net@4bps=-30.759 (t=-2.29); contrarian: n=62 take=0.25 net@4bps=-27.688 (t=-2.12)
- category crypto: momentum: n=622 take=0.336 net@4bps=-16.438 (t=-3.28); contrarian: n=646 take=0.3622 net@4bps=-10.289 (t=-2.07)
- category equity: momentum: n=303 take=0.3636 net@4bps=-9.818 (t=-1.41); contrarian: n=310 take=0.2451 net@4bps=-38.178 (t=-6.2)
- category index: momentum: n=19 take=0.1333 net@4bps=-45.899 (t=-2.42); contrarian: n=19 take=0.1538 net@4bps=-24.707 (t=-1.22)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15548 trades=28 take=0.1538 net=-51.881 (n=14)
  - SILVER-USD [commodity] spread=2.18 slip=1.08 thin=0.0 snaps=15548 trades=49 take=0.4 net=-6.188 (n=32)
  - WTIOIL-USD [commodity] spread=4.82 slip=2.41 thin=0.0 snaps=15548 trades=30 take=0.0714 net=-61.421 (n=16)
  - BTC-USD [crypto] spread=0.21 slip=0.19 thin=0.0 snaps=15548 trades=177 take=0.3141 net=-17.195 (n=156)
  - ETH-USD [crypto] spread=0.7 slip=0.52 thin=0.0 snaps=15547 trades=147 take=0.3571 net=-13.085 (n=126)
  - HYPE-USD [crypto] spread=4.0 slip=1.87 thin=0.0 snaps=15546 trades=206 take=0.371 net=-7.61 (n=186)
  - SOL-USD [crypto] spread=4.27 slip=2.02 thin=0.0 snaps=15547 trades=175 take=0.2987 net=-29.077 (n=154)
  - MU-USD [equity] spread=2.18 slip=1.42 thin=0.0 snaps=15025 trades=106 take=0.4177 net=7.149 (n=80)
  - SKHY-USD [equity] spread=6.19 slip=3.09 thin=0.0 snaps=14954 trades=122 take=0.3372 net=-17.408 (n=87)
  - SKHYNIX-USD [equity] spread=6.67 slip=3.25 thin=0.0 snaps=14546 trades=126 take=0.314 net=-28.312 (n=87)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15547 trades=68 take=0.413 net=8.793 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.52 thin=0.0 snaps=15548 trades=33 take=0.1667 net=-44.965 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15548 trades=14 take=0.0 net=-48.516 (n=5)
- drift 5m: after a momentum signal the signed forward move is mean 0.327 bps (t=0.72, n=8613); basis slope on next move 0.02782 (t=1.68, n=20246)
- drift 15m: after a momentum signal the signed forward move is mean -0.548 bps (t=-0.57, n=3987); basis slope on next move -0.05817 (t=-1.35, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean -0.294 bps (t=-0.09, n=1269); basis slope on next move -0.44462 (t=-2.78, n=1830)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=204 (failed 0), markets scored=73, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-09T23:27:46.098826+00:00
- estimated daily return on the capital tied up (reward only): median 1.131%, best 1887.244%; markets >= 0.5%/day: 49, >= 2%/day: 31
- skipped: book_unavailable=1, one_sided_or_crossed_book=3
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=300 v=6.5c min=20 capital=$19 reward=$300.00 ret=1604.278% cover=6000.0 range=0.005 over 0.33h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will Alexandria Ocasio-Cortez be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$40.21 ret=126.481% cover=1.662 range=0.141 over 0.33h n=3
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=292 v=6.5c min=200 capital=$187 reward=$292.00 ret=98.129% cover=5.899 range=0.523 over 22.51h n=134
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=296 v=4.5c min=200 capital=$191 reward=$296.00 ret=83.214% cover=46.25 range=0.574 over 9.75h n=49
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | pool=414 v=6.5c min=200 capital=$187 reward=$414.00 ret=62.185% cover=10.643 range=0.385 over 33.64h n=40
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
