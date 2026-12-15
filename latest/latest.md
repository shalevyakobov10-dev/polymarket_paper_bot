# Paper session (paper only, no orders)

- started: 2026-12-15T10:25:12+00:00
- finished: 2026-12-15T15:55:38.269025+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49517687088

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 996.2184148481983700000000000
- cash: 958.7446734394733700000000000
- open_positions: 3
- closed_positions: 35
- closed_net_pnl: -3.728719442526630000000000018
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.3810
- perf_closed_trades: 35
- perf_winning_trades: 8
- perf_losing_trades: 27
- perf_win_rate_pct: 22.86
- perf_profit_factor: 0.4367
- perf_net_expectancy_per_closed_trade: -0.106535
- perf_net_closed_pnl_after_fees_and_funding: -3.728719442526630000000000018
- perf_total_fees_paid: 0.8727217685
- perf_funding_paid: -0.00027132597337
- perf_out_of_sample_validated: False
- event_counts: CLOSED=35, ENTRY_BLOCKED=22582, FUNDING_SETTLED=65, NO_SIGNAL=1650, PAPER_POSITION_OPENED=38
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=21840, max_open_positions=738, spread_too_wide=4

### event_paper_portfolio
- equity: 99.93221921
- cash: 98.05885652
- open_positions: 1
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: -0.12663731
- total_fees: 0.02135
- win_rate_pct: 50.0
- max_drawdown_pct: 0.14052011
- new_entries_halted: False
- circuit_breaker_tripped: False

### event_worker
- worker_state: running
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- markets_loaded_last_cycle: 1
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7882
- history_rows: 443090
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
- updated_at: 2026-12-15T15:55:31.708321+00:00
- started_at: 2026-12-15T10:25:14.145912+00:00
- last_cycle_at: 2026-12-15T15:51:30.474311+00:00
- last_success_at: 2026-12-15T15:51:31.697676+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 1
- market_universe_discovered_last_cycle: 299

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
- last_success_at: 2026-12-15T15:55:04.088663+00:00
- seconds_since_success: 34.2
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
- updated_at: 2026-12-15T15:55:04.082959+00:00
- starting_cash: 100.0
- cash: 98.05885652
- equity_peak: 100.05885652
- max_drawdown_usd: 0.14060282
- max_drawdown_pct: 0.14052011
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
- last_heartbeat_at: 2026-12-15T15:55:15.317037+00:00
- last_success_at: 2026-12-15T15:55:15.313828+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7882
- history_rows: 443090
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
- closed_trades: 463
- net_pnl_total: -25.3186
- gross_pnl_total: -13.5538
- entry_fees_total: 5.7733
- funding_total: 0.2212
- mean_net_per_trade: -0.05468
- stdev_net_per_trade: 0.37586
- t_stat_mean_net: -3.131
- mean_net_ci95_approx: [-0.08892, -0.02045]
- ci95_lower_above_zero: False
- win_rate_pct: 32.83
- avg_win: 0.3728
- avg_loss: -0.2636
- payoff_ratio: 1.414
- max_drawdown_of_closed_sequence: 25.4425
- median_hold_minutes: 44.5
- by_side: LONG: n=236 net=-15.8668 win%=32.2; SHORT: n=227 net=-9.4518 win%=33.5
- by_close_reason: stop_loss: n=310 net=-76.9294 win%=0.0; take_profit: n=153 net=51.6108 win%=99.3
- by_symbol: MU-USD: n=151 net=-8.6653 win%=35.8; SKHY-USD: n=131 net=-3.404 win%=35.9; SKHYNIX-USD: n=100 net=-10.8528 win%=24.0; SPCX-USD: n=81 net=-2.3964 win%=33.3
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-14T03:42:28.798252+00:00
- last_capture_at: 2026-12-15T15:55:15.273745+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=14, closed_trades=13, net_closed_pnl_after_fees_and_funding=-1.288045294031250000000000012, profit_factor=0.4482079627414404674620535762, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=8 net=-0.1373924444437500000000000125 pf=0.8839 dd%=0.1222 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.69963999280625 pf=0.0000 dd%=0.1239 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=-0.45101285678125 pf=0.0000 dd%=0.0511 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2545 (failed 0), every 300.0s, 9 events / 158 books in the last round (6.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-15T15:55:16.642635+00:00
- complement_buy: observations=105783 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3740
- complement_sell: observations=105782 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3740
- set_buy: observations=3038 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2510 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=31152 mean_spread=0.00457 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2841.04
- spread[culture_fees]: books=10211 mean_spread=0.01024 mean_fee/share@mid=0.00054 mean_top5_depth_usd=2831.81
- spread[economics_fees]: books=11709 mean_spread=0.00347 mean_fee/share@mid=0.00057 mean_top5_depth_usd=227005.73
- spread[none]: books=3740 mean_spread=0.00872 mean_fee/share@mid=0.0 mean_top5_depth_usd=18124.68
- spread[politics_elections_fees]: books=32513 mean_spread=0.00181 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7641.22
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=13675 mean_spread=0.11917 mean_fee/share@mid=0.00986 mean_top5_depth_usd=109027.01
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=581, market_unusable=1347000, no_liquidity_on_a_leg=193563, set_augmented_event=15459, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=34025
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=820 outcomes={'stop': 371, 'gap': 295, 'open_at_end': 13, 'take': 141} take_rate=0.2754 (zero-edge 0.3333, z=-2.78) gross_mean_bps=-17.382 slippage_bps=4.03 | net bps/trade fee 4bps: mean -29.416 t=-5.97 n=512; fee 5bps: mean -31.416 t=-6.38 n=512
- overall contrarian: trades=830 outcomes={'stop': 347, 'take': 170, 'gap': 300, 'open_at_end': 13} take_rate=0.3288 (zero-edge 0.3333, z=-0.22) gross_mean_bps=-4.592 slippage_bps=4.74 | net bps/trade fee 4bps: mean -17.335 t=-3.38 n=517; fee 5bps: mean -19.335 t=-3.77 n=517
- category commodity: momentum: n=59 take=0.2712 net@4bps=-27.055 (t=-1.89); contrarian: n=70 take=0.3286 net@4bps=-15.255 (t=-1.1)
- category crypto: momentum: n=207 take=0.2464 net@4bps=-32.754 (t=-4.44); contrarian: n=198 take=0.3535 net@4bps=-12.367 (t=-1.46)
- category equity: momentum: n=230 take=0.3087 net@4bps=-25.637 (t=-3.3); contrarian: n=229 take=0.3188 net@4bps=-19.913 (t=-2.59)
- category index: momentum: n=16 take=0.1875 net@4bps=-49.24 (t=-2.05); contrarian: n=20 take=0.2 net@4bps=-44.28 (t=-2.01)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15465 trades=25 take=0.1 net=-66.867 (n=10)
  - SILVER-USD [commodity] spread=1.84 slip=0.91 thin=0.0 snaps=15464 trades=53 take=0.3611 net=-6.3 (n=36)
  - WTIOIL-USD [commodity] spread=4.44 slip=2.22 thin=0.0 snaps=15465 trades=30 take=0.1538 net=-53.905 (n=13)
  - BTC-USD [crypto] spread=0.21 slip=0.12 thin=0.0 snaps=15464 trades=72 take=0.2766 net=-22.583 (n=47)
  - ETH-USD [crypto] spread=0.68 slip=0.36 thin=0.0 snaps=15464 trades=62 take=0.1892 net=-45.036 (n=37)
  - HYPE-USD [crypto] spread=3.25 slip=1.48 thin=0.0 snaps=15465 trades=99 take=0.2973 net=-22.913 (n=74)
  - SOL-USD [crypto] spread=2.59 slip=1.22 thin=0.0 snaps=15464 trades=75 take=0.1837 net=-48.098 (n=49)
  - MU-USD [equity] spread=2.46 slip=2.12 thin=0.0 snaps=15373 trades=102 take=0.2714 net=-35.804 (n=70)
  - SKHY-USD [equity] spread=6.55 slip=3.19 thin=0.0 snaps=15188 trades=95 take=0.371 net=-10.134 (n=62)
  - SKHYNIX-USD [equity] spread=6.72 slip=3.28 thin=0.0 snaps=14793 trades=101 take=0.3167 net=-28.369 (n=60)
  - SPCX-USD [equity] spread=0.73 slip=1.44 thin=0.0 snaps=15465 trades=61 take=0.2632 net=-27.891 (n=38)
  - NAS100-USD [index] spread=1.13 slip=0.68 thin=0.0 snaps=15465 trades=32 take=0.2143 net=-43.386 (n=14)
  - SP500-USD [index] spread=0.84 slip=0.55 thin=0.0 snaps=15465 trades=13 take=0.0 net=-90.221 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.044 bps (t=0.12, n=6323); basis slope on next move 0.02563 (t=1.68, n=19949)
- drift 15m: after a momentum signal the signed forward move is mean -1.141 bps (t=-1.45, n=3230); basis slope on next move -0.02721 (t=-0.62, n=7220)
- drift 60m: after a momentum signal the signed forward move is mean 4.18 bps (t=1.88, n=1110); basis slope on next move -0.78545 (t=-4.46, n=1856)
- cells read: 78; flagged (|t|>=3): drift/60m/basis_slope: t=-4.46, mean=-0.78545, n=1856
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1020 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-15T15:55:16.611718+00:00
- estimated daily return on the capital tied up (reward only): median 11.994%, best 1069.519%; markets >= 0.5%/day: 119, >= 2%/day: 96
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=333.333 range=0.129 over 1.5h n=10
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=117.647 range=0.083 over 1.17h n=8
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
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
- trade fetch: requests=34 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -11.08 USD + reward +10.96 USD = -0.12 USD (median market 0.486, median return 0.002523)
  - trading alone, markets pooled per day: mean -11.08 USD/day (t=-0.99, worst day -104.71, 15 days) on 2378 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 3.96 USD/day = 36% of all reward): trading -1.18 + reward +7.00 = +5.83 USD/day over 11 markets
- touch: net positive in 7/12 markets; per day: trading -11.90 USD + reward +10.96 USD = -0.94 USD (median market 0.16, median return 0.000713)
  - trading alone, markets pooled per day: mean -11.90 USD/day (t=-1.06, worst day -104.71, 15 days) on 2378 USD tied up
  - without the biggest reward estimate (Will Avengers: Doomsday be the top grossing movie of 2026?: 3.96 USD/day = 36% of all reward): trading -2.00 + reward +7.00 = +5.00 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.96 trade=3.884403/3.884403 worst=-15.330005 events=5632 days=14.0 inv_end=343.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.88 trade=1.418257/1.418257 worst=-0.72893 events=167 days=14.0 inv_end=116.03
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.16 trade=1.615738/1.615738 worst=-0.076114 events=588 days=14.0 inv_end=400.0
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.29 trade=1.391769/1.391769 worst=-0.28287 events=128 days=14.0 inv_end=297.07
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.09 trade=1.48404/1.48404 worst=-0.548928 events=183 days=14.0 inv_end=177.71
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.65 trade=0.151557/-0.671443 worst=-47.204941 events=5616 days=14.0 inv_end=172.8566
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.17 trade=0.0/0.0 worst=0.0 events=686 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.15 trade=0.0/0.0 worst=0.0 events=2933 days=14.0 inv_end=0.0
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.21 trade=-0.32741/-0.32741 worst=-3.987811 events=98 days=14.0 inv_end=3.81
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.27 trade=-0.99589/-0.99589 worst=-6.44535 events=105 days=14.0 inv_end=555.97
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
