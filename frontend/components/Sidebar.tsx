"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  ScanFace,
  Radio,
  BarChart3,
  FileText,
  Users,
  GraduationCap,
  MessageSquare,
  Bot,
  Scan,
} from "lucide-react";

const navItems = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/faces", label: "Register Face", icon: ScanFace },
  { href: "/live", label: "Live Recognition", icon: Radio },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/reports", label: "Reports", icon: FileText },
  { href: "/users", label: "Users", icon: Users },
  { href: "/classes", label: "Classes", icon: GraduationCap },
  { href: "/sms", label: "SMS Notifications", icon: MessageSquare },
  { href: "/chatbot", label: "Chatbot", icon: Bot },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside
      className="group/sidebar sticky top-0 z-30 flex h-screen w-[72px] shrink-0 flex-col border-r border-white/[0.06] bg-navy-900/80 backdrop-blur-xl transition-all duration-300 hover:w-[240px]"
      aria-label="Sidebar"
    >
      {/* Brand Logo */}
      <Link
        href="/dashboard"
        className="flex h-16 items-center gap-3 border-b border-white/[0.06] px-4 overflow-hidden"
      >
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 shadow-lg shadow-brand-500/20">
          <Scan className="h-5 w-5 text-white" strokeWidth={2.5} />
        </div>
        <div className="min-w-0 opacity-0 transition-opacity duration-300 group-hover/sidebar:opacity-100">
          <p className="truncate text-sm font-bold tracking-tight text-white">
            FaceID
          </p>
          <p className="truncate text-[10px] font-medium uppercase tracking-widest text-brand-400">
            Attend
          </p>
        </div>
      </Link>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto overflow-x-hidden px-3 py-4" aria-label="Main navigation">
        <ul className="space-y-1">
          {navItems.map((item) => {
            const isActive =
              pathname === item.href ||
              (item.href !== "/dashboard" && pathname.startsWith(item.href));
            const Icon = item.icon;

            return (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`group/item relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
                    isActive
                      ? "bg-brand-500/15 text-brand-300 shadow-glow-sm"
                      : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-200"
                  }`}
                >
                  {/* Active indicator bar */}
                  {isActive && (
                    <span className="absolute -left-3 top-1/2 h-5 w-1 -translate-y-1/2 rounded-r-full bg-brand-500 shadow-[0_0_8px_rgba(99,102,241,0.4)]" />
                  )}

                  <Icon
                    className={`h-5 w-5 shrink-0 transition-colors duration-200 ${
                      isActive
                        ? "text-brand-400"
                        : "text-slate-500 group-hover/item:text-slate-300"
                    }`}
                    strokeWidth={isActive ? 2.2 : 1.8}
                  />

                  <span className="truncate opacity-0 transition-opacity duration-300 group-hover/sidebar:opacity-100">
                    {item.label}
                  </span>
                </Link>
              </li>
            );
          })}
        </ul>
      </nav>

      {/* Bottom accent line */}
      <div className="border-t border-white/[0.06] px-4 py-3">
        <div className="h-1.5 w-full overflow-hidden rounded-full bg-white/[0.04]">
          <div className="h-full w-2/3 rounded-full bg-gradient-to-r from-brand-500 to-emerald-500 opacity-60" />
        </div>
      </div>
    </aside>
  );
}
