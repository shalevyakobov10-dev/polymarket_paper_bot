# Paper session (paper only, no orders)

- started: 2026-12-12T02:30:19+00:00
- finished: 2026-12-12T08:00:43.718216+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/48919364665

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-02T18:48:08.343132+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261202T184808Z-funding_history_gap.sqlite3
- 2026-12-05T13:05:26.225396+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261205T130526Z-funding_mark_observation_missing.sqlite3
- 2026-12-06T14:01:20.461865+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261206T140120Z-published_funding_settlement_missing.sqlite3
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 990.4081137402409200000000000
- cash: 952.8321939014659200000000000
- open_positions: 3
- closed_positions: 169
- closed_net_pnl: -9.859080144034080000000000006
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.9601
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
- event_counts: CLOSED=169, ENTRY_BLOCKED=78966, FUNDING_SETTLED=229, NO_SIGNAL=5962, PAPER_POSITION_OPENED=172
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=76578, max_open_positions=2369, spread_too_wide=19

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
- snapshots_inserted_total: 7917
- history_rows: 335854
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
- updated_at: 2026-12-12T08:00:37.137337+00:00
- started_at: 2026-12-12T02:30:21.024916+00:00
- last_cycle_at: 2026-12-12T07:56:35.661513+00:00
- last_success_at: 2026-12-12T07:56:37.127366+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 8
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
- last_success_at: 2026-12-12T08:00:31.412554+00:00
- seconds_since_success: 12.3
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
- updated_at: 2026-12-12T08:00:31.407112+00:00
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
- last_heartbeat_at: 2026-12-12T08:00:25.831319+00:00
- last_success_at: 2026-12-12T08:00:25.828723+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7917
- history_rows: 335854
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
- first_capture_at: 2026-12-10T19:51:10.469847+00:00
- last_capture_at: 2026-12-12T08:00:25.144406+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=4, net_closed_pnl_after_fees_and_funding=-0.8898809270687499999999999986, profit_factor=0E+28, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=1 net=-0.21129740080625 pf=0.0000 dd%=0.0555 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.6785835262624999999999999986 pf=0.0000 dd%=0.0434 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 3: closed=0 net=0 pf=None dd%=0.0133 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 1607 (failed 0), every 300.0s, 4 events / 160 books in the last round (6.3s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-12T08:00:22.569134+00:00
- complement_buy: observations=67500 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1564
- complement_sell: observations=67500 gross>0=0 net>0=0 best_touch_gross=-0.00100 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=1564
- set_buy: observations=2153 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=1643 gross>0=21 net>0=2 best_touch_gross=0.00600 best_touch_net=0.00139 max_edge_usd=10.75168 max_streak_min=5.0 fee_free_obs=0
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_sell net=0.00139 gross=0.00600 sets=1276.56 edge_usd=1.777661 :: Fed Decision in January?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=14812 mean_spread=0.00536 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2889.23
- spread[culture_fees]: books=9569 mean_spread=0.01012 mean_fee/share@mid=0.00045 mean_top5_depth_usd=1700.79
- spread[economics_fees]: books=7586 mean_spread=0.00284 mean_fee/share@mid=0.00047 mean_top5_depth_usd=141117.29
- spread[none]: books=1564 mean_spread=0.00559 mean_fee/share@mid=0.0 mean_top5_depth_usd=28393.96
- spread[politics_elections_fees]: books=23855 mean_spread=0.00191 mean_fee/share@mid=0.00149 mean_top5_depth_usd=7815.33
- spread[politics_fees]: books=1185 mean_spread=0.00368 mean_fee/share@mid=0.00036 mean_top5_depth_usd=1228.85
- spread[sports_fees_v3]: books=7629 mean_spread=0.09954 mean_fee/share@mid=0.00997 mean_top5_depth_usd=142767.57
- spread[tech_fees]: books=758 mean_spread=0.00999 mean_fee/share@mid=0.0091 mean_top5_depth_usd=9948.11
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=327, market_unusable=887633, no_liquidity_on_a_leg=121158, set_augmented_event=8670, set_book_missing_or_unusable=6, set_incomplete_event=978, token_budget=20762
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=1031 outcomes={'gap': 335, 'stop': 481, 'take': 208, 'open_at_end': 7} take_rate=0.3019 (zero-edge 0.3333, z=-1.75) gross_mean_bps=-11.016 slippage_bps=5.35 | net bps/trade fee 4bps: mean -24.368 t=-5.52 n=689; fee 5bps: mean -26.368 t=-5.97 n=689
- overall contrarian: trades=1043 outcomes={'gap': 338, 'stop': 499, 'take': 199, 'open_at_end': 7} take_rate=0.2851 (zero-edge 0.3333, z=-2.7) gross_mean_bps=-14.761 slippage_bps=4.38 | net bps/trade fee 4bps: mean -27.146 t=-6.31 n=698; fee 5bps: mean -29.146 t=-6.77 n=698
- category commodity: momentum: n=71 take=0.2535 net@4bps=-33.593 (t=-2.59); contrarian: n=75 take=0.2933 net@4bps=-24.256 (t=-1.87)
- category crypto: momentum: n=315 take=0.273 net@4bps=-30.576 (t=-4.81); contrarian: n=302 take=0.3377 net@4bps=-13.518 (t=-1.97)
- category equity: momentum: n=287 take=0.3484 net@4bps=-14.718 (t=-2.06); contrarian: n=301 take=0.2392 net@4bps=-39.727 (t=-6.35)
- category index: momentum: n=16 take=0.25 net@4bps=-34.332 (t=-1.28); contrarian: n=20 take=0.15 net@4bps=-54.416 (t=-2.74)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15523 trades=32 take=0.0833 net=-69.79 (n=12)
  - SILVER-USD [commodity] spread=2.07 slip=0.91 thin=0.0 snaps=15523 trades=62 take=0.35 net=-13.797 (n=40)
  - WTIOIL-USD [commodity] spread=4.54 slip=2.35 thin=0.0 snaps=15523 trades=38 take=0.1579 net=-52.407 (n=19)
  - BTC-USD [crypto] spread=0.21 slip=0.17 thin=0.0 snaps=15523 trades=107 take=0.2683 net=-27.272 (n=82)
  - ETH-USD [crypto] spread=0.69 slip=0.42 thin=0.0 snaps=15522 trades=84 take=0.2414 net=-37.742 (n=58)
  - HYPE-USD [crypto] spread=3.45 slip=1.67 thin=0.0 snaps=15521 trades=122 take=0.3196 net=-19.281 (n=97)
  - SOL-USD [crypto] spread=3.64 slip=1.68 thin=0.0 snaps=15522 trades=104 take=0.2436 net=-42.766 (n=78)
  - MU-USD [equity] spread=2.2 slip=1.53 thin=0.0 snaps=15076 trades=114 take=0.3625 net=-11.232 (n=80)
  - SKHY-USD [equity] spread=6.21 slip=3.09 thin=0.0 snaps=15032 trades=120 take=0.3375 net=-16.975 (n=80)
  - SKHYNIX-USD [equity] spread=6.7 slip=3.27 thin=0.0 snaps=14666 trades=115 take=0.3429 net=-21.366 (n=70)
  - SPCX-USD [equity] spread=0.76 slip=0.76 thin=0.0 snaps=15523 trades=81 take=0.3509 net=-8.279 (n=57)
  - NAS100-USD [index] spread=0.39 slip=0.42 thin=0.0 snaps=15523 trades=38 take=0.2667 net=-30.406 (n=15)
  - SP500-USD [index] spread=0.14 slip=0.28 thin=0.0 snaps=15523 trades=14 take=0.0 net=-93.226 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean 0.26 bps (t=0.76, n=8157); basis slope on next move 0.00998 (t=0.66, n=20087)
- drift 15m: after a momentum signal the signed forward move is mean -0.613 bps (t=-0.79, n=4027); basis slope on next move -0.08061 (t=-1.87, n=7219)
- drift 60m: after a momentum signal the signed forward move is mean -2.122 bps (t=-0.86, n=1320); basis slope on next move -0.06585 (t=-0.44, n=1838)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=544 (failed 0), markets scored=103, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-12T08:00:22.549965+00:00
- estimated daily return on the capital tied up (reward only): median 1.375%, best 1887.244%; markets >= 0.5%/day: 74, >= 2%/day: 47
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
- window=14 days, markets=12 (>= 50 trades: 11), quote at 0.5 x max spread
- trade fetch: requests=26 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/11 markets; per day: trading +4.66 USD + reward +3.61 USD = +8.27 USD (median market 0.3703, median return 0.002783)
  - trading alone, markets pooled per day: mean +4.66 USD/day (t=1.06, worst day -29.74, 15 days) on 1580 USD tied up
  - without the biggest reward estimate (Will Spider-Man: Brand New Day be the top grossing movie of : 0.93 USD/day = 26% of all reward): trading +7.44 + reward +2.69 = +10.13 USD/day over 10 markets
- touch: net positive in 8/11 markets; per day: trading +3.83 USD + reward +3.61 USD = +7.44 USD (median market 0.1644, median return 0.001939)
  - trading alone, markets pooled per day: mean +3.83 USD/day (t=0.82, worst day -29.74, 15 days) on 1580 USD tied up
  - without the biggest reward estimate (Will Spider-Man: Brand New Day be the top grossing movie of : 0.93 USD/day = 26% of all reward): trading +6.62 + reward +2.69 = +9.31 USD/day over 10 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=0.51 trade=2.757311/2.757311 worst=-14.320837 events=4350 days=14.0 inv_end=400.0
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.21 trade=2.397076/2.397076 worst=-16.013235 events=4113 days=14.0 inv_end=338.6804
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.551667/1.551667 worst=-0.048541 events=577 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.47 trade=0.606135/0.606135 worst=0.0 events=65 days=14.0 inv_end=202.0769
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.39 trade=0.591194/-0.231806 worst=-47.204941 events=4383 days=14.0 inv_end=572.8566
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.79 trade=-0.419607/-0.419607 worst=-4.619718 events=67 days=14.0 inv_end=355.97
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.16 trade=0.0/0.0 worst=0.0 events=771 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by June 30, 202 | n=20 reward=0.01 trade=0.046533/0.046533 worst=0.0 events=65 days=14.0 inv_end=0.0
  - Gadi Eisenkot announced resignation or removal by December 31, | n=20 reward=0.01 trade=-0.039094/-0.039094 worst=-1.458824 events=169 days=14.0 inv_end=20.0
  - Gadi Eisenkot announced resignation or removal by September 30 | n=20 reward=0.01 trade=-0.046361/-0.046361 worst=-0.74703 events=91 days=14.0 inv_end=40.0
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 0; verdict: collecting (0/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
