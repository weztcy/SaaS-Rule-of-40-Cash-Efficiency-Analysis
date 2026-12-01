"""Stage 5: Data Transformation & SaaS Financial Feature Engineering."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"


def assign_scale_tier(rev: float | int | None) -> str:
    if pd.isna(rev):
        return "Unknown"
    if rev >= 5_000_000_000:
        return "Mega (>$5B)"
    if rev >= 1_000_000_000:
        return "Large ($1B-$5B)"
    if rev >= 500_000_000:
        return "Mid ($500M-$1B)"
    return "Small (<$500M)"


def assign_rule40_quadrant(row: pd.Series) -> str:
    r40 = row["rule_of_40_fcf"]
    g = row["revenue_yoy_pct"]
    fcf_m = row["fcf_margin_pct"]
    if pd.isna(r40) or pd.isna(g) or pd.isna(fcf_m):
        return "Insufficient History"
    if g >= 20.0 and fcf_m >= 20.0:
        return "Elite Compounder"
    if r40 >= 40.0 and g > fcf_m:
        return "Growth-Led (>=40)"
    if r40 >= 40.0 and fcf_m >= g:
        return "Cash-Led (>=40)"
    if fcf_m >= 0.0:
        return "Sub-40 Positive FCF"
    return "Cash-Burning (<40)"


def add_core_ratios(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    rev = out["revenue_usd"]

    out["total_capex_usd"] = np.where(
        out["capex_ppe_usd"].notna(),
        out["capex_ppe_usd"].fillna(0) + out["capitalized_software_usd"].fillna(0),
        np.nan,
    )
    out["fcf_usd"] = np.where(
        out["operating_cash_flow_usd"].notna() & out["total_capex_usd"].notna(),
        out["operating_cash_flow_usd"] - out["total_capex_usd"],
        np.nan,
    )
    out["fcf_ppe_only_usd"] = np.where(
        out["operating_cash_flow_usd"].notna() & out["capex_ppe_usd"].notna(),
        out["operating_cash_flow_usd"] - out["capex_ppe_usd"],
        np.nan,
    )
    out["fcf_ex_sbc_usd"] = np.where(
        out["fcf_usd"].notna() & out["share_based_compensation_usd"].notna(),
        out["fcf_usd"] - out["share_based_compensation_usd"],
        np.nan,
    )

    # Margins (% of revenue)
    out["gross_margin_pct"] = (out["gross_profit_usd_clean"] / rev) * 100.0
    out["operating_margin_pct"] = (out["operating_income_usd"] / rev) * 100.0
    out["ocf_margin_pct"] = (out["operating_cash_flow_usd"] / rev) * 100.0
    out["fcf_margin_pct"] = (out["fcf_usd"] / rev) * 100.0
    out["fcf_ex_sbc_margin_pct"] = (out["fcf_ex_sbc_usd"] / rev) * 100.0
    out["capex_intensity_pct"] = (out["total_capex_usd"] / rev) * 100.0
    out["sbc_pct_rev"] = (out["share_based_compensation_usd"] / rev) * 100.0

    # OpEx ratios (% of revenue)
    out["sm_pct_rev"] = (out["sales_and_marketing_expense_usd"] / rev) * 100.0
    out["rd_pct_rev"] = (out["research_and_development_expense_usd"] / rev) * 100.0
    out["ga_pct_rev"] = (out["general_and_administrative_expense_usd"] / rev) * 100.0
    out["total_opex_reported_usd"] = (
        out["sales_and_marketing_expense_usd"]
        + out["research_and_development_expense_usd"]
        + out["general_and_administrative_expense_usd"]
    )
    out["opex_pct_rev"] = (out["total_opex_reported_usd"] / rev) * 100.0

    # Backlog / Contracted revenue visibility
    out["rpo_to_rev_ratio"] = out["rpo_usd"] / rev
    out["deferred_rev_pct_rev"] = (out["deferred_revenue_current_usd"] / rev) * 100.0
    out["scale_tier"] = out["revenue_usd"].apply(assign_scale_tier)
    return out


def compute_yoy_columns(df: pd.DataFrame, period_col: str | None) -> pd.DataFrame:
    out = df.copy()
    out["period_end_dt"] = pd.to_datetime(out["period_end"])
    join_keys = ["cik", "fiscal_year"] + ([period_col] if period_col else [])

    prev = out[
        join_keys
        + [
            "period_end_dt",
            "revenue_usd",
            "fcf_usd",
            "operating_income_usd",
            "sales_and_marketing_expense_usd",
            "rpo_usd",
            "deferred_revenue_current_usd",
            "fcf_margin_pct",
            "operating_margin_pct",
            "gross_margin_pct",
        ]
    ].copy()
    prev["fiscal_year"] = prev["fiscal_year"] + 1
    rename_map = {
        "period_end_dt": "prev_period_end_dt",
        "revenue_usd": "prev_revenue_usd",
        "fcf_usd": "prev_fcf_usd",
        "operating_income_usd": "prev_operating_income_usd",
        "sales_and_marketing_expense_usd": "prev_sm_usd",
        "rpo_usd": "prev_rpo_usd",
        "deferred_revenue_current_usd": "prev_deferred_rev_usd",
        "fcf_margin_pct": "prev_fcf_margin_pct",
        "operating_margin_pct": "prev_operating_margin_pct",
        "gross_margin_pct": "prev_gross_margin_pct",
    }
    prev = prev.rename(columns=rename_map)

    merged = out.merge(prev, on=join_keys, how="left")
    days_gap = (merged["period_end_dt"] - merged["prev_period_end_dt"]).dt.days
    valid_yoy = days_gap.between(330, 400)

    merged["revenue_yoy_pct"] = np.where(
        valid_yoy & (merged["prev_revenue_usd"] > 0),
        ((merged["revenue_usd"] - merged["prev_revenue_usd"]) / merged["prev_revenue_usd"]) * 100.0,
        np.nan,
    )
    merged["rpo_yoy_pct"] = np.where(
        valid_yoy & (merged["prev_rpo_usd"] > 0) & merged["rpo_usd"].notna(),
        ((merged["rpo_usd"] - merged["prev_rpo_usd"]) / merged["prev_rpo_usd"]) * 100.0,
        np.nan,
    )
    merged["deferred_rev_yoy_pct"] = np.where(
        valid_yoy & (merged["prev_deferred_rev_usd"] > 0) & merged["deferred_revenue_current_usd"].notna(),
        ((merged["deferred_revenue_current_usd"] - merged["prev_deferred_rev_usd"]) / merged["prev_deferred_rev_usd"]) * 100.0,
        np.nan,
    )
    merged["fcf_margin_yoy_pp"] = np.where(
        valid_yoy & merged["fcf_margin_pct"].notna() & merged["prev_fcf_margin_pct"].notna(),
        merged["fcf_margin_pct"] - merged["prev_fcf_margin_pct"],
        np.nan,
    )
    merged["op_margin_yoy_pp"] = np.where(
        valid_yoy & merged["operating_margin_pct"].notna() & merged["prev_operating_margin_pct"].notna(),
        merged["operating_margin_pct"] - merged["prev_operating_margin_pct"],
        np.nan,
    )
    # Sales & Marketing Capital Efficiency / Magic Number Proxy (Net New TTM Rev / Prior-Year TTM S&M)
    merged["sm_efficiency_ratio"] = np.where(
        valid_yoy & (merged["prev_sm_usd"] > 0) & merged["revenue_usd"].notna() & merged["prev_revenue_usd"].notna(),
        (merged["revenue_usd"] - merged["prev_revenue_usd"]) / merged["prev_sm_usd"],
        np.nan,
    )

    # Rule of 40 metrics
    merged["rule_of_40_fcf"] = merged["revenue_yoy_pct"] + merged["fcf_margin_pct"]
    merged["rule_of_40_opinc"] = merged["revenue_yoy_pct"] + merged["operating_margin_pct"]
    merged["rule_of_40_fcf_ex_sbc"] = merged["revenue_yoy_pct"] + merged["fcf_ex_sbc_margin_pct"]
    merged["passes_rule_of_40_fcf"] = np.where(
        merged["rule_of_40_fcf"].notna(), merged["rule_of_40_fcf"] >= 40.0, np.nan
    )
    merged["passes_rule_of_40_opinc"] = np.where(
        merged["rule_of_40_opinc"].notna(), merged["rule_of_40_opinc"] >= 40.0, np.nan
    )
    merged["rule_of_40_quadrant"] = merged.apply(assign_rule40_quadrant, axis=1)

    drop_cols = [c for c in merged.columns if c.startswith("prev_") or c == "period_end_dt"]
    return merged.drop(columns=drop_cols)


def main() -> None:
    companies = pd.read_csv(DATASET_DIR / "companies_clean.csv", dtype={"cik": str, "sic_code": str, "fiscal_year_end_mmdd": str})
    annual = pd.read_csv(DATASET_DIR / "fundamentals_annual_clean.csv", dtype={"cik": str})
    quarterly = pd.read_csv(DATASET_DIR / "fundamentals_quarterly_clean.csv", dtype={"cik": str})
    ttm = pd.read_csv(DATASET_DIR / "fundamentals_ttm_clean.csv", dtype={"cik": str})

    company_meta_cols = [
        "cik",
        "sic_code",
        "sic_description",
        "primary_exchange",
        "primary_filer_tier",
        "is_emerging_growth",
        "has_rpo_series",
        "subscription_mentions_10k",
    ]
    comp_meta = companies[company_meta_cols].copy()

    # Map calendar_quarter_end from quarterly to TTM
    cal_map = quarterly[["cik", "fiscal_year", "fiscal_period", "calendar_quarter_end", "days_from_calendar_quarter_end", "is_recast_fiscal_year"]].copy()

    # Transform TTM
    ttm_tr = add_core_ratios(ttm)
    ttm_tr = compute_yoy_columns(ttm_tr, "fiscal_period")
    ttm_tr = ttm_tr.merge(cal_map, on=["cik", "fiscal_year", "fiscal_period"], how="left")
    ttm_tr = ttm_tr.merge(comp_meta, on="cik", how="left")
    ttm_tr["calendar_year"] = pd.to_datetime(ttm_tr["calendar_quarter_end"]).dt.year
    ttm_tr["calendar_quarter_num"] = pd.to_datetime(ttm_tr["calendar_quarter_end"]).dt.quarter
    ttm_tr["calendar_quarter_label"] = (
        ttm_tr["calendar_year"].astype("Int64").astype(str) + "-Q" + ttm_tr["calendar_quarter_num"].astype("Int64").astype(str)
    )

    # Transform Annual
    annual_tr = add_core_ratios(annual)
    annual_tr = compute_yoy_columns(annual_tr, None)
    annual_tr = annual_tr.merge(comp_meta, on="cik", how="left")

    # Transform Quarterly (core ratios + YoY same-quarter growth)
    quarterly_tr = add_core_ratios(quarterly)
    quarterly_tr = compute_yoy_columns(quarterly_tr, "fiscal_period")
    quarterly_tr = quarterly_tr.merge(comp_meta, on="cik", how="left")

    # Build latest valid TTM snapshot per company (preferring latest period_end with rule_of_40_fcf present if latest lacks it? No: take exact latest period_end so snapshot is strictly current, and also attach latest valid Rule of 40 if missing)
    ttm_sorted = ttm_tr.sort_values(["cik", "period_end"])
    latest_ttm = ttm_sorted.groupby("cik", as_index=False).tail(1).copy()

    # Also compute 2021-Q4 (or earliest 2021-Q4/2022-Q1) comparison for multi-year efficiency shift
    cal_2021q4 = ttm_tr[ttm_tr["calendar_quarter_label"] == "2021-Q4"][
        ["cik", "revenue_yoy_pct", "fcf_margin_pct", "rule_of_40_fcf", "sbc_pct_rev"]
    ].rename(
        columns={
            "revenue_yoy_pct": "fy2021_rev_yoy_pct",
            "fcf_margin_pct": "fy2021_fcf_margin_pct",
            "rule_of_40_fcf": "fy2021_rule_of_40_fcf",
            "sbc_pct_rev": "fy2021_sbc_pct_rev",
        }
    )
    latest_ttm = latest_ttm.merge(cal_2021q4, on="cik", how="left")
    latest_ttm["delta_rule40_since_2021q4"] = latest_ttm["rule_of_40_fcf"] - latest_ttm["fy2021_rule_of_40_fcf"]
    latest_ttm["delta_fcf_margin_since_2021q4"] = latest_ttm["fcf_margin_pct"] - latest_ttm["fy2021_fcf_margin_pct"]
    latest_ttm["delta_rev_growth_since_2021q4"] = latest_ttm["revenue_yoy_pct"] - latest_ttm["fy2021_rev_yoy_pct"]

    # Save enriched datasets
    ttm_tr.to_csv(DATASET_DIR / "saas_ttm_enriched.csv", index=False)
    annual_tr.to_csv(DATASET_DIR / "saas_annual_enriched.csv", index=False)
    quarterly_tr.to_csv(DATASET_DIR / "saas_quarterly_enriched.csv", index=False)
    latest_ttm.to_csv(DATASET_DIR / "saas_company_latest.csv", index=False)

    print("Saved enriched datasets:")
    print(f"  saas_ttm_enriched.csv: {len(ttm_tr)} rows x {len(ttm_tr.columns)} cols")
    print(f"  saas_annual_enriched.csv: {len(annual_tr)} rows x {len(annual_tr.columns)} cols")
    print(f"  saas_quarterly_enriched.csv: {len(quarterly_tr)} rows x {len(quarterly_tr.columns)} cols")
    print(f"  saas_company_latest.csv: {len(latest_ttm)} rows x {len(latest_ttm.columns)} cols")
    print("Latest TTM Rule of 40 non-null:", int(latest_ttm["rule_of_40_fcf"].notna().sum()), "of", len(latest_ttm))
    print("Latest TTM Quadrant counts:\n", latest_ttm["rule_of_40_quadrant"].value_counts())


if __name__ == "__main__":
    main()
