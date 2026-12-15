-- 03_ab_test_analysis.sql
-- Experiment Readout Queries for EXP-2026-04_ONBOARDING_PAYWALL

-- Query 1: Overall Variant Performance + Guardrail Metrics
SELECT
    variant,
    COUNT(*) AS users,
    SUM(trial_started) AS trial_starts,
    ROUND(100.0 * AVG(trial_started), 2) AS trial_rate_pct,
    SUM(converted) AS conversions,
    ROUND(100.0 * AVG(converted), 3) AS cvr_pct,
    ROUND(AVG(revenue_30d_usd), 2) AS rpu_30d_usd,
    ROUND(SUM(revenue_30d_usd), 2) AS total_revenue_30d_usd,
    ROUND(100.0 * SUM(refunded) / NULLIF(SUM(converted), 0), 2) AS refund_rate_pct,
    ROUND(100.0 * AVG(retained_30d), 2) AS retention_30d_pct,
    ROUND(AVG(sessions_first_7d), 2) AS avg_sessions_7d
FROM users_ab_experiment
GROUP BY variant
ORDER BY variant;

-- Query 2: Daily Cumulative Conversion Rate by Variant (Novelty Effect Check)
WITH daily_arm AS (
    SELECT
        signup_date,
        variant,
        COUNT(*) AS n_users,
        SUM(converted) AS n_conv,
        SUM(revenue_30d_usd) AS rev
    FROM users_ab_experiment
    GROUP BY signup_date, variant
)
SELECT
    signup_date,
    variant,
    n_users,
    n_conv,
    SUM(n_users) OVER (PARTITION BY variant ORDER BY signup_date) AS cum_users,
    SUM(n_conv) OVER (PARTITION BY variant ORDER BY signup_date) AS cum_conv,
    ROUND(
        100.0 * SUM(n_conv) OVER (PARTITION BY variant ORDER BY signup_date)
        / NULLIF(SUM(n_users) OVER (PARTITION BY variant ORDER BY signup_date), 0),
        3
    ) AS cum_cvr_pct
FROM daily_arm
ORDER BY signup_date, variant;

-- Query 3: Segment Breakdown by Device and Channel
SELECT
    device,
    channel,
    variant,
    COUNT(*) AS users,
    SUM(converted) AS conversions,
    ROUND(100.0 * AVG(converted), 3) AS cvr_pct,
    ROUND(AVG(revenue_30d_usd), 2) AS rpu_30d_usd
FROM users_ab_experiment
GROUP BY device, channel, variant
ORDER BY device, channel, variant;
