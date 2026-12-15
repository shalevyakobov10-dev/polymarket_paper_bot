# Paper session (paper only, no orders)

- started: 2026-12-15T16:16:39+00:00
- finished: 2026-12-15T21:47:02.665470+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49584916707

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3
- 2026-12-15T16:18:44.365091+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261215T161844Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 999.8944304775594700000000000
- cash: 962.3274473837572700000000000
- open_positions: 3
- closed_positions: 11
- closed_net_pnl: -0.1788033232427300000000000110
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.0248
- perf_closed_trades: 11
- perf_winning_trades: 4
- perf_losing_trades: 7
- perf_win_rate_pct: 36.36
- perf_profit_factor: 0.8913
- perf_net_expectancy_per_closed_trade: -0.016255
- perf_net_closed_pnl_after_fees_and_funding: -0.1788033232427300000000000110
- perf_total_fees_paid: 0.2735845420
- perf_funding_paid: -0.00049321875727
- perf_out_of_sample_validated: False
- event_counts: CLOSED=11, ENTRY_BLOCKED=5679, FUNDING_SETTLED=13, NO_SIGNAL=457, PAPER_POSITION_OPENED=14
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5535, max_open_positions=144

### event_paper_portfolio
- equity: 99.93687772
- cash: 98.05885652
- open_positions: 1
- closed_trades: 2
- realized_pnl: 0.05885652
- unrealized_pnl: -0.1219788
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
- markets_loaded_last_cycle: 5
- opened_last_cycle: 0
- closed_last_cycle: 0
- event_order_journal_present: False
- evaluation_status: insufficient_sample

### perps_market_data
- worker_state: healthy
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7833
- history_rows: 446621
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
- updated_at: 2026-12-15T21:46:34.721627+00:00
- started_at: 2026-12-15T16:18:44.970300+00:00
- last_cycle_at: 2026-12-15T21:46:02.248856+00:00
- last_success_at: 2026-12-15T21:46:04.720339+00:00
- cycles: 66
- consecutive_failures: 0
- total_failures: 0
- retry_delay_seconds: 0.0
- markets_loaded_last_cycle: 5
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
- last_success_at: 2026-12-15T21:46:32.506136+00:00
- seconds_since_success: 30.2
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
- updated_at: 2026-12-15T21:46:32.502926+00:00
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
- last_heartbeat_at: 2026-12-15T21:46:41.733667+00:00
- last_success_at: 2026-12-15T21:46:41.731164+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7833
- history_rows: 446621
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
- closed_trades: 475
- net_pnl_total: -25.7982
- gross_pnl_total: -13.7353
- entry_fees_total: 5.9231
- funding_total: 0.2205
- mean_net_per_trade: -0.05431
- stdev_net_per_trade: 0.37391
- t_stat_mean_net: -3.166
- mean_net_ci95_approx: [-0.08794, -0.02069]
- ci95_lower_above_zero: False
- win_rate_pct: 32.84
- avg_win: 0.3726
- avg_loss: -0.2631
- payoff_ratio: 1.416
- max_drawdown_of_closed_sequence: 27.3884
- median_hold_minutes: 44.7
- by_side: LONG: n=241 net=-17.0118 win%=31.5; SHORT: n=234 net=-8.7865 win%=34.2
- by_close_reason: stop_loss: n=318 net=-78.8753 win%=0.0; take_profit: n=157 net=53.0771 win%=99.4
- by_symbol: MU-USD: n=157 net=-8.9126 win%=35.7; SKHY-USD: n=134 net=-3.504 win%=35.8; SKHYNIX-USD: n=102 net=-10.7614 win%=24.5; SPCX-USD: n=82 net=-2.6202 win%=32.9
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-14T09:23:06.083860+00:00
- last_capture_at: 2026-12-15T21:46:41.716796+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=11, closed_trades=10, net_closed_pnl_after_fees_and_funding=0.630695840631419999999999999, profit_factor=1.494479484866320981120290824, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=4 net=0.3905827369615999999999999987 pf=1.8056 dd%=0.1066 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- fold 2: closed=3 net=1.03077531848232 pf=None dd%=0.0001 blocked=insufficient_closed_trades,profit_factor_not_above_one
- fold 3: closed=3 net=-0.79066221481250 pf=0.0000 dd%=0.1269 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2612 (failed 0), every 300.0s, 4 events / 160 books in the last round (8.9s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-15T21:46:43.306390+00:00
- complement_buy: observations=109457 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- complement_sell: observations=109456 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3830
- set_buy: observations=3106 gross>0=8 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2577 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=33156 mean_spread=0.00454 mean_fee/share@mid=0.00046 mean_top5_depth_usd=2845.76
- spread[culture_fees]: books=10235 mean_spread=0.01023 mean_fee/share@mid=0.00054 mean_top5_depth_usd=2973.34
- spread[economics_fees]: books=12044 mean_spread=0.00351 mean_fee/share@mid=0.00057 mean_top5_depth_usd=226734.18
- spread[none]: books=3830 mean_spread=0.00861 mean_fee/share@mid=0.0 mean_top5_depth_usd=17705.36
- spread[politics_elections_fees]: books=32621 mean_spread=0.00182 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7669.3
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=14735 mean_spread=0.11082 mean_fee/share@mid=0.00928 mean_top5_depth_usd=101690.33
- spread[tech_fees]: books=923 mean_spread=0.0108 mean_fee/share@mid=0.00852 mean_top5_depth_usd=9714.25
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=583, market_unusable=1374214, no_liquidity_on_a_leg=196882, set_augmented_event=16018, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=35370
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=802 outcomes={'stop': 355, 'gap': 299, 'open_at_end': 13, 'take': 135} take_rate=0.2755 (zero-edge 0.3333, z=-2.72) gross_mean_bps=-16.753 slippage_bps=4.29 | net bps/trade fee 4bps: mean -29.046 t=-5.79 n=490; fee 5bps: mean -31.046 t=-6.19 n=490
- overall contrarian: trades=785 outcomes={'gap': 305, 'stop': 322, 'open_at_end': 13, 'take': 145} take_rate=0.3105 (zero-edge 0.3333, z=-1.05) gross_mean_bps=-9.263 slippage_bps=4.58 | net bps/trade fee 4bps: mean -21.841 t=-4.12 n=467; fee 5bps: mean -23.841 t=-4.5 n=467
- category commodity: momentum: n=50 take=0.26 net@4bps=-28.05 (t=-1.84); contrarian: n=58 take=0.3276 net@4bps=-15.874 (t=-1.05)
- category crypto: momentum: n=202 take=0.2624 net@4bps=-28.388 (t=-3.74); contrarian: n=183 take=0.3224 net@4bps=-19.436 (t=-2.26)
- category equity: momentum: n=222 take=0.2973 net@4bps=-28.538 (t=-3.66); contrarian: n=210 take=0.3048 net@4bps=-23.447 (t=-2.95)
- category index: momentum: n=16 take=0.1875 net@4bps=-47.522 (t=-2.0); contrarian: n=16 take=0.1875 net@4bps=-49.906 (t=-2.23)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.27 thin=0.0 snaps=15477 trades=22 take=0.1429 net=-54.253 (n=7)
  - SILVER-USD [commodity] spread=1.83 slip=0.89 thin=0.0 snaps=15477 trades=48 take=0.3226 net=-13.1 (n=31)
  - WTIOIL-USD [commodity] spread=4.45 slip=2.32 thin=0.0 snaps=15477 trades=29 take=0.1667 net=-51.388 (n=12)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15477 trades=67 take=0.2857 net=-21.039 (n=42)
  - ETH-USD [crypto] spread=0.69 slip=0.34 thin=0.0 snaps=15477 trades=64 take=0.2051 net=-41.172 (n=39)
  - HYPE-USD [crypto] spread=3.22 slip=1.49 thin=0.0 snaps=15477 trades=99 take=0.3108 net=-18.721 (n=74)
  - SOL-USD [crypto] spread=2.49 slip=1.22 thin=0.0 snaps=15477 trades=73 take=0.2128 net=-39.568 (n=47)
  - MU-USD [equity] spread=2.47 slip=2.12 thin=0.0 snaps=15320 trades=102 take=0.2754 net=-34.539 (n=69)
  - SKHY-USD [equity] spread=6.56 slip=3.25 thin=0.0 snaps=15126 trades=93 take=0.3729 net=-10.76 (n=59)
  - SKHYNIX-USD [equity] spread=6.72 slip=3.29 thin=0.0 snaps=14784 trades=96 take=0.2963 net=-33.036 (n=54)
  - SPCX-USD [equity] spread=0.73 slip=1.43 thin=0.0 snaps=15477 trades=63 take=0.225 net=-38.339 (n=40)
  - NAS100-USD [index] spread=1.13 slip=0.68 thin=0.0 snaps=15477 trades=32 take=0.2143 net=-41.938 (n=14)
  - SP500-USD [index] spread=0.84 slip=0.56 thin=0.0 snaps=15477 trades=14 take=0.0 net=-86.609 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean -0.186 bps (t=-0.53, n=6209); basis slope on next move 0.02483 (t=1.59, n=19956)
- drift 15m: after a momentum signal the signed forward move is mean -0.922 bps (t=-1.25, n=3176); basis slope on next move -0.03129 (t=-0.69, n=7206)
- drift 60m: after a momentum signal the signed forward move is mean 1.846 bps (t=0.86, n=1116); basis slope on next move -0.16595 (t=-1.06, n=1856)
- cells read: 78; flagged (|t|>=3): none
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=1054 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-15T21:46:43.329532+00:00
- estimated daily return on the capital tied up (reward only): median 11.090%, best 1069.519%; markets >= 0.5%/day: 117, >= 2%/day: 93
- skipped: book_unavailable=1, one_sided_or_crossed_book=26
- top markets (pool $/day, max spread, min size, capital, reward $/day, return/day, reward per share vs the 24h price move, observed mid range over the window):
  - Will "The Hunger Games: Sunrise on the Reaping" 3rd Weekend Box Office | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=4000.0 range=0.0 over 0.17h n=2
  - Will "The Murder of JonBenét Ramsey: Limited Series" be the top US Net | pool=200 v=6.5c min=20 capital=$19 reward=$200.00 ret=1069.519% cover=66.225 range=0.149 over 5.86h n=12
  - Will "Bad Day" be the top global Netflix movie this week? | pool=200 v=6.5c min=20 capital=$19 reward=$11.61 ret=1010.259% cover=20.74 range=0.1475 over 2.86h n=17
  - Will Coventry City FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$33.36 ret=324.788% cover=0.161 range=0.2025 over 0.17h n=2
  - Will Coventry City FC vs. Aston Villa FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$28.71 ret=219.237% cover=0.145 range=0.185 over 0.83h n=6
  - Will Aston Villa FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$384.94 ret=192.663% cover=0.778 range=0.3815 over 1.0h n=7
  - Will Sunderland AFC vs. Nottingham Forest FC end in a draw? | pool=6300 v=2.5c min=1000 capital=$975 reward=$480.33 ret=188.963% cover=0.801 range=0.71 over 1.67h n=11
  - Will Sunderland AFC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$299.72 ret=185.787% cover=1.441 range=0.5825 over 1.67h n=11
  - Will Nottingham Forest FC win on 2026-12-13? | pool=6300 v=2.5c min=1000 capital=$975 reward=$365.75 ret=183.830% cover=0.926 range=0.47 over 1.67h n=11
  - Spread: Aston Villa FC (-1.5) | pool=3600 v=2.5c min=1000 capital=$975 reward=$70.75 ret=129.764% cover=0.103 range=0.595 over 1.33h n=9
- note: A model-based upper bound on reward income for a minimum-size two-sided quote that rests all day: it ignores fills, inventory loss and adverse selection, and the competitor score is taken from the aggregated visible book (conservative for share, optimistic for uptime). It says where rewards are large relative to capital, not that quoting is profitable; that needs a paper simulation against the real trade flow.

## CLOB reward-quoting backtest on the real trade tape (read-only; fixed policy, bracketed fills)
- window=14 days, markets=12 (>= 50 trades: 12), quote at 0.5 x max spread
- trade fetch: requests=43 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 7/12 markets; per day: trading -20.15 USD + reward +45.69 USD = +25.54 USD (median market 0.1731, median return 0.000762)
  - trading alone, markets pooled per day: mean -20.15 USD/day (t=-1.34, worst day -167.77, 15 days) on 2324 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 42.54 USD/day = 93% of all reward): trading -16.81 + reward +3.15 = -13.67 USD/day over 11 markets
- touch: net positive in 7/12 markets; per day: trading -20.86 USD + reward +45.69 USD = +24.83 USD (median market 0.1731, median return 0.000762)
  - trading alone, markets pooled per day: mean -20.86 USD/day (t=-1.38, worst day -167.77, 15 days) on 2324 USD tied up
  - without the biggest reward estimate (Will "Avengers: Doomsday" Opening Weekend Box Office be betw: 42.54 USD/day = 93% of all reward): trading -17.53 + reward +3.15 = -14.38 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will "Avengers: Doomsday" Opening Weekend Box Office be betwee | n=200 reward=42.54 trade=-3.336687/-3.336687 worst=-85.151385 events=612 days=14.0 inv_end=346.8428
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.37 trade=4.032067/4.032067 worst=-15.330005 events=5772 days=14.0 inv_end=143.6804
  - Will David Lisnard win the 2027 French presidential election? | n=300 reward=0.30 trade=1.581052/1.581052 worst=-17.561721 events=2954 days=14.0 inv_end=600.0
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.12 trade=1.606258/1.606258 worst=-0.076114 events=580 days=14.0 inv_end=400.0
  - Jensen Huang announced resignation or removal again by Decembe | n=200 reward=0.09 trade=0.8556/0.8556 worst=-5.070708 events=5123 days=14.0 inv_end=86.0247
  - Will Marine Le Pen win the 2027 French presidential election? | n=300 reward=0.17 trade=0.0/0.0 worst=0.0 events=2909 days=14.0 inv_end=0.0
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.17 trade=0.0/0.0 worst=0.0 events=687 days=14.0 inv_end=0.0
  - Will Marco Rubio win the 2028 Republican presidential nominati | n=200 reward=0.16 trade=-0.517824/-0.517824 worst=-4.130883 events=1230 days=14.0 inv_end=200.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.36 trade=-1.614598/-2.437598 worst=-46.682813 events=5751 days=14.0 inv_end=167.6166
  - Will the average Ornn H200 rental price in December 2026 be ab | n=50 reward=0.46 trade=-4.893467/-4.781134 worst=-16.55641 events=1691 days=14.0 inv_end=116.1659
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
