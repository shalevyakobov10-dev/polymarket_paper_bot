# Paper session (paper only, no orders)

- started: 2026-12-18T21:32:42+00:00
- finished: 2026-12-19T03:03:01.870568+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50391334737

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.91981256990667
- cash: 962.38309246683325
- open_positions: 3
- closed_positions: 11
- closed_net_pnl: -0.22619717616675
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0257
- perf_closed_trades: 11
- perf_winning_trades: 4
- perf_losing_trades: 7
- perf_win_rate_pct: 36.36
- perf_profit_factor: 0.8620
- perf_net_expectancy_per_closed_trade: -0.020563
- perf_net_closed_pnl_after_fees_and_funding: -0.22619717616675
- perf_total_fees_paid: 0.2758658130
- perf_funding_paid: -0.00434463683325
- perf_out_of_sample_validated: False
- event_counts: CLOSED=11, ENTRY_BLOCKED=11068, FUNDING_SETTLED=34, NO_SIGNAL=1048, PAPER_POSITION_OPENED=14
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=10917, max_open_positions=151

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
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- markets_loaded_last_cycle: 6
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8007
- history_rows: 459062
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
- updated_at: 2026-12-19T03:02:45.302879+00:00
- started_at: 2026-12-18T21:32:44.474817+00:00
- last_cycle_at: 2026-12-19T03:00:11.813610+00:00
- last_success_at: 2026-12-19T03:00:15.294355+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 6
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
- last_success_at: 2026-12-19T03:02:51.620720+00:00
- seconds_since_success: 10.2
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
- updated_at: 2026-12-19T03:02:51.615706+00:00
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
- last_heartbeat_at: 2026-12-19T03:02:41.351319+00:00
- last_success_at: 2026-12-19T03:02:41.348725+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 8007
- history_rows: 459062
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
- closed_trades: 550
- net_pnl_total: -42.7379
- gross_pnl_total: -28.7579
- entry_fees_total: 6.8577
- funding_total: 0.2737
- mean_net_per_trade: -0.07771
- stdev_net_per_trade: 0.63852
- t_stat_mean_net: -2.854
- mean_net_ci95_approx: [-0.13107, -0.02434]
- ci95_lower_above_zero: False
- win_rate_pct: 33.45
- avg_win: 0.3702
- avg_loss: -0.3029
- payoff_ratio: 1.222
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.3
- by_side: LONG: n=283 net=-30.9239 win%=33.9; SHORT: n=267 net=-11.814 win%=33.0
- by_close_reason: stop_loss: n=362 net=-91.1215 win%=0.0; take_profit: n=188 net=48.3836 win%=97.9
- by_symbol: MU-USD: n=181 net=-11.525 win%=35.4; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=97 net=-4.4232 win%=30.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-17T05:13:31.246983+00:00
- last_capture_at: 2026-12-19T03:02:41.332358+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=7, closed_trades=4, net_closed_pnl_after_fees_and_funding=-1.086701137168749999999999991, profit_factor=0E+27, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.60887566966875 pf=0.0000 dd%=0.1256 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=2 net=-0.4778254674999999999999999913 pf=0.0000 dd%=0.0922 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=0 net=0 pf=None dd%=0.0083 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3412 (failed 0), every 300.0s, 9 events / 160 books in the last round (10.4s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-19T03:02:46.103927+00:00
- complement_buy: observations=139713 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4412
- complement_sell: observations=139709 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4412
- set_buy: observations=4160 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3534 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=35997 mean_spread=0.00459 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2901.29
- spread[culture_fees]: books=11967 mean_spread=0.01011 mean_fee/share@mid=0.00057 mean_top5_depth_usd=4723.43
- spread[economics_fees]: books=16075 mean_spread=0.00378 mean_fee/share@mid=0.00059 mean_top5_depth_usd=290685.96
- spread[none]: books=4412 mean_spread=0.00829 mean_fee/share@mid=0.0 mean_top5_depth_usd=15818.51
- spread[politics_elections_fees]: books=46316 mean_spread=0.00173 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7060.09
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=21457 mean_spread=0.10623 mean_fee/share@mid=0.00888 mean_top5_depth_usd=74287.03
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=894, market_unusable=1754756, no_liquidity_on_a_leg=262942, set_augmented_event=21051, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=47735
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=784 outcomes={'stop': 330, 'gap': 293, 'take': 154, 'open_at_end': 7} take_rate=0.3182 (zero-edge 0.3333, z=-0.71) gross_mean_bps=-4.619 slippage_bps=17.43 | net bps/trade fee 4bps: mean -30.053 t=-2.67 n=484; fee 5bps: mean -32.053 t=-2.85 n=484
- overall contrarian: trades=778 outcomes={'gap': 296, 'stop': 339, 'take': 136, 'open_at_end': 7} take_rate=0.2863 (zero-edge 0.3333, z=-2.17) gross_mean_bps=-15.694 slippage_bps=21.2 | net bps/trade fee 4bps: mean -44.895 t=-3.65 n=475; fee 5bps: mean -46.895 t=-3.81 n=475
- category commodity: momentum: n=41 take=0.1463 net@4bps=-54.584 (t=-4.15); contrarian: n=35 take=0.2571 net@4bps=-27.96 (t=-1.59)
- category crypto: momentum: n=226 take=0.3274 net@4bps=-15.087 (t=-1.9); contrarian: n=231 take=0.2944 net@4bps=-34.237 (t=-3.93)
- category equity: momentum: n=207 take=0.3527 net@4bps=-39.677 (t=-1.61); contrarian: n=198 take=0.2879 net@4bps=-60.279 (t=-2.19)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=11 take=0.1818 net@4bps=-45.698 (t=-1.6)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15661 trades=23 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.83 slip=0.91 thin=0.0 snaps=15660 trades=44 take=0.1923 net=-45.653 (n=26)
  - WTIOIL-USD [commodity] spread=4.57 slip=2.35 thin=0.0 snaps=15661 trades=28 take=0.125 net=-63.733 (n=8)
  - BTC-USD [crypto] spread=0.22 slip=0.11 thin=0.0 snaps=15660 trades=71 take=0.3111 net=-13.163 (n=45)
  - ETH-USD [crypto] spread=0.7 slip=0.4 thin=0.0 snaps=15660 trades=76 take=0.3725 net=0.471 (n=51)
  - HYPE-USD [crypto] spread=3.27 slip=1.57 thin=0.0 snaps=15660 trades=109 take=0.3333 net=-20.652 (n=84)
  - SOL-USD [crypto] spread=2.19 slip=1.07 thin=0.0 snaps=15660 trades=72 take=0.2826 net=-24.059 (n=46)
  - MU-USD [equity] spread=2.71 slip=2.31 thin=0.0 snaps=14687 trades=91 take=0.3167 net=-18.698 (n=60)
  - SKHY-USD [equity] spread=6.5 slip=3.16 thin=0.0 snaps=14604 trades=87 take=0.3966 net=-17.95 (n=58)
  - SKHYNIX-USD [equity] spread=6.86 slip=3.25 thin=0.0 snaps=14104 trades=96 take=0.3871 net=-85.866 (n=62)
  - SPCX-USD [equity] spread=0.69 slip=1.38 thin=0.0 snaps=15661 trades=51 take=0.2593 net=-26.909 (n=27)
  - NAS100-USD [index] spread=1.15 slip=0.86 thin=0.0 snaps=15661 trades=24 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.12 slip=0.72 thin=0.0 snaps=15661 trades=12 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.38 bps (t=1.11, n=6016); basis slope on next move 0.04305 (t=2.79, n=19861)
- drift 15m: after a momentum signal the signed forward move is mean 0.452 bps (t=0.59, n=3058); basis slope on next move 0.09189 (t=2.08, n=7090)
- drift 60m: after a momentum signal the signed forward move is mean 4.273 bps (t=1.92, n=1097); basis slope on next move -0.02726 (t=-0.16, n=1846)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1461 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-19T03:02:46.069611+00:00
- estimated daily return on the capital tied up (reward only): median 12.623%, best 1227.749%; markets >= 0.5%/day: 116, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=44
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will annual inflation in Argentina increase by between 30% and 32.9% i | pool=191 v=4.5c min=20 capital=$19 reward=$191.00 ret=1000.000% cover=3820.0 range=0.0 over 0.0h n=1
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "Unaccustomed Earth: Season 1" be the top global Netflix show thi | pool=200 v=6.5c min=20 capital=$19 reward=$6.08 ret=602.747% cover=27.636 range=0.111 over 37.84h n=6
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=36 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 12/12 markets; per day: trading +29.57 USD + reward +280.67 USD = +310.24 USD (median market 2.7662, median return 0.014483)
  - trading alone, markets pooled per day: mean +29.57 USD/day (t=1.25, worst day -118.15, 15 days) on 3762 USD tied up
  - without the biggest reward estimate (Spread: BYU (-1.5): 168.48 USD/day = 60% of all reward): trading +23.76 + reward +112.18 = +135.94 USD/day over 11 markets
- touch: net positive in 11/12 markets; per day: trading +27.64 USD + reward +280.67 USD = +308.31 USD (median market 2.7662, median return 0.014483)
  - trading alone, markets pooled per day: mean +27.64 USD/day (t=1.17, worst day -118.15, 15 days) on 3762 USD tied up
  - without the biggest reward estimate (Spread: BYU (-1.5): 168.48 USD/day = 60% of all reward): trading +21.83 + reward +112.18 = +134.01 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Spread: BYU (-1.5) | n=1000 reward=168.48 trade=5.816948/5.816948 worst=-1.508275 events=105 days=14.0 inv_end=482.7979
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=61.19 trade=-0.948335/-0.948335 worst=-109.609894 events=2554 days=14.0 inv_end=427.366
  - Indiana vs. BYU | n=1000 reward=21.04 trade=18.55264/18.55264 worst=-15.945787 events=2494 days=14.0 inv_end=221.2025
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=26.09 trade=-2.324574/-2.417846 worst=-61.096172 events=2256 days=14.0 inv_end=285.3172
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.10 trade=4.957617/4.957617 worst=-29.308753 events=5788 days=14.0 inv_end=235.8724
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.08 trade=3.713319/3.713319 worst=-1.063091 events=3954 days=14.0 inv_end=261.9842
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.11 trade=1.631578/1.631578 worst=-0.076114 events=566 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.23 trade=0.440198/-1.395802 worst=-40.663791 events=5797 days=14.0 inv_end=355.6782
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.14 trade=0.331072/0.331072 worst=-4.130883 events=1268 days=14.0 inv_end=200.0
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | n=100 reward=2.99 trade=-2.59839/-2.596585 worst=-41.520564 events=2225 days=14.0 inv_end=107.9963
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 7; verdict: collecting (7/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -32.72 USD/day (t=-1.1), net with reward +48.70 USD/day (t=1.63, worst day -126.31); markets net positive 7/10
- touch: trading pooled -35.34 USD/day (t=-1.19), net with reward +46.07 USD/day (t=1.55, worst day -126.31); markets net positive 6/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-14.5856/-14.5856 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-14.5856/-14.5856 events=395
  - Jensen Huang announced resignation or removal again by Decembe | reward=2.38 trade=-6.3963/-7.2427 events=426
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.6121/-0.6121 events=714
  - Will Anthropic (ANT) guide 2027 revenue above $110B? | reward=0.29 trade=-0.3754/-0.3754 events=27
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
