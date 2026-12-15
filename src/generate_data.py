"""
Synthetic Marketing Analytics & A/B Experiment Data Generator for PulseFlow.

Generates a realistic 8-week (56-day) B2C subscription funnel dataset across
5 marketing channels and 2 device types, with a randomized 50/50 user-level
A/B test (EXP-2026-04: Personalized Onboarding + Annual Plan Anchor),
multi-touch attribution journeys, and weekly cohort retention tracking.
"""

from __future__ import annotations

import datetime as dt
import math
import os
import random
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCHEMA_PATH = BASE_DIR / "sql" / "01_schema.sql"
DB_PATH = BASE_DIR / "data" / "marketing_analytics.db"

START_DATE = dt.date(2026, 9, 7)  # Monday
NUM_DAYS = 56
TOTAL_USERS = 24_000
EXPERIMENT_ID = "EXP-2026-04_ONBOARDING_PAYWALL"

CHANNELS = [
    {
        "name": "Paid Search",
        "campaigns": ["Search_Brand_Exact", "Search_NonBrand_Intent"],
        "traffic_share": 0.25,
        "daily_spend_mean": 780.0,
        "cpc_mean": 1.45,
        "ctr_mean": 0.048,
        "base_trial_rate": 0.56,
        "base_cvr": 0.105,
        "treatment_lift": 0.011,
        "first_touch_weight": 0.16,
    },
    {
        "name": "Paid Social",
        "campaigns": ["Meta_Prospecting_Video", "TikTok_UGC_Hooks"],
        "traffic_share": 0.34,
        "daily_spend_mean": 920.0,
        "cpc_mean": 0.85,
        "ctr_mean": 0.017,
        "base_trial_rate": 0.44,
        "base_cvr": 0.064,
        "treatment_lift": 0.023,
        "first_touch_weight": 0.46,
    },
    {
        "name": "Email / CRM",
        "campaigns": ["CRM_Nurture_Drip", "CRM_Winback_Promo"],
        "traffic_share": 0.13,
        "daily_spend_mean": 110.0,
        "cpc_mean": 0.24,
        "ctr_mean": 0.062,
        "base_trial_rate": 0.62,
        "base_cvr": 0.118,
        "treatment_lift": 0.012,
        "first_touch_weight": 0.06,
    },
    {
        "name": "Organic Search",
        "campaigns": ["SEO_Comparison_Guides", "SEO_Core_Landing"],
        "traffic_share": 0.18,
        "daily_spend_mean": 0.0,
        "cpc_mean": 0.0,
        "ctr_mean": 0.054,
        "base_trial_rate": 0.52,
        "base_cvr": 0.088,
        "treatment_lift": 0.014,
        "first_touch_weight": 0.23,
    },
    {
        "name": "Affiliate",
        "campaigns": ["Creator_Newsletter_Sponsor", "Partner_Review_Sites"],
        "traffic_share": 0.10,
        "daily_spend_mean": 290.0,
        "cpc_mean": 0.95,
        "ctr_mean": 0.026,
        "base_trial_rate": 0.50,
        "base_cvr": 0.082,
        "treatment_lift": 0.015,
        "first_touch_weight": 0.09,
    },
]

COUNTRIES = [("US", 0.58), ("UK", 0.16), ("CA", 0.12), ("DE", 0.08), ("AU", 0.06)]
DEVICES = [("Mobile", 0.64), ("Desktop", 0.36)]


def weighted_choice(rng: random.Random, options: list[tuple[str, float]]) -> str:
    r = rng.random()
    cum = 0.0
    for val, w in options:
        cum += w
        if r <= cum:
            return val
    return options[-1][0]


def clamp(val: float, low: float, high: float) -> float:
    return max(low, min(high, val))


def generate_database(seed: int = 42) -> None:
    rng = random.Random(seed)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

    # 1. Daily campaign performance rows
    campaign_rows = []
    for day_idx in range(NUM_DAYS):
        cur_date = START_DATE + dt.timedelta(days=day_idx)
        weekday = cur_date.weekday()  # 0=Mon..6=Sun
        # Gentle weekly seasonality + mild upward trend over 8 weeks
        day_mult = (1.08 if weekday in (1, 2, 3) else (0.88 if weekday in (5, 6) else 1.0)) * (
            1.0 + 0.002 * day_idx
        )

        for ch in CHANNELS:
            for camp_idx, camp_name in enumerate(ch["campaigns"]):
                camp_share = 0.55 if camp_idx == 0 else 0.45
                for dev, dev_share in DEVICES:
                    noise = rng.gauss(1.0, 0.07)
                    spend = max(
                        0.0,
                        round(ch["daily_spend_mean"] * camp_share * dev_share * day_mult * noise, 2),
                    )
                    if spend > 0:
                        cpc = max(0.15, ch["cpc_mean"] * (0.92 if dev == "Mobile" else 1.12) * rng.gauss(1.0, 0.05))
                        clicks = max(10, int(round(spend / cpc)))
                    else:
                        # Organic / zero-ad-spend channel traffic
                        clicks = max(
                            40,
                            int(round(460 * camp_share * dev_share * day_mult * rng.gauss(1.0, 0.08))),
                        )
                    ctr = clamp(ch["ctr_mean"] * (1.05 if dev == "Mobile" else 0.94) * rng.gauss(1.0, 0.06), 0.005, 0.15)
                    impressions = max(clicks, int(round(clicks / ctr)))
                    campaign_rows.append(
                        (
                            cur_date.isoformat(),
                            ch["name"],
                            camp_name,
                            dev,
                            impressions,
                            clicks,
                            spend,
                        )
                    )

    conn.executemany(
        """
        INSERT INTO campaigns_daily
        (campaign_date, channel, campaign_name, device, impressions, clicks, spend_usd)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        campaign_rows,
    )

    # 2. Users + A/B test + multi-touch journeys + weekly retention
    channel_weights = [(c["name"], c["traffic_share"]) for c in CHANNELS]
    channel_map = {c["name"]: c for c in CHANNELS}
    first_touch_weights = [(c["name"], c["first_touch_weight"]) for c in CHANNELS]

    user_rows = []
    touch_rows = []
    retention_rows = []

    for i in range(1, TOTAL_USERS + 1):
        user_id = f"USR-{i:06d}"
        day_idx = int((i - 1) * NUM_DAYS / TOTAL_USERS)
        # Jitter within +/- 1 day clamped to window
        day_idx = max(0, min(NUM_DAYS - 1, day_idx + rng.randint(-1, 1)))
        signup_date = START_DATE + dt.timedelta(days=day_idx)
        week_idx = day_idx // 7
        cohort_week = (START_DATE + dt.timedelta(days=week_idx * 7)).isoformat()

        channel = weighted_choice(rng, channel_weights)
        device = weighted_choice(rng, DEVICES)
        country = weighted_choice(rng, COUNTRIES)

        # Clean 50/50 randomization (Bernoulli 0.5)
        variant = "treatment" if rng.random() < 0.5 else "control"

        ch_cfg = channel_map[channel]

        # Trial start probability
        trial_p = ch_cfg["base_trial_rate"] + (0.04 if device == "Desktop" else -0.02)
        if variant == "treatment":
            trial_p += 0.045  # Personalized onboarding boosts trial starts
        trial_started = 1 if rng.random() < clamp(trial_p, 0.05, 0.95) else 0

        # Conversion probability (User-level CVR: signup -> paid)
        # Novelty decay: slightly higher treatment lift in first 10 days, settling to steady state
        novelty_boost = 0.004 * math.exp(-day_idx / 12.0)
        dev_adj = 0.022 if device == "Desktop" else -0.013
        base_cvr = ch_cfg["base_cvr"] + dev_adj

        if variant == "treatment":
            # Treatment shines especially on Mobile (+0.008 extra) and Paid Social
            dev_lift_adj = 0.008 if device == "Mobile" else -0.006
            cvr = base_cvr + ch_cfg["treatment_lift"] + dev_lift_adj + novelty_boost
        else:
            cvr = base_cvr

        # Only trial starters convert (realistic funnel constraint)
        if trial_started == 1:
            cond_cvr = clamp(cvr / max(trial_p, 0.1), 0.02, 0.60)
            converted = 1 if rng.random() < cond_cvr else 0
        else:
            converted = 0

        # Revenue & LTV (skewed subscription plans: Monthly $24 vs Annual $149)
        if converted == 1:
            # Treatment has an annual plan anchor -> higher share choose Annual ($149 vs $24)
            annual_prob = 0.44 if variant == "treatment" else 0.30
            if channel in ("Paid Search", "Organic Search"):
                annual_prob += 0.05
            is_annual = rng.random() < annual_prob
            base_rev = 149.0 if is_annual else 24.0
            # Occasional add-on / team seat upsell
            upsell = rng.choice([0.0, 0.0, 0.0, 19.0, 39.0])
            revenue_30d = round(base_rev + upsell, 2)
            # Refund guardrail: ~2.1% control vs ~2.2% treatment (statistically flat)
            refund_p = 0.022 if variant == "treatment" else 0.021
            refunded = 1 if rng.random() < refund_p else 0
            if refunded == 1:
                revenue_30d = 0.0
            ltv_180d = round(
                0.0 if refunded else (revenue_30d * (1.28 if is_annual else 3.45) * rng.uniform(0.88, 1.15)),
                2,
            )
        else:
            revenue_30d = 0.0
            refunded = 0
            ltv_180d = 0.0

        # Engagement & 30-day retention
        sessions_mean = (4.3 if variant == "treatment" else 3.4) + (1.8 if converted else 0.0)
        sessions_first_7d = max(1, int(round(rng.gauss(sessions_mean, 1.4))))

        ret_30d_p = 0.22 + (0.48 if converted and not refunded else 0.0) + (0.018 if variant == "treatment" else 0.0)
        retained_30d = 1 if rng.random() < clamp(ret_30d_p, 0.05, 0.92) else 0

        user_rows.append(
            (
                user_id,
                signup_date.isoformat(),
                cohort_week,
                channel,
                device,
                country,
                EXPERIMENT_ID,
                variant,
                trial_started,
                converted,
                revenue_30d,
                ltv_180d,
                refunded,
                retained_30d,
                sessions_first_7d,
            )
        )

        # 3. Multi-touch attribution journey (1 to 4 touches ending at signup `channel`)
        # Paid Search & Email frequently act as last-touch closers after Paid Social / Organic discovery
        if channel in ("Paid Search", "Email / CRM") and rng.random() < 0.62:
            n_touches = rng.choice([2, 2, 3, 4])
        elif rng.random() < 0.35:
            n_touches = rng.choice([2, 3])
        else:
            n_touches = 1

        journey_channels = [channel]
        for t in range(n_touches - 1):
            earlier_ch = weighted_choice(rng, first_touch_weights)
            journey_channels.insert(0, earlier_ch)

        for idx_t, t_ch in enumerate(journey_channels, start=1):
            days_before = (n_touches - idx_t) * rng.randint(1, 5)
            t_date = signup_date - dt.timedelta(days=days_before)
            touch_rows.append(
                (
                    user_id,
                    idx_t,
                    n_touches,
                    t_ch,
                    t_date.isoformat(),
                    converted,
                    revenue_30d,
                )
            )

        # 4. Weekly cohort retention (tracked from week 0 up to week 7 within the 8-week window)
        max_obs_week = 7 - week_idx
        still_active = True
        for w in range(max_obs_week + 1):
            if w == 0:
                is_active = 1
            else:
                # Retention curve depends on conversion + treatment onboarding quality
                if converted and not refunded:
                    keep_p = 0.89 - 0.025 * w + (0.015 if variant == "treatment" else 0.0)
                else:
                    keep_p = 0.44 * math.exp(-0.35 * w) + (0.025 if variant == "treatment" else 0.0)
                still_active = still_active and (rng.random() < clamp(keep_p, 0.05, 0.96))
                is_active = 1 if still_active else 0

            mrr = round((revenue_30d / (12.0 if revenue_30d >= 149 else 1.0)) if (is_active and converted and not refunded) else 0.0, 2)
            retention_rows.append((user_id, cohort_week, w, is_active, mrr))

    conn.executemany(
        """
        INSERT INTO users_ab_experiment (
            user_id, signup_date, cohort_week, channel, device, country,
            experiment_id, variant, trial_started, converted, revenue_30d_usd,
            ltv_180d_est_usd, refunded, retained_30d, sessions_first_7d
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        user_rows,
    )

    conn.executemany(
        """
        INSERT INTO touchpoints (
            user_id, touch_order, total_touches, channel, touch_date, converted, revenue_usd
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        touch_rows,
    )

    conn.executemany(
        """
        INSERT INTO user_retention_weekly (
            user_id, cohort_week, week_number, is_active, mrr_usd
        ) VALUES (?, ?, ?, ?, ?)
        """,
        retention_rows,
    )

    conn.commit()
    conn.close()
    print(f"Generated SQLite warehouse at {DB_PATH}")
    print(f"  campaigns_daily rows:       {len(campaign_rows):,}")
    print(f"  users_ab_experiment rows:   {len(user_rows):,}")
    print(f"  touchpoints rows:           {len(touch_rows):,}")
    print(f"  user_retention_weekly rows: {len(retention_rows):,}")


if __name__ == "__main__":
    generate_database()
