"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useToast } from "@/components/ToastProvider";

type ReportRecord = {
  attendance_id: number;
  user_id: number;
  user_email: string;
  user_role: string;
  session_id: number;
  session_name: string;
  class_id: number | null;
  class_name: string | null;
  recognized_at: string;
  session_started_at: string | null;
  session_ended_at: string | null;
};

type ReportResponse = {
  count: number;
  records: ReportRecord[];
};

type ClassItem = {
  id: number;
  name: string;
};

type SessionItem = {
  id: number;
  name: string;
};

export default function ReportsPage() {
  const { showToast } = useToast();
  const [report, setReport] = useState<ReportResponse | null>(null);
  const [classes, setClasses] = useState<ClassItem[]>([]);
  const [sessions, setSessions] = useState<SessionItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);

  // Filters
  const [classId, setClassId] = useState("");
  const [sessionId, setSessionId] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");

  useEffect(() => {
    // Load classes and sessions
    Promise.all([
      fetch("/api/classes", { credentials: "include" }),
      fetch("/api/sessions", { credentials: "include" }),
    ]).then(([classRes, sessionRes]) => {
      if (classRes.ok) classRes.json().then(setClasses);
      if (sessionRes.ok) sessionRes.json().then(setSessions);
    });
  }, []);

  const fetchReport = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (classId) params.set("class_id", classId);
    if (sessionId) params.set("session_id", sessionId);
    if (startDate) params.set("start_date", startDate);
    if (endDate) params.set("end_date", endDate);

    try {
      const res = await fetch("/api/reports/attendance?" + params.toString(), {
        credentials: "include",
      });
      if (res.ok) {
        const data = await res.json();
        setReport(data);
        showToast(`Loaded ${data.count} records`, "success");
      } else {
        showToast("Failed to load report", "error");
      }
    } catch {
      showToast("Failed to load report", "error");
    } finally {
      setLoading(false);
    }
  }, [classId, sessionId, startDate, endDate, showToast]);

  const exportCSV = async () => {
    setExporting(true);
    const params = new URLSearchParams();
    if (classId) params.set("class_id", classId);
    if (sessionId) params.set("session_id", sessionId);
    if (startDate) params.set("start_date", startDate);
    if (endDate) params.set("end_date", endDate);

    try {
      const res = await fetch(
        "/api/reports/attendance/export?" + params.toString(),
        { credentials: "include" }
      );
      if (res.ok) {
        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "attendance_report.csv";
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
        showToast("CSV exported successfully", "success");
      } else {
        showToast("Failed to export CSV", "error");
      }
    } catch {
      showToast("Failed to export CSV", "error");
    } finally {
      setExporting(false);
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold tracking-tight text-white">
        Reports
      </h1>
      <p className="mt-2 text-slate-400">
        Filter and export attendance reports
      </p>

      {/* Filters */}
      <div className="mt-6 glass-card p-5" style={{ transform: "none" }}>
        <h2 className="mb-3 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Filters
        </h2>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div>
            <label
              htmlFor="class"
              className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400"
            >
              Class
            </label>
            <select
              id="class"
              value={classId}
              onChange={(e) => setClassId(e.target.value)}
              className="glass-input w-full appearance-none px-4 py-2.5 text-sm"
            >
              <option value="" className="bg-navy-800">All classes</option>
              {classes.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="session"
              className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400"
            >
              Session
            </label>
            <select
              id="session"
              value={sessionId}
              onChange={(e) => setSessionId(e.target.value)}
              className="glass-input w-full appearance-none px-4 py-2.5 text-sm"
            >
              <option value="" className="bg-navy-800">All sessions</option>
              {sessions.map((s) => (
                <option key={s.id} value={s.id}>
                  {s.name}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label
              htmlFor="startDate"
              className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400"
            >
              Start Date
            </label>
            <input
              type="date"
              id="startDate"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="glass-input w-full px-4 py-2.5 text-sm"
            />
          </div>

          <div>
            <label
              htmlFor="endDate"
              className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400"
            >
              End Date
            </label>
            <input
              type="date"
              id="endDate"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="glass-input w-full px-4 py-2.5 text-sm"
            />
          </div>
        </div>

        <div className="mt-4 flex gap-2">
          <button
            type="button"
            onClick={fetchReport}
            disabled={loading}
            className="btn-primary px-5 py-2.5 text-sm"
          >
            {loading ? "Loading…" : "Generate Report"}
          </button>
          <button
            type="button"
            onClick={exportCSV}
            disabled={exporting}
            className="btn-ghost px-5 py-2.5 text-sm"
          >
            {exporting ? "Exporting…" : "Export CSV"}
          </button>
        </div>
      </div>

      {/* Report Table */}
      {report && (
        <div className="mt-6 overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
          <div className="border-b border-white/[0.06] p-4">
            <h2 className="text-sm font-medium text-slate-300">
              Results: <span className="text-brand-400">{report.count}</span> records
            </h2>
          </div>
          {report.count === 0 ? (
            <div className="p-8 text-center text-sm text-slate-500">
              No records found
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-white/[0.06]">
                <thead className="bg-white/[0.02]">
                  <tr>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                      User
                    </th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Session
                    </th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Class
                    </th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
                      Recognized At
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-white/[0.04]">
                  {report.records.map((record) => (
                    <tr
                      key={record.attendance_id}
                      className="transition-colors hover:bg-white/[0.03]"
                    >
                      <td className="px-5 py-3.5 text-sm font-medium text-slate-200">
                        {record.user_email}
                      </td>
                      <td className="px-5 py-3.5 text-sm text-slate-400">
                        {record.session_name}
                      </td>
                      <td className="px-5 py-3.5 text-sm text-slate-400">
                        {record.class_name || "—"}
                      </td>
                      <td className="px-5 py-3.5 text-sm text-slate-500">
                        {new Date(record.recognized_at).toLocaleString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      <p className="mt-6 text-sm text-slate-500">
        <Link href="/dashboard" className="text-brand-400 hover:text-brand-300 transition-colors">
          Back to dashboard
        </Link>
      </p>
    </div>
  );
}
