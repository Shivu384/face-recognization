"use client";

import { useCallback, useEffect, useState } from "react";

type ClassItem = {
  id: number;
  name: string;
  description: string | null;
};
type User = { id: number; email: string; role: string };
type EnrollmentRow = { enrollment: { id: number; class_id: number; user_id: number }; user: User };

export function EnrollmentModal({
  classItem,
  onClose,
  onEnrolled,
}: {
  classItem: ClassItem;
  onClose: () => void;
  onEnrolled: () => void;
}) {
  const [enrolled, setEnrolled] = useState<EnrollmentRow[]>([]);
  const [allUsers, setAllUsers] = useState<User[]>([]);
  const [selectedIds, setSelectedIds] = useState<Set<number>>(new Set());
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);

  const load = useCallback(async () => {
    const [enrollRes, usersRes] = await Promise.all([
      fetch("/api/classes/" + classItem.id + "/enrollments", { credentials: "include" }),
      fetch("/api/users?role=student", { credentials: "include" }),
    ]);
    if (enrollRes.ok) {
      const data = await enrollRes.json();
      setEnrolled(Array.isArray(data) ? data : []);
    }
    if (usersRes.ok) {
      const data = await usersRes.json();
      setAllUsers(Array.isArray(data) ? data : []);
    }
    setLoading(false);
  }, [classItem.id]);

  useEffect(() => {
    load();
  }, [load]);

  const enrolledIds = new Set(enrolled.map((e) => e.user.id));
  const available = allUsers.filter((u) => !enrolledIds.has(u.id));

  const toggle = (id: number) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const addEnrolled = async () => {
    if (selectedIds.size === 0) return;
    setSubmitting(true);
    const res = await fetch("/api/classes/" + classItem.id + "/enrollments", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_ids: Array.from(selectedIds) }),
    });
    if (res.ok) {
      setSelectedIds(new Set());
      await load();
      onEnrolled();
    }
    setSubmitting(false);
  };

  const remove = async (userId: number) => {
    const res = await fetch(
      "/api/classes/" + classItem.id + "/enrollments/" + userId,
      { method: "DELETE", credentials: "include" }
    );
    if (res.ok) {
      await load();
      onEnrolled();
    }
  };

  return (
    <>
      <div className="fixed inset-0 z-40 bg-black/60 backdrop-blur-sm" aria-hidden onClick={onClose} />
      <div
        className="fixed left-1/2 top-1/2 z-50 w-full max-w-lg -translate-x-1/2 -translate-y-1/2 rounded-2xl border border-white/[0.08] bg-navy-800/95 p-6 shadow-glass backdrop-blur-2xl"
        role="dialog"
        aria-label="Enroll students"
      >
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold text-white">
            Enroll students — {classItem.name}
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

        {loading ? (
          <p className="mt-4 text-sm text-slate-500">Loading…</p>
        ) : (
          <>
            <h3 className="mt-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
              Enrolled ({enrolled.length})
            </h3>
            <ul className="mt-2 max-h-32 space-y-1 overflow-y-auto">
              {enrolled.map(({ user }) => (
                <li
                  key={user.id}
                  className="flex items-center justify-between rounded-xl border border-white/[0.06] px-3 py-2 text-sm"
                >
                  <span className="text-slate-200">{user.email}</span>
                  <button
                    type="button"
                    onClick={() => remove(user.id)}
                    className="text-xs font-medium text-red-400 transition-colors hover:text-red-300"
                  >
                    Remove
                  </button>
                </li>
              ))}
              {enrolled.length === 0 && (
                <li className="text-sm text-slate-500">No students enrolled yet.</li>
              )}
            </ul>

            <h3 className="mt-4 text-xs font-semibold uppercase tracking-wider text-slate-400">
              Add students
            </h3>
            <ul className="mt-2 max-h-40 space-y-1 overflow-y-auto">
              {available.map((u) => (
                <li key={u.id} className="flex items-center gap-2 rounded-lg px-2 py-1.5 transition-colors hover:bg-white/[0.03]">
                  <input
                    type="checkbox"
                    checked={selectedIds.has(u.id)}
                    onChange={() => toggle(u.id)}
                    id={"user-" + u.id}
                    className="h-4 w-4 rounded border-white/20 bg-white/5 text-brand-500 focus:ring-brand-500/50"
                  />
                  <label htmlFor={"user-" + u.id} className="text-sm text-slate-300 cursor-pointer">
                    {u.email}
                  </label>
                </li>
              ))}
              {available.length === 0 && (
                <li className="text-sm text-slate-500">All students are already enrolled.</li>
              )}
            </ul>
            {selectedIds.size > 0 && (
              <button
                type="button"
                onClick={addEnrolled}
                disabled={submitting}
                className="btn-primary mt-4 px-5 py-2.5 text-sm"
              >
                {submitting ? "Adding…" : "Enroll " + selectedIds.size + " student(s)"}
              </button>
            )}
          </>
        )}
      </div>
    </>
  );
}
