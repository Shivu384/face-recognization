"use client";

import { useCallback, useEffect, useState } from "react";

type User = { id: number; email: string; role: string; created_at?: string };
type HistoryItem = {
  attendance_id: number;
  user_id: number;
  email: string;
  session_id: number;
  session_name: string;
  class_id: number | null;
  class_name: string | null;
  recognized_at: string;
};

export function UserDetailDrawer({
  user,
  onClose,
  onUpdated,
}: {
  user: User;
  onClose: () => void;
  onUpdated: () => void;
}) {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    fetch("/api/attendance/history?user_id=" + user.id, { credentials: "include" })
      .then((res) => res.ok ? res.json() : [])
      .then((data) => {
        if (!cancelled) setHistory(Array.isArray(data) ? data : []);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => { cancelled = true; };
  }, [user.id]);

  return (
    <>
      <div
        className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm"
        aria-hidden
        onClick={onClose}
      />
      <div
        className="fixed right-0 top-0 z-50 h-full w-full max-w-md overflow-y-auto border-l border-white/[0.06] bg-navy-800/95 shadow-glass backdrop-blur-2xl"
        role="dialog"
        aria-label="User detail"
      >
        <div className="p-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-white">
              User Detail
            </h2>
            <button
              type="button"
              onClick={onClose}
              className="rounded-lg p-1.5 text-slate-400 transition-colors hover:bg-white/[0.06] hover:text-white"
              aria-label="Close"
            >
              ✕
            </button>
          </div>
          <dl className="mt-4 space-y-3 rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
            <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">Email</dt>
            <dd className="text-sm font-medium text-slate-200">{user.email}</dd>
            <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">Role</dt>
            <dd className="text-sm"><span className="badge badge-info">{user.role}</span></dd>
            <dt className="text-xs font-semibold uppercase tracking-wider text-slate-500">ID</dt>
            <dd className="text-sm text-slate-300">{user.id}</dd>
          </dl>

          <h3 className="mt-6 text-xs font-semibold uppercase tracking-wider text-slate-400">
            Attendance history
          </h3>
          {loading ? (
            <p className="mt-2 text-sm text-slate-500">Loading…</p>
          ) : history.length === 0 ? (
            <p className="mt-2 text-sm text-slate-500">No attendance records.</p>
          ) : (
            <ul className="mt-2 space-y-2">
              {history.map((h) => (
                <li
                  key={h.attendance_id}
                  className="rounded-xl border border-white/[0.06] px-4 py-3 text-sm transition-colors hover:bg-white/[0.02]"
                >
                  <span className="font-medium text-slate-200">
                    {h.session_name}
                  </span>
                  {h.class_name && (
                    <span className="ml-2 text-slate-500">({h.class_name})</span>
                  )}
                  <br />
                  <span className="text-slate-500">
                    {new Date(h.recognized_at).toLocaleString()}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>
    </>
  );
}
