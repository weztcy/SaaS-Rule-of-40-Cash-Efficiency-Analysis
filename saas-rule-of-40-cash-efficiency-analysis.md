# Portfolio Project Data — SaaS Rule of 40 & Cash Efficiency Analysis

- **Category:** `data-analysis` (`Data Analytics`)
- **Accent Color:** `emerald`
- **Target Assets Folder:** `public/images/projects/saas_rule_of_40/`
- **Required Local Images:** `banner.webp`, `slide01.webp` .. `slide15.webp`

## TypeScript Data (`ProjectCaseStudy`)

```typescript
{
  "id": "saas-rule-of-40-cash-efficiency-analysis",
  "code": "PRO-109 // DA-31",
  "title": "SaaS Rule of 40 & Cash Efficiency Analysis",
  "category": "data-analysis",
  "categoryLabel": "Data Analytics",
  "year": "2026",
  "status": "Completed",
  "accentColor": "emerald",
  "repoUrl": "https://github.com/weztcy/SaaS-Rule-of-40-Cash-Efficiency-Analysis",
  "license": "MIT License",
  "banner": "/images/projects/saas_rule_of_40/banner.webp",
  "summary": "Rule of 40 and cash efficiency analysis across 91 US public SaaS companies (2018-2026) using SEC EDGAR filings, non-parametric tests, and dashboards.",
  "projectDescription": "End-to-end financial analytics study evaluating 91 US public SaaS companies from SEC EDGAR filings (2018-2026). Computes FCF, SBC-adjusted margins, and Rule of 40 across three bases, paired with Wilcoxon, Kruskal-Wallis, Mann-Whitney U tests, and a dark-mode interactive dashboard.",
  "architectureSummary": "SEC EDGAR XBRL Filings -> Python Profiling & Feature Engineering -> Non-Parametric Statistical Testing -> FastAPI & Next.js Dashboard",
  "techStack": [
    "Python",
    "Pandas",
    "NumPy",
    "SciPy",
    "Statsmodels",
    "Scikit-Learn",
    "FastAPI",
    "Next.js",
    "React",
    "TypeScript",
    "Tailwind CSS",
    "Canva"
  ],
  "telemetryMatrix": {
    "projectType": "Code-Based Data Analytics",
    "targetPlatform": "Python Pipeline & Web Dashboard",
    "primaryDomain": "SaaS Financial & Cash Efficiency",
    "architecturePipeline": "SEC EDGAR -> Python -> FastAPI & Next.js",
    "testingAndAudit": "Statistical & Visual QA Verified",
    "projectStatus": "Completed",
    "projectYear": "2026"
  },
  "dataAnalyticsProjectInfo": {
    "projectType": "Financial Analytics & Interactive Dashboard",
    "developmentStatus": "Completed",
    "analysisYear": "2026",
    "dataDomain": "Public SaaS Financial Performance",
    "projectCategory": "Data Analytics"
  },
  "dataAnalyticsBusinessContext": "Following the 2021 market peak, public SaaS valuations shifted from growth-at-all-costs toward cash efficiency. However, standard Free Cash Flow masks heavy Share-Based Compensation dilution, creating a blind spot between headline cash generation and true GAAP operating profitability.",
  "dataAnalyticsAnalyticalObjectives": [
    {
      "title": "Tri-Basis Rule of 40 Benchmarking",
      "description": "Measure Rule of 40 pass rates and quadrant distribution across Free Cash Flow, GAAP Operating Income, and FCF ex-SBC lenses on the latest 2026 TTM cohort.",
      "targetMetric": "Rule of 40 Pass Rate (%)"
    },
    {
      "title": "SBC Dilution Impact Quantification",
      "description": "Quantify the spread between reported FCF Margin and FCF ex-SBC Margin to isolate firms whose cash efficiency survives equity compensation adjustments.",
      "targetMetric": "FCF ex-SBC Margin (%)"
    },
    {
      "title": "Post-2021 Regime Shift Verification",
      "description": "Evaluate paired longitudinal shifts from 2021-Q4 to 2026 across 56 matched companies to test how cash discipline offset revenue deceleration.",
      "targetMetric": "Median Paired Shift (pp)"
    },
    {
      "title": "Scale, Go-to-Market & RPO Drivers",
      "description": "Identify whether revenue scale tiers, G&A leverage, S&M conversion efficiency, and RPO backlog growth significantly separate Rule of 40 passers from non-passers.",
      "targetMetric": "S&M Efficiency & RPO Rho"
    }
  ],
  "dataAnalyticsDatasetOverview": {
    "dataSource": "SEC EDGAR XBRL Company Facts, Submissions & Financial Statement Data Sets",
    "dataPeriod": "2018-2026 (Quarterly 2017-Q3 to 2026-Q3; TTM 2018-Q2 to 2026-Q3)",
    "recordsCount": "2,414 TTM / 2,698 Quarterly / 681 Annual Records (91 Companies)",
    "variablesCount": "75 Engineered Variables (Latest Snapshot)",
    "description": "Audited US-GAAP financial filings in USD covering 91 public SaaS firms (SIC 7370-7374) refreshed on 2026-11-15, spanning revenue, gross profit, OpEx lines, operating cash flow, CapEx, capitalized software, SBC, RPO, and deferred revenue."
  },
  "dataAnalyticsDataPreparation": [
    {
      "step": "01",
      "title": "Multi-Table Profiling & Integrity Audit",
      "description": "Audited all four raw SEC EDGAR tables in Python, confirming 100% completeness on core revenue and identity columns, zero duplicate keys, zero orphan CIKs, and zero forbidden negative expense values.",
      "badge": "Quality Audit"
    },
    {
      "step": "02",
      "title": "Controlled Gross Profit Derivation",
      "description": "Derived gross_profit_usd_clean from revenue minus cost of revenue where explicit totals were omitted by filers, filling 44 annual, 177 quarterly, and 161 TTM rows while tagging derived flags.",
      "badge": "Imputation"
    },
    {
      "step": "03",
      "title": "Recast Flagging & Metadata Parsing",
      "description": "Preserved 8 recast company-years (32 quarterly rows including BILL FY2026 Q1 restatement) with explicit boolean flags and parsed semicolon-delimited exchange and SEC filer tiers.",
      "badge": "Standardization"
    },
    {
      "step": "04",
      "title": "Financial Feature Engineering & Alignment",
      "description": "Aligned TTM windows to calendar quarters, computed YoY self-joins (330-400 day window), engineered FCF, FCF ex-SBC, tri-basis Rule of 40, S&M efficiency, scale tiers, quadrants, and 2021-Q4 paired benchmarks.",
      "badge": "Feature Engineering"
    }
  ],
  "analyticalMethodology": {
    "summary": "Non-parametric statistical framework at alpha 0.05 designed for heavily skewed financial ratios across 91 SaaS firms. Combines paired Wilcoxon Signed-Rank regime-shift tests, Mann-Whitney U passer comparisons, Kruskal-Wallis scale tests, and Spearman rank correlations.",
    "methods": [
      {
        "name": "Wilcoxon Signed-Rank Test",
        "description": "Tested paired longitudinal changes across 56 matched companies between 2021-Q4 and the latest 2026 TTM period for revenue growth, FCF margin, SBC intensity, and Rule of 40.",
        "badge": "Paired Longitudinal"
      },
      {
        "name": "Mann-Whitney U Comparison",
        "description": "Evaluated operational medians between Rule of 40 passers (n=32) and non-passers (n=51) across S&M efficiency, gross margin, G&A leverage, R&D intensity, and revenue scale.",
        "badge": "Group Testing"
      },
      {
        "name": "Kruskal-Wallis Scale Segmentation",
        "description": "Assessed monotonic differences in FCF margin, revenue growth, SBC intensity, and Rule of 40 across Mega, Large, Mid, and Small revenue tiers.",
        "badge": "Multi-Tier Test"
      },
      {
        "name": "Spearman Rank Correlation",
        "description": "Quantified monotonic associations linking log revenue scale, S&M efficiency, gross margin, SBC intensity, and RPO YoY growth to Rule of 40 and cash margins.",
        "badge": "Rank Correlation"
      }
    ]
  },
  "analysisWorkflow": {
    "summary": "End-to-end 10-stage Data Analytics workflow spanning SEC EDGAR ingestion, Python cleaning and statistical verification, interactive web dashboard delivery, and executive presentation.",
    "steps": [
      {
        "stepNumber": "01",
        "phase": "Business Understanding",
        "title": "KPI Definition & SaaS Cohort Scoping",
        "description": "Defined tri-basis Rule of 40 KPIs, SBC-adjusted FCF metrics, S&M efficiency, and cohort boundaries across 91 US-GAAP public SaaS filers."
      },
      {
        "stepNumber": "02",
        "phase": "Data Understanding",
        "title": "SEC EDGAR Schema & Granularity Mapping",
        "description": "Mapped 1:N company-to-filing relationships and 1:1 TTM-to-quarterly calendar alignments across 2018-2026 filings."
      },
      {
        "stepNumber": "03",
        "phase": "Data Profiling",
        "title": "Six-Dimension Quality & Anomaly Audit",
        "description": "Verified zero duplicate keys, identified 8 recast company-years, and validated upper-tail Mega-Cap outliers as legitimate SEC disclosures."
      },
      {
        "stepNumber": "04",
        "phase": "Data Cleaning",
        "title": "Controlled Derivation & Quality Flagging",
        "description": "Generated clean CSV datasets with derived gross profit flags, recast indicators, and parsed filer metadata without altering raw files."
      },
      {
        "stepNumber": "05",
        "phase": "Data Transformation",
        "title": "SaaS Financial Feature Engineering",
        "description": "Built enriched annual, quarterly, TTM, and 91-row latest snapshot datasets with 2021-Q4 paired benchmarks and quadrant labels."
      },
      {
        "stepNumber": "06",
        "phase": "Exploratory Data Analysis",
        "title": "Skewness, Trend & Concentration Profiling",
        "description": "Profiled 16 univariate metrics, 2019-2026 calendar-quarter trajectories, and top-10 firm revenue and FCF concentration."
      },
      {
        "stepNumber": "07",
        "phase": "Statistical Analysis",
        "title": "Non-Parametric Hypothesis Verification",
        "description": "Executed Wilcoxon, Mann-Whitney U, Kruskal-Wallis, and Spearman correlation tests at alpha 0.05 in Python."
      },
      {
        "stepNumber": "08",
        "phase": "Data Visualization",
        "title": "Dark-Mode Interactive Dashboard Build",
        "description": "Developed a FastAPI and Next.js single-page analytics dashboard with global filters, custom SVG plots, and full-page PNG export."
      },
      {
        "stepNumber": "09",
        "phase": "Insight Generation",
        "title": "Executive Findings & Strategic Action Plan",
        "description": "Synthesized SBC dilution illusions, scale operating leverage, and S&M conversion insights into prioritized executive recommendations."
      },
      {
        "stepNumber": "10",
        "phase": "Presentation",
        "title": "15-Slide Executive Deck Delivery",
        "description": "Compiled and exported the 15-slide dark-mode executive presentation in both PPTX and PDF formats."
      }
    ]
  },
  "dataAnalyticsPresentationSlides": [
    {
      "slideNumber": 1,
      "title": "Executive Cover & Cohort Scope",
      "imageUrl": "/images/projects/saas_rule_of_40/slide01.webp"
    },
    {
      "slideNumber": 2,
      "title": "Executive Summary & Multi-Lens Rule of 40 Gap",
      "imageUrl": "/images/projects/saas_rule_of_40/slide02.webp"
    },
    {
      "slideNumber": 3,
      "title": "Business Context & Problem Statement",
      "imageUrl": "/images/projects/saas_rule_of_40/slide03.webp"
    },
    {
      "slideNumber": 4,
      "title": "Business Objectives & Analytical Questions",
      "imageUrl": "/images/projects/saas_rule_of_40/slide04.webp"
    },
    {
      "slideNumber": 5,
      "title": "Dataset Overview & Analytical Boundaries",
      "imageUrl": "/images/projects/saas_rule_of_40/slide05.webp"
    },
    {
      "slideNumber": 6,
      "title": "Data Quality & Preparation Audit",
      "imageUrl": "/images/projects/saas_rule_of_40/slide06.webp"
    },
    {
      "slideNumber": 7,
      "title": "Analytical Methodology & Statistical Framework",
      "imageUrl": "/images/projects/saas_rule_of_40/slide07.webp"
    },
    {
      "slideNumber": 8,
      "title": "Overall Performance Overview & Quadrant Distribution",
      "imageUrl": "/images/projects/saas_rule_of_40/slide08.webp"
    },
    {
      "slideNumber": 9,
      "title": "Regime Shift 2021-2026 (Paired Wilcoxon Test)",
      "imageUrl": "/images/projects/saas_rule_of_40/slide09.webp"
    },
    {
      "slideNumber": 10,
      "title": "Cash Illusion vs. SBC Reality",
      "imageUrl": "/images/projects/saas_rule_of_40/slide10.webp"
    },
    {
      "slideNumber": 11,
      "title": "Scale Effects & S&M Efficiency Drivers",
      "imageUrl": "/images/projects/saas_rule_of_40/slide11.webp"
    },
    {
      "slideNumber": 12,
      "title": "Business Insights & Interpretation Discipline",
      "imageUrl": "/images/projects/saas_rule_of_40/slide12.webp"
    },
    {
      "slideNumber": 13,
      "title": "Business Recommendations & Action Plan",
      "imageUrl": "/images/projects/saas_rule_of_40/slide13.webp"
    },
    {
      "slideNumber": 14,
      "title": "Conclusion & Next Steps",
      "imageUrl": "/images/projects/saas_rule_of_40/slide14.webp"
    },
    {
      "slideNumber": 15,
      "title": "Appendix & Technical Reference",
      "imageUrl": "/images/projects/saas_rule_of_40/slide15.webp"
    }
  ],
  "dataAnalyticsKeyFindings": [
    {
      "metricValue": "38.6%",
      "metricLabel": "Rule of 40 Pass Rate (FCF)",
      "title": "Fewer Than Two in Five SaaS Firms Clear Rule of 40",
      "description": "Out of 83 firms with complete TTM history, 32 achieve Rule of 40 on an FCF basis (median score 35.68), while 80 of 91 firms generate positive aggregate FCF totaling $62.49B on $229.72B revenue.",
      "impactTag": "Headline Benchmark"
    },
    {
      "metricValue": "4.9%",
      "metricLabel": "Rule of 40 Pass Rate (ex-SBC)",
      "title": "SBC Dilution Collapses Real Rule of 40 Qualification",
      "description": "Deducting $29.69B in Share-Based Compensation lowers median FCF margin from 20.13% to 5.84% and leaves only 4 of 82 firms (ADSK, ADBE, QLYS, PTC) above 40, matching the GAAP Operating Income pass rate.",
      "impactTag": "Earnings Quality"
    },
    {
      "metricValue": "+8.37 pp",
      "metricLabel": "Paired FCF Margin Gain",
      "title": "Post-2021 Cash Discipline Replaced Hyper-Growth",
      "description": "Paired Wilcoxon testing across 56 matched firms (p < 0.0001) shows median revenue growth slowed -14.44 pp since 2021-Q4 while median FCF margin climbed +8.37 pp and SBC intensity declined -2.03 pp.",
      "impactTag": "Regime Shift"
    },
    {
      "metricValue": "87.5%",
      "metricLabel": "Mega-Cap Rule of 40 Pass Rate",
      "title": "Revenue Scale Unlocks Structural Operating Leverage",
      "description": "Pass rates rise monotonically from Small-Cap (<$500M) at 4.76% to Mega-Cap (>$5B) at 87.50% (Kruskal-Wallis H = 38.09, p < 0.0001), driven by lower G&A ratios (10.76% vs. 15.81%) and higher gross margins (79.49% vs. 73.96%).",
      "impactTag": "Scale Leverage"
    },
    {
      "metricValue": "2.38x",
      "metricLabel": "S&M Efficiency Advantage",
      "title": "Go-to-Market Return Outweighs S&M Budget Share",
      "description": "Rule of 40 passers spend virtually the same S&M share of revenue as non-passers (34.37% vs. 33.12%, p = 0.639) but generate 2.38x higher incremental revenue per S&M dollar (0.619x vs. 0.260x, p = 0.000003).",
      "impactTag": "GTM Efficiency"
    },
    {
      "metricValue": "0.77",
      "metricLabel": "RPO-to-Revenue Spearman Rho",
      "title": "Contracted Backlog Tightly Tracks Forward Growth",
      "description": "Year-over-year RPO growth exhibits a strong monotonic correlation with realized TTM revenue growth (rho = 0.7680, n = 68, p < 0.0001), validating RPO as an early operational signal.",
      "impactTag": "Leading Indicator"
    }
  ],
  "recommendationsAndConclusion": {
    "recommendations": [
      {
        "title": "Enforce Dual-Lens Rule of 40 & FCF ex-SBC Governance",
        "action": "Pair standard Rule of 40 targets with FCF ex-SBC Margin and an SBC-to-revenue ceiling below 15% for mature operators, benchmarking capital discipline against ADBE, ADSK, QLYS, and PTC.",
        "priority": "HIGH"
      },
      {
        "title": "Audit Go-to-Market Productivity Prior to S&M Expansion",
        "action": "Freeze incremental sales quota additions where S&M Efficiency sits below 0.30x and reallocate acquisition spend toward fastest-payback channels to raise efficiency toward 0.45x-0.65x.",
        "priority": "HIGH"
      },
      {
        "title": "Scale G&A Leverage and Cloud Gross Margin Discipline",
        "action": "Target G&A expense below 12% of revenue beyond $500M scale through internal workflow automation while optimizing cloud hosting efficiency to sustain gross margins at or above 78%.",
        "priority": "MEDIUM"
      },
      {
        "title": "Embed RPO Growth into Quarterly FP&A Forecasting",
        "action": "Track RPO YoY growth and RPO-to-TTM revenue coverage quarterly to adjust hiring and OpEx pacing 2 to 4 quarters ahead of top-line deceleration.",
        "priority": "STRATEGIC"
      }
    ],
    "conclusion": "Public SaaS firms achieved substantial cash discipline post-2021, lifting median FCF margin to 20.13%. Yet deducting $29.69B in SBC slashes Rule of 40 pass rates from 38.55% to 4.88%, proving scale, G&A leverage, and S&M conversion efficiency drive durable performance."
  },
  "dataAnalyticsSupportingFiles": [
    {
      "name": "01_profile_and_clean.py",
      "format": "PY"
    },
    {
      "name": "02_transform.py",
      "format": "PY"
    },
    {
      "name": "03_eda_and_analysis.py",
      "format": "PY"
    },
    {
      "name": "saas_company_latest.csv",
      "format": "CSV"
    },
    {
      "name": "saas_ttm_enriched.csv",
      "format": "CSV"
    },
    {
      "name": "analysis_results.json",
      "format": "JSON"
    },
    {
      "name": "dashboard/python/backend/main.py",
      "format": "PY"
    },
    {
      "name": "dashboard/exports/dashboard_full-page.png",
      "format": "PNG"
    },
    {
      "name": "SaaS Rule of 40 & Cash Efficiency Analysis.pptx",
      "format": "PPTX"
    },
    {
      "name": "SaaS Rule of 40 & Cash Efficiency Analysis.pdf",
      "format": "PDF"
    }
  ]
}
```
