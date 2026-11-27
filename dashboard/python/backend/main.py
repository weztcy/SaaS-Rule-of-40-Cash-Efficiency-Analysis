"""Validated analytical data service for SaaS Rule of 40 & Cash Efficiency Analysis."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Literal, Optional

import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DATASET_DIR = PROJECT_ROOT / "dataset"

app = FastAPI(
    title="SaaS Financial Analytics Service",
    version="1.0.0",
    docs_url=None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _clean_num(val: object, digits: int = 2) -> Optional[float]:
    if val is None:
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    if math.isnan(f) or math.isinf(f):
        return None
    return round(f, digits)


def _load_data() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    latest_path = DATASET_DIR / "saas_company_latest.csv"
    ttm_path = DATASET_DIR / "saas_ttm_enriched.csv"
    analysis_path = DATASET_DIR / "analysis_results.json"

    if not latest_path.exists() or not ttm_path.exists() or not analysis_path.exists():
        raise HTTPException(status_code=503, detail="Analytical datasets are not available.")

    latest_df = pd.read_csv(latest_path, dtype={"cik": str, "sic_code": str})
    ttm_df = pd.read_csv(ttm_path, dtype={"cik": str, "sic_code": str})
    with open(analysis_path, encoding="utf-8") as fh:
        analysis_json = json.load(fh)
    return latest_df, ttm_df, analysis_json


LATEST_DF, TTM_DF, ANALYSIS_JSON = _load_data()


class HealthResponse(BaseModel):
    status: str
    companies: int
    ttm_rows: int


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        companies=int(len(LATEST_DF)),
        ttm_rows=int(len(TTM_DF)),
    )


@app.get("/api/dashboard")
def get_dashboard_data(
    scale_tier: str = Query("ALL", description="Filter skala pendapatan atau ALL"),
    quadrant: str = Query("ALL", description="Filter kuadran Rule of 40 atau ALL"),
    basis: Literal["fcf", "opinc", "fcf_ex_sbc"] = Query("fcf", description="Basis perhitungan Rule of 40"),
    start_quarter: str = Query("2019-Q4", description="Kuartal kalender awal grafik tren"),
    search: str = Query("", description="Pencarian ticker atau nama perusahaan"),
    sort_by: str = Query("rule_of_40_fcf", description="Kolom pengurutan tabel"),
    sort_dir: Literal["asc", "desc"] = Query("desc", description="Arah pengurutan"),
) -> dict:
    df = LATEST_DF.copy()

    # Apply global filters
    if scale_tier != "ALL":
        df = df[df["scale_tier"] == scale_tier]
    if quadrant != "ALL":
        df = df[df["rule_of_40_quadrant"] == quadrant]
    if search.strip():
        q = search.strip().lower()
        df = df[
            df["ticker"].str.lower().str.contains(q, na=False)
            | df["company_name"].str.lower().str.contains(q, na=False)
        ]

    # Filter TTM history matching selected companies (scale_tier / quadrant / search)
    selected_ciks = set(df["cik"].tolist())
    ttm_sub = TTM_DF[TTM_DF["cik"].isin(selected_ciks) & TTM_DF["calendar_quarter_label"].notna()].copy()
    ttm_sub = ttm_sub[ttm_sub["calendar_quarter_label"] >= start_quarter]

    r40_col = {
        "fcf": "rule_of_40_fcf",
        "opinc": "rule_of_40_opinc",
        "fcf_ex_sbc": "rule_of_40_fcf_ex_sbc",
    }[basis]
    margin_col = {
        "fcf": "fcf_margin_pct",
        "opinc": "operating_margin_pct",
        "fcf_ex_sbc": "fcf_ex_sbc_margin_pct",
    }[basis]

    valid_r40 = df[df[r40_col].notna()].copy()
    valid_fcf = df[df["fcf_margin_pct"].notna()].copy()

    rev_sum_bn = _clean_num(df["revenue_usd"].sum() / 1e9, 2) or 0.0
    fcf_sum_bn = _clean_num(df["fcf_usd"].sum() / 1e9, 2) or 0.0
    sbc_sum_bn = _clean_num(df["share_based_compensation_usd"].sum() / 1e9, 2) or 0.0
    total_rev = float(df["revenue_usd"].sum())

    kpis = {
        "company_count": int(len(df)),
        "valid_r40_count": int(len(valid_r40)),
        "pass_r40_count": int((valid_r40[r40_col] >= 40.0).sum()) if len(valid_r40) else 0,
        "pass_r40_rate_pct": _clean_num((valid_r40[r40_col] >= 40.0).mean() * 100.0, 1) if len(valid_r40) else None,
        "pass_r40_fcf_count": int((df["rule_of_40_fcf"] >= 40.0).sum()),
        "pass_r40_ex_sbc_count": int((df["rule_of_40_fcf_ex_sbc"] >= 40.0).sum()),
        "median_rule_of_40": _clean_num(valid_r40[r40_col].median(), 1),
        "median_rule_of_40_fcf": _clean_num(df["rule_of_40_fcf"].median(), 1),
        "median_rule_of_40_ex_sbc": _clean_num(df["rule_of_40_fcf_ex_sbc"].median(), 1),
        "median_rev_yoy_pct": _clean_num(df["revenue_yoy_pct"].median(), 1),
        "median_fcf_margin_pct": _clean_num(valid_fcf["fcf_margin_pct"].median(), 1),
        "median_selected_margin_pct": _clean_num(df[margin_col].median(), 1),
        "median_fcf_ex_sbc_margin_pct": _clean_num(df["fcf_ex_sbc_margin_pct"].median(), 1),
        "median_sbc_pct_rev": _clean_num(df["sbc_pct_rev"].median(), 1),
        "median_gross_margin_pct": _clean_num(df["gross_margin_pct"].median(), 1),
        "median_sm_efficiency": _clean_num(df["sm_efficiency_ratio"].median(), 2),
        "total_revenue_bn": rev_sum_bn,
        "total_fcf_bn": fcf_sum_bn,
        "total_sbc_bn": sbc_sum_bn,
        "aggregate_fcf_margin_pct": _clean_num((float(df["fcf_usd"].sum()) / total_rev) * 100.0, 1) if total_rev > 0 else None,
        "aggregate_sbc_pct_rev": _clean_num((float(df["share_based_compensation_usd"].sum()) / total_rev) * 100.0, 1) if total_rev > 0 else None,
    }

    # Trend series aggregated by calendar_quarter_label
    trend_series = []
    if not ttm_sub.empty:
        grp = (
            ttm_sub.groupby("calendar_quarter_label", as_index=False)
            .agg(
                companies=("cik", "nunique"),
                median_rev_yoy=("revenue_yoy_pct", "median"),
                median_fcf_margin=("fcf_margin_pct", "median"),
                median_op_margin=("operating_margin_pct", "median"),
                median_fcf_ex_sbc=("fcf_ex_sbc_margin_pct", "median"),
                median_sbc_pct=("sbc_pct_rev", "median"),
                median_r40_fcf=("rule_of_40_fcf", "median"),
                median_r40_selected=(r40_col, "median"),
                pass_rate_pct=(r40_col, lambda s: float((s.dropna() >= 40.0).mean() * 100.0) if s.dropna().size > 0 else np.nan),
                median_sm_pct=("sm_pct_rev", "median"),
                median_rd_pct=("rd_pct_rev", "median"),
                median_ga_pct=("ga_pct_rev", "median"),
            )
            .sort_values("calendar_quarter_label")
        )
        # Require minimum 5 companies when filtered, or 20 when unfiltered
        min_n = 20 if (scale_tier == "ALL" and quadrant == "ALL" and not search.strip()) else 1
        grp = grp[grp["companies"] >= min_n]
        for _, row in grp.iterrows():
            trend_series.append(
                {
                    "quarter": row["calendar_quarter_label"],
                    "companies": int(row["companies"]),
                    "median_rev_yoy": _clean_num(row["median_rev_yoy"], 1),
                    "median_fcf_margin": _clean_num(row["median_fcf_margin"], 1),
                    "median_op_margin": _clean_num(row["median_op_margin"], 1),
                    "median_fcf_ex_sbc": _clean_num(row["median_fcf_ex_sbc"], 1),
                    "median_sbc_pct": _clean_num(row["median_sbc_pct"], 1),
                    "median_r40_fcf": _clean_num(row["median_r40_fcf"], 1),
                    "median_r40_selected": _clean_num(row["median_r40_selected"], 1),
                    "pass_rate_pct": _clean_num(row["pass_rate_pct"], 1),
                    "median_sm_pct": _clean_num(row["median_sm_pct"], 1),
                    "median_rd_pct": _clean_num(row["median_rd_pct"], 1),
                    "median_ga_pct": _clean_num(row["median_ga_pct"], 1),
                }
            )

    # Quadrant & Scale Breakdown
    quadrant_order = [
        "Elite Compounder",
        "Cash-Led (>=40)",
        "Growth-Led (>=40)",
        "Sub-40 Positive FCF",
        "Cash-Burning (<40)",
        "Insufficient History",
    ]
    quad_summary = []
    for q_name in quadrant_order:
        sub = df[df["rule_of_40_quadrant"] == q_name]
        if len(sub) > 0:
            quad_summary.append(
                {
                    "quadrant": q_name,
                    "count": int(len(sub)),
                    "share_pct": _clean_num(len(sub) / len(df) * 100.0, 1) if len(df) else 0.0,
                    "median_rev_yoy": _clean_num(sub["revenue_yoy_pct"].median(), 1),
                    "median_fcf_margin": _clean_num(sub["fcf_margin_pct"].median(), 1),
                    "median_r40_fcf": _clean_num(sub["rule_of_40_fcf"].median(), 1),
                    "median_sbc_pct": _clean_num(sub["sbc_pct_rev"].median(), 1),
                    "median_sm_efficiency": _clean_num(sub["sm_efficiency_ratio"].median(), 2),
                }
            )

    scale_order = ["Mega (>$5B)", "Large ($1B-$5B)", "Mid ($500M-$1B)", "Small (<$500M)"]
    scale_summary = []
    for s_name in scale_order:
        sub = df[df["scale_tier"] == s_name]
        sub_v = sub[sub[r40_col].notna()]
        if len(sub) > 0:
            scale_summary.append(
                {
                    "scale_tier": s_name,
                    "count": int(len(sub)),
                    "valid_count": int(len(sub_v)),
                    "pass_rate_pct": _clean_num((sub_v[r40_col] >= 40.0).mean() * 100.0, 1) if len(sub_v) else None,
                    "median_rev_yoy": _clean_num(sub_v["revenue_yoy_pct"].median(), 1) if len(sub_v) else _clean_num(sub["revenue_yoy_pct"].median(), 1),
                    "median_fcf_margin": _clean_num(sub_v["fcf_margin_pct"].median(), 1) if len(sub_v) else _clean_num(sub["fcf_margin_pct"].median(), 1),
                    "median_r40": _clean_num(sub_v[r40_col].median(), 1) if len(sub_v) else None,
                    "median_sbc_pct": _clean_num(sub["sbc_pct_rev"].median(), 1),
                    "median_ga_pct": _clean_num(sub["ga_pct_rev"].median(), 1),
                    "median_sm_efficiency": _clean_num(sub["sm_efficiency_ratio"].median(), 2),
                    "total_revenue_bn": _clean_num(sub["revenue_usd"].sum() / 1e9, 2),
                    "total_fcf_bn": _clean_num(sub["fcf_usd"].sum() / 1e9, 2),
                }
            )

    # Scatter points (companies with growth & chosen margin)
    scatter_points = []
    for _, row in df.iterrows():
        x_val = _clean_num(row["revenue_yoy_pct"], 2)
        y_val = _clean_num(row[margin_col], 2)
        if x_val is None or y_val is None:
            continue
        scatter_points.append(
            {
                "ticker": row["ticker"],
                "company_name": row["company_name"],
                "scale_tier": row["scale_tier"],
                "quadrant": row["rule_of_40_quadrant"],
                "revenue_bn": _clean_num(row["revenue_usd"] / 1e9, 2),
                "revenue_yoy_pct": x_val,
                "margin_pct": y_val,
                "fcf_margin_pct": _clean_num(row["fcf_margin_pct"], 1),
                "fcf_ex_sbc_margin_pct": _clean_num(row["fcf_ex_sbc_margin_pct"], 1),
                "operating_margin_pct": _clean_num(row["operating_margin_pct"], 1),
                "sbc_pct_rev": _clean_num(row["sbc_pct_rev"], 1),
                "rule_of_40_selected": _clean_num(row[r40_col], 1),
                "rule_of_40_fcf": _clean_num(row["rule_of_40_fcf"], 1),
                "sm_efficiency_ratio": _clean_num(row["sm_efficiency_ratio"], 2),
                "rpo_to_rev_ratio": _clean_num(row["rpo_to_rev_ratio"], 2),
            }
        )

    # SBC Gap & Top Movers (focus on Cash Illusion: companies with positive/strong FCF R40 >= 15)
    sbc_gap_rows = []
    sub_sbc = df[
        df["rule_of_40_fcf"].notna()
        & df["rule_of_40_fcf_ex_sbc"].notna()
        & (df["rule_of_40_fcf"] >= 15.0)
    ].copy()
    sub_sbc["sbc_drag_pp"] = sub_sbc["rule_of_40_fcf"] - sub_sbc["rule_of_40_fcf_ex_sbc"]
    for _, row in sub_sbc.sort_values("sbc_drag_pp", ascending=False).head(12).iterrows():
        sbc_gap_rows.append(
            {
                "ticker": row["ticker"],
                "company_name": row["company_name"],
                "scale_tier": row["scale_tier"],
                "rule_of_40_fcf": _clean_num(row["rule_of_40_fcf"], 1),
                "rule_of_40_fcf_ex_sbc": _clean_num(row["rule_of_40_fcf_ex_sbc"], 1),
                "sbc_pct_rev": _clean_num(row["sbc_pct_rev"], 1),
                "fcf_margin_pct": _clean_num(row["fcf_margin_pct"], 1),
                "fcf_ex_sbc_margin_pct": _clean_num(row["fcf_ex_sbc_margin_pct"], 1),
            }
        )

    # Top Rule of 40 Leaders
    top_leaders = []
    for _, row in valid_r40.sort_values(r40_col, ascending=False).head(12).iterrows():
        top_leaders.append(
            {
                "ticker": row["ticker"],
                "company_name": row["company_name"],
                "scale_tier": row["scale_tier"],
                "quadrant": row["rule_of_40_quadrant"],
                "revenue_bn": _clean_num(row["revenue_usd"] / 1e9, 2),
                "revenue_yoy_pct": _clean_num(row["revenue_yoy_pct"], 1),
                "fcf_margin_pct": _clean_num(row["fcf_margin_pct"], 1),
                "fcf_ex_sbc_margin_pct": _clean_num(row["fcf_ex_sbc_margin_pct"], 1),
                "sbc_pct_rev": _clean_num(row["sbc_pct_rev"], 1),
                "rule_of_40_fcf": _clean_num(row["rule_of_40_fcf"], 1),
                "rule_of_40_selected": _clean_num(row[r40_col], 1),
            }
        )

    # Sortable company detail table
    allowed_sort = {
        "revenue_usd",
        "revenue_yoy_pct",
        "gross_margin_pct",
        "operating_margin_pct",
        "fcf_margin_pct",
        "sbc_pct_rev",
        "fcf_ex_sbc_margin_pct",
        "rule_of_40_fcf",
        "rule_of_40_fcf_ex_sbc",
        "rule_of_40_opinc",
        "sm_efficiency_ratio",
        "rpo_to_rev_ratio",
        "ticker",
    }
    sort_col = sort_by if sort_by in allowed_sort else "rule_of_40_fcf"
    df_sorted = df.sort_values(sort_col, ascending=(sort_dir == "asc"), na_position="last")

    table_rows = []
    for _, row in df_sorted.iterrows():
        table_rows.append(
            {
                "ticker": row["ticker"],
                "company_name": row["company_name"],
                "period_end": row["period_end"],
                "scale_tier": row["scale_tier"],
                "quadrant": row["rule_of_40_quadrant"],
                "revenue_bn": _clean_num(row["revenue_usd"] / 1e9, 2),
                "revenue_yoy_pct": _clean_num(row["revenue_yoy_pct"], 1),
                "gross_margin_pct": _clean_num(row["gross_margin_pct"], 1),
                "operating_margin_pct": _clean_num(row["operating_margin_pct"], 1),
                "fcf_margin_pct": _clean_num(row["fcf_margin_pct"], 1),
                "sbc_pct_rev": _clean_num(row["sbc_pct_rev"], 1),
                "fcf_ex_sbc_margin_pct": _clean_num(row["fcf_ex_sbc_margin_pct"], 1),
                "rule_of_40_fcf": _clean_num(row["rule_of_40_fcf"], 1),
                "rule_of_40_fcf_ex_sbc": _clean_num(row["rule_of_40_fcf_ex_sbc"], 1),
                "sm_efficiency_ratio": _clean_num(row["sm_efficiency_ratio"], 2),
                "rpo_to_rev_ratio": _clean_num(row["rpo_to_rev_ratio"], 2),
            }
        )

    return {
        "meta": {
            "project_title": "SaaS Rule of 40 & Cash Efficiency Analysis",
            "data_source": "SEC EDGAR XBRL Company Facts (Form 10-K & 10-Q)",
            "last_refreshed": "2026-11-15",
            "reporting_period": "2018–2026 (TTM hingga Q3 2026)",
            "basis": basis,
        },
        "filters": {
            "scale_tiers": scale_order,
            "quadrants": quadrant_order,
            "quarters": sorted(
                [q for q in TTM_DF["calendar_quarter_label"].dropna().unique().tolist() if q >= "2019-Q4"]
            ),
        },
        "kpis": kpis,
        "trend_series": trend_series,
        "quadrant_summary": quad_summary,
        "scale_summary": scale_summary,
        "scatter_points": scatter_points,
        "top_leaders": top_leaders,
        "sbc_gap_rows": sbc_gap_rows,
        "statistical_benchmarks": ANALYSIS_JSON.get("statistical_tests", {}),
        "concentration": ANALYSIS_JSON.get("concentration", {}),
        "companies_table": table_rows,
    }
