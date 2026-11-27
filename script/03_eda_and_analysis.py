"""Stage 6 & 7: Exploratory Data Analysis and Statistical SaaS Rule of 40 & Cash Efficiency Analysis."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"


def safe_round(val: float | int | None, digits: int = 2) -> float | None:
    if val is None or pd.isna(val) or np.isinf(val):
        return None
    return round(float(val), digits)


def summarize_series(s: pd.Series) -> dict:
    s = s.dropna()
    if s.empty:
        return {"n": 0}
    return {
        "n": int(len(s)),
        "mean": safe_round(s.mean()),
        "std": safe_round(s.std(ddof=1)) if len(s) > 1 else 0.0,
        "min": safe_round(s.min()),
        "p10": safe_round(s.quantile(0.10)),
        "p25": safe_round(s.quantile(0.25)),
        "median": safe_round(s.median()),
        "p75": safe_round(s.quantile(0.75)),
        "p90": safe_round(s.quantile(0.90)),
        "max": safe_round(s.max()),
        "skewness": safe_round(stats.skew(s), 3) if len(s) > 2 else None,
    }


def main() -> None:
    ttm = pd.read_csv(DATASET_DIR / "saas_ttm_enriched.csv", dtype={"cik": str, "sic_code": str})
    annual = pd.read_csv(DATASET_DIR / "saas_annual_enriched.csv", dtype={"cik": str, "sic_code": str})
    quarterly = pd.read_csv(DATASET_DIR / "saas_quarterly_enriched.csv", dtype={"cik": str, "sic_code": str})
    latest = pd.read_csv(DATASET_DIR / "saas_company_latest.csv", dtype={"cik": str, "sic_code": str})

    # Inspect insufficient history companies in latest
    insuff = latest[latest["rule_of_40_quadrant"] == "Insufficient History"][
        ["ticker", "company_name", "period_end", "revenue_usd", "revenue_yoy_pct", "fcf_margin_pct", "rule_of_40_fcf"]
    ].to_dict(orient="records")

    # 1. Headline KPIs on latest snapshot (all 91 companies + 83 with Rule of 40)
    valid_r40 = latest[latest["rule_of_40_fcf"].notna()].copy()
    valid_sbc_r40 = latest[latest["rule_of_40_fcf_ex_sbc"].notna()].copy()

    headline_kpis = {
        "total_companies": int(len(latest)),
        "companies_with_valid_rule_of_40": int(len(valid_r40)),
        "companies_passing_rule_of_40_fcf": int((valid_r40["rule_of_40_fcf"] >= 40.0).sum()),
        "rule_of_40_pass_rate_pct": safe_round((valid_r40["rule_of_40_fcf"] >= 40.0).mean() * 100.0),
        "companies_passing_rule_of_40_opinc": int((valid_r40["rule_of_40_opinc"] >= 40.0).sum()),
        "companies_passing_rule_of_40_ex_sbc": int((valid_sbc_r40["rule_of_40_fcf_ex_sbc"] >= 40.0).sum()),
        "rule_of_40_ex_sbc_pass_rate_pct": safe_round((valid_sbc_r40["rule_of_40_fcf_ex_sbc"] >= 40.0).mean() * 100.0),
        "total_latest_ttm_revenue_usd_bn": safe_round(latest["revenue_usd"].sum() / 1e9, 2),
        "total_latest_ttm_fcf_usd_bn": safe_round(latest["fcf_usd"].sum() / 1e9, 2),
        "total_latest_ttm_sbc_usd_bn": safe_round(latest["share_based_compensation_usd"].sum() / 1e9, 2),
        "aggregate_fcf_margin_pct": safe_round((latest["fcf_usd"].sum() / latest["revenue_usd"].sum()) * 100.0),
        "aggregate_sbc_pct_rev": safe_round((latest["share_based_compensation_usd"].sum() / latest["revenue_usd"].sum()) * 100.0),
        "median_revenue_yoy_pct": safe_round(valid_r40["revenue_yoy_pct"].median()),
        "median_gross_margin_pct": safe_round(latest["gross_margin_pct"].median()),
        "median_operating_margin_pct": safe_round(latest["operating_margin_pct"].median()),
        "median_fcf_margin_pct": safe_round(latest["fcf_margin_pct"].median()),
        "median_fcf_ex_sbc_margin_pct": safe_round(latest["fcf_ex_sbc_margin_pct"].median()),
        "median_rule_of_40_fcf": safe_round(valid_r40["rule_of_40_fcf"].median()),
        "median_rule_of_40_opinc": safe_round(valid_r40["rule_of_40_opinc"].median()),
        "median_rule_of_40_ex_sbc": safe_round(valid_sbc_r40["rule_of_40_fcf_ex_sbc"].median()),
        "median_sbc_pct_rev": safe_round(latest["sbc_pct_rev"].median()),
        "positive_fcf_companies_count": int((latest["fcf_margin_pct"] > 0).sum()),
        "positive_opinc_companies_count": int((latest["operating_margin_pct"] > 0).sum()),
        "positive_fcf_ex_sbc_companies_count": int((latest["fcf_ex_sbc_margin_pct"] > 0).sum()),
    }

    # 2. EDA Univariate Distributions (Latest Snapshot)
    eda_metrics = [
        "revenue_yoy_pct",
        "gross_margin_pct",
        "operating_margin_pct",
        "fcf_margin_pct",
        "fcf_ex_sbc_margin_pct",
        "sbc_pct_rev",
        "rule_of_40_fcf",
        "rule_of_40_opinc",
        "rule_of_40_fcf_ex_sbc",
        "sm_pct_rev",
        "rd_pct_rev",
        "ga_pct_rev",
        "sm_efficiency_ratio",
        "rpo_to_rev_ratio",
        "deferred_rev_pct_rev",
        "capex_intensity_pct",
    ]
    univariate_latest = {m: summarize_series(latest[m]) for m in eda_metrics if m in latest.columns}

    # 3. Multi-Year Calendar-Quarter Trend (2019-Q4 to 2026-Q3, keeping periods with >= 25 companies)
    ttm_trend = (
        ttm[ttm["calendar_quarter_label"].notna()]
        .groupby("calendar_quarter_label", as_index=False)
        .agg(
            companies_count=("cik", "nunique"),
            r40_valid_count=("rule_of_40_fcf", lambda x: int(x.notna().sum())),
            median_rev_yoy_pct=("revenue_yoy_pct", "median"),
            median_gross_margin_pct=("gross_margin_pct", "median"),
            median_op_margin_pct=("operating_margin_pct", "median"),
            median_fcf_margin_pct=("fcf_margin_pct", "median"),
            median_fcf_ex_sbc_margin_pct=("fcf_ex_sbc_margin_pct", "median"),
            median_sbc_pct_rev=("sbc_pct_rev", "median"),
            median_rule_of_40_fcf=("rule_of_40_fcf", "median"),
            median_rule_of_40_opinc=("rule_of_40_opinc", "median"),
            r40_pass_rate_pct=("passes_rule_of_40_fcf", lambda x: x.dropna().mean() * 100.0 if x.dropna().size > 0 else np.nan),
            median_sm_pct=("sm_pct_rev", "median"),
            median_rd_pct=("rd_pct_rev", "median"),
            median_ga_pct=("ga_pct_rev", "median"),
            median_sm_efficiency=("sm_efficiency_ratio", "median"),
            total_ttm_revenue_bn=("revenue_usd", lambda x: x.sum() / 1e9),
            total_ttm_fcf_bn=("fcf_usd", lambda x: x.sum() / 1e9),
        )
        .sort_values("calendar_quarter_label")
    )
    ttm_trend = ttm_trend[ttm_trend["companies_count"] >= 20].copy()

    # 4. Segmentation by Scale Tier, Quadrant, SIC Code, Exchange
    scale_order = ["Mega (>$5B)", "Large ($1B-$5B)", "Mid ($500M-$1B)", "Small (<$500M)"]
    by_scale = (
        valid_r40.groupby("scale_tier", as_index=False)
        .agg(
            companies=("cik", "count"),
            r40_pass_rate_pct=("passes_rule_of_40_fcf", lambda x: x.mean() * 100.0),
            median_rev_yoy_pct=("revenue_yoy_pct", "median"),
            median_gross_margin_pct=("gross_margin_pct", "median"),
            median_op_margin_pct=("operating_margin_pct", "median"),
            median_fcf_margin_pct=("fcf_margin_pct", "median"),
            median_fcf_ex_sbc_margin_pct=("fcf_ex_sbc_margin_pct", "median"),
            median_sbc_pct_rev=("sbc_pct_rev", "median"),
            median_rule_of_40_fcf=("rule_of_40_fcf", "median"),
            median_sm_pct=("sm_pct_rev", "median"),
            median_rd_pct=("rd_pct_rev", "median"),
            median_sm_efficiency=("sm_efficiency_ratio", "median"),
            total_revenue_bn=("revenue_usd", lambda x: x.sum() / 1e9),
            total_fcf_bn=("fcf_usd", lambda x: x.sum() / 1e9),
        )
    )
    by_scale["scale_order"] = by_scale["scale_tier"].map({k: i for i, k in enumerate(scale_order)})
    by_scale = by_scale.sort_values("scale_order").drop(columns=["scale_order"])

    by_quadrant = (
        latest.groupby("rule_of_40_quadrant", as_index=False)
        .agg(
            companies=("cik", "count"),
            median_revenue_bn=("revenue_usd", lambda x: x.median() / 1e9),
            median_rev_yoy_pct=("revenue_yoy_pct", "median"),
            median_gross_margin_pct=("gross_margin_pct", "median"),
            median_op_margin_pct=("operating_margin_pct", "median"),
            median_fcf_margin_pct=("fcf_margin_pct", "median"),
            median_sbc_pct_rev=("sbc_pct_rev", "median"),
            median_fcf_ex_sbc_margin_pct=("fcf_ex_sbc_margin_pct", "median"),
            median_rule_of_40_fcf=("rule_of_40_fcf", "median"),
            median_sm_efficiency=("sm_efficiency_ratio", "median"),
            median_rpo_to_rev=("rpo_to_rev_ratio", "median"),
        )
        .sort_values("companies", ascending=False)
    )

    by_sic = (
        valid_r40.groupby(["sic_code", "sic_description"], as_index=False)
        .agg(
            companies=("cik", "count"),
            r40_pass_rate_pct=("passes_rule_of_40_fcf", lambda x: x.mean() * 100.0),
            median_rev_yoy_pct=("revenue_yoy_pct", "median"),
            median_fcf_margin_pct=("fcf_margin_pct", "median"),
            median_rule_of_40_fcf=("rule_of_40_fcf", "median"),
            median_sbc_pct_rev=("sbc_pct_rev", "median"),
        )
        .sort_values("companies", ascending=False)
    )

    # 5. Correlation Matrix (Spearman rho on latest snapshot)
    corr_cols = [
        "revenue_usd",
        "revenue_yoy_pct",
        "gross_margin_pct",
        "operating_margin_pct",
        "fcf_margin_pct",
        "fcf_ex_sbc_margin_pct",
        "sbc_pct_rev",
        "rule_of_40_fcf",
        "sm_pct_rev",
        "rd_pct_rev",
        "ga_pct_rev",
        "sm_efficiency_ratio",
        "rpo_to_rev_ratio",
    ]
    corr_df = valid_r40[corr_cols].corr(method="spearman").round(3)

    # 6. Formal Statistical Hypothesis Tests
    stat_tests = {}

    # Test A: Do Rule of 40 Passers (>=40) differ significantly from Non-Passers (<40) in S&M Efficiency, Gross Margin, Scale (Revenue), SBC %?
    pass_grp = valid_r40[valid_r40["rule_of_40_fcf"] >= 40.0]
    fail_grp = valid_r40[valid_r40["rule_of_40_fcf"] < 40.0]
    for metric in ["revenue_usd", "gross_margin_pct", "sbc_pct_rev", "sm_pct_rev", "rd_pct_rev", "ga_pct_rev", "sm_efficiency_ratio", "rpo_to_rev_ratio"]:
        x = pass_grp[metric].dropna()
        y = fail_grp[metric].dropna()
        if len(x) >= 5 and len(y) >= 5:
            u_stat, p_val = stats.mannwhitneyu(x, y, alternative="two-sided")
            stat_tests[f"mw_pass_vs_fail_{metric}"] = {
                "pass_n": int(len(x)),
                "fail_n": int(len(y)),
                "pass_median": safe_round(x.median(), 3),
                "fail_median": safe_round(y.median(), 3),
                "u_statistic": safe_round(u_stat, 2),
                "p_value": round(float(p_val), 6),
                "significant_alpha_05": bool(p_val < 0.05),
            }

    # Test B: Paired Wilcoxon signed-rank test on Growth vs FCF Margin shift from 2021-Q4 to Latest (same companies)
    paired_2021 = valid_r40.dropna(subset=["fy2021_rule_of_40_fcf", "rule_of_40_fcf"]).copy()
    if len(paired_2021) >= 10:
        for col_now, col_21, label in [
            ("revenue_yoy_pct", "fy2021_rev_yoy_pct", "rev_yoy_2021_vs_latest"),
            ("fcf_margin_pct", "fy2021_fcf_margin_pct", "fcf_margin_2021_vs_latest"),
            ("rule_of_40_fcf", "fy2021_rule_of_40_fcf", "rule_of_40_2021_vs_latest"),
            ("sbc_pct_rev", "fy2021_sbc_pct_rev", "sbc_pct_2021_vs_latest"),
        ]:
            w_stat, p_val = stats.wilcoxon(paired_2021[col_now], paired_2021[col_21])
            stat_tests[f"wilcoxon_{label}"] = {
                "n_paired": int(len(paired_2021)),
                "median_2021q4": safe_round(paired_2021[col_21].median()),
                "median_latest": safe_round(paired_2021[col_now].median()),
                "median_shift_pp": safe_round((paired_2021[col_now] - paired_2021[col_21]).median()),
                "w_statistic": safe_round(w_stat, 2),
                "p_value": round(float(p_val), 8),
                "significant_alpha_05": bool(p_val < 0.05),
            }

    # Test C: Spearman correlation tests on key SaaS relationships
    spearman_pairs = [
        ("log_revenue", "fcf_margin_pct"),
        ("log_revenue", "sbc_pct_rev"),
        ("log_revenue", "rule_of_40_fcf"),
        ("revenue_yoy_pct", "fcf_margin_pct"),
        ("sm_efficiency_ratio", "rule_of_40_fcf"),
        ("gross_margin_pct", "fcf_margin_pct"),
        ("sbc_pct_rev", "fcf_margin_pct"),
        ("sbc_pct_rev", "operating_margin_pct"),
        ("rpo_yoy_pct", "revenue_yoy_pct"),
    ]
    valid_r40["log_revenue"] = np.log10(valid_r40["revenue_usd"].clip(lower=1))
    for a, b in spearman_pairs:
        sub = valid_r40[[a, b]].dropna()
        if len(sub) >= 10:
            rho, p_val = stats.spearmanr(sub[a], sub[b])
            stat_tests[f"spearman_{a}_vs_{b}"] = {
                "n": int(len(sub)),
                "rho": round(float(rho), 4),
                "p_value": round(float(p_val), 8),
                "significant_alpha_05": bool(p_val < 0.05),
            }

    # Test D: Kruskal-Wallis across Scale Tiers for FCF Margin, Revenue Growth, Rule of 40, SBC %
    for metric in ["fcf_margin_pct", "revenue_yoy_pct", "rule_of_40_fcf", "sbc_pct_rev"]:
        groups = [g[metric].dropna().values for _, g in valid_r40.groupby("scale_tier") if len(g[metric].dropna()) >= 3]
        if len(groups) >= 3:
            h_stat, p_val = stats.kruskal(*groups)
            stat_tests[f"kruskal_scale_{metric}"] = {
                "h_statistic": safe_round(h_stat, 3),
                "p_value": round(float(p_val), 8),
                "significant_alpha_05": bool(p_val < 0.05),
            }

    # 7. Top & Bottom Performers + Biggest 2021->2026 Improvers
    top_r40 = (
        valid_r40.sort_values("rule_of_40_fcf", ascending=False)
        .head(15)[
            [
                "ticker", "company_name", "period_end", "scale_tier", "revenue_usd",
                "revenue_yoy_pct", "fcf_margin_pct", "operating_margin_pct", "sbc_pct_rev",
                "fcf_ex_sbc_margin_pct", "rule_of_40_fcf", "rule_of_40_fcf_ex_sbc", "rule_of_40_quadrant",
            ]
        ]
        .to_dict(orient="records")
    )
    bottom_r40 = (
        valid_r40.sort_values("rule_of_40_fcf", ascending=True)
        .head(10)[
            [
                "ticker", "company_name", "period_end", "scale_tier", "revenue_usd",
                "revenue_yoy_pct", "fcf_margin_pct", "operating_margin_pct", "sbc_pct_rev",
                "rule_of_40_fcf", "rule_of_40_quadrant",
            ]
        ]
        .to_dict(orient="records")
    )
    biggest_sbc_gap = (
        valid_r40.assign(gaap_vs_fcf_gap=valid_r40["fcf_margin_pct"] - valid_r40["operating_margin_pct"])
        .sort_values("sbc_pct_rev", ascending=False)
        .head(12)[
            [
                "ticker", "company_name", "revenue_usd", "operating_margin_pct", "fcf_margin_pct",
                "sbc_pct_rev", "fcf_ex_sbc_margin_pct", "rule_of_40_fcf", "rule_of_40_fcf_ex_sbc",
            ]
        ]
        .to_dict(orient="records")
    )
    biggest_r40_improvers = (
        paired_2021.sort_values("delta_rule40_since_2021q4", ascending=False)
        .head(10)[
            [
                "ticker", "company_name", "fy2021_rev_yoy_pct", "revenue_yoy_pct",
                "fy2021_fcf_margin_pct", "fcf_margin_pct", "fy2021_rule_of_40_fcf",
                "rule_of_40_fcf", "delta_rule40_since_2021q4", "delta_fcf_margin_since_2021q4",
            ]
        ]
        .to_dict(orient="records")
    )

    # Concentration / Contribution Analysis
    latest_sorted_rev = latest.sort_values("revenue_usd", ascending=False)
    top10_rev_share = latest_sorted_rev.head(10)["revenue_usd"].sum() / latest["revenue_usd"].sum() * 100.0
    latest_sorted_fcf = latest.sort_values("fcf_usd", ascending=False)
    positive_fcf_sum = latest[latest["fcf_usd"] > 0]["fcf_usd"].sum()
    top10_fcf_share = latest_sorted_fcf.head(10)["fcf_usd"].sum() / positive_fcf_sum * 100.0 if positive_fcf_sum > 0 else np.nan

    results = {
        "headline_kpis": headline_kpis,
        "concentration": {
            "top10_companies_revenue_share_pct": safe_round(top10_rev_share),
            "top10_companies_share_of_positive_fcf_pct": safe_round(top10_fcf_share),
            "top5_revenue_tickers": latest_sorted_rev.head(5)[["ticker", "revenue_usd", "fcf_usd", "rule_of_40_fcf"]].to_dict(orient="records"),
        },
        "insufficient_history_companies": insuff,
        "univariate_latest": univariate_latest,
        "ttm_trend_by_calendar_quarter": ttm_trend.round(2).to_dict(orient="records"),
        "by_scale_tier": by_scale.round(2).to_dict(orient="records"),
        "by_quadrant": by_quadrant.round(2).to_dict(orient="records"),
        "by_sic_code": by_sic.round(2).to_dict(orient="records"),
        "spearman_corr_matrix": corr_df.to_dict(),
        "statistical_tests": stat_tests,
        "top_15_rule_of_40": top_r40,
        "bottom_10_rule_of_40": bottom_r40,
        "top_12_sbc_intensity": biggest_sbc_gap,
        "top_10_improvers_since_2021q4": biggest_r40_improvers,
    }

    with open(DATASET_DIR / "analysis_results.json", "w", encoding="utf-8") as fh:
        json.dump(results, fh, indent=2, default=lambda x: None if pd.isna(x) else x)

    print("Saved dataset/analysis_results.json")
    print("Headline KPIs:", json.dumps(headline_kpis, indent=2))
    print("\nScale Tier summary:")
    print(by_scale[["scale_tier", "companies", "r40_pass_rate_pct", "median_rev_yoy_pct", "median_fcf_margin_pct", "median_rule_of_40_fcf", "median_sbc_pct_rev"]].to_string(index=False))
    print("\nStatistical tests highlights:")
    for k, v in stat_tests.items():
        if v.get("significant_alpha_05"):
            print(f"  [SIG] {k}: {v}")


if __name__ == "__main__":
    main()
