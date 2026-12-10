# Perps-first allocation and data plan

**Status:** Paper/research only. This document defines the current configuration profile and the work still required before any live review. It is not a profitability claim or permission to trade.

## Priority

1. **Polymarket Perps is the primary research sleeve.** The separate isolated-margin Perps Paper engine remains the main simulated position engine.
2. **Event/Prediction markets are a small secondary sleeve.** They remain available for controlled experimentation, but their local budgets and market sampling are deliberately reduced.
3. **Global news remains a broad data source, not an automatic Perps entry signal.** Macro/security headlines can later be joined to instruments as a contextual feature only after timestamp, source quality, symbol relevance and out-of-sample value are independently measured.

## Paper exposure envelopes

The sample local Perps limits remain conservative:

| Perps Paper control | Configuration |
|---|---:|
| Initial simulated equity | USD 1,000 |
| Maximum leverage | 2x |
| Maximum notional per position | USD 25 |
| Maximum aggregate Perps notional | USD 75 |
| Maximum open Perps positions | 3 |
| Risk budget per trade | 0.25% of equity |
| Stop distance | 0.75% |
| Take-profit distance | 1.5% |
| Daily equity drawdown halt | 3% |
| Peak-to-current drawdown halt | 10% |
| Maximum spread | 20 bps |
| Maximum modeled entry impact | 50 bps |
| Maximum accepted market-data age | 15 seconds |

The separate Event/Prediction-market Paper engines use a smaller local envelope: USD 2 maximum position, USD 3 maximum open exposure, one open position, USD 2 daily loss limit for the polling PaperTrader, 0.5% risk per trade and 3% daily / 10% peak drawdown limits for the event-aware engine. The event market discovery sample is reduced to eight binary markets (sixteen outcome-token books) per poll.

The configured gross exposure ceilings sum to USD 81 (USD 75 Perps plus up to USD 3 in each of two separate Event Paper engines). That arithmetic suggests that Perps could account for about 92.6% of these local caps. **It is not an enforced portfolio allocation.** The shared coordinator and unified risk snapshot are still not called by both engine entry paths. The values in `PAPER_COMBINED_*` are target settings until that integration and its crash/concurrency tests are complete.

## Perps market-data coverage

The public collector archives the available instrument metadata, risk tiers, index price, Mark Price, last price, midpoint, open interest, current/next funding information, public fee schedule and bounded two-sided order-book depth. Funding settlement history is fetched from the public funding endpoint and stored separately.

Discovery now uses a rotating slice rather than repeatedly selecting the same lowest instrument IDs:

- Fifteen discovery instruments are fetched per 30-second poll by default.
- The cursor is stored in the worker's atomic status file and restored after restart.
- Open-position instruments are always fetched before the discovery slice and do not consume the discovery budget.
- If an open position has no fresh usable snapshot, the worker blocks all new entries for that cycle while continuing whatever risk-reducing position management the available data safely supports.
- The Control Center reports the current public universe size, selected discovery IDs, next cursor, number of distinct instruments present in the 14-day archive and an approximate historical coverage percentage.

The coverage percentage is a count of unique instruments observed in the retained history compared with the current public instrument list. It is not a guarantee that every instrument has a continuous or equally deep time series. A market can be absent, delisted or have incomplete/stale data.

## Research and signal policy

The current Perps momentum rule is an engineering baseline, not a validated trading edge. It should not be promoted merely because it produces trades in a replay. Continue to compare momentum with its contrarian mirror and simple non-directional baselines, and evaluate net results after taker fees, visible-book impact, funding and liquidation costs.

Required evidence before considering a strategy release:

- Chronological point-in-time replay with no future data leakage.
- Frozen-policy walk-forward folds with fresh Paper ledgers and enough closed trades in each fold.
- Positive net expectancy and profit factor after all modeled costs, with confidence intervals and per-symbol / per-regime breakdowns.
- Stress tests for stale/missing marks, funding gaps, widening spreads, shallow books, exchange outages, price gaps, partial fills and liquidation.
- A prospective forward Paper cohort that was not used to choose or tune the strategy.
- An independent risk and security review.

No automatic learning process may loosen leverage, size, stops, drawdown limits or execution gates based on in-sample performance.

## Remaining integration blockers

- The shared Paper admission coordinator and read-only combined risk snapshot are not wired into both Event and Perps entry paths. Thus the local caps above do not yet form one atomic cross-engine budget.
- The shared starting-capital baseline and combined peak-to-current drawdown ledger are not complete.
- The account supervisor is read-only and opt-in; no real account session has been authorized or connected by this task.
- Live release gates remain source-controlled as blocked. No credentials, signing, order submission or live deployment are part of this branch.

## Intended next implementation steps

1. Finish CI for the rotating Perps collector, persisted discovery cursor, historical coverage count, reduced Event budgets and Control Center.
2. Add Perps-specific data quality dashboards and diagnostics for Mark/Index basis, funding-rate history, open-interest changes, spread, depth and data age.
3. Build point-in-time feature joins for macro/news context to Perps instruments, initially read-only and without changing entry decisions.
4. Wire both Paper engines through the shared admission runtime, including a shared lock, immutable admission IDs, crash recovery and strict Paper/Live ledger isolation.
5. Collect prospective Paper evidence and perform independent legal, jurisdiction, security, account and operational review before even considering a separate live-release review.
