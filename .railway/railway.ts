import { defineRailway, github, project, service, volume } from "railway/iac";

/**
 * Railway project definition for continuous paper and public Perps market-data workers.
 * Both workers are research-only; this IaC never enables account monitoring or live orders.
 * The source remains main so deployment consumes only code after the release branch is merged.
 *
 * Review with `railway config plan` before applying. This file defines
 * infrastructure, but does not deploy it until an authenticated user applies it.
 */
export default defineRailway(() => {
  const data = volume("polymarket-paper-data", {
    region: "europe-west4",
    sizeMB: 1024
  });

  const worker = service("polymarket-paper-bot", {
    source: github("shalevyakobov10-dev/polymarket_paper_bot", { branch: "main" }),
    // Railway auto-detects the repository-root Dockerfile.
    replicas: { "europe-west4": 1 },
    healthcheck: "/health",
    healthcheckTimeout: 300,
    volumeMounts: {
      "/app/data": data
    },
    env: {
      DATA_DIR: "/app/data",
      RAILWAY_DEPLOYMENT_DRAINING_SECONDS: "30",
      DRY_RUN: "true",
      LIVE_EXECUTION_ENABLED: "false",
      LIVE_TRADING_ENABLED: "false",
      LIVE_TRADING_ARMED: "false",
      ENABLE_USER_ORDER_MONITOR: "false",
      // Event/prediction-market Paper is intentionally a small secondary research sleeve.
      ENABLE_EVENT_PAPER_WORKER: "true",
      EVENT_PAPER_WORKER_STATUS_FILE: "/app/data/event_paper_worker_status.json",
      ENABLE_PERPS_MARKET_DATA_WORKER: "true",
      PERPS_MARKET_HISTORY_DB: "/app/data/perps_market_history.sqlite3",
      PERPS_MARKET_WORKER_STATUS_FILE: "/app/data/perps_market_worker_status.json",
      // Perps are the primary research market: scan a wider active universe while prioritizing open positions.
      PERPS_MARKET_LIMIT: "20",
      // Extra contracts sampled in rotation (equity, pre-IPO, commodity, index, the rest of crypto) so every
      // instrument accumulates history, not only the 20 most active ones.
      PERPS_ROTATING_SLOTS: "10",
      PERPS_BACKUP_DIRECTORY: "/app/data/perps_backups",
      PERPS_BACKUP_INTERVAL_HOURS: "6",
      PERPS_WORKER_MAX_CONSECUTIVE_FAILURES: "10",
      PERPS_WORKER_HEARTBEAT_TIMEOUT_SECONDS: "500",
      PERPS_BACKUP_RETAIN: "30",
      PERPS_POLL_INTERVAL_SECONDS: "30",
      PERPS_HISTORY_RETENTION_DAYS: "14",
      PERPS_FUNDING_RESEARCH_ENABLED: "true",
      PERPS_FUNDING_RESEARCH_INTERVAL_SECONDS: "3600",
      PERPS_FUNDING_RESEARCH_LOOKBACK_DAYS: "14",
      ENABLE_PERPS_PAPER_ENGINE: "true",
      PERPS_PAPER_DB: "/app/data/perps_paper.sqlite3",
      PERPS_PAPER_INITIAL_EQUITY: "1000",
      PERPS_PAPER_MAX_POSITION_NOTIONAL: "25",
      PERPS_PAPER_MAX_TOTAL_NOTIONAL: "75",
      PERPS_PAPER_MAX_OPEN_POSITIONS: "3",
      PERPS_PAPER_MAX_LEVERAGE: "2",
      PERPS_PAPER_RISK_PER_TRADE_PCT: "0.0025",
      PERPS_PAPER_STOP_LOSS_PCT: "0.0075",
      PERPS_PAPER_TAKE_PROFIT_PCT: "0.015",
      // Used only to migrate legacy Perps paper positions; new positions use public fee data.
      PERPS_PAPER_LEGACY_TAKER_FEE_RATE: "0.0005",
      PERPS_PAPER_LEGACY_LIQUIDATION_FEE_RATE: "0.01",
      PERPS_PAPER_MAX_SPREAD_BPS: "20",
      PERPS_PAPER_LOOKBACK_OBSERVATIONS: "10",
      PERPS_PAPER_MOMENTUM_THRESHOLD_BPS: "20",
      PERPS_PAPER_MIN_HISTORY_SPAN_SECONDS: "270",
      PERPS_PAPER_DAILY_DRAWDOWN_PCT: "0.03",
      PERPS_PAPER_MAXIMUM_DRAWDOWN_PCT: "0.10",
      PERPS_PAPER_MAX_ENTRY_IMPACT_BPS: "50",
      PERPS_PAPER_MAX_DATA_AGE_SECONDS: "15",
      PERPS_PAPER_FUNDING_SCHEDULE_GRACE_SECONDS: "60",
      PERPS_PAPER_MAX_POST_FUNDING_MARK_DELAY_SECONDS: "90",
      PAPER_MARKET_DATA_SOURCE: "live_clob",
      PAPER_DATABASE_PATH: "/app/data/offline_news_paper.sqlite3",
      MARKET_HISTORY_DATABASE_PATH: "/app/data/market_history.sqlite3",
      NEWS_LOG_PATH: "/app/data/offline_news_events.jsonl",
      PAPER_LIVE_MARKETS_LIMIT: "10",
      PAPER_GAMMA_PAGE_SIZE: "100",
      PAPER_POLL_SECONDS: "900",
      PAPER_EVENT_EVIDENCE_THRESHOLD: "0.75",
      NEWS_MINIMUM_PUBLISHERS: "2",
      PAPER_MIN_EVENT_CONSENSUS_RATIO: "0.75",
      PAPER_RISK_PER_TRADE_PCT: "0.0025",
      PAPER_MAX_DAILY_DRAWDOWN_PCT: "0.02",
      PAPER_MAX_PORTFOLIO_DRAWDOWN_PCT: "0.05",
      PAPER_MAX_SPREAD_BPS: "200",
      PAPER_MAX_ENTRY_IMPACT_BPS: "50",
      PAPER_AUTO_TUNE_ENABLED: "false",
      PAPER_AUTO_TUNE_MINIMUM_TRADES: "60",
      PAPER_AUTO_TUNE_INTERVAL_HOURS: "24",
      PAPER_BACKUP_DIRECTORY: "/app/data/backups",
      PAPER_BACKUP_RETAIN: "30",
      PAPER_BACKUP_INTERVAL_HOURS: "6",
      POLL_SECONDS: "60",
      NEWS_POLL_SECONDS: "300",
      GDELT_TOPICS_PER_POLL: "4",
      GDELT_MAX_RECORDS_PER_TOPIC: "75",
      GDELT_TIMESPAN: "1h",
      MODEL_LEARNING_POLL_SECONDS: "900",
      MODEL_EVALUATION_SECONDS: "21600",
      GAMMA_DISCOVERY_LIMIT: "400",
      MARKETS_TO_TRACK: "20",
      PAPER_STARTING_CASH: "25",
      PAPER_MAX_POSITION_USD: "1",
      PAPER_MAX_OPEN_EXPOSURE_USD: "2.5",
      PAPER_MAX_POSITION_EQUITY_PCT: "0.025",
      PAPER_MAX_OPEN_EXPOSURE_EQUITY_PCT: "0.05",
      PAPER_MAX_OPEN_POSITIONS: "2",
      PAPER_SIGNAL_DELTA: "0.03",
      PAPER_TAKE_PROFIT_PCT: "0.10",
      PAPER_STOP_LOSS_PCT: "0.10",
      PAPER_MAX_HOLD_HOURS: "24",
      PAPER_SLIPPAGE_RATE: "0.005",
      PAPER_FEE_RATE: "0.01",
      PAPER_DAILY_LOSS_LIMIT_USD: "1.25"
    }
  });

  return project("Polymarket Paper Bot", {
    resources: [worker, data]
  });
});
