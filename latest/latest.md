# Paper session (paper only, no orders)

- started: 2026-12-14T17:12:13+00:00
- finished: 2026-12-14T22:42:46.101021+00:00
- planned minutes: 330
- endpoints ok: 8/8
- run: https://github.com/shalevyakobov10-dev/polymarket_paper_bot/actions/runs/49343593559

## Recent reconciliations (operator actions on halted paper accounts)
- 2026-12-09T01:07:37.365695+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261209T010737Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T00:08:54.541773+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T000854Z-funding_mark_observation_missing.sqlite3
- 2026-12-14T13:00:25.133245+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T130025Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T14:00:31.172162+00:00: archived_halted_perps_paper_account (published_funding_settlement_missing) -> perps_paper.archived-20261214T140031Z-published_funding_settlement_missing.sqlite3
- 2026-12-14T17:14:25.394290+00:00: archived_halted_perps_paper_account (funding_mark_observation_missing) -> perps_paper.archived-20261214T171425Z-funding_mark_observation_missing.sqlite3

## Highlights (cumulative: paper state carries over between sessions)

### perps_paper
- equity: 998.9949441442269200000000000
- cash: 961.2587265106119200000000000
- open_positions: 3
- closed_positions: 10
- closed_net_pnl: -1.287977609388080000000000008
- halted: False
- halt_reason: None
- peak_drawdown_pct: 0.1034
- perf_closed_trades: 10
- perf_winning_trades: 2
- perf_losing_trades: 8
- perf_win_rate_pct: 20.00
- perf_profit_factor: 0.3754
- perf_net_expectancy_per_closed_trade: -0.128798
- perf_net_closed_pnl_after_fees_and_funding: -1.287977609388080000000000008
- perf_total_fees_paid: 0.2492965875
- perf_funding_paid: -0.00160797811192
- perf_out_of_sample_validated: False
- event_counts: CLOSED=10, ENTRY_BLOCKED=5523, FUNDING_SETTLED=15, NO_SIGNAL=434, PAPER_POSITION_OPENED=13
- entry_blocked_reasons: current_public_taker_fee_schedule_missing_or_stale=5372, max_open_positions=150, spread_too_wide=1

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
- snapshots_inserted_total: 7698
- history_rows: 422342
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
- updated_at: 2026-12-14T22:42:24.741357+00:00
- started_at: 2026-12-14T17:14:26.163325+00:00
- last_cycle_at: 2026-12-14T22:41:22.455301+00:00
- last_success_at: 2026-12-14T22:41:24.738470+00:00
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
- last_success_at: 2026-12-14T22:42:04.551451+00:00
- seconds_since_success: 41.5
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
- updated_at: 2026-12-14T22:42:04.547877+00:00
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
- last_heartbeat_at: 2026-12-14T22:42:45.033163+00:00
- last_success_at: 2026-12-14T22:42:45.030713+00:00
- last_error: None
- consecutive_failures: 0
- markets_in_last_snapshot: 13
- markets_with_fee_schedule: 4
- snapshots_inserted_total: 7698
- history_rows: 422342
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
- closed_trades: 438
- net_pnl_total: -22.8779
- gross_pnl_total: -11.7378
- entry_fees_total: 5.4614
- funding_total: 0.2198
- mean_net_per_trade: -0.05223
- stdev_net_per_trade: 0.38147
- t_stat_mean_net: -2.866
- mean_net_ci95_approx: [-0.08796, -0.01651]
- ci95_lower_above_zero: False
- win_rate_pct: 33.33
- avg_win: 0.3736
- avg_loss: -0.2652
- payoff_ratio: 1.409
- max_drawdown_of_closed_sequence: 23.7735
- median_hold_minutes: 43.9
- by_side: LONG: n=222 net=-14.3387 win%=32.9; SHORT: n=216 net=-8.5392 win%=33.8
- by_close_reason: stop_loss: n=291 net=-72.3725 win%=0.0; take_profit: n=147 net=49.4947 win%=99.3
- by_symbol: MU-USD: n=145 net=-8.3796 win%=35.9; SKHY-USD: n=122 net=-3.0213 win%=36.1; SKHYNIX-USD: n=92 net=-9.511 win%=25.0; SPCX-USD: n=79 net=-1.966 win%=34.2
- note: descriptive, in-sample; a mean whose 95% interval includes zero is not evidence of an edge, and slicing by symbol/reason multiplies false positives

## Walk-forward diagnostic (frozen policy, exploratory; paper only)
- window: most recent 50000 archived rows
- validation_state: insufficient_sample
- first_capture_at: 2026-12-13T10:26:52.441870+00:00
- last_capture_at: 2026-12-14T22:42:45.012988+00:00
- distinct_capture_timestamps: 50000
- aggregate: paper_entry_events=14, closed_trades=11, net_closed_pnl_after_fees_and_funding=1.679369820470280000000000007, profit_factor=2.750880733229814756561790293, minimum_sample_passed=False, all_folds_consistent=False
- fold 1: closed=2 net=-0.5027455800 pf=0.0000 dd%=0.0766 blocked=insufficient_closed_trades,nonpositive_net_pnl_after_fees_and_funding,profit_factor_not_above_one,positions_unresolved_at_test_window_end
- fold 2: closed=2 net=0.1281077087515300000000000008 pf=1.5466 dd%=0.0280 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- fold 3: closed=7 net=2.054007691718750000000000006 pf=10.2504 dd%=0.0063 blocked=insufficient_closed_trades,positions_unresolved_at_test_window_end
- note: exploratory consistency diagnostic of a frozen policy; not validation, not approval

## CLOB market structure, fee-aware (read-only snapshots; descriptive only)
- rounds: 2344 (failed 0), every 300.0s, 8 events / 160 books in the last round (8.8s)
- window: 2026-12-06T16:56:56.629523+00:00 .. 2026-12-14T22:42:24.360590+00:00
- complement_buy: observations=95175 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3469
- complement_sell: observations=95174 gross>0=0 net>0=0 best_touch_gross=0.00000 best_touch_net=-0.00100 max_edge_usd=0.00000 max_streak_min=0.0 fee_free_obs=3469
- set_buy: observations=2815 gross>0=3 net>0=1 best_touch_gross=0.00500 best_touch_net=0.00054 max_edge_usd=0.13827 max_streak_min=5.0 fee_free_obs=0
- set_sell: observations=2305 gross>0=161 net>0=4 best_touch_gross=0.00700 best_touch_net=0.00354 max_edge_usd=81.80923 max_streak_min=10.0 fee_free_obs=0
  - closest: set_sell net=0.00354 gross=0.00700 sets=23354.834942 edge_usd=81.809233 :: Fed Decision in January?
  - closest: set_sell net=0.00060 gross=0.00100 sets=18041.24 edge_usd=10.751677 :: Fed Decision in December?
  - closest: set_buy net=0.00054 gross=0.00500 sets=254.0 edge_usd=0.13827 :: Fed Decision in January?
  - closest: set_buy net=-0.00036 gross=0.00000 sets=0.0 edge_usd=0.0 :: Fed Decision in December?
  - closest: set_sell net=-0.00060 gross=0.00000 sets=0.0 edge_usd=0.0 :: AC Milan vs. Sunderland AFC
- spread[crypto_fees_v2]: books=22282 mean_spread=0.00471 mean_fee/share@mid=0.00043 mean_top5_depth_usd=2826.54
- spread[culture_fees]: books=9875 mean_spread=0.01018 mean_fee/share@mid=0.0005 mean_top5_depth_usd=2116.01
- spread[economics_fees]: books=10701 mean_spread=0.00337 mean_fee/share@mid=0.00055 mean_top5_depth_usd=218307.75
- spread[none]: books=3469 mean_spread=0.00894 mean_fee/share@mid=0.0 mean_top5_depth_usd=19436.41
- spread[politics_elections_fees]: books=32513 mean_spread=0.00181 mean_fee/share@mid=0.00151 mean_top5_depth_usd=7641.22
- spread[politics_fees]: books=1370 mean_spread=0.00397 mean_fee/share@mid=0.00044 mean_top5_depth_usd=1427.07
- spread[sports_fees_v3]: books=13552 mean_spread=0.11954 mean_fee/share@mid=0.00987 mean_top5_depth_usd=109868.47
- spread[tech_fees]: books=870 mean_spread=0.00961 mean_fee/share@mid=0.00874 mean_top5_depth_usd=9834.31
- spread[zero_fees]: books=542 mean_spread=0.0129 mean_fee/share@mid=0.0 mean_top5_depth_usd=6193.33
- skipped: book_missing_or_unusable=577, market_unusable=1248034, no_liquidity_on_a_leg=182709, set_augmented_event=14212, set_book_missing_or_unusable=6, set_incomplete_event=1007, token_budget=31261
- note: Descriptive snapshots of public books. A net-positive touch is not an executable opportunity (books move between reads, fills are partial, sell sides need inventory or an on-chain split/merge, gas ignored); look at persistence (max_streak_minutes) and visible depth (edge_usd). No claim of edge.

## Perps market structure study (archived history, read-only, in-sample)
- instruments: 13; rule: momentum 10 obs >= 20.0 bps, stop 0.75% / take 1.50%, notional $25, max spread 20 bps, max impact 50 bps
- overall momentum: trades=834 outcomes={'gap': 299, 'stop': 370, 'open_at_end': 11, 'take': 154} take_rate=0.2939 (zero-edge 0.3333, z=-1.92) gross_mean_bps=-12.844 slippage_bps=4.21 | net bps/trade fee 4bps: mean -25.051 t=-5.02 n=524; fee 5bps: mean -27.051 t=-5.42 n=524
- overall contrarian: trades=838 outcomes={'stop': 377, 'gap': 302, 'take': 147, 'open_at_end': 12} take_rate=0.2805 (zero-edge 0.3333, z=-2.56) gross_mean_bps=-16.142 slippage_bps=4.28 | net bps/trade fee 4bps: mean -28.423 t=-5.77 n=524; fee 5bps: mean -30.423 t=-6.18 n=524
- category commodity: momentum: n=60 take=0.2833 net@4bps=-24.074 (t=-1.68); contrarian: n=69 take=0.2899 net@4bps=-25.51 (t=-1.9)
- category crypto: momentum: n=217 take=0.2581 net@4bps=-31.699 (t=-4.23); contrarian: n=196 take=0.301 net@4bps=-23.412 (t=-2.84)
- category equity: momentum: n=230 take=0.3348 net@4bps=-18.124 (t=-2.3); contrarian: n=237 take=0.27 net@4bps=-31.596 (t=-4.33)
- category index: momentum: n=17 take=0.2353 net@4bps=-37.36 (t=-1.48); contrarian: n=22 take=0.1818 net@4bps=-48.01 (t=-2.38)
- per instrument (cost = median spread bps / median $-notional entry slippage bps; momentum net at the first fee level):
  - GOLD-USD [commodity] spread=0.27 slip=0.26 thin=0.0 snaps=15500 trades=25 take=0.1 net=-66.867 (n=10)
  - SILVER-USD [commodity] spread=1.87 slip=0.91 thin=0.0 snaps=15499 trades=52 take=0.4 net=2.674 (n=35)
  - WTIOIL-USD [commodity] spread=4.31 slip=2.22 thin=0.0 snaps=15500 trades=31 take=0.1333 net=-57.958 (n=15)
  - BTC-USD [crypto] spread=0.21 slip=0.11 thin=0.0 snaps=15499 trades=71 take=0.2826 net=-21.937 (n=46)
  - ETH-USD [crypto] spread=0.68 slip=0.35 thin=0.0 snaps=15499 trades=68 take=0.2326 net=-37.014 (n=43)
  - HYPE-USD [crypto] spread=3.24 slip=1.57 thin=0.0 snaps=15499 trades=99 take=0.2838 net=-26.774 (n=74)
  - SOL-USD [crypto] spread=2.72 slip=1.23 thin=0.0 snaps=15499 trades=80 take=0.2222 net=-42.531 (n=54)
  - MU-USD [equity] spread=2.55 slip=2.21 thin=0.0 snaps=15092 trades=106 take=0.3333 net=-20.023 (n=72)
  - SKHY-USD [equity] spread=6.4 slip=3.13 thin=0.0 snaps=15083 trades=98 take=0.371 net=-9.22 (n=62)
  - SKHYNIX-USD [equity] spread=6.75 slip=3.27 thin=0.0 snaps=14831 trades=92 take=0.3333 net=-22.456 (n=54)
  - SPCX-USD [equity] spread=0.73 slip=1.46 thin=0.0 snaps=15499 trades=65 take=0.2857 net=-22.442 (n=42)
  - NAS100-USD [index] spread=0.77 slip=0.68 thin=0.0 snaps=15500 trades=34 take=0.2667 net=-30.312 (n=15)
  - SP500-USD [index] spread=0.7 slip=0.43 thin=0.0 snaps=15500 trades=13 take=0.0 net=-90.221 (n=2)
- drift 5m: after a momentum signal the signed forward move is mean 0.335 bps (t=0.92, n=6338); basis slope on next move 0.0517 (t=3.53, n=19968)
- drift 15m: after a momentum signal the signed forward move is mean -0.305 bps (t=-0.38, n=3243); basis slope on next move 0.00651 (t=0.15, n=7216)
- drift 60m: after a momentum signal the signed forward move is mean 1.615 bps (t=0.68, n=1113); basis slope on next move -0.26184 (t=-1.37, n=1853)
- cells read: 78; flagged (|t|>=3): drift/5m/basis_slope: t=3.53, mean=0.0517, n=19968
- note: Descriptive and in-sample over a few days of archived snapshots, without latency, sizing limits or funding. Many cells are read at once, so only |t| >= 3 is flagged and a flag is a lead to test on new data, not evidence of an edge. Net results already include measured spread/book slippage and the stated taker fees.

## CLOB liquidity rewards, estimated yield of a minimum-size two-sided quote (read-only; model-based)
- rounds=918 (failed 0), markets scored=150, quote at 0.5 x max spread from the midpoint; samples 2026-12-08T13:49:22.277765+00:00 -> 2026-12-14T22:42:24.340361+00:00
- estimated daily return on the capital tied up (reward only): median 13.892%, best 1570.681%; markets >= 0.5%/day: 120, >= 2%/day: 101
- skipped: book_unavailable=1, one_sided_or_crossed_book=25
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
- trade fetch: requests=31 errors=0 truncated markets=0 markets with trades=12/12
- strict: net positive in 6/12 markets; per day: trading -8.09 USD + reward +7.80 USD = -0.29 USD (median market -0.1053, median return -0.00094)
  - trading alone, markets pooled per day: mean -8.09 USD/day (t=-0.97, worst day -100.25, 15 days) on 3072 USD tied up
  - without the biggest reward estimate (Will Spider-Man: Brand New Day be the top grossing movie of : 2.56 USD/day = 33% of all reward): trading -0.77 + reward +5.23 = +4.46 USD/day over 11 markets
- touch: net positive in 6/12 markets; per day: trading -8.91 USD + reward +7.80 USD = -1.11 USD (median market -0.1463, median return -0.001166)
  - trading alone, markets pooled per day: mean -8.91 USD/day (t=-1.05, worst day -100.25, 15 days) on 3072 USD tied up
  - without the biggest reward estimate (Will Spider-Man: Brand New Day be the top grossing movie of : 2.56 USD/day = 33% of all reward): trading -1.60 + reward +5.23 = +3.64 USD/day over 11 markets
- top by strict net (min size, USD/day: reward | trading strict / touch | worst strict day | trades):
  - Will there be no change in Fed interest rates after the Januar | n=200 reward=0.17 trade=3.575297/3.575297 worst=-15.330005 events=5306 days=14.0 inv_end=143.6804
  - Will Anthropic (ANT) 2027 revenue be above $140B? | n=200 reward=0.95 trade=1.423766/1.423766 worst=-0.72893 events=166 days=14.0 inv_end=116.03
  - Will Anthropic (ANT) 2027 revenue be above $160B? | n=200 reward=0.49 trade=1.408234/1.408234 worst=-0.28287 events=110 days=14.0 inv_end=297.07
  - Will Jon Ossoff win the 2028 Democratic presidential nominatio | n=200 reward=0.15 trade=1.604242/1.604242 worst=-0.076114 events=575 days=14.0 inv_end=400.0
  - Steelers vs. Jaguars | n=1000 reward=0.15 trade=0.134389/0.134389 worst=-0.493276 events=564 days=14.0 inv_end=106.4
  - Will J.D. Vance win the 2028 Republican presidential nominatio | n=200 reward=0.21 trade=0.0/0.0 worst=0.0 events=737 days=14.0 inv_end=0.0
  - Will the Fed increase interest rates by 25 bps after the Janua | n=200 reward=0.78 trade=-1.200975/-2.023975 worst=-47.204941 events=5375 days=14.0 inv_end=372.8566
  - Will Anthropic (ANT) 2027 revenue be above $180B? | n=200 reward=0.48 trade=-0.986667/-0.986667 worst=-12.380664 events=103 days=14.0 inv_end=96.83
  - Will Anthropic (ANT) 2027 revenue be above $120B? | n=200 reward=0.49 trade=-0.99589/-0.99589 worst=-6.44535 events=105 days=14.0 inv_end=555.97
  - Will Anthropic (ANT) 2027 revenue be above $100B? | n=200 reward=0.10 trade=-0.806691/-0.806691 worst=-15.962034 events=187 days=14.0 inv_end=144.3538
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
