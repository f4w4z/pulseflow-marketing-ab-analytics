# Tableau Public Workbook Guide (15-Minute Build)

To put a live **Tableau Public** link on your resume alongside this repo, import the 4 pre-cleaned CSV extracts in `data/tableau_exports/` directly into **Tableau Public** (free desktop app or web authoring).

---

## 1. Data Connections

Connect the 4 CSVs from `data/tableau_exports/` as separate data sources (or relate `fact_ab_test_users.csv` and `fact_cohort_retention.csv` on `cohort_week`):

1. `fact_marketing_daily.csv` — Daily Spend, Impressions, Clicks, Signups, Trials, Conversions, 30d Revenue by `channel` and `dt`
2. `fact_ab_test_users.csv` — User-level randomized experiment data (`24,000` rows)
3. `fact_attribution_channels.csv` — Pre-aggregated Last-Touch, First-Touch, and Linear attribution revenue & ROAS
4. `fact_cohort_retention.csv` — Weekly cohort retention grid (`cohort_week` x `week_number`)

---

## 2. Calculated Fields to Create in Tableau

### In `fact_marketing_daily.csv`
- **CTR %**: `SUM([clicks]) / SUM([impressions])` (Format: Percentage)
- **CPC**: `SUM([spend_usd]) / SUM([clicks])` (Format: Currency)
- **CAC**: `SUM([spend_usd]) / SUM([conversions])` (Format: Currency)
- **30d ROAS**: `SUM([revenue_30d_usd]) / SUM([spend_usd])` (Format: `0.00"x"`)
- **Signup-to-Paid CVR**: `SUM([conversions]) / SUM([signups])` (Format: Percentage)

### In `fact_ab_test_users.csv`
- **Conversion Rate**: `AVG([converted])` (Format: Percentage)
- **Control CVR (LOD)**:
  ```tableau
  { FIXED [device], [channel] : AVG(IF [variant] = "control" THEN [converted] END) }
  ```
- **Treatment CVR (LOD)**:
  ```tableau
  { FIXED [device], [channel] : AVG(IF [variant] = "treatment" THEN [converted] END) }
  ```
- **Absolute Lift (pp)**:
  ```tableau
  ([Treatment CVR (LOD)] - [Control CVR (LOD)]) * 100
  ```
- **Two-Prop Z-Score (Segment Level)**:
  ```tableau
  ([Treatment CVR (LOD)] - [Control CVR (LOD)]) /
  SQRT(
    AVG([converted]) * (1 - AVG([converted])) *
    (1 / SUM(IF [variant] = "control" THEN 1 ELSE 0 END) +
     1 / SUM(IF [variant] = "treatment" THEN 1 ELSE 0 END))
  )
  ```
- **Stat Sig Flag (95%)**:
  ```tableau
  IF ABS([Two-Prop Z-Score (Segment Level)]) >= 1.96 THEN "Significant (p < 0.05)" ELSE "Not Significant" END
  ```

---

## 3. Recommended 3-Dashboard Story

1. **Dashboard 1 — Executive Marketing Funnel & Unit Economics**
   - Top KPI BANs: Total Spend (`$124.6K`), 30d Revenue (`$191.8K`), 30d ROAS (`1.54x`), Blended CAC (`$55.23`), Paid CVR (`9.61%`)
   - Dual-axis line chart: `dt` on Columns, `SUM(spend_usd)` & `SUM(revenue_30d_usd)` on Rows
   - Horizontal Bar Chart: Channel CAC vs 30d ROAS, with `channel` filter action
2. **Dashboard 2 — A/B Experiment Readout (`EXP-2026-04`)**
   - Bar chart comparing `variant` Conversion Rate & 30d ARPU (`$6.60` vs `$9.40`)
   - Segment Lift Table/Bar by `device` and `channel` colored by `Stat Sig Flag (95%)`
   - Guardrail Strip: Refund Rate (`2.05%` vs `2.27%`) & 30d Retention (`26.16%` vs `29.05%`)
3. **Dashboard 3 — Multi-Touch Attribution & Cohort Retention**
   - Grouped bar chart from `fact_attribution_channels.csv`: `last_touch_roas` vs `linear_roas` vs `first_touch_roas`
   - Highlight Table (Heatmap) from `fact_cohort_retention.csv`: `week_number` on Columns, `cohort_week` on Rows, `AVG(retention_pct)` on Color & Label

Publish to Tableau Public, copy the share link, and paste it at the top of your resume!
