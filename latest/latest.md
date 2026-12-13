# Paper session (paper only, no orders)

- started: 2026-12-13T06:58:43+00:00
- finished: 2026-12-13T12:29:04.276333+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49079073630

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.5177223286414200000000000
- cash: 953.3821909018971700000000000
- open_positions: 3
- closed_positions: 174
- closed_net_pnl: -9.216543696602830000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9491
- perf_closed_trades: 174
- perf_winning_trades: 55
- perf_losing_trades: 119
- perf_win_rate_pct: 31.61
- perf_profit_factor: 0.6904
- perf_net_expectancy_per_closed_trade: -0.052969
- perf_net_closed_pnl_after_fees_and_funding: -9.216543696602830000000000006
- perf_total_fees_paid: 4.3410929650
- perf_funding_paid: 0.05526673160283
- perf_out_of_sample_validated: False
- event_counts: CLOSED=174, ENTRY_BLOCKED=106344, FUNDING_SETTLED=312, NO_SIGNAL=8983, PAPER_POSITION_OPENED=177
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=103942, max_open_positions=2383, spread_too_wide=19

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
- snapshots_inserted_total: 7734
- history_rows: 375216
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
- updated_at: 2026-12-13T12:28:40.641633+00:00
- started_at: 2026-12-13T06:58:44.908574+00:00
- last_cycle_at: 2026-12-13T12:25:09.440615+00:00
- last_success_at: 2026-12-13T12:25:10.632787+00:00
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
- last_success_at: 2026-12-13T12:28:04.004080+00:00
- seconds_since_success: 60.3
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
- updated_at: 2026-12-13T12:28:04.000152+00:00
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
- last_heartbeat_at: 2026-12-13T12:29:03.555498+00:00
- last_success_at: 2026-12-13T12:29:03.552112+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7734
- history_rows: 375216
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
- closed_trades: 403
- net_pnl_total: -21.7804
- gross_pnl_total: -11.5197
- entry_fees_total: 5.0249
- funding_total: 0.2134
- mean_net_per_trade: -0.05405
- stdev_net_per_trade: 0.38838
- t_stat_mean_net: -2.794
- mean_net_ci95_approx: [-0.09196, -0.01613]
- ci95_lower_above_zero: False
- win_rate_pct: 33.25
- avg_win: 0.3742
- avg_loss: -0.2674
- payoff_ratio: 1.4
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.5
- by_side: LONG: n=204 net=-13.5963 win%=32.8; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=268 net=-66.866 win%=0.0; take_profit: n=135 net=45.0856 win%=99.3
- by_symbol: MU-USD: n=133 net=-9.2682 win%=34.6; SKHY-USD: n=112 net=-3.0312 win%=35.7; SKHYNIX-USD: n=86 net=-8.5057 win%=25.6; SPCX-USD: n=72 net=-0.9753 win%=36.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-12T00:25:44.592037+00:00
- last_capture_at: 2026-12-13T12:29:03.422592+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=5, closed_trades=2, net_closed_pnl_after_fees_and_funding=-0.44584726830000, profit_factor=0E+14, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0131 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=0 net=0 pf=None dd%=0.0133 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=2 net=-0.44584726830000 pf=0.0000 dd%=0.0724 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1942 (failed 0), every 300.0s, 11 events / 160 books in the last round (7.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-13T12:28:46.370978+00:00
- complement_buy: observations=82612 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2026
- complement_sell: observations=82612 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=2026
- set_buy: observations=2428 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1918 gross>0=21 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=18604 mean_spread=0.00498 mean_fee/share@mid=0.00045 mean_top5_depth_usd=2850.33
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=8781 mean_spread=0.00309 mean_fee/share@mid=0.00051 mean_top5_depth_usd=176271.17
- spread[none]: books=2026 mean_spread=0.00929 mean_fee/share@mid=0.0 mean_top5_depth_usd=22557.77
- spread[politics_elections_fees]: books=30069 mean_spread=0.00178 mean_fee/share@mid=0.00141 mean_top5_depth_usd=6772.23
- spread[politics_fees]: books=1295 mean_spread=0.00409 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1255.96
- spread[sports_fees_v3]: books=10903 mean_spread=0.11269 mean_fee/share@mid=0.01016 mean_top5_depth_usd=127120.67
- spread[tech_fees]: books=787 mean_spread=0.00983 mean_fee/share@mid=0.00894 mean_top5_depth_usd=10025.72
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=348, market_unusable=1025006, no_liquidity_on_a_leg=144170, set_augmented_event=10822, set_book_missing_or_unusable=6, set_incomplete_event=992, token_budget=25083
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=900 outcomes={'gap': 318, 'stop': 407, 'take': 170, 'open_at_end': 5} take_rate=0.2946 (zero-edge 0.3333, z=-1.97) gross_mean_bps=-12.771 slippage_bps=4.93 | net bps/trade fee 4bps: mean -25.703 t=-5.38 n=577; fee 5bps: mean -27.703 t=-5.8 n=577
- overall contrarian: trades=902 outcomes={'gap': 320, 'stop': 408, 'take': 169, 'open_at_end': 5} take_rate=0.2929 (zero-edge 0.3333, z=-2.06) gross_mean_bps=-12.412 slippage_bps=3.96 | net bps/trade fee 4bps: mean -24.367 t=-5.11 n=577; fee 5bps: mean -26.367 t=-5.52 n=577
- category commodity: momentum: n=61 take=0.2787 net@4bps=-28.428 (t=-1.94); contrarian: n=69 take=0.2899 net@4bps=-25.96 (t=-1.92)
- category crypto: momentum: n=257 take=0.2724 net@4bps=-29.413 (t=-4.25); contrarian: n=239 take=0.3347 net@4bps=-13.786 (t=-1.81)
- category equity: momentum: n=244 take=0.3238 net@4bps=-20.814 (t=-2.72); contrarian: n=249 take=0.2651 net@4bps=-31.647 (t=-4.4)
- category index: momentum: n=15 take=0.2667 net@4bps=-30.568 (t=-1.08); contrarian: n=20 take=0.15 net@4bps=-54.684 (t=-2.75)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15482 trades=27 take=0.1111 net=-65.049 (n=9)
  - SILVER-USD [commodity] spread=2.02 slip=0.91 thin=0.0 snaps=15481 trades=55 take=0.3611 net=-11.734 (n=36)
  - WTIOIL-USD [commodity] spread=4.32 slip=2.3 thin=0.0 snaps=15482 trades=33 take=0.1875 net=-45.387 (n=16)
  - BTC-USD [crypto] spread=0.21 slip=0.12 thin=0.0 snaps=15481 trades=84 take=0.2881 net=-24.024 (n=59)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15481 trades=76 take=0.2 net=-45.217 (n=50)
  - HYPE-USD [crypto] spread=3.25 slip=1.52 thin=0.0 snaps=15480 trades=108 take=0.3373 net=-13.225 (n=83)
  - SOL-USD [crypto] spread=3.12 slip=1.48 thin=0.0 snaps=15481 trades=91 take=0.2308 net=-42.82 (n=65)
  - MU-USD [equity] spread=2.37 slip=2.08 thin=0.0 snaps=15112 trades=104 take=0.3239 net=-21.224 (n=71)
  - SKHY-USD [equity] spread=6.32 slip=3.11 thin=0.0 snaps=15127 trades=106 take=0.3235 net=-19.974 (n=68)
  - SKHYNIX-USD [equity] spread=6.74 slip=3.22 thin=0.0 snaps=14947 trades=96 take=0.3214 net=-27.963 (n=56)
  - SPCX-USD [equity] spread=0.76 slip=1.42 thin=0.0 snaps=15482 trades=73 take=0.3265 net=-13.214 (n=49)
  - NAS100-USD [index] spread=0.75 slip=0.53 thin=0.0 snaps=15482 trades=34 take=0.2857 net=-26.093 (n=14)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15482 trades=13 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.275 bps (t=0.77, n=6943); basis slope on next move 0.02029 (t=1.29, n=20025)
- drift 15m: after a momentum signal the signed forward move is mean -1.543 bps (t=-1.9, n=3514); basis slope on next move -0.03293 (t=-0.75, n=7225)
- drift 60m: after a momentum signal the signed forward move is mean 0.32 bps (t=0.14, n=1194); basis slope on next move 0.09025 (t=0.57, n=1843)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=714 (failed 0), markets scored=140, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-13T12:28:46.376320+00:00
- estimated daily return on the capital tied up (reward only): median 7.827%, best 1887.244%; markets >= 0.5%/day: 110, >= 2%/day: 84
- skipped: book_unavailable=1, one_sided_or_crossed_book=16
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat's Marvel marathon peak viewers be between 150,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=18.204 range=0.0 over 0.0h n=1
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 8:29 P | pool=500 v=6.5c min=20 capital=$19 reward=$2.85 ret=1269.361% cover=56.993 range=0.497 over 11.32h n=69
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$5.85 ret=1170.525% cover=117.042 range=0.665 over 21.31h n=129
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=25 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/12 markets; per day: trading +4.52 USD + reward +3.04 USD = +7.55 USD (median market 0.1477, median return 0.001288)
  - trading alone, markets pooled per day: mean +4.52 USD/day (t=0.89, worst day -31.31, 15 days) on 1958 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $140B?: 1.29 USD/day = 43% of all reward): trading +3.04 + reward +1.74 = +4.78 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading +3.69 USD + reward +3.04 USD = +6.73 USD (median market 0.0889, median return 0.000669)
  - trading alone, markets pooled per day: mean +3.69 USD/day (t=0.71, worst day -31.31, 15 days) on 1958 USD tied up
  - without the biggest reward estimate (Will Anthropic (ANT) 2027 revenue be above $140B?: 1.29 USD/day = 43% of all reward): trading +2.21 + reward +1.74 = +3.96 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=1.29 trade=1.478915/1.478915 worst=0.0 events=130 days=14.0 inv_end=83.97
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.18 trade=2.391875/2.391875 worst=-16.013235 events=4321 days=14.0 inv_end=338.6804
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.14 trade=1.617414/1.617414 worst=0.0 events=580 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.15 trade=0.559403/-0.263597 worst=-47.204941 events=4573 days=14.0 inv_end=572.8566
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.13 trade=0.339927/0.339927 worst=-17.561721 events=3035 days=14.0 inv_end=600.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.17 trade=0.0/0.0 worst=0.0 events=761 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.13 trade=0.0/0.0 worst=0.0 events=2978 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=72 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by September 30 | n=20 reward=0.01 trade=0.000836/0.000836 worst=-0.74703 events=133 days=14.0 inv_end=40.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.01 trade=-0.022729/-0.022729 worst=-1.458824 events=191 days=14.0 inv_end=20.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 1; verdict: collecting (1/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -207.79 USD/day (t=None), net with reward -126.37 USD/day (t=None, worst day -126.37); markets net positive 7/10
- touch: trading pooled -207.67 USD/day (t=None), net with reward -126.26 USD/day (t=None, worst day -126.26); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=9/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-102.0991/-102.0991 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-102.0991/-102.0991 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.2588/-5.2588 events=60
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=0.0/0.0 events=21
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=0.0/0.1142 events=10
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
