# PulseFlow Growth & Marketing Analytics Readout

**Experiment:** `EXP-2026-04_ONBOARDING_PAYWALL` — *Personalized Onboarding + Annual Plan Anchor*  
**Window:** 2026-09-07 to 2026-11-01 (56 days, 24,000 randomized users)  
**Decision:** **SHIP TO 100% OF USERS**

---

## 1. Executive Summary & Decision

We ran a 50/50 user-level randomized controlled experiment testing a personalized onboarding flow paired with an annual plan pricing anchor against the legacy flow.

- **Primary Metric (Signup-to-Paid CVR):** Increased from **8.88%** to **10.35%** (**+1.47 pp**, **+16.6% relative lift**, 95% CI: `[+0.73, +2.22] pp`, z = 3.87, p = 1.07e-04).
- **Revenue Impact (30-Day ARPU):** Increased from **$6.60** to **$9.40** (**+$2.80/user**, **+42.5%**, Welch t = 6.90, p = 5.22e-12; Bootstrap 95% CI: `[+$2.01, +$3.59]`).
- **Experiment Hygiene (SRM & Power):**
  - Pre-test power calculation (baseline 8.0%, MDE +1.2 pp, alpha=0.05, 80% power) required **8,568 users/arm**; we observed **12,067 control** vs **11,933 treatment** (49.72% treatment share).
  - Chi-square SRM test: $\chi^2 = 0.7482$, $p = 0.3871$ -> **No Sample Ratio Mismatch**.
- **Guardrails:**
  - **30-Day Refund Rate:** 2.05% vs 2.27% (p = 0.7261) — **Flat / Safe** (no deceptive conversion inflation).
  - **30-Day Retention:** 26.16% vs 29.05% (+2.89 pp, p = 0.0000) — **Healthy / Improving**.

---

## 2. Heterogeneous Treatment Effects (BH FDR Corrected)

| Dimension | Segment | Users (Ctrl / Treat) | CVR (Ctrl -> Treat) | Lift (Abs / Rel) | FDR q-value | Sig (q < 0.05) |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: |
| Device | Mobile | 7,741 / 7,648 | 7.52% -> 9.82% | +2.30 pp (+30.6%) | 0.0000 | Yes |
| Device | Desktop | 4,326 / 4,285 | 11.30% -> 11.30% | -0.01 pp (-0.1%) | 0.9900 | No |
| Channel | Paid Social | 4,075 / 4,143 | 6.40% -> 9.08% | +2.67 pp (+41.7%) | 0.0000 | Yes |
| Channel | Paid Search | 3,028 / 2,928 | 10.70% -> 11.24% | +0.54 pp (+5.0%) | 0.8888 | No |
| Channel | Organic Search | 2,163 / 2,096 | 9.71% -> 9.54% | -0.17 pp (-1.7%) | 0.9900 | No |
| Channel | Email / CRM | 1,604 / 1,580 | 10.35% -> 14.05% | +3.70 pp (+35.8%) | 0.0033 | Yes |
| Channel | Affiliate | 1,197 / 1,186 | 9.19% -> 9.11% | -0.08 pp (-0.9%) | 0.9900 | No |

**Takeaway:** The treatment lift is concentrated on **Mobile** and **Paid Social**, directly validating the hypothesis that mobile-first onboarding reduces friction for upper-funnel social traffic.

---

## 3. Marketing Funnel & Multi-Touch Attribution

Across the 8-week window, total paid ad spend was **$124,591.06**, generating **24,000 signups**, **2,306 paid conversions**, **$191,776.00 30-day revenue** (1.54x 30d ROAS), and **$358,325.06 projected 180-day LTV** (2.88x LTV ROAS; blended CAC = **$55.23**).

| Channel | Ad Spend | Last-Touch ROAS | First-Touch ROAS | Linear ROAS |
| :--- | ---: | ---: | ---: | ---: |
| Paid Social | $54,663 | 0.94x | 1.46x | 1.28x |
| Organic Search | $0 | Organic | Organic | Organic |
| Paid Search | $46,307 | 1.24x | 0.62x | 0.84x |
| Email / CRM | $6,506 | 4.6x | 2.22x | 3.15x |
| Affiliate | $17,115 | 1.06x | 1.19x | 1.16x |

**Budget Reallocation Insight:** Last-Touch attribution credits Paid Search and Email/CRM heavily while undercounting Paid Social's discovery role. Under Linear and First-Touch attribution, Paid Social's ROAS expands substantially because it initiates multi-touch conversion journeys.
