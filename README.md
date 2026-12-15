# PulseFlow — Marketing Analytics, A/B Experimentation & Executive BI

A complete end-to-end **Marketing Analytics, Formal A/B Testing, and Executive BI Dashboard** project designed around a B2C subscription funnel (`N = 24,000` users, `5` acquisition channels, `43,522` multi-touch attribution events, `107,979` weekly retention observations).

This project directly demonstrates:
1. **Dashboards & Reporting (BI + Tableau-Ready):** Interactive 3-tab executive BI dashboard ([`dashboard/index.html`](dashboard/index.html)) plus pre-modeled Tableau CSV extracts and a 15-minute Tableau Public workbook guide ([`docs/TABLEAU_PUBLIC_GUIDE.md`](docs/TABLEAU_PUBLIC_GUIDE.md)).
2. **Formal A/B Testing on Randomized Users:** Pre-test power/MDE planning, Chi-square Sample Ratio Mismatch (SRM) diagnostics, two-proportion z-tests, Welch's t-tests + non-parametric bootstrap 95% CIs for skewed revenue, guardrail monitoring, and Benjamini-Hochberg FDR correction across segments.
3. **Marketing Analytics:** Full acquisition funnel (Impressions → Clicks → Signups → Trials → Paid), CAC, 30-day ROAS, 180-day LTV:CAC, weekly cohort retention heatmaps, and Last-Touch vs. First-Touch vs. Linear multi-touch attribution modeling.

---

## Key Results Summary (`EXP-2026-04_ONBOARDING_PAYWALL`)

- **Decision:** **SHIP TO 100% OF USERS** (see [`reports/experiment_readout.md`](reports/experiment_readout.md))
- **Primary Metric (Signup-to-Paid CVR):** `8.88%` → `10.35%` (**+1.47 pp / +16.6% relative lift**, 95% CI `[+0.73, +2.22] pp`, `z = 3.87`, `p = 1.07e-04`)
- **30-Day ARPU (Skewed Revenue):** `$6.60` → `$9.40` (**+$2.80/user / +42.5%**, Welch `t = 6.90`, `p = 5.22e-12`; 1,500-resample Bootstrap 95% CI `[+$2.01, +$3.59]`)
- **Experiment Hygiene:** Required `8,568/arm` (80% power, MDE +1.2 pp); observed `12,067` control vs `11,933` treatment (`SRM chi2 = 0.7482`, `p = 0.3871` — clean 50/50 split)
- **Guardrails:** 30-day refund rate flat (`2.05%` vs `2.27%`, `p = 0.7261`); 30-day retention improved (`26.16%` → `29.05%`, `+2.89 pp`)
- **Heterogeneous Effects (BH FDR Corrected):** Gains concentrated in **Mobile** (`+2.30 pp`, `q < 0.0001`), **Paid Social** (`+2.67 pp`, `q < 0.0001`), and **Email / CRM** (`+3.70 pp`, `q = 0.0033`)
- **Attribution Insight:** Paid Social shows `0.94x` 30d ROAS under Last-Touch (appearing unprofitable), but `1.46x` First-Touch and `1.28x` Linear ROAS because it drives top-of-funnel discovery for Paid Search & Email closers.

---

## Project Structure

```text
pulseflow-marketing-ab-analytics/
├── sql/
│   ├── 01_schema.sql                  # SQLite warehouse DDL (campaigns, users/AB, touchpoints, retention)
│   ├── 02_marketing_kpis.sql          # Channel CAC, ROAS, CTR, CVR, LTV:CAC & daily trends
│   ├── 03_ab_test_analysis.sql        # Variant rollups, cumulative novelty curve, segment splits
│   └── 04_attribution_cohorts.sql     # Last/First/Linear multi-touch attribution & cohort retention
├── src/
│   ├── generate_data.py               # Reproducible synthetic warehouse generator (seed=42)
│   ├── stats_engine.py                # Pure-Python stats: SRM, power, z-test, Welch t, bootstrap, BH FDR
│   └── run_analysis.py                # SQL + stats pipeline, Tableau CSV exporter & memo generator
├── data/
│   ├── marketing_analytics.db         # Generated SQLite database
│   └── tableau_exports/               # Clean CSV extracts ready for Tableau Public
├── dashboard/
│   ├── index.html                     # Interactive 3-tab Executive BI Dashboard (zero dependencies)
│   └── data/dashboard_data.js         # Pipeline output consumed by dashboard
├── reports/
│   └── experiment_readout.md          # Executive A/B experiment decision memo
└── docs/
    └── TABLEAU_PUBLIC_GUIDE.md        # Step-by-step Tableau Public workbook + LOD/Z-score formulas
```

---

## Quickstart

```bash
# 1. Generate the SQLite warehouse
python3 src/generate_data.py

# 2. Run SQL aggregations, formal A/B tests, and export Tableau CSVs + dashboard data
python3 src/run_analysis.py

# 3. Open the interactive BI dashboard in your browser
open dashboard/index.html
```

*(Note: Requires Python 3.10+ standard library only—no external packages needed.)*

---

## Resume Bullets You Can Use

> **Marketing Analytics, A/B Experimentation & Executive BI Dashboard (Python, SQL, Tableau)**
> - Built a SQLite marketing warehouse (`24K` users, `43.5K` multi-touch events) tracking acquisition spend (`$124.6K`), CAC (`$55.23`), 30d/180d ROAS (`1.54x` / `2.88x`), and 8-week cohort retention across 5 channels.
> - Designed and analyzed a 50/50 randomized onboarding/paywall A/B test (`80%` power plan, Chi-square SRM check `p=0.39`), proving a **+1.47 pp (+16.6%) conversion lift** (`p=1.07e-4`) and **+$2.80 30d ARPU** (Welch `t=6.90`, bootstrap 95% CI) with flat refund guardrails and BH FDR-corrected segment analysis.
> - Compared Last-Touch, First-Touch, and Linear attribution models in SQL and built an interactive 3-tab executive BI dashboard (plus Tableau Public extracts), surfacing that Paid Social's `0.94x` Last-Touch ROAS undervalues its `1.46x` First-Touch discovery impact.
