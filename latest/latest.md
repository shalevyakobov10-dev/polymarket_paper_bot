# Paper session (paper only, no orders)

- started: 2026-12-19T03:18:10+00:00
- finished: 2026-12-19T08:48:36.087063+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/50436218213

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3
- 2026-12-16T21:10:52.638987+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261216T211052Z-funding_mark_observation_missing.sqlite3
- 2026-12-17T22:20:39.385903+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261217T222039Z-funding_history_gap.sqlite3
- 2026-12-18T04:04:49.278473+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261218T040449Z-funding_mark_observation_missing.sqlite3
- 2026-12-18T15:42:31.557336+00:00: archived_halted_perps_paper_account (funding_history_gap) -> perps_paper.archived-20261218T154231Z-funding_history_gap.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.99272682753107
- cash: 962.73964841138325
- open_positions: 3
- closed_positions: 12
- closed_net_pnl: 0.15346785438325
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0186
- perf_closed_trades: 12
- perf_winning_trades: 5
- perf_losing_trades: 7
- perf_win_rate_pct: 41.67
- perf_profit_factor: 1.0936
- perf_net_expectancy_per_closed_trade: 0.012789
- perf_net_closed_pnl_after_fees_and_funding: 0.15346785438325
- perf_total_fees_paid: 0.3010194610
- perf_funding_paid: -0.00293931538325
- perf_out_of_sample_validated: False
- event_counts: CLOSED=12, ENTRY_BLOCKED=16567, FUNDING_SETTLED=49, NO_SIGNAL=1658, PAPER_POSITION_OPENED=15
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=16416, max_open_positions=151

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
- markets_loaded_last_cycle: 4
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7942
- history_rows: 459004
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
- updated_at: 2026-12-19T08:48:25.235499+00:00
- started_at: 2026-12-19T03:18:19.190251+00:00
- last_cycle_at: 2026-12-19T08:44:53.453573+00:00
- last_success_at: 2026-12-19T08:44:55.228605+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 4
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
- status: degraded
- mode: paper_only
- worker_running: True
- last_success_at: 2026-12-19T08:48:23.221204+00:00
- seconds_since_success: 12.9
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
- updated_at: 2026-12-19T08:48:23.216439+00:00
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
- last_heartbeat_at: 2026-12-19T08:48:34.782262+00:00
- last_success_at: 2026-12-19T08:48:34.780458+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7942
- history_rows: 459004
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
- closed_trades: 551
- net_pnl_total: -42.3582
- gross_pnl_total: -28.3517
- entry_fees_total: 6.8702
- funding_total: 0.2751
- mean_net_per_trade: -0.07688
- stdev_net_per_trade: 0.63824
- t_stat_mean_net: -2.827
- mean_net_ci95_approx: [-0.13017, -0.02358]
- ci95_lower_above_zero: False
- win_rate_pct: 33.58
- avg_win: 0.3702
- avg_loss: -0.3029
- payoff_ratio: 1.222
- max_drawdown_of_closed_sequence: 43.6861
- median_hold_minutes: 47.3
- by_side: LONG: n=284 net=-30.5443 win%=34.2; SHORT: n=267 net=-11.814 win%=33.0
- by_close_reason: stop_loss: n=362 net=-91.1215 win%=0.0; take_profit: n=189 net=48.7632 win%=97.9
- by_symbol: MU-USD: n=181 net=-11.525 win%=35.4; SKHY-USD: n=155 net=-5.7238 win%=36.1; SKHYNIX-USD: n=117 net=-21.066 win%=29.1; SPCX-USD: n=98 net=-4.0435 win%=31.6
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-17T11:05:55.682573+00:00
- last_capture_at: 2026-12-19T08:48:34.763470+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=13, closed_trades=10, net_closed_pnl_after_fees_and_funding=0.73462533031875, profit_factor=1.667748793205696001775554991, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=7 net=-0.32451142857500 pf=0.7050 dd%=0.1010 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=1.05913675889375 pf=None dd%=0.0000 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 3: closed=0 net=0 pf=None dd%=0.0190 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 3479 (failed 0), every 300.0s, 12 events / 160 books in the last round (9.2s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-19T08:48:21.953885+00:00
- complement_buy: observations=142047 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4535
- complement_sell: observations=142043 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=4535
- set_buy: observations=4241 gross>0=9 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=3605 gross>0=336 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=37019 mean_spread=0.00457 mean_fee/share@mid=0.00047 mean_top5_depth_usd=2901.4
- spread[culture_fees]: books=12149 mean_spread=0.01032 mean_fee/share@mid=0.00058 mean_top5_depth_usd=4698.57
- spread[economics_fees]: books=16400 mean_spread=0.0038 mean_fee/share@mid=0.00059 mean_top5_depth_usd=302475.08
- spread[none]: books=4535 mean_spread=0.00833 mean_fee/share@mid=0.0 mean_top5_depth_usd=15498.36
- spread[politics_elections_fees]: books=46596 mean_spread=0.00173 mean_fee/share@mid=0.0015 mean_top5_depth_usd=7029.24
- spread[politics_fees]: books=1793 mean_spread=0.00459 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2620.89
- spread[sports_fees_v3]: books=21859 mean_spread=0.10948 mean_fee/share@mid=0.00887 mean_top5_depth_usd=73105.21
- spread[tech_fees]: books=1150 mean_spread=0.00928 mean_fee/share@mid=0.00708 mean_top5_depth_usd=19753.55
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=1010, market_unusable=1991033, no_liquidity_on_a_leg=268676, set_augmented_event=21367, set_book_missing_or_unusable=6, set_incomplete_event=1145, token_budget=48607
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=786 outcomes={'stop': 330, 'gap': 295, 'take': 156, 'open_at_end': 5} take_rate=0.321 (zero-edge 0.3333, z=-0.58) gross_mean_bps=-3.904 slippage_bps=17.36 | net bps/trade fee 4bps: mean -29.265 t=-2.61 n=486; fee 5bps: mean -31.265 t=-2.79 n=486
- overall contrarian: trades=778 outcomes={'gap': 298, 'stop': 340, 'take': 135, 'open_at_end': 5} take_rate=0.2842 (zero-edge 0.3333, z=-2.27) gross_mean_bps=-16.21 slippage_bps=21.21 | net bps/trade fee 4bps: mean -45.424 t=-3.69 n=475; fee 5bps: mean -47.424 t=-3.86 n=475
- category commodity: momentum: n=41 take=0.1463 net@4bps=-54.584 (t=-4.15); contrarian: n=35 take=0.2571 net@4bps=-27.96 (t=-1.59)
- category crypto: momentum: n=228 take=0.3333 net@4bps=-13.539 (t=-1.71); contrarian: n=231 take=0.29 net@4bps=-35.325 (t=-4.07)
- category equity: momentum: n=207 take=0.3527 net@4bps=-39.677 (t=-1.61); contrarian: n=198 take=0.2879 net@4bps=-60.279 (t=-2.19)
- category index: momentum: n=10 take=0.1 net@4bps=-68.457 (t=-2.92); contrarian: n=11 take=0.1818 net@4bps=-45.698 (t=-1.6)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15655 trades=23 take=0.0 net=-77.299 (n=7)
  - SILVER-USD [commodity] spread=1.82 slip=0.91 thin=0.0 snaps=15655 trades=44 take=0.1923 net=-45.653 (n=26)
  - WTIOIL-USD [commodity] spread=4.58 slip=2.35 thin=0.0 snaps=15656 trades=28 take=0.125 net=-63.733 (n=8)
  - BTC-USD [crypto] spread=0.22 slip=0.13 thin=0.0 snaps=15655 trades=71 take=0.3111 net=-12.935 (n=45)
  - ETH-USD [crypto] spread=0.7 slip=0.4 thin=0.0 snaps=15655 trades=77 take=0.3846 net=3.358 (n=52)
  - HYPE-USD [crypto] spread=3.32 slip=1.65 thin=0.0 snaps=15655 trades=110 take=0.3294 net=-21.468 (n=85)
  - SOL-USD [crypto] spread=2.24 slip=1.06 thin=0.0 snaps=15655 trades=72 take=0.3043 net=-18.582 (n=46)
  - MU-USD [equity] spread=2.68 slip=2.09 thin=0.0 snaps=14681 trades=91 take=0.3167 net=-18.698 (n=60)
  - SKHY-USD [equity] spread=6.32 slip=3.1 thin=0.0 snaps=14597 trades=87 take=0.3966 net=-17.95 (n=58)
  - SKHYNIX-USD [equity] spread=6.86 slip=3.38 thin=0.0 snaps=14170 trades=96 take=0.3871 net=-85.866 (n=62)
  - SPCX-USD [equity] spread=0.69 slip=1.37 thin=0.0 snaps=15655 trades=51 take=0.2593 net=-26.909 (n=27)
  - NAS100-USD [index] spread=1.14 slip=0.85 thin=0.0 snaps=15656 trades=24 take=0.125 net=-63.296 (n=8)
  - SP500-USD [index] spread=1.12 slip=0.82 thin=0.0 snaps=15655 trades=12 take=0.0 net=-89.102 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.357 bps (t=1.04, n=6057); basis slope on next move 0.04151 (t=2.69, n=19843)
- drift 15m: after a momentum signal the signed forward move is mean 0.366 bps (t=0.48, n=3078); basis slope on next move 0.08724 (t=1.98, n=7088)
- drift 60m: after a momentum signal the signed forward move is mean 4.009 bps (t=1.81, n=1104); basis slope on next move -0.05484 (t=-0.32, n=1846)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1495 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-19T08:48:21.934110+00:00
- estimated daily return on the capital tied up (reward only): median 8.296%, best 1227.749%; markets >= 0.5%/day: 114, >= 2%/day: 90
- skipped: book_unavailable=1, complement_mids_inconsistent=1, one_sided_or_crossed_book=44
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be at least 405m? | pool=237 v=4.5c min=20 capital=$19 reward=$237.00 ret=1227.749% cover=4740.0 range=0.205 over 8.87h n=2
  - Will 93+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.075 over 2.5h n=16
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will the US national average gas price be between $3.3800 and $3.3899  | pool=200 v=4.5c min=20 capital=$19 reward=$200.00 ret=1047.120% cover=4000.0 range=0.0 over 0.0h n=1
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will the US national average gas price be less than $3.3800 on Decembe | pool=183 v=4.5c min=20 capital=$19 reward=$183.00 ret=947.644% cover=3660.0 range=0.29 over 0.5h n=2
  - Will 96+ senators vote to override Trump's veto of Epstein Files Trans | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=907.392% cover=4000.0 range=0.43 over 2.5h n=16
  - Will "Unaccustomed Earth: Season 1" be the top global Netflix show thi | pool=200 v=6.5c min=20 capital=$19 reward=$7.32 ret=522.234% cover=122.035 range=0.111 over 40.43h n=7
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=494.039% cover=7.503 range=0.3105 over 40.09h n=65
  - Will UK annual inflation be between 3.2% and 3.4% in December? | pool=150 v=4.5c min=20 capital=$19 reward=$79.37 ret=415.573% cover=1587.488 range=0.0 over 0.0h n=1
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=35 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 9/12 markets; per day: trading -12.19 USD + reward +511.22 USD = +499.03 USD (median market 0.5, median return 0.002603)
  - trading alone, markets pooled per day: mean -12.19 USD/day (t=-0.86, worst day -119.81, 15 days) on 2051 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 334.33 USD/day = 65% of all reward): trading -8.47 + reward +176.90 = +168.43 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -14.24 USD + reward +511.22 USD = +496.98 USD (median market 0.3105, median return 0.001626)
  - trading alone, markets pooled per day: mean -14.24 USD/day (t=-1.02, worst day -121.38, 15 days) on 2051 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 334.33 USD/day = 65% of all reward): trading -10.31 + reward +176.90 = +166.59 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=334.33 trade=-3.718113/-3.934996 worst=-61.096172 events=2412 days=14.0 inv_end=180.3485
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=173.34 trade=-3.73126/-3.73126 worst=-109.609894 events=2746 days=14.0 inv_end=16.5869
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.07 trade=4.909928/4.909928 worst=-29.308753 events=5803 days=14.0 inv_end=235.8724
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.09 trade=2.438826/2.438826 worst=-0.559411 events=3784 days=14.0 inv_end=200.0
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.630971/1.630971 worst=-0.076114 events=571 days=14.0 inv_end=400.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.13 trade=0.41402/-1.42198 worst=-40.663791 events=5832 days=14.0 inv_end=355.6782
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.12 trade=0.335524/0.335524 worst=-4.130883 events=1267 days=14.0 inv_end=200.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.17 trade=0.0/0.0 worst=0.0 events=623 days=14.0 inv_end=0.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=200 reward=0.07 trade=0.0/0.0 worst=0.0 events=2451 days=14.0 inv_end=0.0
  - Will Dejan Šoškić be the next Prime Minister of Serbia? | n=100 reward=1.50 trade=-2.720847/-2.719062 worst=-35.990033 events=2257 days=14.0 inv_end=113.8563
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
