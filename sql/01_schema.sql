-- PulseFlow Marketing & Growth Experimentation Warehouse Schema
-- Compatible with SQLite 3 (and easily portable to Postgres/Snowflake/BigQuery)

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS user_retention_weekly;
DROP TABLE IF EXISTS touchpoints;
DROP TABLE IF EXISTS users_ab_experiment;
DROP TABLE IF EXISTS campaigns_daily;

CREATE TABLE campaigns_daily (
    campaign_date   TEXT NOT NULL,
    channel         TEXT NOT NULL,
    campaign_name   TEXT NOT NULL,
    device          TEXT NOT NULL,
    impressions     INTEGER NOT NULL,
    clicks          INTEGER NOT NULL,
    spend_usd       REAL NOT NULL,
    PRIMARY KEY (campaign_date, channel, campaign_name, device)
);

CREATE TABLE users_ab_experiment (
    user_id             TEXT PRIMARY KEY,
    signup_date         TEXT NOT NULL,
    cohort_week         TEXT NOT NULL,
    channel             TEXT NOT NULL,
    device              TEXT NOT NULL,
    country             TEXT NOT NULL,
    experiment_id       TEXT NOT NULL,
    variant             TEXT NOT NULL CHECK (variant IN ('control', 'treatment')),
    trial_started       INTEGER NOT NULL CHECK (trial_started IN (0, 1)),
    converted           INTEGER NOT NULL CHECK (converted IN (0, 1)),
    revenue_30d_usd     REAL NOT NULL,
    ltv_180d_est_usd    REAL NOT NULL,
    refunded            INTEGER NOT NULL CHECK (refunded IN (0, 1)),
    retained_30d        INTEGER NOT NULL CHECK (retained_30d IN (0, 1)),
    sessions_first_7d   INTEGER NOT NULL
);

CREATE TABLE touchpoints (
    touch_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         TEXT NOT NULL,
    touch_order     INTEGER NOT NULL,
    total_touches   INTEGER NOT NULL,
    channel         TEXT NOT NULL,
    touch_date      TEXT NOT NULL,
    converted       INTEGER NOT NULL CHECK (converted IN (0, 1)),
    revenue_usd     REAL NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users_ab_experiment(user_id)
);

CREATE TABLE user_retention_weekly (
    user_id         TEXT NOT NULL,
    cohort_week     TEXT NOT NULL,
    week_number     INTEGER NOT NULL,
    is_active       INTEGER NOT NULL CHECK (is_active IN (0, 1)),
    mrr_usd         REAL NOT NULL,
    PRIMARY KEY (user_id, week_number),
    FOREIGN KEY (user_id) REFERENCES users_ab_experiment(user_id)
);

CREATE INDEX idx_campaigns_date_channel ON campaigns_daily(campaign_date, channel);
CREATE INDEX idx_users_variant_channel ON users_ab_experiment(variant, channel, device);
CREATE INDEX idx_touchpoints_user ON touchpoints(user_id);
CREATE INDEX idx_retention_cohort_week ON user_retention_weekly(cohort_week, week_number);
