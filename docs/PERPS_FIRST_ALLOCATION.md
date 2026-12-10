# Perps-first research and allocation policy

**Mode:** Paper/research only. This policy does not authorize live execution, signing, account activation or deployment changes.

## Priority

Polymarket Perps is the primary research lane. Event/Prediction markets are retained as a small secondary Paper sleeve because binary event outcomes are harder to forecast consistently and expose the strategy to different event-resolution risks.

The Perps Paper engine remains isolated-margin only and keeps its existing limits: 2x maximum leverage, USD 25 maximum notional per position, USD 75 maximum aggregate Perps notional, three open positions, 0.25% equity risk per trade, 0.75% stop distance, 1.5% take-profit distance, 3% daily drawdown halt and 10% peak-to-current drawdown halt. These limits are not being increased as part of this coverage change.

The two Event Paper processes have separate local budgets, each configured for USD 1 maximum position, USD 2.50 maximum open exposure and two open positions. The event-aware engine also uses 0.5% risk per trade, 2% daily drawdown and 5% peak drawdown limits, and polls every 15 minutes. Event market discovery is capped at ten binary markets (twenty outcome-token books) per poll in the deployment profile.

**Important:** these are per-engine configuration limits, not a single portfolio-wide allocation. The shared admission monitor and unified risk snapshot are not yet wired into both entry transactions. Their sum must not be represented as an enforced combined budget or a guaranteed Perps/Event percentage split.

## Perps discovery and archive coverage

The public Perps provider ranks the currently available contracts by 24-hour traded volume, then open interest, and uses instrument ID as a deterministic tie-breaker. The bounded discovery window now rotates through that ranked list instead of repeatedly selecting only the first twenty instruments.

- Up to twenty new discovery instruments are sampled per 30-second polling cycle.
- Instruments with existing open Paper positions are fetched first and do not consume the discovery budget.
- The discovery cursor is saved in the worker's atomic status file and restored on restart.
- If a poll fails, the cursor advances by one bounded slice to avoid endlessly retrying one unavailable part of the list.
- The status reader validates the cursor and selected instrument IDs before exposing them.
- `/perps-market`, `/health` and the Control Center expose universe size, selected IDs, current/next offset, active rotation and the number of distinct instruments retained in the history database.

The displayed coverage percentage is a rough count of distinct instruments in retained history divided by the current public universe count. It does not prove continuous observations for every contract. The ranking can change between polls; rotation reduces permanent bias toward the first IDs but does not guarantee a stable order or equal data depth for all contracts.

## Data used for Perps research

The collector archives public instrument metadata and risk tiers, Mark Price, Index Price, last/mid price, open interest, 24-hour volume, funding rate, next funding time, published taker-fee schedules, liquidation-fee metadata and bounded two-sided order-book depth. Funding settlement history is stored with receipt timestamps so point-in-time studies can avoid using settlements that were not yet available at a historical decision time.

The read-only Perps funding study and market-structure diagnostics are research tools. The current Perps Paper momentum rule remains an engineering baseline, not a validated trading edge. It must not be described as profitable based on in-sample replay or descriptive statistics. The Perps entry engine does not yet use global news as an automatic trading signal; RSS/GDELT remain broad context data until a point-in-time, instrument-specific join is validated out of sample.

## Research acceptance criteria

Before any strategy is considered for a separate live-release review, it needs:

- Chronological point-in-time replay with no future data leakage.
- Frozen-policy walk-forward folds, each using a fresh Paper ledger.
- Net expectancy and profit-factor reporting after taker fees, depth impact, funding and liquidation costs, with confidence intervals and per-symbol / per-regime breakdowns.
- Stress tests for stale or missing marks, funding gaps, widening spreads, shallow books, partial fills, price gaps, feed outages and liquidation.
- A prospective Paper cohort that was not used to choose or tune the strategy.
- Independent risk, security, account-eligibility and jurisdiction review.

No automated tuning or learning loop may raise leverage, position size, exposure, drawdown limits or execution permissions based on in-sample performance.

## Remaining blockers

- Shared admission is observable but is not yet called atomically by both Event and Perps entry paths.
- A shared initial-capital ledger and true combined peak-to-current drawdown history are not yet complete.
- Current release gates remain source-controlled as blocked. No real credentials, signing, order submission, account activation or live deployment is part of this branch.
- A successful CI run verifies code and tests only; it does not establish a strategy edge, production uptime or readiness for real-money execution.
