"""Stage 3 & 4: Data Profiling, Quality Assessment, and Cleaning for SaaS SEC Filings."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "dataset"


def profile_dataframe(df: pd.DataFrame, name: str, key_cols: list[str]) -> dict:
    """Return completeness, uniqueness, dtype, and basic numeric stats for a DataFrame."""
    total_rows = len(df)
    missing_summary = []
    for col in df.columns:
        n_miss = int(df[col].isna().sum())
        pct_miss = round((n_miss / total_rows) * 100, 2) if total_rows else 0.0
        missing_summary.append(
            {
                "column": col,
                "dtype": str(df[col].dtype),
                "non_null": int(df[col].notna().sum()),
                "missing_count": n_miss,
                "missing_pct": pct_miss,
            }
        )

    dup_full = int(df.duplicated().sum())
    dup_keys = int(df.duplicated(subset=key_cols).sum()) if key_cols else 0

    numeric_stats = {}
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    for col in num_cols:
        s = df[col].dropna()
        if s.empty:
            continue
        q1 = float(s.quantile(0.25))
        q3 = float(s.quantile(0.75))
        iqr = q3 - q1
        lower_fence = q1 - 1.5 * iqr
        upper_fence = q3 + 1.5 * iqr
        outliers = int(((s < lower_fence) | (s > upper_fence)).sum())
        numeric_stats[col] = {
            "count": int(len(s)),
            "mean": round(float(s.mean()), 2),
            "std": round(float(s.std(ddof=1)), 2) if len(s) > 1 else 0.0,
            "min": round(float(s.min()), 2),
            "p25": round(q1, 2),
            "median": round(float(s.median()), 2),
            "p75": round(q3, 2),
            "max": round(float(s.max()), 2),
            "iqr_outlier_count": outliers,
            "iqr_outlier_pct": round((outliers / len(s)) * 100, 2),
            "negative_count": int((s < 0).sum()),
        }

    return {
        "table": name,
        "rows": total_rows,
        "cols": int(len(df.columns)),
        "duplicate_full_rows": dup_full,
        "key_columns": key_cols,
        "duplicate_key_rows": dup_keys,
        "completeness_overall_pct": round(
            float(df.notna().sum().sum()) / float(total_rows * len(df.columns)) * 100, 2
        ),
        "missing_by_column": missing_summary,
        "numeric_summary": numeric_stats,
    }


def main() -> None:
    companies = pd.read_csv(DATASET_DIR / "companies.csv", dtype={"cik": str, "sic_code": str, "fiscal_year_end_mmdd": str})
    annual = pd.read_csv(DATASET_DIR / "fundamentals_annual.csv", dtype={"cik": str})
    quarterly = pd.read_csv(DATASET_DIR / "fundamentals_quarterly.csv", dtype={"cik": str})
    ttm = pd.read_csv(DATASET_DIR / "fundamentals_ttm.csv", dtype={"cik": str})

    # Normalize string whitespace (preserving boolean dtype) before profiling checks
    for df in (companies, annual, quarterly, ttm):
        for col in df.select_dtypes(include=["object", "string"]).columns:
            if col == "quarters_sum_matches_annual":
                continue
            df[col] = df[col].astype("string").str.strip()
    if "quarters_sum_matches_annual" in quarterly.columns:
        quarterly["quarters_sum_matches_annual"] = quarterly["quarters_sum_matches_annual"].map(
            lambda x: True if str(x).strip().lower() == "true" else (False if str(x).strip().lower() == "false" else pd.NA)
        )

    profiles = {
        "companies": profile_dataframe(companies, "companies.csv", ["cik"]),
        "fundamentals_annual": profile_dataframe(annual, "fundamentals_annual.csv", ["cik", "fiscal_year"]),
        "fundamentals_quarterly": profile_dataframe(quarterly, "fundamentals_quarterly.csv", ["cik", "fiscal_year", "fiscal_period"]),
        "fundamentals_ttm": profile_dataframe(ttm, "fundamentals_ttm.csv", ["cik", "fiscal_year", "fiscal_period"]),
    }

    # Domain validity checks
    non_neg_cols = [
        "revenue_usd",
        "cost_of_revenue_usd",
        "sales_and_marketing_expense_usd",
        "research_and_development_expense_usd",
        "general_and_administrative_expense_usd",
        "capex_ppe_usd",
        "capitalized_software_usd",
        "rpo_usd",
        "deferred_revenue_current_usd",
    ]

    validity_checks = {}
    for name, df in [("annual", annual), ("quarterly", quarterly), ("ttm", ttm)]:
        neg_violations = {}
        for c in non_neg_cols:
            if c in df.columns:
                n_neg = int((df[c].dropna() < 0).sum())
                if n_neg > 0:
                    neg_violations[c] = n_neg
        # Check gross profit consistency: revenue - cost_of_revenue vs gross_profit
        gp_mask = df["revenue_usd"].notna() & df["cost_of_revenue_usd"].notna() & df["gross_profit_usd"].notna()
        gp_diff = (df.loc[gp_mask, "revenue_usd"] - df.loc[gp_mask, "cost_of_revenue_usd"] - df.loc[gp_mask, "gross_profit_usd"]).abs()
        gp_mismatch = int((gp_diff > 5000).sum())

        # Check period_start <= period_end
        p_start = pd.to_datetime(df["period_start"], errors="coerce")
        p_end = pd.to_datetime(df["period_end"], errors="coerce")
        date_order_err = int((p_start > p_end).sum())

        validity_checks[name] = {
            "non_negative_violations": neg_violations,
            "gross_profit_reconciliation_mismatches_gt_5k": gp_mismatch,
            "gross_profit_reconciled_rows": int(gp_mask.sum()),
            "period_start_after_end_count": date_order_err,
        }

    # Check quarters_sum_matches_annual in quarterly
    q_match_counts = quarterly["quarters_sum_matches_annual"].value_counts(dropna=False).to_dict()
    recast_company_years = (
        quarterly[quarterly["quarters_sum_matches_annual"] == False][["ticker", "fiscal_year"]]
        .drop_duplicates()
        .sort_values(["ticker", "fiscal_year"])
        .to_dict(orient="records")
    )

    # Check orphan CIKs
    company_ciks = set(companies["cik"].unique())
    orphan_ciks = {
        "annual": len(set(annual["cik"].unique()) - company_ciks),
        "quarterly": len(set(quarterly["cik"].unique()) - company_ciks),
        "ttm": len(set(ttm["cik"].unique()) - company_ciks),
    }

    # --- Cleaning & Standardization ---
    # 1. Standardize date columns to YYYY-MM-DD strings & validate
    companies_clean = companies.copy()
    companies_clean["cik"] = companies_clean["cik"].astype(str).str.strip()
    companies_clean["sic_code"] = companies_clean["sic_code"].astype(str).str.strip()
    companies_clean["fiscal_year_end_mmdd"] = companies_clean["fiscal_year_end_mmdd"].astype(str).str.zfill(4)
    companies_clean["primary_exchange"] = companies_clean["exchange"].str.split(";").str[0].str.strip()
    companies_clean["primary_filer_tier"] = companies_clean["filer_category"].str.split(";").str[0].str.strip()
    companies_clean["is_emerging_growth"] = companies_clean["filer_category"].str.contains("Emerging growth", na=False)
    companies_clean["is_smaller_reporting"] = companies_clean["filer_category"].str.contains("Smaller reporting", na=False)
    companies_clean["has_rpo_series"] = companies_clean["rpo_quarter_ends"] >= 8

    # Clean annual
    annual_clean = annual.copy()
    annual_clean["period_start"] = pd.to_datetime(annual_clean["period_start"]).dt.strftime("%Y-%m-%d")
    annual_clean["period_end"] = pd.to_datetime(annual_clean["period_end"]).dt.strftime("%Y-%m-%d")
    annual_clean["period_days"] = (pd.to_datetime(annual_clean["period_end"]) - pd.to_datetime(annual_clean["period_start"])).dt.days + 1
    annual_clean["is_standard_fy_length"] = annual_clean["period_days"].between(350, 380)

    # Derive gross_profit where revenue & cost_of_revenue exist and gross_profit is missing, tracking imputation flag
    gp_imputable_ann = annual_clean["gross_profit_usd"].isna() & annual_clean["revenue_usd"].notna() & annual_clean["cost_of_revenue_usd"].notna()
    annual_clean["gross_profit_derived_flag"] = gp_imputable_ann
    annual_clean["gross_profit_usd_clean"] = annual_clean["gross_profit_usd"].where(
        annual_clean["gross_profit_usd"].notna(),
        annual_clean["revenue_usd"] - annual_clean["cost_of_revenue_usd"],
    )

    # Clean quarterly
    quarterly_clean = quarterly.copy()
    quarterly_clean["period_start"] = pd.to_datetime(quarterly_clean["period_start"]).dt.strftime("%Y-%m-%d")
    quarterly_clean["period_end"] = pd.to_datetime(quarterly_clean["period_end"]).dt.strftime("%Y-%m-%d")
    quarterly_clean["calendar_quarter_end"] = pd.to_datetime(quarterly_clean["calendar_quarter_end"]).dt.strftime("%Y-%m-%d")
    quarterly_clean["period_days"] = (pd.to_datetime(quarterly_clean["period_end"]) - pd.to_datetime(quarterly_clean["period_start"])).dt.days + 1
    quarterly_clean["is_standard_qtr_length"] = quarterly_clean["period_days"].between(78, 105)
    quarterly_clean["is_recast_fiscal_year"] = quarterly_clean["quarters_sum_matches_annual"] == False
    quarterly_clean["is_bill_2026_restated_q1"] = (quarterly_clean["ticker"] == "BILL") & (quarterly_clean["fiscal_year"] == 2026) & (quarterly_clean["fiscal_period"] == "Q1")

    gp_imputable_q = quarterly_clean["gross_profit_usd"].isna() & quarterly_clean["revenue_usd"].notna() & quarterly_clean["cost_of_revenue_usd"].notna()
    quarterly_clean["gross_profit_derived_flag"] = gp_imputable_q
    quarterly_clean["gross_profit_usd_clean"] = quarterly_clean["gross_profit_usd"].where(
        quarterly_clean["gross_profit_usd"].notna(),
        quarterly_clean["revenue_usd"] - quarterly_clean["cost_of_revenue_usd"],
    )

    # Clean TTM
    ttm_clean = ttm.copy()
    ttm_clean["period_start"] = pd.to_datetime(ttm_clean["period_start"]).dt.strftime("%Y-%m-%d")
    ttm_clean["period_end"] = pd.to_datetime(ttm_clean["period_end"]).dt.strftime("%Y-%m-%d")
    ttm_clean["period_days"] = (pd.to_datetime(ttm_clean["period_end"]) - pd.to_datetime(ttm_clean["period_start"])).dt.days + 1
    ttm_clean["is_standard_ttm_length"] = ttm_clean["period_days"].between(350, 380)

    gp_imputable_ttm = ttm_clean["gross_profit_usd"].isna() & ttm_clean["revenue_usd"].notna() & ttm_clean["cost_of_revenue_usd"].notna()
    ttm_clean["gross_profit_derived_flag"] = gp_imputable_ttm
    ttm_clean["gross_profit_usd_clean"] = ttm_clean["gross_profit_usd"].where(
        ttm_clean["gross_profit_usd"].notna(),
        ttm_clean["revenue_usd"] - ttm_clean["cost_of_revenue_usd"],
    )

    # Flag negative SBC (rare reversal or edge cases) without altering raw values
    # Save cleaned files
    companies_clean.to_csv(DATASET_DIR / "companies_clean.csv", index=False)
    annual_clean.to_csv(DATASET_DIR / "fundamentals_annual_clean.csv", index=False)
    quarterly_clean.to_csv(DATASET_DIR / "fundamentals_quarterly_clean.csv", index=False)
    ttm_clean.to_csv(DATASET_DIR / "fundamentals_ttm_clean.csv", index=False)

    cleaning_summary = {
        "profiles": profiles,
        "validity_checks": validity_checks,
        "quarters_sum_matches_annual_counts": {str(k): int(v) for k, v in q_match_counts.items()},
        "recast_company_years": recast_company_years,
        "orphan_ciks": orphan_ciks,
        "cleaning_interventions": {
            "annual_gross_profit_derived_from_rev_minus_cor": int(gp_imputable_ann.sum()),
            "quarterly_gross_profit_derived_from_rev_minus_cor": int(gp_imputable_q.sum()),
            "ttm_gross_profit_derived_from_rev_minus_cor": int(gp_imputable_ttm.sum()),
            "annual_non_standard_fy_length_rows": int((~annual_clean["is_standard_fy_length"]).sum()),
            "quarterly_non_standard_qtr_length_rows": int((~quarterly_clean["is_standard_qtr_length"]).sum()),
            "ttm_non_standard_ttm_length_rows": int((~ttm_clean["is_standard_ttm_length"]).sum()),
            "recast_quarterly_rows_flagged": int(quarterly_clean["is_recast_fiscal_year"].sum()),
        },
    }

    with open(DATASET_DIR / "profiling_cleaning_summary.json", "w", encoding="utf-8") as fh:
        json.dump(cleaning_summary, fh, indent=2)

    print("Saved cleaned datasets and profiling_cleaning_summary.json")
    print("GP imputed counts (annual/quarterly/ttm):",
          int(gp_imputable_ann.sum()), int(gp_imputable_q.sum()), int(gp_imputable_ttm.sum()))
    print("Orphan CIKs:", orphan_ciks)
    print("Recast company-years:", len(recast_company_years))


if __name__ == "__main__":
    main()
