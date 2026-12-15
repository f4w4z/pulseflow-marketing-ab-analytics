"""
Formal Statistical Inference Engine for A/B Experimentation.

Pure Python 3.12 implementation (zero external dependencies) covering:
- Pre-experiment power & sample size planning
- Chi-square Sample Ratio Mismatch (SRM) diagnostic
- Two-proportion z-test with unpooled 95% confidence intervals
- Welch's t-test for skewed continuous metrics (Revenue per User)
- Non-parametric percentile bootstrap 95% CI
- Benjamini-Hochberg FDR correction for segmented testing
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass


def norm_cdf(x: float) -> float:
    """Standard normal cumulative distribution function."""
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def norm_ppf(p: float) -> float:
    """Inverse standard normal CDF (Acklam's rational approximation)."""
    if not 0.0 < p < 1.0:
        raise ValueError(f"p must be in (0, 1), got {p}")

    a = [
        -3.969683028665376e01,
        2.209460984245205e02,
        -2.759285104469687e02,
        1.383577518672690e02,
        -3.066479806614716e01,
        2.506628277459239e00,
    ]
    b = [
        -5.447609879822406e01,
        1.615858368580409e02,
        -1.556989798598866e02,
        6.680131188771972e01,
        -1.328068155288572e01,
    ]
    c = [
        -7.784894002430293e-03,
        -3.223964580411365e-01,
        -2.400758277161838e00,
        -2.549732539343734e00,
        4.374664141464968e00,
        2.938163982698783e00,
    ]
    d = [
        7.784695709041462e-03,
        3.224671290700398e-01,
        2.445134137142996e00,
        3.754408661907416e00,
    ]
    p_low = 0.02425
    p_high = 1.0 - p_low

    if p < p_low:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
            (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
        )
    if p <= p_high:
        q = p - 0.5
        r = q * q
        return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (
            ((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0
        )
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / (
        (((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0
    )


def student_t_two_sided_p(t_stat: float, df: float) -> float:
    """Exact two-sided p-value for Student's t-distribution via Simpson integration."""
    t_abs = abs(t_stat)
    if t_abs == 0.0:
        return 1.0
    if df > 1000:
        return 2.0 * (1.0 - norm_cdf(t_abs))

    # Integrate Student's t PDF from 0 to t_abs
    log_coef = math.lgamma((df + 1.0) / 2.0) - math.lgamma(df / 2.0) - 0.5 * math.log(df * math.pi)
    coef = math.exp(log_coef)

    def pdf(x: float) -> float:
        return coef * math.pow(1.0 + (x * x) / df, -(df + 1.0) / 2.0)

    n = 400
    h = t_abs / n
    total = pdf(0.0) + pdf(t_abs)
    for i in range(1, n):
        weight = 4.0 if i % 2 == 1 else 2.0
        total += weight * pdf(i * h)
    one_sided_tail = max(0.0, 0.5 - (h / 3.0) * total)
    return min(1.0, 2.0 * one_sided_tail)


def sample_size_two_proportions(
    baseline_rate: float,
    mde_abs: float,
    alpha: float = 0.05,
    power: float = 0.80,
) -> int:
    """Required sample size per variant arm for a two-sided two-proportion z-test."""
    p1 = baseline_rate
    p2 = baseline_rate + mde_abs
    p_bar = 0.5 * (p1 + p2)
    z_alpha = norm_ppf(1.0 - alpha / 2.0)
    z_beta = norm_ppf(power)
    num = (
        z_alpha * math.sqrt(2.0 * p_bar * (1.0 - p_bar))
        + z_beta * math.sqrt(p1 * (1.0 - p1) + p2 * (1.0 - p2))
    ) ** 2
    return math.ceil(num / ((p2 - p1) ** 2))


def srm_chi_square_check(n_control: int, n_treatment: int, expected_ratio: float = 0.5) -> dict:
    """Chi-square goodness-of-fit test for Sample Ratio Mismatch (1 df)."""
    total = n_control + n_treatment
    exp_ctrl = total * (1.0 - expected_ratio)
    exp_treat = total * expected_ratio
    chi2 = ((n_control - exp_ctrl) ** 2) / exp_ctrl + ((n_treatment - exp_treat) ** 2) / exp_treat
    p_val = 2.0 * (1.0 - norm_cdf(math.sqrt(chi2)))
    return {
        "n_control": n_control,
        "n_treatment": n_treatment,
        "total": total,
        "observed_treatment_share": round(n_treatment / total, 5),
        "expected_treatment_share": expected_ratio,
        "chi2_stat": round(chi2, 4),
        "p_value": round(p_val, 4),
        "srm_detected": p_val < 0.001,
    }


def two_proportion_z_test(k_ctrl: int, n_ctrl: int, k_treat: int, n_treat: int, alpha: float = 0.05) -> dict:
    """Two-sided two-proportion z-test with unpooled 95% confidence interval."""
    p1 = k_ctrl / n_ctrl
    p2 = k_treat / n_treat
    diff = p2 - p1
    rel_lift = (diff / p1) if p1 > 0 else 0.0

    p_pool = (k_ctrl + k_treat) / (n_ctrl + n_treat)
    se_pool = math.sqrt(p_pool * (1.0 - p_pool) * (1.0 / n_ctrl + 1.0 / n_treat))
    z_stat = diff / se_pool if se_pool > 0 else 0.0
    p_val = 2.0 * (1.0 - norm_cdf(abs(z_stat)))

    se_unpooled = math.sqrt((p1 * (1.0 - p1) / n_ctrl) + (p2 * (1.0 - p2) / n_treat))
    z_crit = norm_ppf(1.0 - alpha / 2.0)
    ci_low = diff - z_crit * se_unpooled
    ci_high = diff + z_crit * se_unpooled

    return {
        "control_rate": p1,
        "treatment_rate": p2,
        "abs_lift": diff,
        "rel_lift": rel_lift,
        "z_stat": z_stat,
        "p_value": p_val,
        "ci95_low": ci_low,
        "ci95_high": ci_high,
        "significant": p_val < alpha,
    }


def welch_t_test(xs_ctrl: list[float], xs_treat: list[float], alpha: float = 0.05) -> dict:
    """Welch's two-sample t-test for unequal variances (e.g., Revenue per User)."""
    n1, n2 = len(xs_ctrl), len(xs_treat)
    m1 = sum(xs_ctrl) / n1
    m2 = sum(xs_treat) / n2
    v1 = sum((x - m1) ** 2 for x in xs_ctrl) / (n1 - 1)
    v2 = sum((x - m2) ** 2 for x in xs_treat) / (n2 - 1)

    se = math.sqrt(v1 / n1 + v2 / n2)
    diff = m2 - m1
    rel_lift = (diff / m1) if m1 > 0 else 0.0
    t_stat = diff / se if se > 0 else 0.0

    num_df = (v1 / n1 + v2 / n2) ** 2
    den_df = ((v1 / n1) ** 2) / (n1 - 1) + ((v2 / n2) ** 2) / (n2 - 1)
    df = num_df / den_df if den_df > 0 else (n1 + n2 - 2)

    p_val = student_t_two_sided_p(t_stat, df)
    z_crit = norm_ppf(1.0 - alpha / 2.0)
    return {
        "control_mean": m1,
        "treatment_mean": m2,
        "abs_lift": diff,
        "rel_lift": rel_lift,
        "t_stat": t_stat,
        "df": df,
        "p_value": p_val,
        "ci95_low": diff - z_crit * se,
        "ci95_high": diff + z_crit * se,
        "significant": p_val < alpha,
    }


def bootstrap_diff_ci(
    xs_ctrl: list[float],
    xs_treat: list[float],
    n_boot: int = 1500,
    seed: int = 42,
) -> tuple[float, float]:
    """Non-parametric percentile bootstrap 95% CI for difference in means."""
    rng = random.Random(seed)
    n1, n2 = len(xs_ctrl), len(xs_treat)
    diffs = []
    for _ in range(n_boot):
        s1 = sum(xs_ctrl[rng.randrange(n1)] for _ in range(n1)) / n1
        s2 = sum(xs_treat[rng.randrange(n2)] for _ in range(n2)) / n2
        diffs.append(s2 - s1)
    diffs.sort()
    low_idx = int(0.025 * n_boot)
    high_idx = int(0.975 * n_boot)
    return diffs[low_idx], diffs[high_idx]


def benjamini_hochberg(p_values: list[float]) -> list[float]:
    """Benjamini-Hochberg FDR adjusted p-values (q-values)."""
    m = len(p_values)
    indexed = sorted(enumerate(p_values), key=lambda x: x[1])
    q_vals = [0.0] * m
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_idx, p = indexed[rank_rev]
        rank = rank_rev + 1
        adj = min(running_min, p * m / rank)
        running_min = adj
        q_vals[orig_idx] = min(1.0, adj)
    return q_vals
