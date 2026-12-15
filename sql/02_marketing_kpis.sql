-- 02_marketing_kpis.sql
-- Channel-level and daily marketing funnel performance metrics

-- Query 1: Channel Performance Summary (Full 8-Week Window)
WITH spend_agg AS (
    SELECT
        channel,
        SUM(impressions) AS impressions,
        SUM(clicks) AS clicks,
        ROUND(SUM(spend_usd), 2) AS spend_usd
    FROM campaigns_daily
    GROUP BY channel
),
user_agg AS (
    SELECT
        channel,
        COUNT(*) AS signups,
        SUM(trial_started) AS trials,
        SUM(converted) AS paid_users,
        SUM(CASE WHEN converted = 1 AND refunded = 0 THEN 1 ELSE 0 END) AS net_paid_users,
        ROUND(SUM(revenue_30d_usd), 2) AS revenue_30d_usd,
        ROUND(SUM(ltv_180d_est_usd), 2) AS ltv_180d_usd
    FROM users_ab_experiment
    GROUP BY channel
)
SELECT
    s.channel,
    s.impressions,
    s.clicks,
    ROUND(100.0 * s.clicks / NULLIF(s.impressions, 0), 2) AS ctr_pct,
    s.spend_usd,
    ROUND(s.spend_usd / NULLIF(s.clicks, 0), 2) AS cpc_usd,
    u.signups,
    u.trials,
    u.paid_users,
    u.net_paid_users,
    ROUND(100.0 * u.trials / NULLIF(u.signups, 0), 2) AS signup_to_trial_pct,
    ROUND(100.0 * u.paid_users / NULLIF(u.signups, 0), 2) AS signup_to_paid_cvr_pct,
    ROUND(s.spend_usd / NULLIF(u.net_paid_users, 0), 2) AS cac_usd,
    u.revenue_30d_usd,
    u.ltv_180d_usd,
    ROUND(u.ltv_180d_usd / NULLIF(u.net_paid_users, 0), 2) AS avg_ltv_usd,
    CASE WHEN s.spend_usd > 0 THEN ROUND(u.revenue_30d_usd / s.spend_usd, 2) ELSE NULL END AS roas_30d,
    CASE WHEN s.spend_usd > 0 THEN ROUND(u.ltv_180d_usd / s.spend_usd, 2) ELSE NULL END AS roas_180d,
    CASE WHEN s.spend_usd > 0 AND u.net_paid_users > 0
         THEN ROUND((u.ltv_180d_usd / u.net_paid_users) / (s.spend_usd / u.net_paid_users), 2)
         ELSE NULL END AS ltv_to_cac
FROM spend_agg s
JOIN user_agg u ON s.channel = u.channel
ORDER BY u.revenue_30d_usd DESC;

-- Query 2: Daily Marketing Spend & Revenue Trend
WITH daily_spend AS (
    SELECT
        campaign_date AS dt,
        ROUND(SUM(spend_usd), 2) AS spend_usd,
        SUM(impressions) AS impressions,
        SUM(clicks) AS clicks
    FROM campaigns_daily
    GROUP BY campaign_date
),
daily_users AS (
    SELECT
        signup_date AS dt,
        COUNT(*) AS signups,
        SUM(converted) AS conversions,
        ROUND(SUM(revenue_30d_usd), 2) AS revenue_30d_usd
    FROM users_ab_experiment
    GROUP BY signup_date
)
SELECT
    ds.dt,
    ds.spend_usd,
    ds.impressions,
    ds.clicks,
    COALESCE(du.signups, 0) AS signups,
    COALESCE(du.conversions, 0) AS conversions,
    COALESCE(du.revenue_30d_usd, 0.0) AS revenue_30d_usd,
    ROUND(COALESCE(du.revenue_30d_usd, 0.0) / NULLIF(ds.spend_usd, 0), 2) AS daily_roas
FROM daily_spend ds
LEFT JOIN daily_users du ON ds.dt = du.dt
ORDER BY ds.dt;
