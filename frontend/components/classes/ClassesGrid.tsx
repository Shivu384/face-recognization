"use client";

import { useState } from "react";

type ClassItem = {
  id: number;
  name: string;
  description: string | null;
  created_at: string | null;
  created_by_id: number | null;
};

export function ClassesGrid({
  classes,
  onEnrollClick,
  onUpdated,
}: {
  classes: ClassItem[];
  onEnrollClick: (c: ClassItem) => void;
  onUpdated: () => void;
}) {
  const [creating, setCreating] = useState(false);
  const [name, setName] = useState("");
  const [desc, setDesc] = useState("");

  const createClass = async () => {
    const res = await fetch("/api/classes", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: name || "New class", description: desc || null }),
    });
    if (res.ok) {
      setName("");
      setDesc("");
      setCreating(false);
      onUpdated();
    }
  };

  return (
    <div className="mt-6">
      <div className="mb-4 flex justify-end">
        {creating ? (
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="Class name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="glass-input px-4 py-2.5 text-sm"
            />
            <input
              type="text"
              placeholder="Description (optional)"
              value={desc}
              onChange={(e) => setDesc(e.target.value)}
              className="glass-input px-4 py-2.5 text-sm"
            />
            <button
              type="button"
              onClick={createClass}
              className="btn-primary px-4 py-2.5 text-sm"
            >
              Save
            </button>
            <button
              type="button"
              onClick={() => setCreating(false)}
              className="btn-ghost px-4 py-2.5 text-sm"
            >
              Cancel
            </button>
          </div>
        ) : (
          <button
            type="button"
            onClick={() => setCreating(true)}
            className="btn-primary px-4 py-2.5 text-sm"
          >
            Create class
          </button>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {classes.map((c) => (
          <div
            key={c.id}
            className="glass-card p-5" style={{ transform: "none" }}
          >
            <h3 className="font-semibold text-white">
              {c.name}
            </h3>
            {c.description && (
              <p className="mt-1 text-sm text-slate-400">
                {c.description}
              </p>
            )}
            <p className="mt-2 text-xs text-slate-500">
              ID: {c.id}
            </p>
            <button
              type="button"
              onClick={() => onEnrollClick(c)}
              className="btn-ghost mt-3 px-3 py-1.5 text-sm"
            >
              Enroll students
            </button>
          </div>
        ))}
      </div>
      {classes.length === 0 && !creating && (
        <p className="text-center text-sm text-slate-500">
          No classes yet. Create one above.
        </p>
      )}
    </div>
  );
}
