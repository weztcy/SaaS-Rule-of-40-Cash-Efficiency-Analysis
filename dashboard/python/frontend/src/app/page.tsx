"use client";

import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity,
  ArrowDownUp,
  BarChart3,
  CheckCircle2,
  Compass,
  DollarSign,
  Filter,
  Info,
  Layers,
  Search,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import {
  QuadrantBreakdownBars,
  QuadrantScatterChart,
  SbcGapChart,
  ScaleTierChart,
  TrendRegimeChart,
  formatPct,
} from "@/components/Charts";
import type { BasisType, DashboardPayload } from "@/types/dashboard";

const API_BASE =
  process.env.NEXT_PUBLIC_ANALYTICS_URL || "http://127.0.0.1:8000";

const QUADRANT_BADGE: Record<string, string> = {
  "Elite Compounder": "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  "Cash-Led (>=40)": "bg-sky-500/15 text-sky-300 border-sky-500/30",
  "Growth-Led (>=40)": "bg-purple-500/15 text-purple-300 border-purple-500/30",
  "Sub-40 Positive FCF": "bg-slate-700/40 text-slate-300 border-slate-600/50",
  "Cash-Burning (<40)": "bg-rose-500/15 text-rose-300 border-rose-500/30",
  "Insufficient History": "bg-slate-800/70 text-slate-400 border-slate-700/60",
};

const NAV_ITEMS = [
  { id: "ringkasan", label: "Ringkasan Eksekutif", icon: Activity },
  { id: "tren", label: "Tren & Pergeseran Rezim", icon: TrendingUp },
  { id: "segmen", label: "Segmen & Kuadran", icon: Layers },
  { id: "sbc", label: "Kualitas Kas & SBC", icon: ShieldAlert },
  { id: "tabel", label: "Detail Emiten", icon: BarChart3 },
  { id: "insight", label: "Insight & Rekomendasi", icon: Compass },
];

export default function DashboardPage() {
  const [data, setData] = useState<DashboardPayload | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Global interactive filters
  const [basis, setBasis] = useState<BasisType>("fcf");
  const [scaleTier, setScaleTier] = useState<string>("ALL");
  const [quadrant, setQuadrant] = useState<string>("ALL");
  const [startQuarter, setStartQuarter] = useState<string>("2019-Q4");
  const [search, setSearch] = useState<string>("");
  const [sortBy, setSortBy] = useState<string>("rule_of_40_fcf");
  const [sortDir, setSortDir] = useState<"asc" | "desc">("desc");
  const [showAllRows, setShowAllRows] = useState<boolean>(false);

  const fetchDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const params = new URLSearchParams({
        basis,
        scale_tier: scaleTier,
        quadrant,
        start_quarter: startQuarter,
        search,
        sort_by: sortBy,
        sort_dir: sortDir,
      });
      const res = await fetch(`${API_BASE}/api/dashboard?${params.toString()}`, {
        cache: "no-store",
      });
      if (!res.ok) {
        throw new Error(`Status ${res.status}`);
      }
      const json: DashboardPayload = await res.json();
      setData(json);
    } catch {
      setError(
        "Layanan data analitik belum merespons. Silakan periksa ketersediaan sumber data lalu muat ulang."
      );
    } finally {
      setLoading(false);
    }
  }, [basis, scaleTier, quadrant, startQuarter, search, sortBy, sortDir]);

  useEffect(() => {
    fetchDashboard();
  }, [fetchDashboard]);

  const handleSort = (col: string) => {
    if (sortBy === col) {
      setSortDir((prev) => (prev === "desc" ? "asc" : "desc"));
    } else {
      setSortBy(col);
      setSortDir("desc");
    }
  };

  const resetFilters = () => {
    setBasis("fcf");
    setScaleTier("ALL");
    setQuadrant("ALL");
    setStartQuarter("2019-Q4");
    setSearch("");
    setSortBy("rule_of_40_fcf");
    setSortDir("desc");
  };

  const basisDisplay = useMemo(() => {
    if (basis === "fcf") return "Basis Free Cash Flow (FCF)";
    if (basis === "fcf_ex_sbc") return "Basis FCF ex-SBC (Pasca-Dilusi)";
    return "Basis GAAP Operating Income";
  }, [basis]);

  const visibleRows = useMemo(() => {
    if (!data) return [];
    return showAllRows ? data.companies_table : data.companies_table.slice(0, 15);
  }, [data, showAllRows]);

  return (
    <div className="min-h-screen flex bg-[#070B14] text-slate-100">
      {/* Left Sidebar (stretches full document height on scroll/export) */}
      <aside className="w-72 shrink-0 border-r border-slate-800/80 bg-[#0B1120] flex flex-col justify-between p-5">
        <div className="space-y-6">
          {/* Brand / Context Header */}
          <div className="border-b border-slate-800/80 pb-4">
            <div className="inline-flex items-center gap-2 rounded-md bg-sky-500/10 border border-sky-500/20 px-2.5 py-1 text-[11px] font-medium text-sky-300 mb-2">
              <DollarSign className="w-3.5 h-3.5" />
              Tolok Ukur SaaS Publik AS
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Pemantauan efisiensi kas, pertumbuhan berimbang, dan beban kompensasi saham dari laporan resmi SEC EDGAR.
            </p>
          </div>

          {/* Section Navigation */}
          <nav className="space-y-1">
            <div className="px-2 pb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
              Navigasi Laporan
            </div>
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <a
                  key={item.id}
                  href={`#${item.id}`}
                  className="flex items-center gap-2.5 rounded-lg px-2.5 py-2 text-xs font-medium text-slate-300 hover:bg-slate-800/70 hover:text-white transition-colors"
                >
                  <Icon className="w-4 h-4 text-sky-400/90" />
                  {item.label}
                </a>
              );
            })}
          </nav>

          {/* Global Filters */}
          <div className="space-y-3.5 border-t border-slate-800/80 pt-4">
            <div className="flex items-center justify-between">
              <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                <Filter className="w-3.5 h-3.5 text-sky-400" /> Filter Global
              </span>
              <button
                onClick={resetFilters}
                className="text-[11px] text-sky-400 hover:text-sky-300 font-medium"
              >
                Reset
              </button>
            </div>

            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Basis Margin Rule of 40
              </label>
              <select
                value={basis}
                onChange={(e) => setBasis(e.target.value as BasisType)}
                className="w-full rounded-lg border border-slate-700/80 bg-[#131C2E] px-2.5 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
              >
                <option value="fcf">Free Cash Flow (FCF)</option>
                <option value="fcf_ex_sbc">FCF ex-SBC (Pasca-SBC)</option>
                <option value="opinc">GAAP Operating Income</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Segmen Skala Pendapatan
              </label>
              <select
                value={scaleTier}
                onChange={(e) => setScaleTier(e.target.value)}
                className="w-full rounded-lg border border-slate-700/80 bg-[#131C2E] px-2.5 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
              >
                <option value="ALL">Semua Skala (91 Emiten)</option>
                {(data?.filters.scale_tiers ?? [
                  "Mega (>$5B)",
                  "Large ($1B-$5B)",
                  "Mid ($500M-$1B)",
                  "Small (<$500M)",
                ]).map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Kuadran Rule of 40
              </label>
              <select
                value={quadrant}
                onChange={(e) => setQuadrant(e.target.value)}
                className="w-full rounded-lg border border-slate-700/80 bg-[#131C2E] px-2.5 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none"
              >
                <option value="ALL">Semua Kuadran</option>
                {(data?.filters.quadrants ?? [
                  "Elite Compounder",
                  "Cash-Led (>=40)",
                  "Growth-Led (>=40)",
                  "Sub-40 Positive FCF",
                  "Cash-Burning (<40)",
                  "Insufficient History",
                ]).map((q) => (
                  <option key={q} value={q}>
                    {q}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Periode Awal Grafik Tren
              </label>
              <select
                value={startQuarter}
                onChange={(e) => setStartQuarter(e.target.value)}
                className="w-full rounded-lg border border-slate-700/80 bg-[#131C2E] px-2.5 py-1.5 text-xs text-slate-100 focus:border-sky-500 focus:outline-none font-mono"
              >
                {(data?.filters.quarters ?? ["2019-Q4", "2020-Q4", "2021-Q4", "2022-Q4"]).map(
                  (q) => (
                    <option key={q} value={q}>
                      {q}
                    </option>
                  )
                )}
              </select>
            </div>
          </div>

          {/* Scope & Formula Card */}
          <div className="rounded-xl border border-slate-800 bg-[#101829] p-3.5 text-[11px] space-y-2">
            <div className="font-semibold text-slate-200 flex items-center gap-1.5">
              <Info className="w-3.5 h-3.5 text-amber-400" /> Metodologi Ringkas
            </div>
            <p className="text-slate-400 leading-relaxed">
              <strong className="text-slate-300">Rule of 40:</strong> Pertumbuhan Revenue YoY (%) + Margin Profitabilitas/Kas (%).
            </p>
            <p className="text-slate-400 leading-relaxed">
              <strong className="text-slate-300">FCF:</strong> Arus Kas Operasi dikurangi CapEx PP&E dan pengembangan perangkat lunak terkapitalisasi.
            </p>
            <p className="text-slate-500">
              Cakupan: 91 perusahaan (SIC 7370–7374), 2.414 observasi TTM.
            </p>
          </div>
        </div>

        <div className="pt-6 border-t border-slate-800/80 text-[11px] text-slate-500 space-y-1">
          <div>Sumber: SEC EDGAR 10-K & 10-Q</div>
          <div>Pembaruan data: 15 Nov 2026</div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 min-w-0 p-6 lg:p-7 space-y-6">
        {/* Top Header */}
        <header
          id="ringkasan"
          className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-800/80 pb-5"
        >
          <div>
            <h1 className="text-2xl lg:text-[26px] font-bold tracking-tight text-white">
              SaaS Rule of 40 &amp; Cash Efficiency Analysis
            </h1>
            <p className="mt-1 text-sm text-slate-400">
              Evaluasi Kinerja Pertumbuhan, Efisiensi Arus Kas Bebas, dan Dampak Dilusi Share-Based Compensation pada 91 Perusahaan SaaS Publik AS
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="rounded-full border border-slate-700/80 bg-[#131C2E] px-3 py-1 text-slate-300">
              Periode: <strong className="text-white">2018–2026 (TTM Q3 2026)</strong>
            </span>
            <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-emerald-300 font-medium">
              {basisDisplay}
            </span>
          </div>
        </header>

        {error && (
          <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200">
            {error}
          </div>
        )}

        {loading && !data ? (
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
            {[1, 2, 3, 4, 5].map((i) => (
              <div
                key={i}
                className="h-28 rounded-xl border border-slate-800 bg-[#131C2E] animate-pulse"
              />
            ))}
          </div>
        ) : data ? (
          <>
            {/* 5 KPI Cards */}
            <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-4">
              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Tingkat Lolos Rule of 40</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="my-2 flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono text-white tabular-nums">
                    {formatPct(data.kpis.pass_r40_rate_pct)}
                  </span>
                  <span className="text-xs font-mono text-slate-400">
                    ({data.kpis.pass_r40_count}/{data.kpis.valid_r40_count})
                  </span>
                </div>
                <div className="text-[11px] text-slate-400">
                  Pasca-SBC hanya{" "}
                  <span className="text-rose-300 font-mono font-semibold">
                    {data.kpis.pass_r40_ex_sbc_count}
                  </span>{" "}
                  emiten lolos ≥40
                </div>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Median Skor Rule of 40</span>
                  <Activity className="w-4 h-4 text-amber-400" />
                </div>
                <div className="my-2 flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono text-amber-300 tabular-nums">
                    {data.kpis.median_rule_of_40?.toFixed(1) ?? "—"}
                  </span>
                  <span className="text-xs text-slate-400">poin</span>
                </div>
                <div className="text-[11px] text-slate-400 font-mono">
                  Growth {formatPct(data.kpis.median_rev_yoy_pct)} + Margin{" "}
                  {formatPct(data.kpis.median_selected_margin_pct)}
                </div>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Skala Revenue &amp; FCF TTM</span>
                  <DollarSign className="w-4 h-4 text-sky-400" />
                </div>
                <div className="my-2 flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono text-white tabular-nums">
                    ${data.kpis.total_revenue_bn.toFixed(1)}B
                  </span>
                  <span className="text-xs font-mono text-emerald-300">
                    FCF ${data.kpis.total_fcf_bn.toFixed(1)}B
                  </span>
                </div>
                <div className="text-[11px] text-slate-400">
                  Margin FCF agregat:{" "}
                  <span className="text-emerald-300 font-mono">
                    {formatPct(data.kpis.aggregate_fcf_margin_pct)}
                  </span>{" "}
                  ({data.kpis.company_count} emiten)
                </div>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Beban SBC vs Margin Riil</span>
                  <ShieldAlert className="w-4 h-4 text-rose-400" />
                </div>
                <div className="my-2 flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono text-rose-300 tabular-nums">
                    {formatPct(data.kpis.median_sbc_pct_rev)}
                  </span>
                  <span className="text-xs text-slate-400 font-mono">
                    (${data.kpis.total_sbc_bn.toFixed(1)}B)
                  </span>
                </div>
                <div className="text-[11px] text-slate-400">
                  Median FCF ex-SBC turun ke{" "}
                  <span className="text-slate-200 font-mono font-semibold">
                    {formatPct(data.kpis.median_fcf_ex_sbc_margin_pct)}
                  </span>
                </div>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-4 flex flex-col justify-between">
                <div className="flex items-center justify-between text-xs text-slate-400">
                  <span>Efisiensi Akuisisi &amp; Margin</span>
                  <TrendingUp className="w-4 h-4 text-purple-400" />
                </div>
                <div className="my-2 flex items-baseline gap-2">
                  <span className="text-2xl font-bold font-mono text-white tabular-nums">
                    {data.kpis.median_sm_efficiency !== null
                      ? `${data.kpis.median_sm_efficiency.toFixed(2)}x`
                      : "—"}
                  </span>
                  <span className="text-xs text-slate-400">S&amp;M Eff.</span>
                </div>
                <div className="text-[11px] text-slate-400">
                  Median Gross Margin:{" "}
                  <span className="text-sky-300 font-mono">
                    {formatPct(data.kpis.median_gross_margin_pct)}
                  </span>
                </div>
              </div>
            </section>

            {/* Section 2: Flagship Trend & Scatter Charts */}
            <section id="tren" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              <div className="xl:col-span-7 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5">
                <div className="flex flex-wrap items-start justify-between gap-2 mb-3">
                  <div>
                    <h2 className="text-base font-semibold text-white">
                      Tren Rezim Pertumbuhan vs Efisiensi Kas (2019–2026)
                    </h2>
                    <p className="text-xs text-slate-400 mt-0.5">
                      Median TTM lintas perusahaan: pertumbuhan turun -14,4 pp sejak 2021-Q4, namun margin FCF naik +8,4 pp (p &lt; 0,0001).
                    </p>
                  </div>
                </div>
                <TrendRegimeChart data={data.trend_series} basis={basis} />
              </div>

              <div className="xl:col-span-5 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5">
                <div className="mb-2">
                  <h2 className="text-base font-semibold text-white">
                    Peta Kuadran Rule of 40 (Pertumbuhan vs Margin)
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Emiten di kanan atas garis putus-putus memenuhi Rule of 40 pada basis aktif.
                  </p>
                </div>
                <QuadrantScatterChart points={data.scatter_points} basis={basis} />
              </div>
            </section>

            {/* Section 3: Scale Tiers & Quadrant Breakdown */}
            <section id="segmen" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              <div className="xl:col-span-6 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5">
                <div className="mb-3">
                  <h2 className="text-base font-semibold text-white">
                    Keunggulan Skala: Performa Menurut Segmen Revenue TTM
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Skala berkorelasi kuat dengan skor Rule of 40 (Spearman ρ = 0,71; Kruskal-Wallis H = 38,09, p &lt; 0,0001).
                  </p>
                </div>
                <ScaleTierChart data={data.scale_summary} />
              </div>

              <div className="xl:col-span-6 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5 space-y-5">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Komposisi Kuadran &amp; Pemimpin Rule of 40 Teratas
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Distribusi seluruh emiten terpilih serta 6 pemimpin skor tertinggi saat ini.
                  </p>
                </div>

                <QuadrantBreakdownBars data={data.quadrant_summary} />

                <div className="border-t border-slate-800 pt-3">
                  <div className="text-xs font-semibold text-slate-300 mb-2">
                    Top 6 Skor Tertinggi ({basisDisplay})
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {data.top_leaders.slice(0, 6).map((item) => (
                      <div
                        key={item.ticker}
                        className="flex items-center justify-between rounded-lg border border-slate-800 bg-slate-900/60 px-3 py-2 text-xs"
                      >
                        <div>
                          <span className="font-mono font-bold text-white">
                            {item.ticker}
                          </span>{" "}
                          <span className="text-slate-400 text-[11px]">
                            (${item.revenue_bn?.toFixed(1) ?? "—"}B)
                          </span>
                        </div>
                        <div className="font-mono text-right">
                          <span className="text-emerald-300 font-semibold">
                            {item.rule_of_40_selected?.toFixed(1) ?? "—"}
                          </span>
                          <span className="text-[10px] text-slate-400 ml-1.5">
                            (G {item.revenue_yoy_pct?.toFixed(0)}%)
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </section>

            {/* Section 4: Cash Illusion (SBC Gap) & Statistical Drivers */}
            <section id="sbc" className="grid grid-cols-1 xl:grid-cols-12 gap-5">
              <div className="xl:col-span-7 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5">
                <div className="mb-3">
                  <h2 className="text-base font-semibold text-white">
                    Jurang Dilusi SBC: Rule of 40 (FCF) vs Rule of 40 (ex-SBC)
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Sepuluh emiten (skor R40 ≥15) dengan beban dilusi SBC terbesar. Beban non-kas SBC memangkas median margin FCF industri dari 20,1% menjadi 5,8%.
                  </p>
                </div>
                <SbcGapChart rows={data.sbc_gap_rows} />
              </div>

              <div className="xl:col-span-5 rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5">
                <div className="mb-3">
                  <h2 className="text-base font-semibold text-white">
                    Pembeda Statistik: Lolos vs Gagal Rule of 40
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Uji Mann-Whitney U (Lolos n=32 vs Gagal n=51) dan asosiasi indikator utama.
                  </p>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-slate-800 text-slate-400 text-left">
                        <th className="py-2 font-medium">Faktor Pembeda</th>
                        <th className="py-2 font-medium text-right">Lolos ≥40</th>
                        <th className="py-2 font-medium text-right">Gagal &lt;40</th>
                        <th className="py-2 font-medium text-right">p-value</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/70 font-mono">
                      <tr>
                        <td className="py-2 font-sans text-slate-200">Skala Revenue TTM</td>
                        <td className="py-2 text-right text-emerald-300">$2,46B</td>
                        <td className="py-2 text-right text-slate-400">$0,75B</td>
                        <td className="py-2 text-right text-sky-300">&lt;0,0001</td>
                      </tr>
                      <tr>
                        <td className="py-2 font-sans text-slate-200">S&amp;M Efficiency Ratio</td>
                        <td className="py-2 text-right text-emerald-300">0,62x</td>
                        <td className="py-2 text-right text-slate-400">0,26x</td>
                        <td className="py-2 text-right text-sky-300">&lt;0,0001</td>
                      </tr>
                      <tr>
                        <td className="py-2 font-sans text-slate-200">G&amp;A % Revenue</td>
                        <td className="py-2 text-right text-emerald-300">10,8%</td>
                        <td className="py-2 text-right text-slate-400">15,8%</td>
                        <td className="py-2 text-right text-sky-300">0,0001</td>
                      </tr>
                      <tr>
                        <td className="py-2 font-sans text-slate-200">Gross Margin (%)</td>
                        <td className="py-2 text-right text-emerald-300">79,5%</td>
                        <td className="py-2 text-right text-slate-400">74,0%</td>
                        <td className="py-2 text-right text-sky-300">0,0011</td>
                      </tr>
                      <tr>
                        <td className="py-2 font-sans text-slate-200">SBC % Revenue</td>
                        <td className="py-2 text-right text-amber-300">16,2%</td>
                        <td className="py-2 text-right text-slate-400">10,6%</td>
                        <td className="py-2 text-right text-sky-300">0,0076</td>
                      </tr>
                      <tr>
                        <td className="py-2 font-sans text-slate-200">S&amp;M % Revenue</td>
                        <td className="py-2 text-right text-slate-300">34,4%</td>
                        <td className="py-2 text-right text-slate-400">33,1%</td>
                        <td className="py-2 text-right text-slate-500">0,639 (NS)</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
                <div className="mt-3 rounded-lg bg-slate-900/80 border border-slate-800 px-3 py-2 text-[11px] text-slate-300">
                  <strong className="text-sky-300">Sinyal Backlog RPO:</strong> Pertumbuhan RPO tahunan berkorelasi erat dengan pertumbuhan Revenue TTM (Spearman ρ = 0,77, p &lt; 0,0001).
                </div>
              </div>
            </section>

            {/* Section 5: Interactive Company Detail Table */}
            <section
              id="tabel"
              className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5 space-y-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <h2 className="text-base font-semibold text-white">
                    Rincian Kinerja Perusahaan (Snapshot TTM Terbaru)
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Menampilkan {visibleRows.length} dari {data.companies_table.length} emiten sesuai filter. Klik judul kolom untuk mengurutkan.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <div className="relative">
                    <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
                    <input
                      type="text"
                      value={search}
                      onChange={(e) => setSearch(e.target.value)}
                      placeholder="Cari ticker / emiten..."
                      className="rounded-lg border border-slate-700/80 bg-[#0E1525] pl-8 pr-3 py-1.5 text-xs text-slate-100 placeholder:text-slate-500 focus:border-sky-500 focus:outline-none w-52"
                    />
                  </div>
                  {data.companies_table.length > 15 && (
                    <button
                      onClick={() => setShowAllRows((prev) => !prev)}
                      className="rounded-lg border border-slate-700 bg-slate-800/70 px-3 py-1.5 text-xs font-medium text-slate-200 hover:bg-slate-700"
                    >
                      {showAllRows
                        ? "Ringkas (15 Baris)"
                        : `Tampilkan Semua (${data.companies_table.length})`}
                    </button>
                  )}
                </div>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs whitespace-nowrap">
                  <thead>
                    <tr className="border-b border-slate-800 text-slate-400 text-left">
                      {[
                        { key: "ticker", label: "Emiten", align: "left" },
                        { key: "revenue_usd", label: "Rev TTM", align: "right" },
                        { key: "revenue_yoy_pct", label: "Growth YoY", align: "right" },
                        { key: "gross_margin_pct", label: "Gross Margin", align: "right" },
                        { key: "fcf_margin_pct", label: "FCF Margin", align: "right" },
                        { key: "sbc_pct_rev", label: "SBC %", align: "right" },
                        { key: "fcf_ex_sbc_margin_pct", label: "FCF ex-SBC", align: "right" },
                        { key: "rule_of_40_fcf", label: "Rule of 40", align: "right" },
                        { key: "rule_of_40_fcf_ex_sbc", label: "R40 ex-SBC", align: "right" },
                        { key: "sm_efficiency_ratio", label: "S&M Eff.", align: "right" },
                      ].map((col) => (
                        <th
                          key={col.key}
                          onClick={() => handleSort(col.key)}
                          className={`py-2.5 px-2 font-medium cursor-pointer hover:text-white ${
                            col.align === "right" ? "text-right" : "text-left"
                          }`}
                        >
                          <span className="inline-flex items-center gap-1">
                            {col.label}
                            {sortBy === col.key && (
                              <ArrowDownUp className="w-3 h-3 text-sky-400" />
                            )}
                          </span>
                        </th>
                      ))}
                      <th className="py-2.5 px-2 font-medium text-left">Kuadran</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60">
                    {visibleRows.length === 0 ? (
                      <tr>
                        <td colSpan={11} className="py-6 text-center text-slate-400">
                          Tidak ada perusahaan yang cocok dengan kriteria pencarian.
                        </td>
                      </tr>
                    ) : (
                      visibleRows.map((row) => (
                        <tr
                          key={row.ticker}
                          className="hover:bg-slate-800/40 transition-colors"
                        >
                          <td className="py-2 px-2">
                            <div className="font-mono font-bold text-white">
                              {row.ticker}
                            </div>
                            <div className="text-[10px] text-slate-400 max-w-[165px] truncate">
                              {row.company_name}
                            </div>
                          </td>
                          <td className="py-2 px-2 text-right font-mono text-slate-200 tabular-nums">
                            ${row.revenue_bn?.toFixed(2) ?? "—"}B
                          </td>
                          <td
                            className={`py-2 px-2 text-right font-mono tabular-nums ${
                              (row.revenue_yoy_pct ?? 0) >= 20
                                ? "text-sky-300 font-semibold"
                                : (row.revenue_yoy_pct ?? 0) < 0
                                ? "text-rose-400"
                                : "text-slate-200"
                            }`}
                          >
                            {formatPct(row.revenue_yoy_pct)}
                          </td>
                          <td className="py-2 px-2 text-right font-mono text-slate-300 tabular-nums">
                            {formatPct(row.gross_margin_pct)}
                          </td>
                          <td
                            className={`py-2 px-2 text-right font-mono tabular-nums ${
                              (row.fcf_margin_pct ?? 0) >= 20
                                ? "text-emerald-300"
                                : (row.fcf_margin_pct ?? 0) < 0
                                ? "text-rose-400"
                                : "text-slate-200"
                            }`}
                          >
                            {formatPct(row.fcf_margin_pct)}
                          </td>
                          <td className="py-2 px-2 text-right font-mono text-amber-300/90 tabular-nums">
                            {formatPct(row.sbc_pct_rev)}
                          </td>
                          <td
                            className={`py-2 px-2 text-right font-mono tabular-nums ${
                              (row.fcf_ex_sbc_margin_pct ?? 0) < 0
                                ? "text-rose-400"
                                : "text-slate-300"
                            }`}
                          >
                            {formatPct(row.fcf_ex_sbc_margin_pct)}
                          </td>
                          <td className="py-2 px-2 text-right font-mono font-bold text-white tabular-nums">
                            {row.rule_of_40_fcf?.toFixed(1) ?? "—"}
                          </td>
                          <td className="py-2 px-2 text-right font-mono text-slate-300 tabular-nums">
                            {row.rule_of_40_fcf_ex_sbc?.toFixed(1) ?? "—"}
                          </td>
                          <td className="py-2 px-2 text-right font-mono text-slate-300 tabular-nums">
                            {row.sm_efficiency_ratio !== null
                              ? `${row.sm_efficiency_ratio.toFixed(2)}x`
                              : "—"}
                          </td>
                          <td className="py-2 px-2">
                            <span
                              className={`inline-block rounded-md border px-2 py-0.5 text-[10px] font-medium ${
                                QUADRANT_BADGE[row.quadrant] ??
                                "bg-slate-800 text-slate-300"
                              }`}
                            >
                              {row.quadrant}
                            </span>
                          </td>
                        </tr>
                      ))
                    )}
                  </tbody>
                </table>
              </div>
            </section>

            {/* Section 6: Executive Insights, Recommendations & Limitations */}
            <section id="insight" className="grid grid-cols-1 lg:grid-cols-3 gap-5">
              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5 space-y-2.5">
                <h3 className="text-sm font-semibold text-emerald-300">
                  Executive Summary &amp; Temuan Utama
                </h3>
                <ul className="space-y-2 text-xs text-slate-300 leading-relaxed list-disc pl-4">
                  <li>
                    <strong>Ilusi Kas vs Realitas SBC:</strong> 38,6% emiten lolos Rule of 40 berbasis FCF, namun hanya <strong>4,9% (4 emiten)</strong> yang bertahan jika SBC ($29,69B total) diperlakukan sebagai biaya kas.
                  </li>
                  <li>
                    <strong>Skala Menentukan Efisiensi:</strong> 87,5% perusahaan Mega-Cap (&gt;$5B) lolos Rule of 40 dibanding hanya 4,8% pada Small-Cap (&lt;$500M).
                  </li>
                  <li>
                    <strong>Kualitas Penjualan &gt; Besarnya Anggaran:</strong> Porsi anggaran S&amp;M peraih vs gagal hampir sama (34,4% vs 33,1%), namun efisiensi pengembalian S&amp;M peraih <strong>2,38x lebih tinggi</strong>.
                  </li>
                </ul>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5 space-y-2.5">
                <h3 className="text-sm font-semibold text-sky-300">
                  Rekomendasi Bisnis &amp; Prioritas Aksi
                </h3>
                <ul className="space-y-2 text-xs text-slate-300 leading-relaxed list-disc pl-4">
                  <li>
                    <strong>Gunakan Dual-Lens Rule of 40:</strong> Manajemen dan analis perlu memantau <em>Rule of 40 (FCF)</em> bersamaan dengan <em>FCF ex-SBC</em> (contoh tolok ukur sehat: ADBE, ADSK, QLYS, PTC).
                  </li>
                  <li>
                    <strong>Relokasi Belanja Go-to-Market:</strong> Perusahaan dengan S&amp;M Efficiency &lt;0,30x perlu memfokuskan ulang belanja akuisisi sebelum menambah anggaran penjualan.
                  </li>
                  <li>
                    <strong>Jadikan RPO YoY Sinyal Dini:</strong> Gunakan pertumbuhan RPO sebagai indikator pendahulu laju pendapatan 12 bulan ke depan.
                  </li>
                </ul>
              </div>

              <div className="rounded-xl border border-[#1F2D45] bg-[#131C2E] p-5 space-y-2.5">
                <h3 className="text-sm font-semibold text-amber-300">
                  Konteks Data, Asumsi &amp; Keterbatasan
                </h3>
                <ul className="space-y-2 text-xs text-slate-400 leading-relaxed list-disc pl-4">
                  <li>
                    Seluruh metrik dihitung dari laporan US-GAAP USD SEC EDGAR (<em>as last reported</em> per 15 Nov 2026); korelasi tidak menunjukkan hubungan kausalitas langsung.
                  </li>
                  <li>
                    8 emiten berstatus <em>Insufficient History</em> pada TTM terbaru karena jeda pelaporan 1 kuartal OCF/CapEx (7 emiten) atau riwayat IPO &lt;8 kuartal (NTSK).
                  </li>
                  <li>
                    Metrik NRR, churn, jumlah pelanggan, serta valuasi pasar tidak tersedia dalam data SEC terstruktur.
                  </li>
                </ul>
              </div>
            </section>
          </>
        ) : null}
      </main>
    </div>
  );
}
