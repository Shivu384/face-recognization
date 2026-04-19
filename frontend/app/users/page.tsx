"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { UserDetailDrawer } from "@/components/users/UserDetailDrawer";
import { TableSkeleton } from "@/components/LoadingSkeleton";

type User = { id: number; email: string; role: string; created_at?: string };

function UserTable({
  users,
  onSelectUser,
}: {
  users: User[];
  onSelectUser: (u: User) => void;
}) {
  if (users.length === 0) {
    return (
      <div className="p-8 text-center text-sm text-slate-500">
        No users found.
      </div>
    );
  }
  return (
    <table className="min-w-full divide-y divide-white/[0.06]">
      <thead className="bg-white/[0.02]">
        <tr>
          <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
            Email
          </th>
          <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
            Role
          </th>
          <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">
            ID
          </th>
        </tr>
      </thead>
      <tbody className="divide-y divide-white/[0.04]">
        {users.map((u) => (
          <tr
            key={u.id}
            onClick={() => onSelectUser(u)}
            className="cursor-pointer transition-colors hover:bg-white/[0.03]"
          >
            <td className="px-5 py-3.5 text-sm font-medium text-slate-200">
              {u.email}
            </td>
            <td className="px-5 py-3.5 text-sm"><span className="badge badge-info">{u.role}</span></td>
            <td className="px-5 py-3.5 text-sm text-slate-500">
              {u.id}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export default function UsersPage() {
  const [users, setUsers] = useState<User[]>([]);
  const [roleFilter, setRoleFilter] = useState<string>("");
  const [search, setSearch] = useState("");
  const [selectedUser, setSelectedUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (roleFilter) params.set("role", roleFilter);
    if (search) params.set("search", search);
    const res = await fetch("/api/users?" + params.toString(), { credentials: "include" });
    if (res.ok) {
      const data = await res.json();
      setUsers(data);
    }
    setLoading(false);
  }, [roleFilter, search]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  return (
    <div>
      <h1 className="text-3xl font-bold tracking-tight text-white">
        Users
      </h1>
      <p className="mt-2 text-slate-400">
        Manage users. Click a row to view details and attendance history.
      </p>

      <div className="mt-4 flex flex-wrap gap-3">
        <input
          type="text"
          placeholder="Search by email..."
          aria-label="Search users by email"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="glass-input px-4 py-2.5 text-sm"
        />
        <select
          value={roleFilter}
          onChange={(e) => setRoleFilter(e.target.value)}
          aria-label="Filter users by role"
          className="glass-input appearance-none px-4 py-2.5 text-sm"
        >
          <option value="">All roles</option>
          <option value="admin">Admin</option>
          <option value="teacher">Teacher</option>
          <option value="student">Student</option>
        </select>
      </div>

      <div className="mt-4 overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
        {loading ? (
          <TableSkeleton rows={8} cols={4} />
        ) : (
          <UserTable users={users} onSelectUser={setSelectedUser} />
        )}
      </div>

      {selectedUser && (
        <UserDetailDrawer
          user={selectedUser}
          onClose={() => setSelectedUser(null)}
          onUpdated={fetchUsers}
        />
      )}

      <p className="mt-6 text-sm text-slate-500">
        <Link href="/dashboard" className="text-brand-400 hover:text-brand-300 transition-colors">Back to dashboard</Link>
      </p>
    </div>
  );
}
