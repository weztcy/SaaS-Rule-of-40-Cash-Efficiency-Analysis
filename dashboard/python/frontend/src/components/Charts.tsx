"use client";

import React, { useState } from "react";
import type {
  BasisType,
  QuadrantSummary,
  SbcGapRow,
  ScaleSummary,
  ScatterPoint,
  TrendPoint,
} from "@/types/dashboard";

const QUADRANT_COLORS: Record<string, string> = {
  "Elite Compounder": "#10B981",
  "Cash-Led (>=40)": "#38BDF8",
  "Growth-Led (>=40)": "#A855F7",
  "Sub-40 Positive FCF": "#64748B",
  "Cash-Burning (<40)": "#F43F5E",
  "Insufficient History": "#475569",
};

const QUADRANT_LABELS_ID: Record<string, string> = {
  "Elite Compounder": "Elite Compounder",
  "Cash-Led (>=40)": "Cash-Led (≥40)",
  "Growth-Led (>=40)": "Growth-Led (≥40)",
  "Sub-40 Positive FCF": "Sub-40 FCF Positif",
  "Cash-Burning (<40)": "Cash-Burning (<40)",
  "Insufficient History": "Histori Parsial",
};

export function formatPct(val: number | null | undefined, digits = 1): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  return `${val.toFixed(digits)}%`;
}

export function TrendRegimeChart({
  data,
  basis,
}: {
  data: TrendPoint[];
  basis: BasisType;
}) {
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);

  if (!data.length) {
    return (
      <div className="h-72 flex items-center justify-center text-sm text-slate-400">
        Tidak ada histori kuartal yang memenuhi filter aktif.
      </div>
    );
  }

  const width = 760;
  const height = 290;
  const pad = { top: 20, right: 20, bottom: 38, left: 46 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  const vals: number[] = [0, 40];
  data.forEach((d) => {
    if (d.median_rev_yoy !== null) vals.push(d.median_rev_yoy);
    if (d.median_fcf_margin !== null) vals.push(d.median_fcf_margin);
    if (d.median_fcf_ex_sbc !== null) vals.push(d.median_fcf_ex_sbc);
    if (d.median_r40_selected !== null) vals.push(d.median_r40_selected);
  });

  const minY = Math.min(-15, Math.floor(Math.min(...vals) / 10) * 10);
  const maxY = Math.max(45, Math.ceil(Math.max(...vals) / 10) * 10);

  const xScale = (i: number) =>
    data.length === 1 ? pad.left + plotW / 2 : pad.left + (i / (data.length - 1)) * plotW;
  const yScale = (v: number) =>
    pad.top + ((maxY - v) / (maxY - minY || 1)) * plotH;

  const buildPath = (accessor: (d: TrendPoint) => number | null) => {
    let path = "";
    data.forEach((d, i) => {
      const v = accessor(d);
      if (v === null) return;
      const cmd = path === "" ? "M" : "L";
      path += `${cmd}${xScale(i).toFixed(1)},${yScale(v).toFixed(1)} `;
    });
    return path.trim();
  };

  const yTicks: number[] = [];
  for (let t = minY; t <= maxY; t += 10) {
    yTicks.push(t);
  }

  const basisLabel =
    basis === "fcf"
      ? "Median Rule of 40 (FCF)"
      : basis === "opinc"
      ? "Median Rule of 40 (OpInc)"
      : "Median Rule of 40 (ex-SBC)";

  const hovered = hoverIdx !== null ? data[hoverIdx] : null;

  return (
    <div className="relative select-none">
      <div className="flex flex-wrap items-center gap-4 mb-3 text-xs text-slate-300">
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-0.5 bg-amber-400 inline-block" /> {basisLabel}
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-0.5 bg-sky-400 inline-block" /> Median Revenue YoY (%)
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-0.5 bg-emerald-400 inline-block" /> Median FCF Margin (%)
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-3 h-0.5 bg-rose-400 border-b border-dashed border-rose-400 inline-block" /> Median FCF ex-SBC (%)
        </span>
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-auto overflow-visible"
        onMouseLeave={() => setHoverIdx(null)}
      >
        {/* Grid lines */}
        {yTicks.map((t) => {
          const y = yScale(t);
          const isZero = t === 0;
          const isForty = t === 40;
          return (
            <g key={t}>
              <line
                x1={pad.left}
                x2={width - pad.right}
                y1={y}
                y2={y}
                stroke={isForty ? "#F59E0B" : isZero ? "#475569" : "#1E293B"}
                strokeWidth={isForty || isZero ? 1.2 : 1}
                strokeDasharray={isForty ? "5 4" : undefined}
                opacity={isForty ? 0.55 : 0.8}
              />
              <text
                x={pad.left - 8}
                y={y + 4}
                textAnchor="end"
                className="fill-slate-400 text-[10px] font-mono"
              >
                {t}%
              </text>
            </g>
          );
        })}

        {/* 40% benchmark tag */}
        <text
          x={width - pad.right - 4}
          y={yScale(40) - 5}
          textAnchor="end"
          className="fill-amber-400/90 text-[10px] font-medium"
        >
          Ambang Rule of 40
        </text>

        {/* Series paths */}
        <path
          d={buildPath((d) => d.median_fcf_ex_sbc)}
          fill="none"
          stroke="#FB7185"
          strokeWidth={2}
          strokeDasharray="4 3"
        />
        <path
          d={buildPath((d) => d.median_fcf_margin)}
          fill="none"
          stroke="#10B981"
          strokeWidth={2.3}
        />
        <path
          d={buildPath((d) => d.median_rev_yoy)}
          fill="none"
          stroke="#38BDF8"
          strokeWidth={2.3}
        />
        <path
          d={buildPath((d) => d.median_r40_selected)}
          fill="none"
          stroke="#F59E0B"
          strokeWidth={2.7}
        />

        {/* X-axis ticks (every Q4 or first/last) */}
        {data.map((d, i) => {
          const showLabel =
            d.quarter.endsWith("Q4") || i === 0 || i === data.length - 1;
          if (!showLabel) return null;
          return (
            <text
              key={d.quarter}
              x={xScale(i)}
              y={height - 10}
              textAnchor="middle"
              className="fill-slate-400 text-[10px] font-mono"
            >
              {d.quarter}
            </text>
          );
        })}

        {/* Hover columns */}
        {data.map((d, i) => {
          const colW = data.length > 1 ? plotW / (data.length - 1) : plotW;
          return (
            <rect
              key={d.quarter}
              x={xScale(i) - colW / 2}
              y={pad.top}
              width={colW}
              height={plotH}
              fill="transparent"
              onMouseEnter={() => setHoverIdx(i)}
            />
          );
        })}

        {hoverIdx !== null && hovered && (
          <g>
            <line
              x1={xScale(hoverIdx)}
              x2={xScale(hoverIdx)}
              y1={pad.top}
              y2={height - pad.bottom}
              stroke="#64748B"
              strokeDasharray="3 3"
            />
            {hovered.median_r40_selected !== null && (
              <circle
                cx={xScale(hoverIdx)}
                cy={yScale(hovered.median_r40_selected)}
                r={4}
                fill="#F59E0B"
                stroke="#070B14"
                strokeWidth={1.5}
              />
            )}
            {hovered.median_rev_yoy !== null && (
              <circle
                cx={xScale(hoverIdx)}
                cy={yScale(hovered.median_rev_yoy)}
                r={4}
                fill="#38BDF8"
                stroke="#070B14"
                strokeWidth={1.5}
              />
            )}
            {hovered.median_fcf_margin !== null && (
              <circle
                cx={xScale(hoverIdx)}
                cy={yScale(hovered.median_fcf_margin)}
                r={4}
                fill="#10B981"
                stroke="#070B14"
                strokeWidth={1.5}
              />
            )}
          </g>
        )}
      </svg>

      {hovered && (
        <div className="mt-2 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-700/80 bg-slate-900/90 px-3 py-2 text-xs">
          <span className="font-mono font-semibold text-slate-100">
            {hovered.quarter} <span className="text-slate-400 font-normal">({hovered.companies} emiten)</span>
          </span>
          <div className="flex flex-wrap gap-4 font-mono">
            <span className="text-amber-300">R40: {hovered.median_r40_selected ?? "—"}</span>
            <span className="text-sky-300">Growth: {formatPct(hovered.median_rev_yoy)}</span>
            <span className="text-emerald-300">FCF: {formatPct(hovered.median_fcf_margin)}</span>
            <span className="text-rose-300">FCF ex-SBC: {formatPct(hovered.median_fcf_ex_sbc)}</span>
            <span className="text-slate-300">Lolos ≥40: {formatPct(hovered.pass_rate_pct)}</span>
          </div>
        </div>
      )}
    </div>
  );
}

export function QuadrantScatterChart({
  points,
  basis,
}: {
  points: ScatterPoint[];
  basis: BasisType;
}) {
  const [hovered, setHovered] = useState<ScatterPoint | null>(null);

  if (!points.length) {
    return (
      <div className="h-72 flex items-center justify-center text-sm text-slate-400">
        Tidak ada titik sebaran untuk kombinasi filter saat ini.
      </div>
    );
  }

  const width = 620;
  const height = 310;
  const pad = { top: 18, right: 18, bottom: 38, left: 46 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  // Clip extreme negative outliers visually while keeping axes crisp
  const minX = -25;
  const maxX = 50;
  const minY = -45;
  const maxY = 50;

  const clamp = (v: number, lo: number, hi: number) => Math.max(lo, Math.min(hi, v));
  const xScale = (v: number) => pad.left + ((clamp(v, minX, maxX) - minX) / (maxX - minX)) * plotW;
  const yScale = (v: number) => pad.top + ((maxY - clamp(v, minY, maxY)) / (maxY - minY)) * plotH;

  // Rule of 40 diagonal line: x + y = 40 => y = 40 - x
  // Intersects plot box at x = -10 (y=50) and x = 50 (y=-10)
  const r40x1 = -10;
  const r40y1 = 50;
  const r40x2 = 50;
  const r40y2 = -10;

  const labeledTickers = new Set([
    "RBRK",
    "FIG",
    "FROG",
    "DDOG",
    "QLYS",
    "ADSK",
    "ADBE",
    "NOW",
    "CRWD",
    "CRM",
    "AI",
  ]);

  const labelOffsets: Record<string, { dx: number; dy: number; anchor?: "start" | "end" }> = {
    QLYS: { dx: 0, dy: -8, anchor: "start" },
    ADBE: { dx: 6, dy: -4, anchor: "start" },
    ADSK: { dx: 6, dy: 4, anchor: "start" },
    CRM: { dx: -7, dy: 8, anchor: "end" },
    NOW: { dx: 6, dy: -6, anchor: "start" },
    CRWD: { dx: 6, dy: 7, anchor: "start" },
    FROG: { dx: 6, dy: -4, anchor: "start" },
    DDOG: { dx: 6, dy: 3, anchor: "start" },
    RBRK: { dx: -6, dy: -6, anchor: "end" },
    FIG: { dx: 6, dy: 6, anchor: "start" },
    AI: { dx: 6, dy: 3, anchor: "start" },
  };

  const yAxisLabel =
    basis === "fcf"
      ? "FCF Margin (%)"
      : basis === "opinc"
      ? "GAAP Operating Margin (%)"
      : "FCF ex-SBC Margin (%)";

  return (
    <div className="relative select-none">
      <div className="flex flex-wrap items-center gap-3 mb-2 text-[11px] text-slate-300">
        {["Elite Compounder", "Cash-Led (>=40)", "Growth-Led (>=40)", "Sub-40 Positive FCF", "Cash-Burning (<40)"].map(
          (q) => (
            <span key={q} className="inline-flex items-center gap-1.5">
              <span
                className="w-2.5 h-2.5 rounded-full inline-block"
                style={{ backgroundColor: QUADRANT_COLORS[q] }}
              />
              {QUADRANT_LABELS_ID[q]}
            </span>
          )
        )}
      </div>

      <svg
        viewBox={`0 0 ${width} ${height}`}
        className="w-full h-auto overflow-visible"
        onMouseLeave={() => setHovered(null)}
      >
        {/* Elite Compounder zone shading (x >= 20, y >= 20) */}
        <rect
          x={xScale(20)}
          y={yScale(50)}
          width={xScale(50) - xScale(20)}
          height={yScale(20) - yScale(50)}
          fill="#10B981"
          opacity={0.07}
        />
        <text
          x={xScale(49)}
          y={yScale(47)}
          textAnchor="end"
          className="fill-emerald-400/80 text-[10px] font-medium"
        >
          Zona Elite (≥20% & ≥20%)
        </text>

        {/* Grid ticks */}
        {[-20, 0, 20, 40].map((x) => (
          <g key={`x-${x}`}>
            <line
              x1={xScale(x)}
              x2={xScale(x)}
              y1={pad.top}
              y2={height - pad.bottom}
              stroke={x === 0 ? "#475569" : "#1E293B"}
              strokeWidth={x === 0 ? 1.2 : 1}
            />
            <text
              x={xScale(x)}
              y={height - 20}
              textAnchor="middle"
              className="fill-slate-400 text-[10px] font-mono"
            >
              {x}%
            </text>
          </g>
        ))}

        {[-40, -20, 0, 20, 40].map((y) => (
          <g key={`y-${y}`}>
            <line
              x1={pad.left}
              x2={width - pad.right}
              y1={yScale(y)}
              y2={yScale(y)}
              stroke={y === 0 ? "#475569" : "#1E293B"}
              strokeWidth={y === 0 ? 1.2 : 1}
            />
            <text
              x={pad.left - 7}
              y={yScale(y) + 3.5}
              textAnchor="end"
              className="fill-slate-400 text-[10px] font-mono"
            >
              {y}%
            </text>
          </g>
        ))}

        {/* Rule of 40 Diagonal Threshold */}
        <line
          x1={xScale(r40x1)}
          y1={yScale(r40y1)}
          x2={xScale(r40x2)}
          y2={yScale(r40y2)}
          stroke="#F59E0B"
          strokeWidth={1.6}
          strokeDasharray="6 4"
          opacity={0.85}
        />
        <text
          x={xScale(26)}
          y={yScale(1)}
          className="fill-amber-400 text-[10px] font-medium"
        >
          Garis Rule of 40 (x + y = 40%)
        </text>

        {/* Axis labels */}
        <text
          x={pad.left + plotW / 2}
          y={height - 4}
          textAnchor="middle"
          className="fill-slate-400 text-[10px]"
        >
          Pertumbuhan Revenue YoY (%)
        </text>
        <text
          x={12}
          y={pad.top + plotH / 2}
          textAnchor="middle"
          transform={`rotate(-90 12 ${pad.top + plotH / 2})`}
          className="fill-slate-400 text-[10px]"
        >
          {yAxisLabel}
        </text>

        {/* Data points */}
        {points.map((pt) => {
          const cx = xScale(pt.revenue_yoy_pct);
          const cy = yScale(pt.margin_pct);
          const r = Math.max(3.8, Math.min(11, 3.5 + Math.sqrt(pt.revenue_bn) * 1.15));
          const color = QUADRANT_COLORS[pt.quadrant] ?? "#94A3B8";
          const isHovered = hovered?.ticker === pt.ticker;
          return (
            <g key={pt.ticker}>
              <circle
                cx={cx}
                cy={cy}
                r={isHovered ? r + 2 : r}
                fill={color}
                fillOpacity={isHovered ? 0.95 : 0.72}
                stroke={isHovered ? "#F8FAFC" : "#070B14"}
                strokeWidth={isHovered ? 2 : 1}
                className="cursor-pointer transition-all"
                onMouseEnter={() => setHovered(pt)}
              />
              {labeledTickers.has(pt.ticker) && (() => {
                const off = labelOffsets[pt.ticker] ?? { dx: r + 3, dy: 3, anchor: "start" as const };
                return (
                  <text
                    x={cx + off.dx}
                    y={cy + off.dy}
                    textAnchor={off.anchor ?? "start"}
                    className="fill-slate-200 text-[9.5px] font-mono pointer-events-none"
                  >
                    {pt.ticker}
                  </text>
                );
              })()}
            </g>
          );
        })}
      </svg>

      {hovered ? (
        <div className="mt-2 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-700/80 bg-slate-900/90 px-3 py-2 text-xs">
          <div>
            <span className="font-mono font-bold text-slate-100">{hovered.ticker}</span>{" "}
            <span className="text-slate-300">— {hovered.company_name}</span>{" "}
            <span className="text-slate-400">(${hovered.revenue_bn.toFixed(2)}B TTM)</span>
          </div>
          <div className="flex flex-wrap gap-3 font-mono">
            <span className="text-sky-300">Growth: {hovered.revenue_yoy_pct.toFixed(1)}%</span>
            <span className="text-emerald-300">Margin: {hovered.margin_pct.toFixed(1)}%</span>
            <span className="text-amber-300">R40: {hovered.rule_of_40_selected?.toFixed(1) ?? "—"}</span>
            <span className="text-rose-300">SBC: {hovered.sbc_pct_rev?.toFixed(1) ?? "—"}%</span>
          </div>
        </div>
      ) : (
        <p className="mt-2 text-[11px] text-slate-400">
          Ukuran gelembung mencerminkan skala pendapatan TTM. Arahkan kursor ke titik untuk detail emiten.
        </p>
      )}
    </div>
  );
}

export function ScaleTierChart({ data }: { data: ScaleSummary[] }) {
  if (!data.length) return null;

  return (
    <div className="space-y-3">
      {data.map((row) => {
        const passPct = row.pass_rate_pct ?? 0;
        const r40 = row.median_r40 ?? 0;
        const growth = row.median_rev_yoy ?? 0;
        const fcf = row.median_fcf_margin ?? 0;
        return (
          <div
            key={row.scale_tier}
            className="rounded-lg border border-slate-800/80 bg-slate-900/50 p-3"
          >
            <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
              <div className="flex items-center gap-2">
                <span className="text-sm font-semibold text-slate-100">
                  {row.scale_tier}
                </span>
                <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] font-mono text-slate-300">
                  {row.count} emiten
                </span>
              </div>
              <div className="flex items-center gap-3 text-xs font-mono">
                <span className="text-amber-300">
                  Median R40: <strong>{r40.toFixed(1)}</strong>
                </span>
                <span className="text-emerald-300">
                  Lolos: <strong>{passPct.toFixed(1)}%</strong>
                </span>
              </div>
            </div>

            {/* Pass rate bar */}
            <div className="h-2 w-full rounded-full bg-slate-800 overflow-hidden mb-2.5">
              <div
                className="h-full rounded-full bg-gradient-to-r from-sky-500 to-emerald-400"
                style={{ width: `${Math.max(2, Math.min(100, passPct))}%` }}
              />
            </div>

            <div className="grid grid-cols-4 gap-2 text-[11px] text-slate-400 font-mono">
              <div>
                Growth: <span className="text-sky-300">{growth.toFixed(1)}%</span>
              </div>
              <div>
                FCF: <span className="text-emerald-300">{fcf.toFixed(1)}%</span>
              </div>
              <div>
                S&M Eff:{" "}
                <span className="text-slate-200">
                  {row.median_sm_efficiency !== null ? `${row.median_sm_efficiency.toFixed(2)}x` : "—"}
                </span>
              </div>
              <div>
                G&A: <span className="text-slate-200">{formatPct(row.median_ga_pct)}</span>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function SbcGapChart({ rows }: { rows: SbcGapRow[] }) {
  if (!rows.length) return null;
  const topRows = rows.slice(0, 10);
  const minVal = Math.min(-10, ...topRows.map((r) => r.rule_of_40_fcf_ex_sbc));
  const maxVal = Math.max(65, ...topRows.map((r) => r.rule_of_40_fcf));

  const toPct = (v: number) =>
    ((v - minVal) / (maxVal - minVal || 1)) * 100;

  return (
    <div className="space-y-2.5">
      <div className="flex flex-wrap items-center gap-4 text-[11px] text-slate-300 mb-1">
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 inline-block" /> Rule of 40 (FCF)
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full bg-rose-400 inline-block" /> Rule of 40 (FCF ex-SBC)
        </span>
        <span className="text-amber-300/90">│ Garis putus: Ambang 40</span>
      </div>

      {topRows.map((r) => {
        const leftPct = Math.max(0, Math.min(100, toPct(r.rule_of_40_fcf_ex_sbc)));
        const rightPct = Math.max(0, Math.min(100, toPct(r.rule_of_40_fcf)));
        const threshPct = Math.max(0, Math.min(100, toPct(40)));
        const drag = (r.rule_of_40_fcf - r.rule_of_40_fcf_ex_sbc).toFixed(1);

        return (
          <div key={r.ticker} className="grid grid-cols-12 items-center gap-2 text-xs">
            <div className="col-span-3 flex items-center justify-between pr-1">
              <span className="font-mono font-semibold text-slate-200">{r.ticker}</span>
              <span className="font-mono text-[10px] text-rose-300 bg-rose-500/10 border border-rose-500/20 px-1.5 py-0.5 rounded">
                -{drag}pp
              </span>
            </div>
            <div className="col-span-7 relative h-5 flex items-center">
              <div className="w-full h-1 bg-slate-800 rounded-full relative">
                {/* Threshold 40 marker */}
                <div
                  className="absolute -top-1.5 bottom-0 h-4 w-px border-l border-dashed border-amber-400/70"
                  style={{ left: `${threshPct}%` }}
                />
                {/* Connecting bar */}
                <div
                  className="absolute top-0 h-1 bg-gradient-to-r from-rose-500/80 to-emerald-400/80 rounded-full"
                  style={{
                    left: `${Math.min(leftPct, rightPct)}%`,
                    width: `${Math.abs(rightPct - leftPct)}%`,
                  }}
                />
                {/* ex-SBC dot */}
                <div
                  className="absolute -top-1 w-3 h-3 rounded-full bg-rose-400 border border-[#070B14] -translate-x-1/2"
                  style={{ left: `${leftPct}%` }}
                  title={`${r.ticker} ex-SBC: ${r.rule_of_40_fcf_ex_sbc}`}
                />
                {/* FCF dot */}
                <div
                  className="absolute -top-1 w-3 h-3 rounded-full bg-emerald-400 border border-[#070B14] -translate-x-1/2"
                  style={{ left: `${rightPct}%` }}
                  title={`${r.ticker} FCF: ${r.rule_of_40_fcf}`}
                />
              </div>
            </div>
            <div className="col-span-2 text-right font-mono text-[11px] text-slate-300">
              {r.rule_of_40_fcf_ex_sbc.toFixed(0)} → {r.rule_of_40_fcf.toFixed(0)}
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function QuadrantBreakdownBars({ data }: { data: QuadrantSummary[] }) {
  const total = data.reduce((acc, d) => acc + d.count, 0) || 1;
  return (
    <div className="space-y-2.5">
      {/* Stacked bar */}
      <div className="h-3.5 w-full rounded-full overflow-hidden flex bg-slate-800">
        {data.map((q) => (
          <div
            key={q.quadrant}
            style={{
              width: `${(q.count / total) * 100}%`,
              backgroundColor: QUADRANT_COLORS[q.quadrant] ?? "#64748B",
            }}
            title={`${QUADRANT_LABELS_ID[q.quadrant] ?? q.quadrant}: ${q.count} (${q.share_pct}%)`}
          />
        ))}
      </div>

      <div className="space-y-2 pt-1">
        {data.map((q) => (
          <div
            key={q.quadrant}
            className="flex items-center justify-between text-xs py-1 border-b border-slate-800/70 last:border-0"
          >
            <div className="flex items-center gap-2">
              <span
                className="w-2.5 h-2.5 rounded-full shrink-0"
                style={{ backgroundColor: QUADRANT_COLORS[q.quadrant] ?? "#64748B" }}
              />
              <span className="text-slate-200 font-medium">
                {QUADRANT_LABELS_ID[q.quadrant] ?? q.quadrant}
              </span>
            </div>
            <div className="flex items-center gap-4 font-mono text-[11px]">
              <span className="text-slate-400">
                R40: <span className="text-slate-200">{q.median_r40_fcf ?? "—"}</span>
              </span>
              <span className="text-slate-400">
                SBC: <span className="text-rose-300">{formatPct(q.median_sbc_pct)}</span>
              </span>
              <span className="text-slate-100 font-semibold w-24 text-right whitespace-nowrap">
                {q.count} ({q.share_pct}%)
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
