export type BasisType = "fcf" | "opinc" | "fcf_ex_sbc";

export interface DashboardMeta {
  project_title: string;
  data_source: string;
  last_refreshed: string;
  reporting_period: string;
  basis: BasisType;
}

export interface DashboardKpis {
  company_count: number;
  valid_r40_count: number;
  pass_r40_count: number;
  pass_r40_rate_pct: number | null;
  pass_r40_fcf_count: number;
  pass_r40_ex_sbc_count: number;
  median_rule_of_40: number | null;
  median_rule_of_40_fcf: number | null;
  median_rule_of_40_ex_sbc: number | null;
  median_rev_yoy_pct: number | null;
  median_fcf_margin_pct: number | null;
  median_selected_margin_pct: number | null;
  median_fcf_ex_sbc_margin_pct: number | null;
  median_sbc_pct_rev: number | null;
  median_gross_margin_pct: number | null;
  median_sm_efficiency: number | null;
  total_revenue_bn: number;
  total_fcf_bn: number;
  total_sbc_bn: number;
  aggregate_fcf_margin_pct: number | null;
  aggregate_sbc_pct_rev: number | null;
}

export interface TrendPoint {
  quarter: string;
  companies: number;
  median_rev_yoy: number | null;
  median_fcf_margin: number | null;
  median_op_margin: number | null;
  median_fcf_ex_sbc: number | null;
  median_sbc_pct: number | null;
  median_r40_fcf: number | null;
  median_r40_selected: number | null;
  pass_rate_pct: number | null;
  median_sm_pct: number | null;
  median_rd_pct: number | null;
  median_ga_pct: number | null;
}

export interface QuadrantSummary {
  quadrant: string;
  count: number;
  share_pct: number;
  median_rev_yoy: number | null;
  median_fcf_margin: number | null;
  median_r40_fcf: number | null;
  median_sbc_pct: number | null;
  median_sm_efficiency: number | null;
}

export interface ScaleSummary {
  scale_tier: string;
  count: number;
  valid_count: number;
  pass_rate_pct: number | null;
  median_rev_yoy: number | null;
  median_fcf_margin: number | null;
  median_r40: number | null;
  median_sbc_pct: number | null;
  median_ga_pct: number | null;
  median_sm_efficiency: number | null;
  total_revenue_bn: number | null;
  total_fcf_bn: number | null;
}

export interface ScatterPoint {
  ticker: string;
  company_name: string;
  scale_tier: string;
  quadrant: string;
  revenue_bn: number;
  revenue_yoy_pct: number;
  margin_pct: number;
  fcf_margin_pct: number | null;
  fcf_ex_sbc_margin_pct: number | null;
  operating_margin_pct: number | null;
  sbc_pct_rev: number | null;
  rule_of_40_selected: number | null;
  rule_of_40_fcf: number | null;
  sm_efficiency_ratio: number | null;
  rpo_to_rev_ratio: number | null;
}

export interface SbcGapRow {
  ticker: string;
  company_name: string;
  scale_tier: string;
  rule_of_40_fcf: number;
  rule_of_40_fcf_ex_sbc: number;
  sbc_pct_rev: number;
  fcf_margin_pct: number;
  fcf_ex_sbc_margin_pct: number;
}

export interface CompanyTableRow {
  ticker: string;
  company_name: string;
  period_end: string;
  scale_tier: string;
  quadrant: string;
  revenue_bn: number | null;
  revenue_yoy_pct: number | null;
  gross_margin_pct: number | null;
  operating_margin_pct: number | null;
  fcf_margin_pct: number | null;
  sbc_pct_rev: number | null;
  fcf_ex_sbc_margin_pct: number | null;
  rule_of_40_fcf: number | null;
  rule_of_40_fcf_ex_sbc: number | null;
  sm_efficiency_ratio: number | null;
  rpo_to_rev_ratio: number | null;
}

export interface DashboardPayload {
  meta: DashboardMeta;
  filters: {
    scale_tiers: string[];
    quadrants: string[];
    quarters: string[];
  };
  kpis: DashboardKpis;
  trend_series: TrendPoint[];
  quadrant_summary: QuadrantSummary[];
  scale_summary: ScaleSummary[];
  scatter_points: ScatterPoint[];
  top_leaders: Array<{
    ticker: string;
    company_name: string;
    scale_tier: string;
    quadrant: string;
    revenue_bn: number | null;
    revenue_yoy_pct: number | null;
    fcf_margin_pct: number | null;
    fcf_ex_sbc_margin_pct: number | null;
    sbc_pct_rev: number | null;
    rule_of_40_fcf: number | null;
    rule_of_40_selected: number | null;
  }>;
  sbc_gap_rows: SbcGapRow[];
  statistical_benchmarks: Record<string, Record<string, number | boolean | string>>;
  concentration: {
    top10_companies_revenue_share_pct?: number;
    top10_companies_share_of_positive_fcf_pct?: number;
  };
  companies_table: CompanyTableRow[];
}
