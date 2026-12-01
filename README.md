# SaaS Rule of 40 & Cash Efficiency Analysis

![Project Banner](screenshots/banner.webp)

![Project Type](https://img.shields.io/badge/Project_Type-Code--Based_Analytics-blue)
![Primary Language](https://img.shields.io/badge/Primary_Language-Python-blue)
![Analytics Tools](https://img.shields.io/badge/Analytics_Tools-Pandas_%7C_SciPy_%7C_NumPy-orange)
![Data Processing](https://img.shields.io/badge/Data_Processing-Pandas_%7C_NumPy-informational)
![Visualization Tools](https://img.shields.io/badge/Visualization_Tools-Next.js_%7C_Custom_SVG_%7C_Canva-purple)
![Dashboard Platform](https://img.shields.io/badge/Dashboard_Platform-FastAPI_%2B_Next.js-red)
![Dataset Format](https://img.shields.io/badge/Dataset_Format-CSV_%2F_JSON-green)
![Project Status](https://img.shields.io/badge/Project_Status-Completed-success)
![Project Year](https://img.shields.io/badge/Project_Year-2026-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## Project Overview

This project delivers an end-to-end financial analytics investigation of **91 U.S. public Software-as-a-Service (SaaS) companies** across the **2018–2026** reporting horizon using audited SEC EDGAR XBRL filings. It evaluates operational health through the **Rule of 40** across three profitability lenses—Free Cash Flow (FCF), GAAP Operating Income, and SBC-adjusted Free Cash Flow (FCF ex-SBC)—while quantifying the structural shift from 2021 hyper-growth to post-2022 cash discipline. The deliverables comprise a reproducible Python profiling, transformation, and statistical testing pipeline, a 10-stage analytical report suite, a dark-mode FastAPI and Next.js interactive dashboard, and a 15-slide executive presentation.

## Business Understanding

Following the 2020–2021 expansion cycle, institutional investors and SaaS executives pivoted sharply from growth-at-all-costs toward capital efficiency and durable cash generation. However, evaluating SaaS performance through headline Free Cash Flow alone creates an analytical blind spot because **Share-Based Compensation (SBC)**—a non-cash income statement expense that represents real equity dilution—is added back to operating cash flow. Furthermore, financial efficiency varies dramatically across revenue scale tiers, cost structures, and contracted backlog visibility.

- **Problem Statement:** Standardized derived metrics—including FCF, FCF ex-SBC, Rule of 40 across three bases, Sales & Marketing (S&M) Efficiency Ratio, and Remaining Performance Obligations (RPO) coverage—were not yet computed across the 91-company SEC EDGAR cohort to quantify post-2021 regime shifts and isolate true operational differentiators.
- **Objective 1 — Multi-Lens Rule of 40 Profiling:** Measure Rule of 40 pass rates and quadrant distributions (`Elite Compounder`, `Cash-Led`, `Growth-Led`, `Sub-40 Positive FCF`, `Cash-Burning`) on the latest Trailing Twelve Months (TTM) snapshot through Q3 2026.
- **Objective 2 — SBC Dilution Quantification:** Measure the gap between reported FCF Margin and FCF ex-SBC Margin to identify companies whose cash generation remains intact after accounting for stock-based compensation.
- **Objective 3 — Longitudinal Regime Shift Testing:** Conduct paired statistical comparisons between `2021-Q4` and the latest TTM snapshot (`n = 56` matched companies) to verify whether FCF margin expansion compensated for revenue growth deceleration.
- **Objective 4 — Operational Driver & Backlog Analysis:** Test whether revenue scale, gross margin, G&A operating leverage, S&M conversion efficiency, and RPO growth significantly differentiate Rule of 40 passers from non-passers.

## Dataset & Data Sources

All raw figures originate from official **U.S. Securities and Exchange Commission (SEC) EDGAR** interfaces—specifically the EDGAR XBRL Company Facts API (Form 10-K and 10-Q US-GAAP filings in USD), Company Submissions API, and Financial Statement Data Sets (`SIC 7370–7374`), retrieved on `2026-10-10` and refreshed on `2026-11-15`. Selection criteria and the 19 excluded non-core software firms are documented in [sources.md](reports/sources.md) and [EXCLUSIONS.md](reports/EXCLUSIONS.md). The Python pipeline preserves raw files untouched and produces cleaned (`*_clean.csv`) and feature-enriched (`saas_*_enriched.csv`) tables alongside structured statistical summaries.

| Dataset | Source | Period | Rows | Columns | Format |
| :--- | :--- | :--- | :---: | :---: | :--- |
| [companies.csv](dataset/companies.csv) | SEC EDGAR Submissions & 10-K Text | Current Snapshot (2026) | 91 | 15 | CSV |
| [fundamentals_annual.csv](dataset/fundamentals_annual.csv) | SEC EDGAR Form 10-K | FY2018–FY2026 | 681 | 20 | CSV |
| [fundamentals_quarterly.csv](dataset/fundamentals_quarterly.csv) | SEC EDGAR Form 10-Q & Derived Q4 | 2017-Q3–2026-Q3 | 2,698 | 24 | CSV |
| [fundamentals_ttm.csv](dataset/fundamentals_ttm.csv) | SEC EDGAR Rolling 4-Quarter Sums | 2018-Q2–2026-Q3 | 2,414 | 20 | CSV |
| [companies_clean.csv](dataset/companies_clean.csv) | Cleaned Company Metadata (`01_profile_and_clean.py`) | Current Snapshot (2026) | 91 | 20 | CSV |
| [fundamentals_annual_clean.csv](dataset/fundamentals_annual_clean.csv) | Cleaned Annual Filings (`01_profile_and_clean.py`) | FY2018–FY2026 | 681 | 23 | CSV |
| [fundamentals_quarterly_clean.csv](dataset/fundamentals_quarterly_clean.csv) | Cleaned Quarterly Filings (`01_profile_and_clean.py`) | 2017-Q3–2026-Q3 | 2,698 | 29 | CSV |
| [fundamentals_ttm_clean.csv](dataset/fundamentals_ttm_clean.csv) | Cleaned TTM Filings (`01_profile_and_clean.py`) | 2018-Q2–2026-Q3 | 2,414 | 23 | CSV |
| [saas_annual_enriched.csv](dataset/saas_annual_enriched.csv) | Feature-Engineered Annual (`02_transform.py`) | FY2018–FY2026 | 681 | 62 | CSV |
| [saas_quarterly_enriched.csv](dataset/saas_quarterly_enriched.csv) | Feature-Engineered Quarterly (`02_transform.py`) | 2017-Q3–2026-Q3 | 2,698 | 68 | CSV |
| [saas_ttm_enriched.csv](dataset/saas_ttm_enriched.csv) | Feature-Engineered TTM (`02_transform.py`) | 2018-Q2–2026-Q3 | 2,414 | 68 | CSV |
| [saas_company_latest.csv](dataset/saas_company_latest.csv) | Latest TTM & 2021-Q4 Benchmark (`02_transform.py`) | Latest TTM (to 2026-Q3) | 91 | 75 | CSV |
| [data_dictionary.csv](dataset/data_dictionary.csv) | Official Schema Documentation | 2018–2026 | 82 | 3 | CSV |
| [profiling_cleaning_summary.json](dataset/profiling_cleaning_summary.json) | Automated Profiling Audit (`01_profile_and_clean.py`) | 2018–2026 | — | — | JSON |
| [analysis_results.json](dataset/analysis_results.json) | Statistical Test & KPI Outputs (`03_eda_and_analysis.py`) | 2018–2026 | — | — | JSON |

## Tech Stack

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Programming Language** | Python | Core analytical scripting, data cleaning, feature engineering, and statistical testing |
| **Data Manipulation** | Pandas, NumPy | Multi-table merges, TTM alignment, YoY self-joins, and financial ratio vectorization |
| **Statistical Computing** | SciPy, Statsmodels, Scikit-Learn | Non-parametric hypothesis tests (Mann-Whitney U, Wilcoxon, Kruskal-Wallis, Spearman) |
| **Backend Data Service** | FastAPI, Uvicorn, Pydantic | Validated REST API serving dynamically filtered SaaS metrics and time-series cohorts |
| **Interactive Dashboard UI** | Next.js, React, TypeScript, Tailwind CSS, Lucide React | Dark-mode SPA dashboard with custom SVG charts, quadrant scatter plots, and sortable tables |
| **Presentation & Export** | Canva | Executive 15-slide dark-mode deck exported to `.pptx` and `.pdf` deliverables |

## Analytical Workflow

The analysis follows the standardized 10-stage Data Analytics workflow, with every stage documented in `reports/` and backed by reproducible Python scripts in `scripts/`.

| No. | Workflow | Status | Documentation |
| :---: | :--- | :--- | :--- |
| 1 | Business Understanding | Mandatory (Completed) | [01. Business Understanding.md](reports/01.%20Business%20Understanding.md) |
| 2 | Data Understanding & Inspection | Mandatory (Completed) | [02. Data Understanding.md](reports/02.%20Data%20Understanding.md) |
| 3 | Data Profiling & Quality Assessment | Mandatory (Completed) | [03. Data Profiling & Quality Assessment.md](reports/03.%20Data%20Profiling%20%26%20Quality%20Assessment.md) |
| 4 | Data Cleaning | Conditional (Performed) | [04. Data Cleaning.md](reports/04.%20Data%20Cleaning.md) |
| 5 | Data Transformation & Preparation | Conditional (Performed) | [05. Data Transformation.md](reports/05.%20Data%20Transformation.md) |
| 6 | Exploratory Data Analysis (EDA) | Mandatory (Completed) | [06. Exploratory Data Analysis.md](reports/06.%20Exploratory%20Data%20Analysis.md) |
| 7 | Statistical Analysis | Conditional (Performed) | [07. Data Analysis.md](reports/07.%20Data%20Analysis.md) |
| 8 | Data Visualization | Mandatory (Completed) | [08. Data Visualization.md](reports/08.%20Data%20Visualization.md) |
| 9 | Insight Generation & Interpretation | Mandatory (Completed) | [09. Business Insights & Recommendations.md](reports/09.%20Business%20Insights%20%26%20Recommendations.md) |
| 10 | Reporting & Business Recommendation | Mandatory (Completed) | [10. Data Analysis Presentation.md](reports/10.%20Data%20Analysis%20Presentation.md) |

## Data Cleaning

Data profiling and cleaning are executed reproducibly in [01_profile_and_clean.py](scripts/01_profile_and_clean.py) without modifying raw SEC EDGAR files. Across all four raw tables (`91` companies, `681` annual rows, `2,698` quarterly rows, `2,414` TTM rows), profiling verified `0` duplicate keys, `0` orphan `cik` references, `0` date ordering violations, and `0` forbidden negative expense or revenue values.

| Table / Field | Issue Detected | Cleaning Action Applied | Rows Affected |
| :--- | :--- | :--- | :--- |
| `gross_profit_usd` | Missing explicit total despite available `revenue_usd` and `cost_of_revenue_usd` | Controlled derivation into `gross_profit_usd_clean` with `gross_profit_derived_flag = True` | `44` Annual, `177` Quarterly, `161` TTM |
| `quarters_sum_matches_annual` | Retrospective recasts cause 4 quarters to diverge from 10-K totals (e.g., `BILL` FY2026 Q1) | Parsed explicitly as nullable boolean and flagged via `is_recast_fiscal_year` and `is_bill_2026_restated_q1` | `32` Quarterly rows (`8` company-years) |
| `exchange` & `filer_category` | Semicolon-delimited compound strings in `companies.csv` | Extracted `primary_exchange`, `primary_filer_tier`, `is_emerging_growth`, and `is_smaller_reporting` | `91` Company rows |
| `capitalized_software_usd` & `rpo_usd` | Not reported separately by all filers (blank does not equal zero) | Preserved as `NaN` in clean tables; added `has_rpo_series` (`rpo_quarter_ends >= 8`) | Preserved transparently |
| Extreme Values (`CRM`, `ADBE`, `AI`, `FIG`) | Upper-tail Mega-Cap revenue (8–14% IQR outliers) and distressed ratios | Retained 100% as verified SEC facts; mitigated skewness via non-parametric methods | `0` rows dropped |

1. Standardize identifier strings (`cik`, `sic_code`, zero-padded 4-digit `fiscal_year_end_mmdd`) and enforce ISO `YYYY-MM-DD` dates across all four tables.
2. Compute `period_days` and validate standard fiscal lengths (`is_standard_fy_length`, `is_standard_qtr_length`, `is_standard_ttm_length`).
3. Derive `gross_profit_usd_clean` solely where both `revenue_usd` and `cost_of_revenue_usd` are populated, preserving raw `gross_profit_usd` intact.
4. Retain missing `operating_cash_flow_usd` or `capex_ppe_usd` values in the latest TTM window for 7 firms (`VEEV`, `APPF`, `TWLO`, `EXFY`, `DOCS`, `VERX`, `RAMP`) rather than synthetically imputing cash flows.

## Data Transformation & Preparation

Feature engineering in [02_transform.py](scripts/02_transform.py) merges company metadata and calendar-quarter alignments onto the cleaned tables, executes fiscal-year YoY self-joins (enforcing a `330–400` day interval and positive denominators), and constructs the 91-row `saas_company_latest.csv` snapshot paired against `2021-Q4` benchmarks (`56` matched firms).

| Derived Feature | Formula / Logic | Unit | Analytical Purpose |
| :--- | :--- | :--- | :--- |
| `fcf_usd` & `fcf_margin_pct` | `operating_cash_flow_usd - (capex_ppe_usd + coalesce(capitalized_software_usd, 0))` divided by `revenue_usd` | USD / % | Standard SaaS cash conversion efficiency |
| `fcf_ex_sbc_usd` & `fcf_ex_sbc_margin_pct` | `fcf_usd - share_based_compensation_usd` divided by `revenue_usd` | USD / % | True economic cash margin after equity dilution |
| `rule_of_40_fcf` | `revenue_yoy_pct + fcf_margin_pct` | Points (%) | Primary Rule of 40 benchmark (`83` valid firms) |
| `rule_of_40_fcf_ex_sbc` | `revenue_yoy_pct + fcf_ex_sbc_margin_pct` | Points (%) | Dilution-adjusted Rule of 40 (`82` valid firms) |
| `rule_of_40_opinc` | `revenue_yoy_pct + operating_margin_pct` | Points (%) | GAAP operating profitability lens |
| `sm_efficiency_ratio` | `(revenue_usd_t - revenue_usd_{t-1}) / sales_and_marketing_expense_usd_{t-1}` | Ratio (x) | TTM proxy for the SaaS Magic Number |
| `rpo_to_rev_ratio` | `rpo_usd / revenue_usd` | Ratio (x) | Contracted backlog coverage in years of TTM revenue |
| `scale_tier` | `Mega (>$5B)`, `Large ($1B-$5B)`, `Mid ($500M-$1B)`, `Small (<$500M)` | Category | Revenue scale segmentation |
| `rule_of_40_quadrant` | `Elite Compounder` (`G>=20% & FCF>=20%`), `Growth-Led`, `Cash-Led`, `Sub-40 Positive FCF`, `Cash-Burning`, `Insufficient History` | Category | Strategic growth-vs-cash profile classification |

1. Left-join `fundamentals_ttm_clean.csv` with `fundamentals_quarterly_clean.csv` on `(cik, fiscal_year, fiscal_period)` to attach `calendar_quarter_end` and `calendar_quarter_label`.
2. Enrich all tables with `companies_clean.csv` attributes (`sic_code`, `primary_exchange`, `primary_filer_tier`, `has_rpo_series`).
3. Compute YoY growth rates and S&M efficiency ratios via `(cik, fiscal_year - 1, fiscal_period)` self-joins guarded against missing periods or calendar shifts outside `330–400` days.
4. Build `saas_company_latest.csv` by extracting each company's latest TTM row and joining its `2021-Q4` baseline to compute multi-year deltas (`delta_rule40_since_2021q4`, `delta_fcf_margin_since_2021q4`).

## Statistical Analysis

Because SaaS financial ratios and absolute revenue scales exhibit substantial skewness (e.g., `sbc_pct_rev` skewness = `4.432`, `rule_of_40_fcf` skewness = `-2.947`), [03_eda_and_analysis.py](scripts/03_eda_and_analysis.py) evaluates all hypotheses at $\alpha = 0.05$ using distribution-free non-parametric tests.

| Statistical Test | Comparison / Variables | Sample (`n`) | Test Statistic | p-value | Finding |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Wilcoxon Signed-Rank** | Revenue YoY Growth (`2021-Q4` vs Latest) | 56 | `W = 104.0` | `< 0.0001` | Median paired shift `-14.44 pp` (`26.62%` → `10.98%`) |
| **Wilcoxon Signed-Rank** | FCF Margin (`2021-Q4` vs Latest) | 56 | `W = 149.0` | `< 0.0001` | Median paired shift `+8.37 pp` (`9.09%` → `23.49%`) |
| **Wilcoxon Signed-Rank** | SBC % of Revenue (`2021-Q4` vs Latest) | 56 | `W = 402.0` | `0.0012` | Median paired shift `-2.03 pp` (`14.20%` → `11.45%`) |
| **Kruskal-Wallis** | Rule of 40 (FCF) across 4 Scale Tiers | 83 | `H = 38.09` | `< 0.0001` | Pass rate scales monotonically (`87.5%` Mega vs `4.8%` Small) |
| **Mann-Whitney U** | S&M Efficiency Ratio (Passers vs Non-Passers) | 32 vs 51 | `U = 1,312.0` | `0.000003` | Passers achieve `2.38x` higher efficiency (`0.619x` vs `0.260x`) |
| **Mann-Whitney U** | S&M % of Revenue (Passers vs Non-Passers) | 32 vs 51 | `U = 867.0` | `0.639` (NS) | Budget share does not differ (`34.37%` vs `33.12%`) |
| **Mann-Whitney U** | G&A % of Revenue (Passers vs Non-Passers) | 32 vs 51 | `U = 383.0` | `0.00013` | Passers demonstrate `5.05 pp` G&A leverage (`10.76%` vs `15.81%`) |
| **Spearman Rank** | `rpo_yoy_pct` vs `revenue_yoy_pct` | 68 | `rho = 0.7680` | `< 0.0001` | Strong leading association between backlog and revenue growth |
| **Spearman Rank** | `sm_efficiency_ratio` vs `rule_of_40_fcf` | 83 | `rho = 0.7330` | `< 0.0001` | Go-to-market conversion efficiency strongly tracks Rule of 40 |

```python
# Excerpt from scripts/03_eda_and_analysis.py — Paired Wilcoxon & Mann-Whitney U tests
u_stat, p_val = stats.mannwhitneyu(pass_grp[metric].dropna(), fail_grp[metric].dropna(), alternative="two-sided")

paired_2021 = valid_r40.dropna(subset=["fy2021_rule_of_40_fcf", "rule_of_40_fcf"]).copy()
w_stat, p_val = stats.wilcoxon(paired_2021["fcf_margin_pct"], paired_2021["fy2021_fcf_margin_pct"])

rho, p_val = stats.spearmanr(sub["rpo_yoy_pct"], sub["revenue_yoy_pct"])
```

## Data Dictionary

Key fields from [data_dictionary.csv](dataset/data_dictionary.csv) and engineered metrics in [saas_company_latest.csv](dataset/saas_company_latest.csv) are summarized below.

| Column | Table | Type | Unit / Format | Description |
| :--- | :--- | :--- | :--- | :--- |
| `cik`, `ticker` | All | String | ID / Symbol | SEC Central Index Key (no leading zeros) and primary stock ticker |
| `fiscal_year`, `fiscal_period` | Annual / Qtr / TTM | Integer / String | `YYYY` / `Q1`–`Q4` | Fiscal year-end calendar year and fiscal quarter |
| `calendar_quarter_label` | Enriched | String | `YYYY-QN` | Closest calendar quarter end (`±34` days max offset) for cross-firm alignment |
| `revenue_usd` | All Fundamentals | Integer | USD | Total revenue in the period |
| `gross_profit_usd_clean` | Clean / Enriched | Float | USD | Reported `gross_profit_usd` or `revenue_usd - cost_of_revenue_usd` when derived |
| `operating_income_usd` | All Fundamentals | Integer | USD | GAAP operating income or loss |
| `operating_cash_flow_usd` | All Fundamentals | Integer | USD | Net cash provided by (used in) operating activities |
| `capex_ppe_usd`, `capitalized_software_usd` | All Fundamentals | Integer | USD | Cash paid for property/equipment and capitalized software development |
| `share_based_compensation_usd` | All Fundamentals | Integer | USD | Share-based compensation expense |
| `rpo_usd`, `deferred_revenue_current_usd` | All Fundamentals | Integer | USD | Point-in-time Remaining Performance Obligations and current deferred revenue |
| `fcf_usd`, `fcf_ex_sbc_usd` | Enriched | Float | USD | Free Cash Flow and SBC-adjusted Free Cash Flow |
| `rule_of_40_fcf`, `rule_of_40_fcf_ex_sbc` | Enriched | Float | Percentage Points | Revenue YoY growth (%) plus FCF Margin (%) or FCF ex-SBC Margin (%) |
| `sm_efficiency_ratio` | Enriched | Float | Ratio (x) | Incremental TTM revenue divided by prior-year TTM S&M expense |

## Dashboard

The interactive analytics dashboard delivers executive and operational visibility into SaaS Rule of 40 performance, multi-year regime shifts, scale-tier operating leverage, SBC dilution gaps, and company-level financial benchmarking across all 91 firms. Built as a dark-mode single-page web application (`#070B14` obsidian canvas) backed by a validated FastAPI analytical service and Next.js frontend, the interface allows stakeholders to dynamically toggle Rule of 40 profitability bases and filter cohorts in real time.

![SaaS Rule of 40 & Cash Efficiency Interactive Dashboard](dashboard/exports/dashboard_full-page.png)

The full-page dashboard layout pairs a fixed left navigation and global filter sidebar with five top-row executive KPI summary cards (`38.6%` pass rate, `35.7` median Rule of 40, `$229.7B` revenue / `$62.5B` FCF, `12.4%` median SBC intensity, and `0.37x` S&M efficiency). Below the KPI strip, the analytical canvas flows vertically through a 2019–2026 regime trend line chart alongside a Rule of 40 bubble scatter plot, followed by scale-tier progress bars paired with quadrant composition and top-6 leaders, an SBC dilution dumbbell slope chart paired with Mann-Whitney U statistical benchmarks, a searchable 91-company performance table, and executive synthesis cards.

**Key Performance Indicators (KPIs):**
- **Rule of 40 Pass Rate (`38.6%`, `32/83`):** Share of valid-history SaaS companies achieving `Revenue YoY Growth % + Margin % >= 40` under the active margin basis (`4.9%` / `4` firms on `FCF ex-SBC`).
- **Median Rule of 40 Score (`35.7` points):** Cohort median combining `12.0%` median revenue growth and `20.1%` median FCF margin.
- **Aggregate Revenue & FCF Scale (`$229.7B` / `$62.5B`):** Combined TTM revenue and Free Cash Flow across all 91 firms (`27.2%` aggregate FCF margin).
- **SBC Intensity vs. Real Margin (`12.4%` / `$29.7B`):** Median SBC share of revenue, illustrating how deducting `$29.69B` in SBC lowers median FCF margin from `20.1%` to `5.8%`.
- **S&M Efficiency & Gross Margin (`0.37x` / `75.4%`):** Median incremental revenue generated per prior-year S&M dollar paired with median gross margin.

**Interactive Features & Slicers:**
- **Rule of 40 Margin Basis Selector:** Switch dynamically across `Free Cash Flow (FCF)`, `FCF ex-SBC`, and `GAAP Operating Income` to recalculate KPIs, scatter coordinates, and pass thresholds.
- **Revenue Scale Tier Filter:** Segment the 91-company universe into `Mega (>$5B)`, `Large ($1B-$5B)`, `Mid ($500M-$1B)`, or `Small (<$500M)`.
- **Quadrant Filter & Trend Horizon Selector:** Isolate individual Rule of 40 quadrants and adjust the longitudinal trend start quarter (e.g., `2019-Q4` through `2026-Q3`).
- **Live Company Search & Multi-Column Table Sorting:** Filter by ticker or company name (e.g., `ADBE`, `RBRK`, `FIG`) and sort all 11 metric columns with `Compact (15)` or `All (91)` row toggles.

**Deliverable & Live Access:**
- **Backend Analytical Service:** [main.py](dashboard/python/backend/main.py) (FastAPI REST service serving `/api/health` and `/api/dashboard`)
- **Frontend Dashboard Application:** [page.tsx](dashboard/python/frontend/src/app/page.tsx) and [Charts.tsx](dashboard/python/frontend/src/components/Charts.tsx)
- **Full-Page Dashboard Export:** [dashboard_full-page.png](dashboard/exports/dashboard_full-page.png) (`2880 × 5984` px)

## Data Visualizations

Analytical findings and executive narratives are synthesized across 15 structured presentation slides (`Slide 01` through `Slide 15`) stored in `screenshots/`. Note that the visual deck embeds Indonesian-language slide copy produced for stakeholder presentation, while each section below provides an English technical breakdown of the charted metrics and implications.

### Slide 01 — Executive Cover & Cohort Scope

![Slide 01 — Executive Cover & Cohort Scope](screenshots/Slide%2001.webp)

The opening cover slide frames the study's core scope: evaluating revenue growth and cash efficiency across **91 U.S. public SaaS companies** for the **2026** reporting cycle. It establishes the analytical focus on SEC-verified fundamental performance before introducing headline portfolio metrics.

### Slide 02 — Executive Summary & Multi-Lens Rule of 40 Gap

![Slide 02 — Executive Summary & Multi-Lens Rule of 40 Gap](screenshots/Slide%2002.webp)

Six KPI cards summarize the central empirical finding across the 91-company cohort: while total TTM revenue reaches **$229.72B** and aggregate Free Cash Flow hits **$62.49B** (`27.2%` aggregate margin), total Share-Based Compensation equals **$29.69B** (`12.9%` of revenue). Treating SBC as a real economic cost slashes the Rule of 40 pass rate from **38.6%** (`32/83` firms) on a standard FCF basis down to just **4.9%** (`4/82` firms) on an FCF ex-SBC basis.

### Slide 03 — Business Context & Problem Statement

![Slide 03 — Business Context & Problem Statement](screenshots/Slide%2003.webp)

This three-pillar context slide outlines the post-2021 paradigm shift from growth-at-all-costs toward disciplined cash generation and highlights the measurement gap between non-SBC Free Cash Flow and GAAP operating reality. It establishes why relying on a single valuation lens risks overstating earnings quality and motivates a tri-basis evaluation framework (FCF, GAAP, and FCF ex-SBC).

### Slide 04 — Business Objectives & Analytical Questions

![Slide 04 — Business Objectives & Analytical Questions](screenshots/Slide%2004.webp)

Four structured inquiry cards map out the core analytical hypotheses tested in the pipeline: quantifying Rule of 40 pass rates across all three margin definitions, measuring the longitudinal growth-versus-cash shift between `2021-Q4` and `2026`, identifying statistical differentiators of Rule of 40 leaders, and testing whether RPO backlog growth predicts actual revenue expansion.

### Slide 05 — Dataset Overview & Analytical Boundaries

![Slide 05 — Dataset Overview & Analytical Boundaries](screenshots/Slide%2005.webp)

Four metric cards detail the SEC EDGAR dataset dimensions: **91** US-GAAP companies (`SIC 7370–7374`), **2,414** TTM records, **2,698** quarterly filings, and **681** annual 10-K records spanning `2018–2026`. Two boundary cards clarify that private SaaS metrics (ARR, NRR, churn) and equity market valuations are intentionally excluded so that all findings reconcile 100% to audited SEC filings.

### Slide 06 — Data Quality & Preparation Audit

![Slide 06 — Data Quality & Preparation Audit](screenshots/Slide%2006.webp)

Three audit cards verify **100%** completeness on core revenue and identity fields with zero duplicate primary keys, controlled derivation of **44 / 177 / 161** missing gross profit rows (annual / quarterly / TTM), and explicit flagging of **8** recast company-years (`32` quarterly rows). The bottom callout notes that **8** companies carry partial history on the latest TTM window and are preserved transparently via analytical flags.

### Slide 07 — Analytical Methodology & Statistical Framework

![Slide 07 — Analytical Methodology & Statistical Framework](screenshots/Slide%2007.webp)

Four methodology blocks standardize the quantitative definitions applied throughout the project: Free Cash Flow (`OCF - (CapEx PP&E + Capitalized Software)`), tri-basis Rule of 40 scoring, S&M Efficiency as an annual Magic Number proxy, and the four non-parametric statistical tests (`Mann-Whitney U`, `Wilcoxon Signed-Rank`, `Kruskal-Wallis`, and `Spearman rho`) chosen to handle skewed financial distributions.

### Slide 08 — Overall Performance Overview & Quadrant Distribution

![Slide 08 — Overall Performance Overview & Quadrant Distribution](screenshots/Slide%2008.webp)

Headline benchmark cards display the cohort medians—**35.7** Rule of 40 (`12.0%` revenue growth + `20.1%` FCF margin), **75.4%** Gross Margin, and **0.37x** S&M Efficiency—above a horizontal bar chart showing company counts across the five valid quadrants. The distribution reveals that while **48** firms reside in `Sub-40 Positive FCF` (`52.7%` of all 91 firms), only **9** qualify as `Elite Compounders` (`Growth >= 20%` and `FCF Margin >= 20%`), alongside **17** `Cash-Led`, **6** `Growth-Led`, and **3** `Cash-Burning` firms.

### Slide 09 — Regime Shift 2021–2026 (Paired Wilcoxon Test)

![Slide 09 — Regime Shift 2021–2026 (Paired Wilcoxon Test)](screenshots/Slide%2009.webp)

A grouped bar comparison contrasts `2021-Q4` against the latest `2026` TTM snapshot across `n = 56` matched companies, backed by paired Wilcoxon Signed-Rank cards (`p < 0.0001`). Median revenue growth fell by **-14.4 pp** (`26.62%` to `10.98%`) while median FCF margin surged by **+8.4 pp** (`9.09%` to `23.49%`) and SBC eased by **-2.0 pp**, confirming a statistically significant industry-wide pivot toward cash discipline that nonetheless left median Rule of 40 slightly lower (`-5.63` points).

### Slide 10 — Cash Illusion vs. SBC Reality

![Slide 10 — Cash Illusion vs. SBC Reality](screenshots/Slide%2010.webp)

This spotlight slide quantifies the economic impact of **$29.69B** in Share-Based Compensation across the cohort: deducting SBC slashes median FCF margin from **20.1%** to **5.8%** and collapses the Rule of 40 pass rate from **38.6%** to **4.9%**. Highlight cards show that only four companies (**ADBE**, **ADSK**, **QLYS**, **PTC**) maintain a Rule of 40 score `>= 40` post-SBC, whereas high-SBC growth leader **FIG** drops sharply from **60.2** to **10.6** (`49.58%` SBC intensity).

### Slide 11 — Scale Effects & S&M Efficiency Drivers

![Slide 11 — Scale Effects & S&M Efficiency Drivers](screenshots/Slide%2011.webp)

A horizontal bar comparison highlights the dramatic gap in Rule of 40 pass rates between **Mega-Cap (`>$5B`)** firms at **87.5%** and **Small-Cap (`<$500M`)** firms at **4.8%** (`Kruskal-Wallis p < 0.0001`). Adjacent summary cards confirm that Rule of 40 passers convert S&M spend **2.38x** more efficiently (`0.62x` vs `0.26x`), achieve superior G&A operating leverage (`10.8%` vs `15.8%`), and exhibit a strong leading correlation between RPO growth and revenue growth (`rho = 0.77`).

### Slide 12 — Business Insights & Interpretation Discipline

![Slide 12 — Business Insights & Interpretation Discipline](screenshots/Slide%2012.webp)

Three insight cards synthesize the statistical evidence into strategic principles: acquisition conversion efficiency and operating scale outperform raw S&M budget allocation, S&M percentage of revenue alone fails to separate winners from laggards (`p = 0.639`), and historical SEC correlations must be interpreted strictly as associative benchmarks rather than automatic causal guarantees.

### Slide 13 — Business Recommendations & Action Plan

![Slide 13 — Business Recommendations & Action Plan](screenshots/Slide%2013.webp)

Three numbered strategic actions translate the empirical findings into executive governance: adopting a dual-lens Rule of 40 plus `FCF ex-SBC` scorecard, auditing go-to-market productivity before expanding sales budgets where `S&M Efficiency < 0.30x`, and integrating RPO growth as a quarterly leading indicator within a continuous review-diagnosis-action cadence.

### Slide 14 — Conclusion & Next Steps

![Slide 14 — Conclusion & Next Steps](screenshots/Slide%2014.webp)

The closing synthesis contrasts improved post-2021 cash discipline against uneven earnings quality once SBC is accounted for, emphasizing that durable post-SBC performance remains concentrated among scaled platforms. It outlines immediate next steps for ongoing quarterly SEC monitoring and internal integration of Net Revenue Retention (NRR) and customer-level unit economics.

### Slide 15 — Appendix & Technical Reference

![Slide 15 — Appendix & Technical Reference](screenshots/Slide%2015.webp)

The appendix slide consolidates core metric formulas (`Rule of 40`, `FCF`, `S&M Efficiency`), the four non-parametric statistical methods applied, and key SEC EDGAR data limitations—including fiscal calendar offsets, 8 recast company-years, 8 partial-history latest TTM records, and excluded private SaaS metrics.

## Key Findings & Insights

- **Aggregate Scale & Concentration:** The 91 SaaS firms generated **$229.72B** in TTM revenue and **$62.49B** in FCF (`27.20%` aggregate margin), with **80 of 91** firms generating positive FCF; the top 10 firms account for **57.29%** of total revenue and **69.51%** of positive FCF.
- **The SBC Dilution Gap:** Total SBC equals **$29.69B** (`12.93%` of revenue). Deducting SBC cuts median FCF margin from **20.13%** to **5.84%** and drops the Rule of 40 pass rate from **38.55% (`32/83`)** to **4.88% (`4/82`)**, matching the GAAP Operating Income pass rate (**4/83**). Only **ADSK** (`45.32`), **ADBE** (`44.84`), **QLYS** (`44.46`), and **PTC** (`43.02`) pass Rule of 40 ex-SBC.
- **2021–2026 Structural Regime Shift:** Paired testing (`n = 56`, `p < 0.0001`) proves median revenue growth slowed **-14.44 pp** (`26.62%` → `10.98%`) while median FCF margin expanded **+8.37 pp** (`9.09%` → `23.49%`), led by turnaround improvers `GWRE` (`+50.34` pts) and `NTNX` (`+31.36` pts).
- **Scale & Operating Leverage:** Rule of 40 pass rates rise monotonically with revenue tier (`Mega 87.50%`, `Large 55.26%`, `Mid 18.75%`, `Small 4.76%`; `H = 38.09, p < 0.0001`), backed by lower G&A ratios (`10.76%` vs `15.81%`) and higher gross margins (`79.49%` vs `73.96%`).
- **Conversion Efficiency Over Budget Size:** Passers and non-passers spend nearly identical shares of revenue on S&M (`34.37%` vs `33.12%`, `p = 0.639`), yet passers achieve **2.38x** higher S&M Efficiency (`0.619x` vs `0.260x`, `p = 0.000003`) and **r = 0.7680** Spearman alignment between RPO growth and revenue growth.

| Finding | Evidence / Metric | Interpretation |
| :--- | :--- | :--- |
| **Rule of 40 Pass Rate (FCF vs. ex-SBC)** | `38.55%` (`32/83`) vs. `4.88%` (`4/82`) | Headline FCF overstates operational quality for high-SBC firms (`FIG`: `60.21` → `10.63`) |
| **Post-2021 Cash Discipline Shift** | Growth `-14.44 pp`; FCF Margin `+8.37 pp` (`p < 0.0001`) | SaaS operators prioritized cash conversion as top-line hyper-growth normalized |
| **Scale Tier Advantage** | Mega `87.50%` vs. Small `4.76%` (`H = 38.09, p < 0.0001`) | Larger revenue bases unlock G&A operating leverage and sustained FCF margins |
| **Go-to-Market Efficiency Gap** | `0.619x` vs. `0.260x` S&M Efficiency (`p = 0.000003`) | Return on S&M spend (`rho = 0.7330`), not S&M % of revenue, drives Rule of 40 success |
| **Backlog Leading Signal** | RPO YoY vs. Revenue YoY `rho = 0.7680` (`n = 68, p < 0.0001`) | Contracted RPO expansion provides strong visibility into forward 12-month revenue |

## Reporting & Business Recommendations

The evidence demonstrates that post-2021 SaaS cash discipline is statistically real, yet true economic profitability after equity dilution remains concentrated among scaled, capital-efficient platforms. While historical SEC correlations cannot establish direct causality and survivorship bias applies to public filers, management teams and financial analysts should execute four targeted actions:

1. **Adopt a Dual-Lens Rule of 40 + FCF ex-SBC Scorecard (High Priority):** Track `FCF ex-SBC Margin` and enforce explicit `SBC % Revenue` guardrails (`<15%` for mature operators) alongside headline Rule of 40, benchmarking against `ADSK`, `ADBE`, `QLYS`, and `PTC` to prevent equity dilution from masking weak GAAP profitability.
2. **Audit Go-to-Market Productivity Before Scaling S&M Budgets (High Priority):** For companies operating below `0.30x` S&M Efficiency, pause incremental sales quota expansion and reallocate spend toward high-payback customer segments to lift conversion toward the `0.45x–0.65x` tier without inflating `S&M % Revenue`.
3. **Accelerate G&A Operating Leverage & Gross Margin Discipline (Medium Priority):** Target `G&A % Revenue <= 12%` as firms scale past `$500M` in ARR/revenue through back-office automation and cloud infrastructure optimization to preserve `Gross Margin >= 78%`.
4. **Integrate RPO Growth as a Quarterly Early-Warning Indicator (Medium Priority):** Embed `RPO YoY %` and `RPO / TTM Revenue` coverage ratios into FP&A forecasting cadences to recalibrate hiring and OpEx commitments 2–4 quarters ahead of top-line deceleration.

## Analysis Presentation

The executive presentation synthesizes the 10-stage SEC EDGAR investigation into a 15-slide dark-mode deck designed for CFOs, FP&A leaders, and institutional SaaS analysts. Both editable PowerPoint and static PDF exports are stored in `presentation/`.

- **Executive Summary & Context (Slides 1–4):** Portfolio scale (`$229.72B` revenue, `$62.49B` FCF, `$29.69B` SBC), post-2021 market regime shift, and core business questions.
- **Data Governance & Methodology (Slides 5–7):** SEC EDGAR dataset coverage (`91` companies, `2,414` TTM rows), quality flags (`8` recast years), and non-parametric statistical framework.
- **Empirical Findings & Synthesis (Slides 8–12):** Quadrant composition, paired Wilcoxon shift (`n = 56`), SBC dilution collapse (`38.6%` → `4.9%`), and scale/S&M efficiency differentials.
- **Recommendations & Technical Appendix (Slides 13–15):** Dual-lens governance action plan, next steps for NRR integration, and KPI formula appendix.
- **PowerPoint Deliverable:** [SaaS Rule of 40 & Cash Efficiency Analysis.pptx](presentation/SaaS%20Rule%20of%2040%20%26%20Cash%20Efficiency%20Analysis.pptx)
- **PDF Deliverable:** [SaaS Rule of 40 & Cash Efficiency Analysis.pdf](presentation/SaaS%20Rule%20of%2040%20%26%20Cash%20Efficiency%20Analysis.pdf)

## Reproducibility & Execution

To reproduce the complete analytical pipeline—from raw SEC EDGAR profiling and feature engineering to statistical testing and launching the interactive dashboard—execute the following steps from the repository root:

1. **Create a Python virtual environment and install analytical dependencies:**
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   pip install -r scripts/requirements.txt
   ```
2. **Run the 3-stage data profiling, transformation, and statistical analysis scripts sequentially:**
   ```bash
   python scripts/01_profile_and_clean.py
   python scripts/02_transform.py
   python scripts/03_eda_and_analysis.py
   ```
3. **Start the FastAPI analytical backend service (`port 8000`):**
   ```bash
   pip install -r dashboard/python/backend/requirements.txt
   uvicorn dashboard.python.backend.main:app --host 127.0.0.1 --port 8000
   ```
4. **Install frontend packages and launch the Next.js interactive dashboard (`port 3000`):**
   ```bash
   cd dashboard/python/frontend
   npm install
   npm run dev
   ```
5. **Access the interactive dashboard** in a web browser at `http://localhost:3000` to explore global margin basis filters, scale tiers, quadrant scatter plots, and company-level metrics.

## Contributing

Contributions to extend the analytical cohort, add new efficiency metrics, or enhance dashboard interactivity are welcome. Please follow this standard workflow:

1. Fork the repository.
2. Create a feature branch for your change (`git checkout -b feature/your-feature`).
3. Make the changes cleanly without altering raw SEC source CSVs.
4. Validate or re-run the Python pipeline (`01_profile_and_clean.py`, `02_transform.py`, `03_eda_and_analysis.py`) and dashboard checks when applicable.
5. Commit and push your branch to your fork.
6. Open a pull request with a clear explanation of the analytical or visual enhancement.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.

## Author & Contact

**Yohanes Dimas Pratama**

- GitHub: [github.com/weztcy](https://github.com/weztcy)
- Portfolio: [yohanesdimas.com](https://yohanesdimas.com)
- LinkedIn: [linkedin.com/in/yohanes-dimas](https://www.linkedin.com/in/yohanes-dimas)
