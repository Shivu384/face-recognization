"use client";

import { useRouter } from "next/navigation";
import { useAuthStore } from "@/store/authStore";
import { logout } from "@/lib/authClient";
import { LogOut, ChevronRight } from "lucide-react";

export function Topbar() {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);

  async function handleLogout() {
    await logout();
    useAuthStore.getState().setUser(null);
    router.push("/login");
    router.refresh();
  }

  return (
    <header
      className="sticky top-0 z-20 flex h-16 shrink-0 items-center border-b border-white/[0.06] bg-navy-900/60 px-8 backdrop-blur-xl"
      aria-label="Top bar"
    >
      <div className="flex w-full items-center justify-between">
        {/* Breadcrumb area */}
        <div className="flex items-center gap-2 text-sm">
          <span className="text-slate-500">Home</span>
          <ChevronRight className="h-3.5 w-3.5 text-slate-600" />
          <span className="font-medium text-slate-300">Dashboard</span>
        </div>

        {/* User section */}
        {user ? (
          <div className="flex items-center gap-4">
            {/* Role badge */}
            <span className="badge badge-info">
              {user.role}
            </span>

            {/* User info */}
            <div className="flex items-center gap-3">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-gradient-to-br from-brand-500 to-brand-700 text-xs font-semibold text-white shadow-lg shadow-brand-500/20">
                {user.email.charAt(0).toUpperCase()}
              </div>
              <span className="hidden text-sm font-medium text-slate-300 sm:block">
                {user.email}
              </span>
            </div>

            {/* Logout */}
            <button
              type="button"
              onClick={handleLogout}
              className="flex items-center gap-2 rounded-lg border border-white/[0.06] px-3 py-1.5 text-xs font-medium text-slate-400 transition-all duration-200 hover:border-red-500/30 hover:bg-red-500/10 hover:text-red-400"
            >
              <LogOut className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        ) : null}
      </div>
    </header>
  );
}
