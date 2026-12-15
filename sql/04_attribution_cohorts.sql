-- 04_attribution_cohorts.sql
-- Multi-Touch Attribution Modeling & Weekly Cohort Retention

-- Query 1: Multi-Touch Attribution Comparison (Last-Touch vs First-Touch vs Linear)
WITH attributed AS (
    SELECT
        channel,
        SUM(CASE WHEN touch_order = total_touches AND converted = 1 THEN 1.0 ELSE 0.0 END) AS last_touch_conv,
        SUM(CASE WHEN touch_order = total_touches THEN revenue_usd ELSE 0.0 END) AS last_touch_rev,
        SUM(CASE WHEN touch_order = 1 AND converted = 1 THEN 1.0 ELSE 0.0 END) AS first_touch_conv,
        SUM(CASE WHEN touch_order = 1 THEN revenue_usd ELSE 0.0 END) AS first_touch_rev,
        SUM(CASE WHEN converted = 1 THEN 1.0 / total_touches ELSE 0.0 END) AS linear_conv,
        SUM(revenue_usd / total_touches) AS linear_rev
    FROM touchpoints
    GROUP BY channel
),
spend_by_ch AS (
    SELECT channel, ROUND(SUM(spend_usd), 2) AS spend_usd
    FROM campaigns_daily
    GROUP BY channel
)
SELECT
    a.channel,
    s.spend_usd,
    ROUND(a.last_touch_conv, 1) AS last_touch_conv,
    ROUND(a.last_touch_rev, 2) AS last_touch_rev,
    ROUND(a.first_touch_conv, 1) AS first_touch_conv,
    ROUND(a.first_touch_rev, 2) AS first_touch_rev,
    ROUND(a.linear_conv, 1) AS linear_conv,
    ROUND(a.linear_rev, 2) AS linear_rev,
    CASE WHEN s.spend_usd > 0 THEN ROUND(a.last_touch_rev / s.spend_usd, 2) ELSE NULL END AS last_touch_roas,
    CASE WHEN s.spend_usd > 0 THEN ROUND(a.first_touch_rev / s.spend_usd, 2) ELSE NULL END AS first_touch_roas,
    CASE WHEN s.spend_usd > 0 THEN ROUND(a.linear_rev / s.spend_usd, 2) ELSE NULL END AS linear_roas
FROM attributed a
JOIN spend_by_ch s ON a.channel = s.channel
ORDER BY linear_rev DESC;

-- Query 2: Weekly Cohort Retention Matrix
SELECT
    cohort_week,
    week_number,
    COUNT(*) AS cohort_size,
    SUM(is_active) AS active_users,
    ROUND(100.0 * AVG(is_active), 2) AS retention_pct,
    ROUND(SUM(mrr_usd), 2) AS active_mrr_usd
FROM user_retention_weekly
GROUP BY cohort_week, week_number
ORDER BY cohort_week, week_number;

-- Query 3: Cohort Retention by Experiment Variant
SELECT
    u.variant,
    r.week_number,
    COUNT(*) AS users_observed,
    SUM(r.is_active) AS active_users,
    ROUND(100.0 * AVG(r.is_active), 2) AS retention_pct
FROM user_retention_weekly r
JOIN users_ab_experiment u ON r.user_id = u.user_id
GROUP BY u.variant, r.week_number
ORDER BY r.week_number, u.variant;
