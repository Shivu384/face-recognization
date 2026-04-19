"use client";

import Link from "next/link";
import { useAuthStore } from "@/store/authStore";
import {
  Radio,
  BarChart3,
  Users,
  GraduationCap,
  FileText,
  ScanFace,
  MessageSquare,
  Bot,
  ArrowUpRight,
  Sparkles,
} from "lucide-react";

const quickLinks = [
  {
    href: "/live",
    label: "Live Recognition",
    description: "Start face recognition session",
    icon: Radio,
    gradient: "from-blue-500 to-cyan-500",
    glow: "shadow-blue-500/20",
    adminOnly: false,
  },
  {
    href: "/analytics",
    label: "Analytics",
    description: "View attendance insights and trends",
    icon: BarChart3,
    gradient: "from-brand-500 to-purple-500",
    glow: "shadow-brand-500/20",
    adminOnly: true,
  },
  {
    href: "/users",
    label: "Users",
    description: "Manage users and attendance history",
    icon: Users,
    gradient: "from-amber-500 to-orange-500",
    glow: "shadow-amber-500/20",
    adminOnly: true,
  },
  {
    href: "/classes",
    label: "Classes",
    description: "Create classes and enrollments",
    icon: GraduationCap,
    gradient: "from-emerald-500 to-teal-500",
    glow: "shadow-emerald-500/20",
    adminOnly: true,
  },
  {
    href: "/reports",
    label: "Reports",
    description: "Filter and export attendance data",
    icon: FileText,
    gradient: "from-rose-500 to-pink-500",
    glow: "shadow-rose-500/20",
    adminOnly: true,
  },
  {
    href: "/faces",
    label: "Face Registration",
    description: "Register your face for attendance",
    icon: ScanFace,
    gradient: "from-violet-500 to-brand-500",
    glow: "shadow-violet-500/20",
    adminOnly: false,
  },
  {
    href: "/sms",
    label: "SMS Notifications",
    description: "Manage SMS alerts and templates",
    icon: MessageSquare,
    gradient: "from-sky-500 to-blue-500",
    glow: "shadow-sky-500/20",
    adminOnly: true,
  },
  {
    href: "/chatbot",
    label: "Chatbot",
    description: "Ask about attendance and schedules",
    icon: Bot,
    gradient: "from-fuchsia-500 to-brand-500",
    glow: "shadow-fuchsia-500/20",
    adminOnly: false,
  },
];

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const isAdminOrTeacher = user?.role === "admin" || user?.role === "teacher";

  const visibleLinks = quickLinks.filter(
    (link) => !link.adminOnly || isAdminOrTeacher
  );

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-3">
          <h1 className="text-3xl font-bold tracking-tight text-white">
            Dashboard
          </h1>
          <Sparkles className="h-6 w-6 text-brand-400" />
        </div>
        <p className="mt-2 text-slate-400">
          Welcome back{user ? `, ${user.email.split("@")[0]}` : ""}. Here&apos;s your workspace.
        </p>
      </div>

      {/* User card */}
      {user && (
        <div className="mb-8 glass-card p-6" style={{ transform: "none" }}>
          <div className="flex items-center gap-4">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 text-lg font-bold text-white shadow-lg shadow-brand-500/20">
              {user.email.charAt(0).toUpperCase()}
            </div>
            <div>
              <p className="font-semibold text-white">{user.email}</p>
              <div className="mt-1 flex items-center gap-2">
                <span className="badge badge-info">{user.role}</span>
                <span className="badge badge-success">Active</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Quick Links Grid */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {visibleLinks.map((link, index) => {
          const Icon = link.icon;
          return (
            <Link
              key={link.href}
              href={link.href}
              className="group glass-card p-5 animate-slide-up"
              style={{ animationDelay: `${index * 50}ms` }}
            >
              <div className="flex items-start justify-between">
                <div className={`flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br ${link.gradient} shadow-lg ${link.glow}`}>
                  <Icon className="h-5 w-5 text-white" strokeWidth={2} />
                </div>
                <ArrowUpRight className="h-4 w-4 text-slate-600 transition-all duration-300 group-hover:text-slate-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
              </div>
              <h3 className="mt-4 font-semibold text-white">
                {link.label}
              </h3>
              <p className="mt-1 text-sm text-slate-400 leading-relaxed">
                {link.description}
              </p>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
