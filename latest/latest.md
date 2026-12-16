# Paper session (paper only, no orders)

- started: 2026-12-15T22:03:22+00:00
- finished: 2026-12-16T03:33:44.915479+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49657180635

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T22:05:25.852816+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T220525Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 984.6752606089352100000000000
- cash: 984.6752606089352100000000000
- open_positions: 0
- closed_positions: 13
- closed_net_pnl: -15.32473939106479000000000000
- halted: False
- halt_reason: None
- peak_drawdown_pct: 1.5575
- perf_closed_trades: 13
- perf_winning_trades: 3
- perf_losing_trades: 10
- perf_win_rate_pct: 23.08
- perf_profit_factor: 0.0650
- perf_net_expectancy_per_closed_trade: -1.178826
- perf_net_closed_pnl_after_fees_and_funding: -15.32473939106479000000000000
- perf_total_fees_paid: 0.3172526045
- perf_funding_paid: 0.00059578656479
- perf_out_of_sample_validated: False
- event_counts: CLOSED=13, ENTRY_BLOCKED=5768, FUNDING_SETTLED=12, NO_SIGNAL=349, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5083, max_open_positions=202, spread_too_wide=483

### event_paper_portfolio
- equity: 99.93921197
- cash: 99.93921197
- open_positions: 0
- closed_trades: 3
- realized_pnl: -0.06078803
- unrealized_pnl: 0.0
- total_fees: 0.03682
- win_rate_pct: 33.3333
- max_drawdown_pct: 0.14052011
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
- markets_in_last_snapshot: 10
- markets_with_fee_schedule: 1
- snapshots_inserted_total: 7501
- history_rows: 454174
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
- updated_at: 2026-12-16T03:33:25.576588+00:00
- started_at: 2026-12-15T22:05:26.469747+00:00
- last_cycle_at: 2026-12-16T03:32:23.240352+00:00
- last_success_at: 2026-12-16T03:32:25.574140+00:00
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
- last_success_at: 2026-12-16T03:33:09.820903+00:00
- seconds_since_success: 35.1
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
- updated_at: 2026-12-16T03:33:09.817797+00:00
- starting_cash: 100.0
- cash: 99.93921197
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
- last_heartbeat_at: 2026-12-16T03:33:43.164060+00:00
- last_success_at: 2026-12-16T03:33:43.161520+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 10
- markets_with_fee_schedule: 1
- snapshots_inserted_total: 7501
- history_rows: 454174
- poll_interval_seconds: 30

## /perps-paper — 200
- mode: POLYMARKET_PERPS_ISOLATED_MARGIN_PAPER
- enabled: True
- worker_state: healthy
- degraded_reason: None
- markets_in_last_snapshot: 10
- markets_with_verified_fee_schedule: 1
- fee_coverage_status: partial
- fee_verified_entry_path_available: True
- research_only: True
- live_execution_enabled: False
- order_submission_allowed: False
- execution: none

## Perps paper trade statistics (all epochs; descriptive only)
- closed_trades: 488
- net_pnl_total: -41.123
- gross_pnl_total: -28.7422
- entry_fees_total: 6.0852
- funding_total: 0.2211
- mean_net_per_trade: -0.08427
- stdev_net_per_trade: 0.66636
- t_stat_mean_net: -2.794
- mean_net_ci95_approx: [-0.14339, -0.02515]
- ci95_lower_above_zero: False
- win_rate_pct: 32.58
- avg_win: 0.3723
- avg_loss: -0.3049
- payoff_ratio: 1.221
- max_drawdown_of_closed_sequence: 41.2468
- median_hold_minutes: 44.4
- by_side: LONG: n=249 net=-31.7013 win%=31.3; SHORT: n=239 net=-9.4217 win%=33.9
- by_close_reason: stop_loss: n=325 net=-80.5875 win%=0.0; take_profit: n=163 net=39.4645 win%=97.5
- by_symbol: MU-USD: n=160 net=-9.9124 win%=35.0; SKHY-USD: n=138 net=-5.065 win%=36.2; SKHYNIX-USD: n=106 net=-23.055 win%=24.5; SPCX-USD: n=84 net=-3.0905 win%=32.1
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-14T14:51:09.967263+00:00
- last_capture_at: 2026-12-16T03:33:43.150713+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=8, closed_trades=8, net_closed_pnl_after_fees_and_funding=-0.64555749618750, profit_factor=0.5451119550255306206974831544, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=3 net=-0.68582114299375 pf=0.0000 dd%=0.0686 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 2: closed=3 net=-0.12774033094375 pf=0.7473 dd%=0.0128 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- fold 3: closed=2 net=0.16800397775000 pf=1.7373 dd%=0.0000 blocked=insufficient_closed_trades
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2679 (failed 0), every 300.0s, 6 events / 156 books in the last round (8.0s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-16T03:33:24.791153+00:00
- complement_buy: observations=112265 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- complement_sell: observations=112264 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- set_buy: observations=3173 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2644 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33583 mean_spread=0.00455 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2811.87
- spread[culture_fees]: books=10257 mean_spread=0.01022 mean_fee/share@mid=0.00054 mean_top5_depth_usd=3124.28
- spread[economics_fees]: books=12379 mean_spread=0.00354 mean_fee/share@mid=0.00057 mean_top5_depth_usd=229899.98
- spread[none]: books=3830 mean_spread=0.00861 mean_fee/share@mid=0.0 mean_top5_depth_usd=17705.36
- spread[politics_elections_fees]: books=32705 mean_spread=0.00182 mean_fee/share@mid=0.00152 mean_top5_depth_usd=7698.2
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=16577 mean_spread=0.10687 mean_fee/share@mid=0.00911 mean_top5_depth_usd=91527.4
- spread[tech_fees]: books=1021 mean_spread=0.00991 mean_fee/share@mid=0.00771 mean_top5_depth_usd=17690.5
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=587, market_unusable=1391874, no_liquidity_on_a_leg=201974, set_augmented_event=16363, set_book_missing_or_unusable=6, set_incomplete_event=1008, token_budget=36042
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=779 outcomes={'gap': 295, 'stop': 339, 'open_at_end': 11, 'take': 134} take_rate=0.2833 (zero-edge 0.3333, z=-2.31) gross_mean_bps=-14.083 slippage_bps=18.35 | net bps/trade fee 4bps: mean -40.435 t=-3.54 n=473; fee 5bps: mean -42.435 t=-3.72 n=473
- overall contrarian: trades=756 outcomes={'stop': 311, 'gap': 301, 'open_at_end': 11, 'take': 133} take_rate=0.2995 (zero-edge 0.3333, z=-1.51) gross_mean_bps=-12.035 slippage_bps=9.29 | net bps/trade fee 4bps: mean -29.328 t=-4.68 n=444; fee 5bps: mean -31.328 t=-5.0 n=444
- category commodity: momentum: n=48 take=0.25 net@4bps=-31.599 (t=-2.08); contrarian: n=52 take=0.3077 net@4bps=-20.106 (t=-1.3)
- category crypto: momentum: n=196 take=0.2653 net@4bps=-30.99 (t=-3.81); contrarian: n=182 take=0.3242 net@4bps=-23.924 (t=-2.36)
- category equity: momentum: n=216 take=0.3148 net@4bps=-50.205 (t=-2.13); contrarian: n=198 take=0.2828 net@4bps=-35.449 (t=-3.71)
- category index: momentum: n=13 take=0.1538 net@4bps=-53.135 (t=-2.2); contrarian: n=12 take=0.1667 net@4bps=-50.254 (t=-1.86)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15511 trades=21 take=0.1667 net=-47.767 (n=6)
  - SILVER-USD [commodity] spread=1.85 slip=0.91 thin=0.0 snaps=15511 trades=47 take=0.3 net=-20.45 (n=30)
  - WTIOIL-USD [commodity] spread=4.52 slip=2.32 thin=0.0 snaps=15512 trades=29 take=0.1667 net=-51.388 (n=12)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15511 trades=67 take=0.2857 net=-19.716 (n=42)
  - ETH-USD [crypto] spread=0.69 slip=0.41 thin=0.0 snaps=15511 trades=61 take=0.1944 net=-43.903 (n=36)
  - HYPE-USD [crypto] spread=3.25 slip=1.5 thin=0.0 snaps=15511 trades=98 take=0.3288 net=-23.725 (n=73)
  - SOL-USD [crypto] spread=2.47 slip=1.22 thin=0.0 snaps=15511 trades=71 take=0.2 net=-42.968 (n=45)
  - MU-USD [equity] spread=2.54 slip=2.1 thin=0.0 snaps=15212 trades=98 take=0.2879 net=-31.42 (n=66)
  - SKHY-USD [equity] spread=6.58 slip=3.2 thin=0.0 snaps=15028 trades=91 take=0.4068 net=-16.555 (n=59)
  - SKHYNIX-USD [equity] spread=6.75 slip=3.16 thin=0.0 snaps=14647 trades=94 take=0.3148 net=-117.637 (n=54)
  - SPCX-USD [equity] spread=0.73 slip=1.45 thin=0.0 snaps=15512 trades=60 take=0.2162 net=-38.959 (n=37)
  - NAS100-USD [index] spread=1.14 slip=0.68 thin=0.0 snaps=15512 trades=30 take=0.1667 net=-50.295 (n=12)
  - SP500-USD [index] spread=0.85 slip=0.56 thin=0.0 snaps=15511 trades=12 take=0.0 net=-87.216 (n=1)
- drift 5m: after a momentum signal the signed forward move is mean -0.076 bps (t=-0.22, n=6133); basis slope on next move 0.03052 (t=1.94, n=19940)
- drift 15m: after a momentum signal the signed forward move is mean -0.991 bps (t=-1.34, n=3137); basis slope on next move 0.00448 (t=0.1, n=7198)
- drift 60m: after a momentum signal the signed forward move is mean 1.404 bps (t=0.65, n=1106); basis slope on next move -0.46045 (t=-2.64, n=1864)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1088 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-16T03:33:24.780957+00:00
- estimated daily return on the capital tied up (reward only): median 9.618%, best 1069.519%; markets >= 0.5%/day: 117, >= 2%/day: 91
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$25.59 ret=897.608% cover=511.734 range=0.3105 over 6.11h n=17
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Will the total domestic gross for "Avengers: Doomsday" be less than $8 | pool=297 v=4.5c min=20 capital=$19 reward=$4.59 ret=281.727% cover=91.876 range=0.225 over 1.5h n=10
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Luigi Mangione be sentenced to between 25 and 40 years in federal | pool=250 v=4.5c min=20 capital=$19 reward=$2.63 ret=197.117% cover=52.605 range=0.215 over 3.0h n=18
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=35 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 8/12 markets; per day: trading -9.37 USD + reward +27.78 USD = +18.42 USD (median market 0.255, median return 0.000955)
  - trading alone, markets pooled per day: mean -9.37 USD/day (t=-1.05, worst day -62.47, 15 days) on 2017 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 16.87 USD/day = 61% of all reward): trading -3.74 + reward +10.92 = +7.18 USD/day over 11 markets
- touch: net positive in 8/12 markets; per day: trading -9.50 USD + reward +27.78 USD = +18.29 USD (median market 0.255, median return 0.000955)
  - trading alone, markets pooled per day: mean -9.50 USD/day (t=-1.09, worst day -62.47, 15 days) on 2017 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be less: 16.87 USD/day = 61% of all reward): trading -3.87 + reward +10.92 = +7.05 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be less t | n=200 reward=16.87 trade=-5.628784/-5.628784 worst=-45.057751 events=1147 days=14.0 inv_end=419.284
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.15 trade=4.575042/4.575042 worst=-21.3678 events=5745 days=14.0 inv_end=102.9224
  - Will the total domestic gross for "Avengers: Doomsday" be less | n=20 reward=4.39 trade=-0.653569/-0.653569 worst=-9.294924 events=57 days=14.0 inv_end=41.5214
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.63 trade=1.501442/1.501442 worst=-5.070708 events=5395 days=14.0 inv_end=86.0247
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.6089/1.6089 worst=-0.076114 events=580 days=14.0 inv_end=400.0
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.16 trade=0.199133/0.199133 worst=-17.561721 events=2987 days=14.0 inv_end=600.0
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.15 trade=0.0/0.0 worst=0.0 events=2847 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.12 trade=0.0/0.0 worst=0.0 events=680 days=14.0 inv_end=0.0
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.20 trade=-0.515476/-0.515476 worst=-4.130883 events=1221 days=14.0 inv_end=200.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.50 trade=-1.442816/-1.688031 worst=-45.823824 events=5770 days=14.0 inv_end=158.9959
- note: Replay of a fixed quoting policy on real taker trades, with the *current* reward pool and competition assumed for the whole window. strict = fills only when the price trades through our quote (pessimistic), touch = also at the quote (optimistic, first in queue). The window is too short to contain a resolution jump, the main tail risk of holding inventory in an event market, so a positive net is only a lead for a longer replay and a paper session.

## CLOB reward quoting: pre-registered forward test (H7; read-only, trading days after selection only)
- cohort of 10 markets selected 2026-12-11T03:44Z; full days evaluated: 4; verdict: collecting (4/14 full days)
- rule: ends in >= 45 days, pool 5..200 USD/day, 24h volume >= 500, |24h change| <= 0.03, mid 0.1..0.9, top 10 by estimated daily return, quote at 0.5 x max spread; reward = the estimate at selection, held constant (81.42 USD/day for the cohort)
- strict: trading pooled -46.92 USD/day (t=-0.87), net with reward +34.49 USD/day (t=0.64, worst day -126.31); markets net positive 10/10
- touch: trading pooled -47.81 USD/day (t=-0.89), net with reward +33.61 USD/day (t=0.63, worst day -126.31); markets net positive 10/10
- trade fetch: requests=10 errors=0 truncated markets=0 markets with trades=10/10
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Predict.fun FDV above $800M one day after launch? | reward=37.00 trade=-25.5248/-25.5248 events=395
  - Howard Lutnick out as Secretary of Commerce by March 31, 2027? | reward=0.11 trade=-0.0484/-0.0484 events=181
  - Will the Fed hike-hike-pause in the next three decisions (Dec- | reward=0.81 trade=-0.0176/-0.0176 events=56
  - Will Anthropic (ANT) guide 2027 revenue above $110B? | reward=0.29 trade=0.0745/0.0745 events=15
- note: a positive verdict only means the idea survived a frozen, forward, model-reward test; the reward is not re-measured and fills are bracketed, so the next step would be a live-book paper simulation, never money.
