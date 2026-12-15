# Paper session (paper only, no orders)

- started: 2026-12-14T22:58:42+00:00
- finished: 2026-12-15T04:29:01.457307+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49413356688

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.3288615997320800000000000
- cash: 960.9617394289695800000000000
- open_positions: 3
- closed_positions: 19
- closed_net_pnl: -1.579968700030420000000000008
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1700
- perf_closed_trades: 19
- perf_winning_trades: 5
- perf_losing_trades: 14
- perf_win_rate_pct: 26.32
- perf_profit_factor: 0.5387
- perf_net_expectancy_per_closed_trade: -0.083156
- perf_net_closed_pnl_after_fees_and_funding: -1.579968700030420000000000008
- perf_total_fees_paid: 0.4733918635
- perf_funding_paid: -0.00379616346958
- perf_out_of_sample_validated: False
- event_counts: CLOSED=19, ENTRY_BLOCKED=11293, FUNDING_SETTLED=33, NO_SIGNAL=775, PAPER_POSITION_OPENED=22
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10880, max_open_positions=412, spread_too_wide=1

### event_paper_portfolio
- equity: 99.93921197
- cash: 98.05885652
- open_positions: 1
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: -0.11964455
- total_fees: 0.02135
- win_rate_pct: 50.0
- max_drawdown_pct: 0.11957418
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
- snapshots_inserted_total: 7953
- history_rows: 430295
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
- updated_at: 2026-12-15T04:28:51.081637+00:00
- started_at: 2026-12-14T22:58:44.336774+00:00
- last_cycle_at: 2026-12-15T04:25:48.366676+00:00
- last_success_at: 2026-12-15T04:25:51.074534+00:00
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
- status: healthy
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-15T04:28:28.065013+00:00
- seconds_since_success: 33.4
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
- updated_at: 2026-12-15T04:28:28.062033+00:00
- starting_cash: 100.0
- cash: 98.05885652
- equity_peak: 100.05885652
- max_drawdown_usd: 0.11964455
- max_drawdown_pct: 0.11957417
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
- last_heartbeat_at: 2026-12-15T04:28:46.772125+00:00
- last_success_at: 2026-12-15T04:28:46.769378+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7953
- history_rows: 430295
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
- closed_trades: 447
- net_pnl_total: -23.1699
- gross_pnl_total: -11.8079
- entry_fees_total: 5.5738
- funding_total: 0.2176
- mean_net_per_trade: -0.05183
- stdev_net_per_trade: 0.37964
- t_stat_mean_net: -2.887
- mean_net_ci95_approx: [-0.08703, -0.01664]
- ci95_lower_above_zero: False
- win_rate_pct: 33.33
- avg_win: 0.3733
- avg_loss: -0.2644
- payoff_ratio: 1.412
- max_drawdown_of_closed_sequence: 23.7735
- median_hold_minutes: 43.9
- by_side: LONG: n=225 net=-14.9969 win%=32.4; SHORT: n=222 net=-8.173 win%=34.2
- by_close_reason: stop_loss: n=297 net=-73.7354 win%=0.0; take_profit: n=150 net=50.5655 win%=99.3
- by_symbol: MU-USD: n=147 net=-8.8034 win%=35.4; SKHY-USD: n=125 net=-2.5282 win%=36.8; SKHYNIX-USD: n=96 net=-9.8722 win%=25.0; SPCX-USD: n=79 net=-1.966 win%=34.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-13T16:15:13.961456+00:00
- last_capture_at: 2026-12-15T04:28:46.751403+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=12, closed_trades=11, net_closed_pnl_after_fees_and_funding=1.254434500666840000000000000, profit_factor=2.033614153266511575721385391, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.6980587720385100000000000001 pf=0.0000 dd%=0.0812 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=1.22565741074375 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 3: closed=5 net=0.72683586196160 pf=2.4097 dd%=0.0745 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2411 (failed 0), every 300.0s, 6 events / 160 books in the last round (9.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-15T04:28:45.278701+00:00
- complement_buy: observations=98277 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3533
- complement_sell: observations=98276 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3533
- set_buy: observations=2882 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2372 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=24795 mean_spread=0.00465 mean_fee/share@mid=0.00043 mean_top5_depth_usd=2745.9
- spread[culture_fees]: books=10009 mean_spread=0.01022 mean_fee/share@mid=0.00052 mean_top5_depth_usd=2322.6
- spread[economics_fees]: books=11036 mean_spread=0.0034 mean_fee/share@mid=0.00056 mean_top5_depth_usd=221982.41
- spread[none]: books=3533 mean_spread=0.00884 mean_fee/share@mid=0.0 mean_top5_depth_usd=19126.88
- spread[politics_elections_fees]: books=32513 mean_spread=0.00181 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7641.22
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=13608 mean_spread=0.1197 mean_fee/share@mid=0.00986 mean_top5_depth_usd=109445.67
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=581, market_unusable=1300431, no_liquidity_on_a_leg=187217, set_augmented_event=14588, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=32545
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=830 outcomes={'gap': 293, 'stop': 370, 'take': 155, 'open_at_end': 12} take_rate=0.2952 (zero-edge 0.3333, z=-1.85) gross_mean_bps=-12.563 slippage_bps=4.49 | net bps/trade fee 4bps: mean -25.05 t=-5.01 n=525; fee 5bps: mean -27.05 t=-5.41 n=525
- overall contrarian: trades=847 outcomes={'stop': 381, 'gap': 297, 'take': 157, 'open_at_end': 12} take_rate=0.2918 (zero-edge 0.3333, z=-2.04) gross_mean_bps=-13.446 slippage_bps=4.38 | net bps/trade fee 4bps: mean -25.822 t=-5.27 n=538; fee 5bps: mean -27.822 t=-5.68 n=538
- category commodity: momentum: n=61 take=0.2787 net@4bps=-24.934 (t=-1.77); contrarian: n=70 take=0.2857 net@4bps=-25.865 (t=-1.95)
- category crypto: momentum: n=213 take=0.2488 net@4bps=-34.117 (t=-4.54); contrarian: n=200 take=0.33 net@4bps=-16.461 (t=-1.97)
- category equity: momentum: n=235 take=0.3447 net@4bps=-16.223 (t=-2.07); contrarian: n=246 take=0.2724 net@4bps=-31.436 (t=-4.4)
- category index: momentum: n=16 take=0.25 net@4bps=-34.447 (t=-1.29); contrarian: n=22 take=0.1818 net@4bps=-48.01 (t=-2.38)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15475 trades=25 take=0.1 net=-66.867 (n=10)
  - SILVER-USD [commodity] spread=1.87 slip=0.88 thin=0.0 snaps=15474 trades=53 take=0.3889 net=0.474 (n=36)
  - WTIOIL-USD [commodity] spread=4.32 slip=2.22 thin=0.0 snaps=15475 trades=32 take=0.1333 net=-57.958 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15475 trades=70 take=0.2889 net=-20.772 (n=45)
  - ETH-USD [crypto] spread=0.68 slip=0.34 thin=0.0 snaps=15475 trades=65 take=0.225 net=-39.51 (n=40)
  - HYPE-USD [crypto] spread=3.26 slip=1.53 thin=0.0 snaps=15475 trades=101 take=0.2632 net=-31.632 (n=76)
  - SOL-USD [crypto] spread=2.67 slip=1.23 thin=0.0 snaps=15475 trades=78 take=0.2115 net=-45.147 (n=52)
  - MU-USD [equity] spread=2.5 slip=2.08 thin=0.0 snaps=15254 trades=103 take=0.338 net=-19.2 (n=71)
  - SKHY-USD [equity] spread=6.54 slip=3.16 thin=0.0 snaps=15121 trades=98 take=0.375 net=-8.543 (n=64)
  - SKHYNIX-USD [equity] spread=6.75 slip=3.16 thin=0.0 snaps=14875 trades=96 take=0.3559 net=-17.73 (n=59)
  - SPCX-USD [equity] spread=0.73 slip=1.45 thin=0.0 snaps=15476 trades=64 take=0.2927 net=-20.888 (n=41)
  - NAS100-USD [index] spread=0.78 slip=0.64 thin=0.0 snaps=15475 trades=32 take=0.2857 net=-26.479 (n=14)
  - SP500-USD [index] spread=0.7 slip=0.43 thin=0.0 snaps=15475 trades=13 take=0.0 net=-90.221 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.429 bps (t=1.17, n=6343); basis slope on next move 0.04502 (t=3.09, n=19987)
- drift 15m: after a momentum signal the signed forward move is mean -0.334 bps (t=-0.41, n=3251); basis slope on next move 0.01055 (t=0.24, n=7216)
- drift 60m: after a momentum signal the signed forward move is mean 2.487 bps (t=1.03, n=1114); basis slope on next move -0.40914 (t=-2.41, n=1854)
- cells read: 78; flagged (|t|>=3): drift/5m/basis_slope: t=3.09, mean=0.04502, n=19987
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=952 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-15T04:28:45.294561+00:00
- estimated daily return on the capital tied up (reward only): median 17.049%, best 1570.681%; markets >= 0.5%/day: 122, >= 2%/day: 103
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat's Marvel marathon peak viewers be between 150,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=18.204 range=0.0 over 0.0h n=1
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Sunderland AFC vs. Nottingham Forest FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$5400.00 ret=242.071% cover=9.31 range=0.3595 over 1.0h n=7
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Brighton & Hove Albion FC vs. Everton FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$126.97 ret=132.266% cover=2.116 range=0.285 over 1.33h n=9
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=36 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -3.83 USD + reward +7.14 USD = +3.31 USD (median market 0.563, median return 0.002948)
  - trading alone, markets pooled per day: mean -3.83 USD/day (t=-0.41, worst day -105.24, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 1.95 USD/day = 27% of all reward): trading +0.91 + reward +5.20 = +6.11 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -4.66 USD + reward +7.14 USD = +2.49 USD (median market 0.563, median return 0.002948)
  - trading alone, markets pooled per day: mean -4.66 USD/day (t=-0.49, worst day -105.24, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 1.95 USD/day = 27% of all reward): trading +0.09 + reward +5.20 = +5.28 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.22 trade=3.55614/3.55614 worst=-15.330005 events=5376 days=14.0 inv_end=143.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.62 trade=1.423766/1.423766 worst=-0.72893 events=166 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.50 trade=1.408234/1.408234 worst=-0.28287 events=110 days=14.0 inv_end=297.07
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.611072/1.611072 worst=-0.076114 events=585 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.09 trade=1.32217/1.32217 worst=-7.832792 events=186 days=14.0 inv_end=344.9862
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.08 trade=0.821746/0.821746 worst=-5.070708 events=5156 days=14.0 inv_end=86.0247
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.52 trade=-0.300087/-0.300087 worst=-4.003436 events=98 days=14.0 inv_end=4.81
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.11 trade=0.0/0.0 worst=0.0 events=725 days=14.0 inv_end=0.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.68 trade=-1.200523/-2.023523 worst=-47.204941 events=5409 days=14.0 inv_end=372.8566
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.46 trade=-0.99589/-0.99589 worst=-6.44535 events=105 days=14.0 inv_end=555.97
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 3; verdict: collecting (3/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -65.13 USD/day (t=-0.91), net with reward +16.28 USD/day (t=0.23, worst day -126.31); markets net positive 8/10
- touch: trading pooled -65.70 USD/day (t=-0.92), net with reward +15.71 USD/day (t=0.22, worst day -126.31); markets net positive 8/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-34.033/-34.033 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-34.033/-34.033 events=395
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=-0.2599/-0.2599 events=105
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.2216/-0.2216 events=92
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=-0.0055/-0.0055 events=44
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
