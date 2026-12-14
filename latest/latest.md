# Paper session (paper only, no orders)

- started: 2026-12-14T11:28:15+00:00
- finished: 2026-12-14T16:58:30.900681+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49275143314

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-08T23:01:21.769620+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261208T230121Z-published_funding_settlement_missing.sqlite3
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 1001.972336511425000000000000
- cash: 964.2202822510375000000000000
- open_positions: 3
- closed_positions: 11
- closed_net_pnl: 1.626060661037500000000000008
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0313
- perf_closed_trades: 11
- perf_winning_trades: 7
- perf_losing_trades: 4
- perf_win_rate_pct: 63.64
- perf_profit_factor: 2.7508
- perf_net_expectancy_per_closed_trade: 0.147824
- perf_net_closed_pnl_after_fees_and_funding: 1.626060661037500000000000008
- perf_total_fees_paid: 0.2746750780
- perf_funding_paid: 0.00000226096250
- perf_out_of_sample_validated: False
- event_counts: CLOSED=11, ENTRY_BLOCKED=3150, FUNDING_SETTLED=6, NO_SIGNAL=186, PAPER_POSITION_OPENED=14
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=3014, max_open_positions=135, spread_too_wide=1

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
- cycles: 36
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
- snapshots_inserted_total: 4292
- history_rows: 414592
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
- updated_at: 2026-12-14T16:58:28.491230+00:00
- started_at: 2026-12-14T14:00:31.905267+00:00
- last_cycle_at: 2026-12-14T16:56:26.537983+00:00
- last_success_at: 2026-12-14T16:56:28.486583+00:00
- cycles: 36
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
- last_success_at: 2026-12-14T16:57:57.187622+00:00
- seconds_since_success: 33.7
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
- updated_at: 2026-12-14T16:57:57.183849+00:00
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
- last_heartbeat_at: 2026-12-14T16:58:26.784841+00:00
- last_success_at: 2026-12-14T16:58:26.782268+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 4292
- history_rows: 414592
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
- closed_trades: 428
- net_pnl_total: -21.5899
- gross_pnl_total: -10.6975
- entry_fees_total: 5.3366
- funding_total: 0.2214
- mean_net_per_trade: -0.05044
- stdev_net_per_trade: 0.38364
- t_stat_mean_net: -2.72
- mean_net_ci95_approx: [-0.08679, -0.0141]
- ci95_lower_above_zero: False
- win_rate_pct: 33.64
- avg_win: 0.3734
- avg_loss: -0.2654
- payoff_ratio: 1.407
- max_drawdown_of_closed_sequence: 23.7735
- median_hold_minutes: 44.4
- by_side: LONG: n=219 net=-13.4572 win%=33.3; SHORT: n=209 net=-8.1326 win%=34.0
- by_close_reason: stop_loss: n=283 net=-70.3103 win%=0.0; take_profit: n=145 net=48.7205 win%=99.3
- by_symbol: MU-USD: n=141 net=-8.0466 win%=36.2; SKHY-USD: n=118 net=-2.6795 win%=36.4; SKHYNIX-USD: n=90 net=-8.8978 win%=25.6; SPCX-USD: n=79 net=-1.966 win%=34.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-13T04:49:13.253195+00:00
- last_capture_at: 2026-12-14T16:58:26.762614+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=9, closed_trades=7, net_closed_pnl_after_fees_and_funding=-1.039189576137150000000000010, profit_factor=0.2611224733400770640309559194, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=0 net=0 pf=None dd%=0.0075 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=4 net=-0.9525997541452000000000000098 pf=0.0000 dd%=0.0953 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=3 net=-0.08658982199195 pf=0.8092 dd%=0.0325 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2277 (failed 0), every 300.0s, 5 events / 160 books in the last round (9.1s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-14T16:58:19.867272+00:00
- complement_buy: observations=92534 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3089
- complement_sell: observations=92533 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3089
- set_buy: observations=2748 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2238 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=21233 mean_spread=0.0048 mean_fee/share@mid=0.00043 mean_top5_depth_usd=2809.51
- spread[culture_fees]: books=9791 mean_spread=0.01016 mean_fee/share@mid=0.00049 mean_top5_depth_usd=1994.9
- spread[economics_fees]: books=10366 mean_spread=0.00332 mean_fee/share@mid=0.00055 mean_top5_depth_usd=219151.22
- spread[none]: books=3089 mean_spread=0.00938 mean_fee/share@mid=0.0 mean_top5_depth_usd=19217.06
- spread[politics_elections_fees]: books=32474 mean_spread=0.00181 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7647.76
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=12798 mean_spread=0.12414 mean_fee/share@mid=0.01003 mean_top5_depth_usd=113879.13
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=576, market_unusable=1219960, no_liquidity_on_a_leg=177273, set_augmented_event=13635, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=30091
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=831 outcomes={'gap': 301, 'stop': 365, 'open_at_end': 11, 'take': 154} take_rate=0.2967 (zero-edge 0.3333, z=-1.77) gross_mean_bps=-12.642 slippage_bps=4.07 | net bps/trade fee 4bps: mean -24.708 t=-4.93 n=519; fee 5bps: mean -26.708 t=-5.33 n=519
- overall contrarian: trades=839 outcomes={'stop': 375, 'gap': 303, 'take': 149, 'open_at_end': 12} take_rate=0.2844 (zero-edge 0.3333, z=-2.38) gross_mean_bps=-14.451 slippage_bps=4.18 | net bps/trade fee 4bps: mean -26.633 t=-5.43 n=524; fee 5bps: mean -28.633 t=-5.84 n=524
- category commodity: momentum: n=58 take=0.2931 net@4bps=-21.56 (t=-1.46); contrarian: n=70 take=0.2857 net@4bps=-26.368 (t=-1.98)
- category crypto: momentum: n=221 take=0.2534 net@4bps=-33.677 (t=-4.6); contrarian: n=197 take=0.3198 net@4bps=-17.88 (t=-2.16)
- category equity: momentum: n=223 take=0.3453 net@4bps=-15.674 (t=-1.95); contrarian: n=236 take=0.2627 net@4bps=-32.364 (t=-4.49)
- category index: momentum: n=17 take=0.2353 net@4bps=-37.36 (t=-1.48); contrarian: n=21 take=0.1905 net@4bps=-45.23 (t=-2.16)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15496 trades=25 take=0.1 net=-66.867 (n=10)
  - SILVER-USD [commodity] spread=1.92 slip=0.91 thin=0.0 snaps=15495 trades=51 take=0.4118 net=5.66 (n=34)
  - WTIOIL-USD [commodity] spread=4.31 slip=2.21 thin=0.0 snaps=15496 trades=31 take=0.1429 net=-55.305 (n=14)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15495 trades=74 take=0.2653 net=-26.524 (n=49)
  - ETH-USD [crypto] spread=0.68 slip=0.34 thin=0.0 snaps=15495 trades=69 take=0.2045 net=-44.728 (n=44)
  - HYPE-USD [crypto] spread=3.23 slip=1.52 thin=0.0 snaps=15495 trades=98 take=0.3014 net=-23.347 (n=73)
  - SOL-USD [crypto] spread=2.77 slip=1.25 thin=0.0 snaps=15495 trades=81 take=0.2182 net=-44.92 (n=55)
  - MU-USD [equity] spread=2.54 slip=2.34 thin=0.0 snaps=15092 trades=104 take=0.3429 net=-17.781 (n=70)
  - SKHY-USD [equity] spread=6.4 slip=3.12 thin=0.0 snaps=15083 trades=96 take=0.3793 net=-7.204 (n=58)
  - SKHYNIX-USD [equity] spread=6.76 slip=3.3 thin=0.0 snaps=14870 trades=89 take=0.3529 net=-18.174 (n=51)
  - SPCX-USD [equity] spread=0.75 slip=1.47 thin=0.0 snaps=15496 trades=67 take=0.2955 net=-20.589 (n=44)
  - NAS100-USD [index] spread=0.76 slip=0.64 thin=0.0 snaps=15496 trades=34 take=0.2667 net=-30.312 (n=15)
  - SP500-USD [index] spread=0.43 slip=0.42 thin=0.0 snaps=15496 trades=12 take=0.0 net=-90.221 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.368 bps (t=1.02, n=6314); basis slope on next move 0.05566 (t=3.71, n=19974)
- drift 15m: after a momentum signal the signed forward move is mean -0.43 bps (t=-0.53, n=3242); basis slope on next move 0.02253 (t=0.52, n=7215)
- drift 60m: after a momentum signal the signed forward move is mean 1.598 bps (t=0.67, n=1106); basis slope on next move 0.19506 (t=1.2, n=1853)
- cells read: 78; flagged (|t|>=3): drift/5m/basis_slope: t=3.71, mean=0.05566, n=19974
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=884 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-14T16:58:19.863677+00:00
- estimated daily return on the capital tied up (reward only): median 17.520%, best 1570.681%; markets >= 0.5%/day: 122, >= 2%/day: 104
- skipped: book_unavailable=1, one_sided_or_crossed_book=23
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will Kai Cenat's Marvel marathon peak viewers be between 150,000 and 1 | pool=300 v=4.5c min=20 capital=$19 reward=$300.00 ret=1570.681% cover=18.204 range=0.0 over 0.0h n=1
  - Will Kai Cenat's Marvel marathon peak viewers be between 110,000 and 1 | pool=289 v=4.5c min=20 capital=$19 reward=$10.25 ret=456.295% cover=6.289 range=0.359 over 35.57h n=53
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Sunderland AFC vs. Nottingham Forest FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$5400.00 ret=242.071% cover=9.31 range=0.3595 over 1.0h n=7
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Brighton & Hove Albion FC vs. Everton FC: O/U 2.5 | pool=5400 v=2.5c min=1000 capital=$975 reward=$126.97 ret=132.266% cover=2.116 range=0.285 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=31 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 7/12 markets; per day: trading -5.14 USD + reward +416.84 USD = +411.70 USD (median market 0.8784, median return 0.004688)
  - trading alone, markets pooled per day: mean -5.14 USD/day (t=-0.69, worst day -87.40, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 403.00 USD/day = 97% of all reward): trading -8.16 + reward +13.84 = +5.68 USD/day over 11 markets
- touch: net positive in 7/12 markets; per day: trading -5.72 USD + reward +416.84 USD = +411.12 USD (median market 0.8784, median return 0.004688)
  - trading alone, markets pooled per day: mean -5.72 USD/day (t=-0.78, worst day -80.84, 15 days) on 2288 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 403.00 USD/day = 97% of all reward): trading -8.98 + reward +13.84 = +4.86 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=403.00 trade=3.016717/3.261839 worst=-10.074644 events=426 days=14.0 inv_end=407.2065
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.80 trade=3.651589/3.651589 worst=-15.330005 events=5215 days=14.0 inv_end=143.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.96 trade=1.430681/1.430681 worst=-0.625196 events=163 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.48 trade=1.408234/1.408234 worst=-0.28287 events=110 days=14.0 inv_end=297.07
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.13 trade=1.611604/1.611604 worst=0.0 events=571 days=14.0 inv_end=400.0
  - Will Avengers: Doomsday be the top grossing movie of 2026? | n=200 reward=6.16 trade=-4.556967/-4.556967 worst=-72.591226 events=5428 days=14.0 inv_end=442.1217
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.15 trade=0.0/0.0 worst=0.0 events=730 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.44 trade=-0.986667/-0.986667 worst=-12.380664 events=103 days=14.0 inv_end=96.83
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.41 trade=-0.99589/-0.99589 worst=-6.44535 events=105 days=14.0 inv_end=555.97
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.14 trade=-0.816944/-0.816944 worst=-15.962034 events=186 days=14.0 inv_end=144.3538
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 2; verdict: collecting (2/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -106.14 USD/day (t=None), net with reward -24.72 USD/day (t=None, worst day -126.31); markets net positive 7/10
- touch: trading pooled -106.14 USD/day (t=None), net with reward -24.72 USD/day (t=None, worst day -126.31); markets net positive 7/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-51.0495/-51.0495 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-51.0495/-51.0495 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-5.2909/-5.2909 events=92
  - Pete Hegseth out as Secretary of Defense by June 30, 2027? | reward=0.23 trade=-0.0833/-0.0833 events=56
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=0.0/0.0 events=38
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
