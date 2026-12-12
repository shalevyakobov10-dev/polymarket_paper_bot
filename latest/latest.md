# Paper session (paper only, no orders)

- started: 2026-12-12T08:13:27+00:00
- finished: 2026-12-12T13:43:52.140004+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48950684219

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.7366177236721700000000000
- cash: 952.8321939014659200000000000
- open_positions: 3
- closed_positions: 169
- closed_net_pnl: -9.859080144034080000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9272
- perf_closed_trades: 169
- perf_winning_trades: 52
- perf_losing_trades: 117
- perf_win_rate_pct: 30.77
- perf_profit_factor: 0.6638
- perf_net_expectancy_per_closed_trade: -0.058338
- perf_net_closed_pnl_after_fees_and_funding: -9.859080144034080000000000006
- perf_total_fees_paid: 4.2164812720
- perf_funding_paid: 0.04182487203408
- perf_out_of_sample_validated: False
- event_counts: CLOSED=169, ENTRY_BLOCKED=84546, FUNDING_SETTLED=244, NO_SIGNAL=6582, PAPER_POSITION_OPENED=172
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=82158, max_open_positions=2369, spread_too_wide=19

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
- markets_loaded_last_cycle: 8
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8060
- history_rows: 343914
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
- updated_at: 2026-12-12T13:43:28.676434+00:00
- started_at: 2026-12-12T08:13:28.737673+00:00
- last_cycle_at: 2026-12-12T13:40:26.681316+00:00
- last_success_at: 2026-12-12T13:40:28.669171+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
- market_universe_discovered_last_cycle: 296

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
- last_success_at: 2026-12-12T13:43:26.989495+00:00
- seconds_since_success: 25.1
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
- updated_at: 2026-12-12T13:43:26.984216+00:00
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
- last_heartbeat_at: 2026-12-12T13:43:52.051747+00:00
- last_success_at: 2026-12-12T13:43:52.048863+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8060
- history_rows: 343914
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
- closed_trades: 398
- net_pnl_total: -22.4229
- gross_pnl_total: -12.3003
- entry_fees_total: 4.9628
- funding_total: 0.1999
- mean_net_per_trade: -0.05634
- stdev_net_per_trade: 0.38893
- t_stat_mean_net: -2.89
- mean_net_ci95_approx: [-0.09455, -0.01813]
- ci95_lower_above_zero: False
- win_rate_pct: 32.91
- avg_win: 0.3744
- avg_loss: -0.2677
- payoff_ratio: 1.399
- max_drawdown_of_closed_sequence: 23.0938
- median_hold_minutes: 44.0
- by_side: LONG: n=199 net=-14.2389 win%=32.2; SHORT: n=199 net=-8.1841 win%=33.7
- by_close_reason: stop_loss: n=266 net=-66.4204 win%=0.0; take_profit: n=132 net=43.9975 win%=99.2
- by_symbol: MU-USD: n=131 net=-9.4388 win%=34.4; SKHY-USD: n=111 net=-3.3665 win%=35.1; SKHYNIX-USD: n=86 net=-8.5057 win%=25.6; SPCX-USD: n=70 net=-1.1119 win%=35.7
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-11T01:47:20.808524+00:00
- last_capture_at: 2026-12-12T13:43:51.928490+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=3, net_closed_pnl_after_fees_and_funding=-0.7129166305125000000000000005, profit_factor=0E+28, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.7129166305125000000000000005 pf=0.0000 dd%=0.0984 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=0 net=0 pf=None dd%=0.0213 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=0 net=0 pf=None dd%=0.0123 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1674 (failed 0), every 300.0s, 8 events / 160 books in the last round (8.7s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-12T13:43:30.571482+00:00
- complement_buy: observations=71159 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1656
- complement_sell: observations=71159 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1656
- set_buy: observations=2216 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1706 gross>0=21 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=16114 mean_spread=0.00526 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2903.11
- spread[culture_fees]: books=9605 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1695.92
- spread[economics_fees]: books=7841 mean_spread=0.0029 mean_fee/share@mid=0.00048 mean_top5_depth_usd=147381.62
- spread[none]: books=1656 mean_spread=0.00623 mean_fee/share@mid=0.0 mean_top5_depth_usd=27075.56
- spread[politics_elections_fees]: books=25005 mean_spread=0.00188 mean_fee/share@mid=0.00147 mean_top5_depth_usd=7560.42
- spread[politics_fees]: books=1193 mean_spread=0.00375 mean_fee/share@mid=0.00037 mean_top5_depth_usd=1231.56
- spread[sports_fees_v3]: books=8445 mean_spread=0.1016 mean_fee/share@mid=0.01002 mean_top5_depth_usd=135903.81
- spread[tech_fees]: books=758 mean_spread=0.00999 mean_fee/share@mid=0.0091 mean_top5_depth_usd=9948.11
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=328, market_unusable=914661, no_liquidity_on_a_leg=124498, set_augmented_event=9108, set_book_missing_or_unusable=6, set_incomplete_event=978, token_budget=21640
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1008 outcomes={'gap': 333, 'stop': 466, 'take': 202, 'open_at_end': 7} take_rate=0.3024 (zero-edge 0.3333, z=-1.7) gross_mean_bps=-10.706 slippage_bps=5.36 | net bps/trade fee 4bps: mean -24.061 t=-5.38 n=668; fee 5bps: mean -26.061 t=-5.82 n=668
- overall contrarian: trades=1014 outcomes={'gap': 336, 'stop': 483, 'take': 188, 'open_at_end': 7} take_rate=0.2802 (zero-edge 0.3333, z=-2.92) gross_mean_bps=-16.107 slippage_bps=4.35 | net bps/trade fee 4bps: mean -28.459 t=-6.53 n=671; fee 5bps: mean -30.459 t=-6.99 n=671
- category commodity: momentum: n=71 take=0.2535 net@4bps=-33.593 (t=-2.59); contrarian: n=75 take=0.2933 net@4bps=-24.256 (t=-1.87)
- category crypto: momentum: n=295 take=0.2746 net@4bps=-29.754 (t=-4.55); contrarian: n=278 take=0.3273 net@4bps=-16.319 (t=-2.31)
- category equity: momentum: n=286 take=0.3462 net@4bps=-15.248 (t=-2.13); contrarian: n=298 take=0.2416 net@4bps=-39.099 (t=-6.2)
- category index: momentum: n=16 take=0.25 net@4bps=-34.332 (t=-1.28); contrarian: n=20 take=0.15 net@4bps=-54.416 (t=-2.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15482 trades=32 take=0.0833 net=-69.79 (n=12)
  - SILVER-USD [commodity] spread=2.05 slip=0.91 thin=0.0 snaps=15483 trades=62 take=0.35 net=-13.797 (n=40)
  - WTIOIL-USD [commodity] spread=4.49 slip=2.33 thin=0.0 snaps=15482 trades=38 take=0.1579 net=-52.407 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.16 thin=0.0 snaps=15483 trades=99 take=0.2568 net=-30.794 (n=74)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15482 trades=80 take=0.2778 net=-27.381 (n=54)
  - HYPE-USD [crypto] spread=3.41 slip=1.67 thin=0.0 snaps=15481 trades=118 take=0.3011 net=-22.51 (n=93)
  - SOL-USD [crypto] spread=3.52 slip=1.62 thin=0.0 snaps=15482 trades=100 take=0.2568 net=-39.549 (n=74)
  - MU-USD [equity] spread=2.21 slip=1.61 thin=0.0 snaps=15084 trades=113 take=0.3625 net=-11.232 (n=80)
  - SKHY-USD [equity] spread=6.21 slip=3.1 thin=0.0 snaps=15192 trades=119 take=0.3375 net=-16.975 (n=80)
  - SKHYNIX-USD [equity] spread=6.69 slip=3.3 thin=0.0 snaps=14901 trades=113 take=0.3333 net=-23.66 (n=69)
  - SPCX-USD [equity] spread=0.76 slip=0.77 thin=0.0 snaps=15483 trades=82 take=0.3509 net=-8.279 (n=57)
  - NAS100-USD [index] spread=0.39 slip=0.38 thin=0.0 snaps=15483 trades=38 take=0.2667 net=-30.406 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15482 trades=14 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.236 bps (t=0.69, n=7983); basis slope on next move 0.00234 (t=0.15, n=20075)
- drift 15m: after a momentum signal the signed forward move is mean -0.75 bps (t=-0.97, n=3964); basis slope on next move -0.08361 (t=-1.92, n=7225)
- drift 60m: after a momentum signal the signed forward move is mean -0.832 bps (t=-0.35, n=1312); basis slope on next move -0.46565 (t=-2.76, n=1840)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=578 (failed 0), markets scored=106, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-12T13:43:30.622175+00:00
- estimated daily return on the capital tied up (reward only): median 1.398%, best 1887.244%; markets >= 0.5%/day: 77, >= 2%/day: 50
- skipped: book_unavailable=1, one_sided_or_crossed_book=13
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will NVIDIA (NVDA) file its Q3 FY27 10-Q by December 9, 2026? | pool=800 v=3c min=50 capital=$48 reward=$800.00 ret=1887.244% cover=100.0 range=0.425 over 5.47h n=34
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$13.33 ret=1558.029% cover=266.509 range=0.425 over 2.67h n=17
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 8:29 P | pool=500 v=6.5c min=20 capital=$19 reward=$2.85 ret=1269.361% cover=56.993 range=0.497 over 11.32h n=69
  - Will Kai Cenat finish his Marvel movie marathon by December 11, 9:59 P | pool=500 v=6.5c min=20 capital=$19 reward=$5.85 ret=1170.525% cover=117.042 range=0.665 over 21.31h n=129
  - Will Kai Cenat finish his Marvel movie marathon by December 12, 11:59  | pool=400 v=6.5c min=20 capital=$19 reward=$0.68 ret=1095.079% cover=13.626 range=0.55 over 16.42h n=100
  - Will Elon Musk be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1051.678% cover=1666.667 range=0.206 over 6.0h n=3
  - Will Rama Duwaji be TIME Person of the Year 2026? | pool=500 v=4.5c min=200 capital=$191 reward=$179.57 ret=1045.547% cover=359.13 range=0.43 over 0.67h n=5
  - Will Greg Abel be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$27.89 ret=968.490% cover=6.786 range=0.1705 over 15.77h n=8
  - Will Satya Nadella be TIME's CEO of the Year for 2026? | pool=300 v=4.5c min=20 capital=$19 reward=$3.38 ret=794.191% cover=56.349 range=0.2945 over 0.5h n=2
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$0.33 ret=542.798% cover=0.304 range=0.33 over 24.99h n=43
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=22 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -2.05 USD + reward +23.40 USD = +21.35 USD (median market 0.1988, median return 0.00222)
  - trading alone, markets pooled per day: mean -2.05 USD/day (t=-0.22, worst day -73.68, 15 days) on 1580 USD tied up
  - without the biggest reward estimate (Will Labor win the third-most seats in the next Victorian st: 8.61 USD/day = 37% of all reward): trading +8.91 + reward +14.79 = +23.71 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -2.88 USD + reward +23.40 USD = +20.53 USD (median market 0.1245, median return 0.001246)
  - trading alone, markets pooled per day: mean -2.88 USD/day (t=-0.3, worst day -73.68, 15 days) on 1580 USD tied up
  - without the biggest reward estimate (Will Labor win the third-most seats in the next Victorian st: 8.61 USD/day = 37% of all reward): trading +8.09 + reward +14.79 = +22.88 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will One Nation win the third-most seats in the next Victorian | n=100 reward=7.50 trade=3.630533/3.630533 worst=-27.128781 events=800 days=14.0 inv_end=81.5856
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=5.62 trade=1.470055/1.470055 worst=0.0 events=118 days=14.0 inv_end=83.97
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.25 trade=2.603515/2.603515 worst=-16.013235 events=4195 days=14.0 inv_end=338.6804
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.571751/1.571751 worst=0.0 events=590 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.38 trade=0.603543/-0.219457 worst=-47.204941 events=4419 days=14.0 inv_end=572.8566
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.31 trade=0.0/0.0 worst=0.0 events=767 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=200 reward=0.08 trade=0.0/0.0 worst=0.0 events=2965 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=65 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.01 trade=-0.034396/-0.034396 worst=-1.458824 events=172 days=14.0 inv_end=20.0
  - Gadi Eisenkot announced resignation or removal by September 30 | n=20 reward=0.01 trade=-0.045402/-0.045402 worst=-0.74703 events=94 days=14.0 inv_end=40.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
