# Paper session (paper only, no orders)

- started: 2026-12-09T12:19:22+00:00
- finished: 2026-12-09T17:49:30.300158+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48299842156

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.6173459389227800000000000
- cash: 960.8931651579623800000000000
- open_positions: 3
- closed_positions: 27
- closed_net_pnl: -1.603396369537619999999999996
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1392
- perf_closed_trades: 27
- perf_winning_trades: 8
- perf_losing_trades: 19
- perf_win_rate_pct: 29.63
- perf_profit_factor: 0.6624
- perf_net_expectancy_per_closed_trade: -0.059385
- perf_net_closed_pnl_after_fees_and_funding: -1.603396369537619999999999996
- perf_total_fees_paid: 0.6738539755
- perf_funding_paid: 0.00184539403762
- perf_out_of_sample_validated: False
- event_counts: CLOSED=27, ENTRY_BLOCKED=16958, FUNDING_SETTLED=45, NO_SIGNAL=1332, PAPER_POSITION_OPENED=30
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=16486, max_open_positions=470, spread_too_wide=2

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
- markets_loaded_last_cycle: 9
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7960
- history_rows: 249402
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
- updated_at: 2026-12-09T17:49:03.388586+00:00
- started_at: 2026-12-09T12:19:24.288149+00:00
- last_cycle_at: 2026-12-09T17:46:01.272644+00:00
- last_success_at: 2026-12-09T17:46:03.381191+00:00
- cycles: 66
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
- last_success_at: 2026-12-09T17:49:12.786330+00:00
- seconds_since_success: 17.5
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
- updated_at: 2026-12-09T17:49:12.781547+00:00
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
- last_heartbeat_at: 2026-12-09T17:49:27.992138+00:00
- last_success_at: 2026-12-09T17:49:27.990279+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7960
- history_rows: 249402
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
- closed_trades: 256
- net_pnl_total: -14.1672
- gross_pnl_total: -7.6273
- entry_fees_total: 3.1915
- funding_total: 0.1599
- mean_net_per_trade: -0.05534
- stdev_net_per_trade: 0.43369
- t_stat_mean_net: -2.042
- mean_net_ci95_approx: [-0.10847, -0.00221]
- ci95_lower_above_zero: False
- win_rate_pct: 33.98
- avg_win: 0.3762
- avg_loss: -0.2775
- payoff_ratio: 1.356
- max_drawdown_of_closed_sequence: 15.1809
- median_hold_minutes: 54.3
- by_side: LONG: n=131 net=-10.2929 win%=32.8; SHORT: n=125 net=-3.8743 win%=35.2
- by_close_reason: stop_loss: n=168 net=-41.8425 win%=0.0; take_profit: n=88 net=27.6753 win%=98.9
- by_symbol: MU-USD: n=84 net=-6.6134 win%=35.7; SKHY-USD: n=72 net=-0.5433 win%=38.9; SKHYNIX-USD: n=56 net=-6.4048 win%=23.2; SPCX-USD: n=44 net=-0.6057 win%=36.4
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-08T05:51:40.998411+00:00
- last_capture_at: 2026-12-09T17:49:27.959347+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=10, closed_trades=10, net_closed_pnl_after_fees_and_funding=-0.129612780197909999999999999, profit_factor=0.9169971327952997657363818603, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=1.072768548692450000000000001 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 2: closed=4 net=-1.033721159618660000000000000 pf=0.0000 dd%=0.1087 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.16866016927170 pf=0.6805 dd%=0.0182 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 870 (failed 0), every 300.0s, 9 events / 160 books in the last round (6.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-09T17:44:26.847350+00:00
- complement_buy: observations=35617 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=295
- complement_sell: observations=35617 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=295
- set_buy: observations=1260 gross>0=1 net>0=0 best_touch_gross=0.00100 best_touch_net=-0.00036 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=0
- set_sell: observations=783 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00060 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Avigdor Lieberman be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Benjamin Netanyahu be the next Prime Minister of Israel?
  - closest: complement_buy net=-0.00100 gross=-0.00100 sets=0.0 edge_usd=0.0 :: Will Naftali Bennett be the next Prime Minister of Israel?
- spread[crypto_fees_v2]: books=7880 mean_spread=0.00427 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1768.28
- spread[culture_fees]: books=991 mean_spread=0.00574 mean_fee/share@mid=0.0008 mean_top5_depth_usd=308.59
- spread[economics_fees]: books=4049 mean_spread=0.00117 mean_fee/share@mid=0.00011 mean_top5_depth_usd=127411.74
- spread[none]: books=295 mean_spread=0.00446 mean_fee/share@mid=0.0 mean_top5_depth_usd=6951.3
- spread[politics_elections_fees]: books=19289 mean_spread=0.00193 mean_fee/share@mid=0.0014 mean_top5_depth_usd=7321.95
- spread[politics_fees]: books=1139 mean_spread=0.00352 mean_fee/share@mid=0.00035 mean_top5_depth_usd=1220.46
- spread[sports_fees_v3]: books=1206 mean_spread=0.02862 mean_fee/share@mid=0.00862 mean_top5_depth_usd=165463.14
- spread[tech_fees]: books=226 mean_spread=0.01174 mean_fee/share@mid=0.00979 mean_top5_depth_usd=14669.79
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=180, market_unusable=569925, no_liquidity_on_a_leg=67673, set_augmented_event=4504, set_book_missing_or_unusable=4, set_incomplete_event=656, token_budget=12045
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1260 outcomes={'timeout': 20, 'stop': 645, 'gap': 247, 'open_at_end': 13, 'take': 335} take_rate=0.3418 (zero-edge 0.3333, z=0.56) gross_mean_bps=-0.017 slippage_bps=6.26 | net bps/trade fee 4bps: mean -14.277 t=-3.7 n=1000; fee 5bps: mean -16.277 t=-4.22 n=1000
- overall contrarian: trades=1284 outcomes={'timeout': 19, 'gap': 248, 'stop': 693, 'open_at_end': 13, 'take': 311} take_rate=0.3098 (zero-edge 0.3333, z=-1.58) gross_mean_bps=-9.313 slippage_bps=4.67 | net bps/trade fee 4bps: mean -21.986 t=-5.89 n=1023; fee 5bps: mean -23.986 t=-6.42 n=1023
- category commodity: momentum: n=51 take=0.2791 net@4bps=-21.855 (t=-1.45); contrarian: n=54 take=0.2128 net@4bps=-34.577 (t=-2.7)
- category crypto: momentum: n=641 take=0.3385 net@4bps=-15.776 (t=-3.18); contrarian: n=665 take=0.3564 net@4bps=-11.822 (t=-2.41)
- category equity: momentum: n=292 take=0.3649 net@4bps=-8.738 (t=-1.26); contrarian: n=289 take=0.2254 net@4bps=-42.679 (t=-6.9)
- category index: momentum: n=16 take=0.1818 net@4bps=-31.104 (t=-1.5); contrarian: n=15 take=0.0 net@4bps=-28.548 (t=-1.57)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.26 slip=0.26 thin=0.0 snaps=15547 trades=24 take=0.2222 net=-27.056 (n=11)
  - SILVER-USD [commodity] spread=2.18 slip=0.91 thin=0.0 snaps=15547 trades=41 take=0.4091 net=-1.524 (n=25)
  - WTIOIL-USD [commodity] spread=4.85 slip=2.47 thin=0.0 snaps=15547 trades=28 take=0.0833 net=-51.926 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.21 thin=0.0 snaps=15547 trades=179 take=0.3208 net=-15.957 (n=159)
  - ETH-USD [crypto] spread=0.7 slip=0.47 thin=0.0 snaps=15546 trades=149 take=0.3488 net=-14.814 (n=129)
  - HYPE-USD [crypto] spread=4.02 slip=1.83 thin=0.0 snaps=15545 trades=211 take=0.3698 net=-7.393 (n=192)
  - SOL-USD [crypto] spread=4.35 slip=2.01 thin=0.0 snaps=15546 trades=181 take=0.3106 net=-26.367 (n=161)
  - MU-USD [equity] spread=2.18 slip=1.38 thin=0.0 snaps=15024 trades=103 take=0.4286 net=10.848 (n=78)
  - SKHY-USD [equity] spread=6.22 slip=3.07 thin=0.0 snaps=14957 trades=119 take=0.3529 net=-11.914 (n=86)
  - SKHYNIX-USD [equity] spread=6.69 slip=3.31 thin=0.0 snaps=14554 trades=116 take=0.3077 net=-29.863 (n=79)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15546 trades=67 take=0.3778 net=-0.286 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.52 thin=0.0 snaps=15547 trades=30 take=0.2222 net=-29.026 (n=12)
  - SP500-USD [index] spread=0.14 slip=0.41 thin=0.0 snaps=15547 trades=12 take=0.0 net=-37.339 (n=4)
- drift 5m: after a momentum signal the signed forward move is mean 0.179 bps (t=0.39, n=8540); basis slope on next move 0.02825 (t=1.66, n=20276)
- drift 15m: after a momentum signal the signed forward move is mean -1.132 bps (t=-1.17, n=3944); basis slope on next move -0.07097 (t=-1.63, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean 2.261 bps (t=0.72, n=1262); basis slope on next move -0.55034 (t=-3.26, n=1829)
- cells read: 78; flagged (|t|>=3): drift/60m/basis_slope: t=-3.26, mean=-0.55034, n=1829
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=170 (failed 0), markets scored=62, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-09T17:49:26.863811+00:00
- estimated daily return on the capital tied up (reward only): median 0.734%, best 1967.213%; markets >= 0.5%/day: 38, >= 2%/day: 16
- skipped: book_unavailable=1, one_sided_or_crossed_book=1
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=500 v=3.5c min=20 capital=$19 reward=$500.00 ret=1967.213% cover=185.185 range=0.17 over 1.67h n=11
  - Will Vesna Spasojević Brkić be the next Prime Minister of Serbia? | pool=308 v=6.5c min=100 capital=$94 reward=$308.00 ret=323.716% cover=7.558 range=0.1675 over 1.0h n=7
  - Will MrBeast Gaming's next video get between 46 and 47 million views o | pool=300 v=4.5c min=100 capital=$96 reward=$300.00 ret=314.136% cover=1200.0 range=0.0 over 0.0h n=1
  - Will Lindsay Clancy be the #1 searched person on Google in the US this | pool=310 v=4.5c min=20 capital=$19 reward=$310.00 ret=235.632% cover=172.222 range=0.535 over 11.25h n=62
  - Will TIME’s 2026 Person of the Year fall under Tech / AI / Space? | pool=339 v=3.5c min=200 capital=$193 reward=$241.88 ret=107.761% cover=14.228 range=0.04 over 0.33h n=3
  - Will Jugoslav Gašić be the next Prime Minister of Serbia? | pool=444 v=6.5c min=200 capital=$187 reward=$16.34 ret=85.517% cover=0.15 range=0.291 over 17.7h n=108
  - Will Flávio Bolsonaro be the #1 searched person on Google this year? | pool=296 v=4.5c min=200 capital=$191 reward=$296.00 ret=83.214% cover=46.25 range=0.574 over 9.75h n=49
  - Next Israeli government formed by December 11, 2026? | pool=300 v=4.5c min=100 capital=$96 reward=$2.50 ret=41.632% cover=0.061 range=0.425 over 28.0h n=170
  - Will Lindsay Clancy be the #1 searched person on Google this year? | pool=379 v=4.5c min=200 capital=$191 reward=$18.08 ret=36.464% cover=4.52 range=0.18 over 11.09h n=68
  - Next Israeli government formed by December 10, 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$1.43 ret=32.129% cover=0.183 range=0.44 over 28.0h n=170
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.
