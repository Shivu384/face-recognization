"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";

type KPIs = {
  total_students: number;
  total_classes: number;
  total_sessions: number;
  total_attendance: number;
  attendance_rate: number;
};

type TrendItem = { date: string; count: number };
type ClassItem = { class_id: number; class_name: string; count: number };
type DayItem = { day: number; day_name: string; count: number };
type HeatmapItem = { date: string; count: number };

function KPICard({ label, value, suffix = "" }: { label: string; value: number | string; suffix?: string }) {
  return (
    <div className="glass-card p-5" style={{ transform: "none" }}>
      <p className="text-sm text-slate-400">{label}</p>
      <p className="mt-2 text-3xl font-bold text-white">
        {value}{suffix}
      </p>
    </div>
  );
}

function LineChart({ data }: { data: TrendItem[] }) {
  if (data.length === 0) {
    return <p className="text-sm text-slate-500">No data available</p>;
  }

  const max = Math.max(...data.map((d) => d.count), 1);
  const width = 600;
  const height = 200;
  const padding = 40;
  const chartWidth = width - padding * 2;
  const chartHeight = height - padding * 2;

  const points = data.map((d, i) => {
    const x = padding + (i / (data.length - 1 || 1)) * chartWidth;
    const y = padding + chartHeight - (d.count / max) * chartHeight;
    return `${x},${y}`;
  }).join(" ");

  return (
    <div className="overflow-x-auto">
      <svg width={width} height={height} className="mx-auto">
        {/* Grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((ratio) => (
          <line
            key={ratio}
            x1={padding}
            y1={padding + chartHeight * ratio}
            x2={width - padding}
            y2={padding + chartHeight * ratio}
            stroke="currentColor"
            strokeWidth="1"
            className="text-white/10"
            opacity="0.5"
          />
        ))}
        {/* Polyline */}
        <polyline
          points={points}
          fill="none"
          stroke="currentColor"
          strokeWidth="2"
          className="text-brand-400"
        />
        {/* Data points */}
        {data.map((d, i) => {
          const x = padding + (i / (data.length - 1 || 1)) * chartWidth;
          const y = padding + chartHeight - (d.count / max) * chartHeight;
          return (
            <circle
              key={i}
              cx={x}
              cy={y}
              r="3"
              fill="currentColor"
              className="text-brand-400"
            />
          );
        })}
        {/* Axes */}
        <line
          x1={padding}
          y1={height - padding}
          x2={width - padding}
          y2={height - padding}
          stroke="currentColor"
          strokeWidth="2"
          className="text-slate-600"
        />
        <line
          x1={padding}
          y1={padding}
          x2={padding}
          y2={height - padding}
          stroke="currentColor"
          strokeWidth="2"
          className="text-slate-600"
        />
      </svg>
    </div>
  );
}

function BarChart({ data }: { data: ClassItem[] }) {
  if (data.length === 0) {
    return <p className="text-sm text-slate-500">No data available</p>;
  }

  const max = Math.max(...data.map((d) => d.count), 1);

  return (
    <div className="space-y-3">
      {data.map((item) => (
        <div key={item.class_id}>
          <div className="mb-1 flex items-center justify-between text-sm">
            <span className="truncate font-medium text-slate-200">
              {item.class_name}
            </span>
            <span className="ml-2 text-slate-400">{item.count}</span>
          </div>
          <div className="h-2 w-full overflow-hidden rounded-full bg-white/[0.06]">
            <div
              className="h-2 rounded-full bg-gradient-to-r from-brand-500 to-brand-400"
              style={{ width: `${(item.count / max) * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}

function DonutChart({ data }: { data: DayItem[] }) {
  if (data.length === 0) {
    return <p className="text-sm text-slate-500">No data available</p>;
  }

  const total = data.reduce((sum, d) => sum + d.count, 0);
  const colors = [
    "text-red-500",
    "text-orange-500",
    "text-yellow-500",
    "text-green-500",
    "text-blue-500",
    "text-indigo-500",
    "text-purple-500",
  ];

  let cumulativePercent = 0;

  return (
    <div className="flex items-center gap-6">
      <svg width="160" height="160" viewBox="0 0 160 160">
        {data.map((item, i) => {
          const percent = item.count / total;
          const angle = percent * 360;
          const startAngle = cumulativePercent * 360 - 90;
          const endAngle = startAngle + angle;

          const startRad = (startAngle * Math.PI) / 180;
          const endRad = (endAngle * Math.PI) / 180;

          const outerRadius = 75;
          const innerRadius = 50;

          const x1 = 80 + outerRadius * Math.cos(startRad);
          const y1 = 80 + outerRadius * Math.sin(startRad);
          const x2 = 80 + outerRadius * Math.cos(endRad);
          const y2 = 80 + outerRadius * Math.sin(endRad);

          const x3 = 80 + innerRadius * Math.cos(endRad);
          const y3 = 80 + innerRadius * Math.sin(endRad);
          const x4 = 80 + innerRadius * Math.cos(startRad);
          const y4 = 80 + innerRadius * Math.sin(startRad);

          const largeArc = angle > 180 ? 1 : 0;

          const pathData = [
            `M ${x1} ${y1}`,
            `A ${outerRadius} ${outerRadius} 0 ${largeArc} 1 ${x2} ${y2}`,
            `L ${x3} ${y3}`,
            `A ${innerRadius} ${innerRadius} 0 ${largeArc} 0 ${x4} ${y4}`,
            "Z",
          ].join(" ");

          cumulativePercent += percent;

          return (
            <path
              key={i}
              d={pathData}
              fill="currentColor"
              className={colors[i % colors.length]}
            />
          );
        })}
      </svg>
      <ul className="space-y-1 text-sm">
        {data.map((item, i) => (
          <li key={i} className="flex items-center gap-2">
            <span className={`inline-block h-3 w-3 rounded-full ${colors[i % colors.length].replace("text-", "bg-")}`} />
            <span className="text-slate-200">{item.day_name}</span>
            <span className="text-slate-500">({item.count})</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function CalendarHeatmap({ data }: { data: HeatmapItem[] }) {
  if (data.length === 0) {
    return <p className="text-sm text-slate-500">No data available</p>;
  }

  const max = Math.max(...data.map((d) => d.count), 1);

  return (
    <div className="grid grid-cols-10 gap-1">
      {data.slice(-90).map((item, i) => {
        const intensity = item.count / max;
        const opacity = 0.2 + intensity * 0.8;
        return (
          <div
            key={i}
            className="h-4 w-4 rounded-sm bg-brand-500"
            style={{ opacity }}
            title={`${item.date}: ${item.count}`}
          />
        );
      })}
    </div>
  );
}

export default function AnalyticsPage() {
  const [kpis, setKpis] = useState<KPIs | null>(null);
  const [trend, setTrend] = useState<TrendItem[]>([]);
  const [byClass, setByClass] = useState<ClassItem[]>([]);
  const [byDay, setByDay] = useState<DayItem[]>([]);
  const [heatmap, setHeatmap] = useState<HeatmapItem[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    try {
      const [kpisRes, trendRes, classRes, dayRes, heatmapRes] = await Promise.all([
        fetch("/api/analytics/kpis", { credentials: "include" }),
        fetch("/api/analytics/trend?days=30", { credentials: "include" }),
        fetch("/api/analytics/by-class", { credentials: "include" }),
        fetch("/api/analytics/by-day-of-week", { credentials: "include" }),
        fetch("/api/analytics/heatmap?days=90", { credentials: "include" }),
      ]);

      if (kpisRes.ok) setKpis(await kpisRes.json());
      if (trendRes.ok) setTrend(await trendRes.json());
      if (classRes.ok) setByClass(await classRes.json());
      if (dayRes.ok) setByDay(await dayRes.json());
      if (heatmapRes.ok) setHeatmap(await heatmapRes.json());
    } catch (err) {
      console.error("Failed to fetch analytics:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 30000); // Auto-refresh every 30s
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="animate-fade-in">
        <h1 className="text-3xl font-bold tracking-tight text-white">
          Analytics Dashboard
        </h1>
        <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {[1, 2, 3, 4, 5].map((i) => (
            <div key={i} className="glass-card p-5" style={{ transform: "none" }}>
              <LoadingSkeleton className="h-4 w-24" />
              <LoadingSkeleton className="mt-3 h-8 w-16" />
            </div>
          ))}
        </div>
        <div className="mt-6 grid gap-4 lg:grid-cols-2">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="glass-card p-5" style={{ transform: "none" }}>
              <LoadingSkeleton className="mb-4 h-5 w-48" />
              <LoadingSkeleton className="h-48 w-full" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="animate-fade-in">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-white">
            Analytics Dashboard
          </h1>
          <p className="mt-2 text-slate-400">
            Attendance insights and trends
          </p>
        </div>
        <button
          onClick={fetchData}
          className="btn-ghost px-4 py-2 text-sm"
        >
          Refresh
        </button>
      </div>

      {/* KPIs */}
      {kpis && (
        <div className="mb-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          <KPICard label="Total Students" value={kpis.total_students} />
          <KPICard label="Total Classes" value={kpis.total_classes} />
          <KPICard label="Total Sessions" value={kpis.total_sessions} />
          <KPICard label="Total Attendance" value={kpis.total_attendance} />
          <KPICard label="Attendance Rate" value={kpis.attendance_rate} suffix="%" />
        </div>
      )}

      {/* Charts Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Trend Chart */}
        <div className="glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-4 text-lg font-semibold text-white">
            30-Day Attendance Trend
          </h2>
          <LineChart data={trend} />
        </div>

        {/* By Class */}
        <div className="glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-4 text-lg font-semibold text-white">
            Attendance by Class
          </h2>
          <BarChart data={byClass} />
        </div>

        {/* By Day of Week */}
        <div className="glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-4 text-lg font-semibold text-white">
            Attendance by Day of Week
          </h2>
          <DonutChart data={byDay} />
        </div>

        {/* Heatmap */}
        <div className="glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-4 text-lg font-semibold text-white">
            90-Day Activity Heatmap
          </h2>
          <CalendarHeatmap data={heatmap} />
        </div>
      </div>

      <p className="mt-6 text-sm text-slate-500">
        <Link href="/dashboard" className="text-brand-400 hover:text-brand-300 transition-colors">
          Back to dashboard
        </Link>
      </p>
    </div>
  );
}
