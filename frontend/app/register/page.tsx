"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { register } from "@/lib/authClient";
import { Scan, Mail, Lock, Shield, AlertCircle, ArrowRight, Loader2 } from "lucide-react";

export default function RegisterPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("student");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await register(email, password, role);
      router.push("/login");
      router.refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fixed inset-0 flex items-center justify-center overflow-hidden bg-navy-900">
      {/* Background mesh gradient */}
      <div className="pointer-events-none absolute inset-0 opacity-30 bg-gradient-mesh" />
      <div className="pointer-events-none absolute inset-0 bg-navy-900/60" />

      {/* Floating orbs */}
      <div className="pointer-events-none absolute -top-40 -left-40 h-96 w-96 rounded-full bg-emerald-500/10 blur-3xl animate-pulse-slow" />
      <div className="pointer-events-none absolute -bottom-40 -right-40 h-96 w-96 rounded-full bg-brand-500/10 blur-3xl animate-pulse-slow" style={{ animationDelay: "1.5s" }} />

      {/* Register Card */}
      <div className="relative z-10 w-full max-w-md animate-fade-in px-4">
        <div className="rounded-3xl border border-white/[0.08] bg-white/[0.04] p-8 shadow-glass backdrop-blur-2xl sm:p-10">
          {/* Brand Logo */}
          <div className="mb-8 flex flex-col items-center">
            <div className="mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-gradient-to-br from-emerald-500 to-brand-600 shadow-xl shadow-emerald-500/25">
              <Scan className="h-7 w-7 text-white" strokeWidth={2.5} />
            </div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              Create <span className="bg-gradient-to-r from-brand-400 to-emerald-400 bg-clip-text text-transparent">Account</span>
            </h1>
            <p className="mt-1.5 text-sm text-slate-400">
              Join the attendance system
            </p>
          </div>

          {/* Error Alert */}
          {error && (
            <div className="mb-6 flex items-center gap-3 rounded-xl border border-red-500/20 bg-red-500/10 px-4 py-3 animate-slide-up">
              <AlertCircle className="h-4 w-4 shrink-0 text-red-400" />
              <p className="text-sm font-medium text-red-300">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-5">
            {/* Email */}
            <div>
              <label htmlFor="email" className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Email address
              </label>
              <div className="relative">
                <Mail className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <input
                  id="email"
                  type="email"
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                  placeholder="you@example.com"
                  className="glass-input w-full py-3 pl-11 pr-4 text-sm"
                />
              </div>
            </div>

            {/* Password */}
            <div>
              <label htmlFor="password" className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Password
              </label>
              <div className="relative">
                <Lock className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <input
                  id="password"
                  type="password"
                  autoComplete="new-password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                  placeholder="Create a strong password"
                  className="glass-input w-full py-3 pl-11 pr-4 text-sm"
                />
              </div>
            </div>

            {/* Role */}
            <div>
              <label htmlFor="role" className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">
                Role
              </label>
              <div className="relative">
                <Shield className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <select
                  id="role"
                  value={role}
                  onChange={(e) => setRole(e.target.value)}
                  className="glass-input w-full appearance-none py-3 pl-11 pr-4 text-sm"
                >
                  <option value="student" className="bg-navy-800 text-slate-200">Student</option>
                  <option value="teacher" className="bg-navy-800 text-slate-200">Teacher</option>
                  <option value="admin" className="bg-navy-800 text-slate-200">Admin</option>
                </select>
              </div>
            </div>

            {/* Submit */}
            <button
              type="submit"
              disabled={loading}
              className="btn-primary flex w-full items-center justify-center gap-2 py-3 text-sm"
            >
              {loading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Creating account...
                </>
              ) : (
                <>
                  Create account
                  <ArrowRight className="h-4 w-4" />
                </>
              )}
            </button>
          </form>

          {/* Login link */}
          <p className="mt-6 text-center text-sm text-slate-500">
            Already have an account?{" "}
            <Link
              href="/login"
              className="font-semibold text-brand-400 transition-colors hover:text-brand-300"
            >
              Sign in
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}
