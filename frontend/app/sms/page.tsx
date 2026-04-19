"use client";

import { useEffect, useState } from "react";
import { LoadingSkeleton } from "@/components/LoadingSkeleton";
import { Send, Plus, Save, Trash2, MessageSquare, Phone, Bell, CheckCircle2, XCircle, Clock } from "lucide-react";

type SMSNotification = {
  id: number;
  user_id: number;
  phone_number: string;
  message: string;
  status: string;
  category: string;
  provider_message_id: string | null;
  error_message: string | null;
  sent_at: string | null;
  created_at: string;
};

type SMSTemplate = {
  id: number;
  name: string;
  body: string;
  category: string;
  created_at: string;
  updated_at: string | null;
};

type SMSPreference = {
  id: number;
  user_id: number;
  phone_number: string | null;
  attendance_alerts: boolean;
  session_reminders: boolean;
  absentee_alerts: boolean;
  enabled: boolean;
  updated_at: string | null;
};

type SMSStats = {
  total_sent: number;
  total_delivered: number;
  total_failed: number;
  total_pending: number;
};

type Tab = "notifications" | "templates" | "preferences" | "send";

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    delivered: "badge-success",
    pending: "badge-warning",
    failed: "badge-error",
  };
  return (
    <span className={`badge ${styles[status] || "badge-info"}`}>
      {status}
    </span>
  );
}

export default function SMSPage() {
  const [tab, setTab] = useState<Tab>("notifications");
  const [notifications, setNotifications] = useState<SMSNotification[]>([]);
  const [templates, setTemplates] = useState<SMSTemplate[]>([]);
  const [preference, setPreference] = useState<SMSPreference | null>(null);
  const [stats, setStats] = useState<SMSStats | null>(null);
  const [loading, setLoading] = useState(true);

  // Send form state
  const [sendUserId, setSendUserId] = useState("");
  const [sendPhone, setSendPhone] = useState("");
  const [sendMessage, setSendMessage] = useState("");
  const [sendCategory, setSendCategory] = useState("general");
  const [sending, setSending] = useState(false);
  const [sendResult, setSendResult] = useState<string | null>(null);

  // Template form state
  const [tplName, setTplName] = useState("");
  const [tplBody, setTplBody] = useState("");
  const [tplCategory, setTplCategory] = useState("general");
  const [tplSaving, setTplSaving] = useState(false);

  // Preference form state
  const [prefPhone, setPrefPhone] = useState("");
  const [prefAttendance, setPrefAttendance] = useState(true);
  const [prefReminders, setPrefReminders] = useState(true);
  const [prefAbsentee, setPrefAbsentee] = useState(false);
  const [prefEnabled, setPrefEnabled] = useState(true);
  const [prefSaving, setPrefSaving] = useState(false);

  const fetchAll = async () => {
    setLoading(true);
    try {
      const [nRes, tRes, pRes, sRes] = await Promise.all([
        fetch("/api/sms/notifications", { credentials: "include" }),
        fetch("/api/sms/templates", { credentials: "include" }),
        fetch("/api/sms/preferences", { credentials: "include" }),
        fetch("/api/sms/stats", { credentials: "include" }),
      ]);
      if (nRes.ok) setNotifications(await nRes.json());
      if (tRes.ok) setTemplates(await tRes.json());
      if (pRes.ok) {
        const p = await pRes.json();
        if (p) {
          setPreference(p);
          setPrefPhone(p.phone_number || "");
          setPrefAttendance(p.attendance_alerts);
          setPrefReminders(p.session_reminders);
          setPrefAbsentee(p.absentee_alerts);
          setPrefEnabled(p.enabled);
        }
      }
      if (sRes.ok) setStats(await sRes.json());
    } catch (err) {
      console.error("Failed to fetch SMS data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAll();
  }, []);

  const handleSend = async () => {
    setSending(true);
    setSendResult(null);
    try {
      const res = await fetch("/api/sms/send", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          user_id: parseInt(sendUserId),
          phone_number: sendPhone,
          message: sendMessage,
          category: sendCategory,
        }),
      });
      if (res.ok) {
        setSendResult("SMS sent successfully!");
        setSendUserId("");
        setSendPhone("");
        setSendMessage("");
        fetchAll();
      } else {
        const data = await res.json();
        setSendResult(`Error: ${data.detail || "Failed to send"}`);
      }
    } catch {
      setSendResult("Error: Network failure");
    } finally {
      setSending(false);
    }
  };

  const handleCreateTemplate = async () => {
    setTplSaving(true);
    try {
      const res = await fetch("/api/sms/templates", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: tplName, body: tplBody, category: tplCategory }),
      });
      if (res.ok) {
        setTplName("");
        setTplBody("");
        setTplCategory("general");
        fetchAll();
      }
    } catch (err) {
      console.error("Failed to create template:", err);
    } finally {
      setTplSaving(false);
    }
  };

  const handleDeleteTemplate = async (id: number) => {
    try {
      await fetch(`/api/sms/templates/${id}`, {
        method: "DELETE",
        credentials: "include",
      });
      fetchAll();
    } catch (err) {
      console.error("Failed to delete template:", err);
    }
  };

  const handleSavePreferences = async () => {
    setPrefSaving(true);
    try {
      await fetch("/api/sms/preferences", {
        method: "PUT",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          phone_number: prefPhone || null,
          attendance_alerts: prefAttendance,
          session_reminders: prefReminders,
          absentee_alerts: prefAbsentee,
          enabled: prefEnabled,
        }),
      });
      fetchAll();
    } catch (err) {
      console.error("Failed to save preferences:", err);
    } finally {
      setPrefSaving(false);
    }
  };

  if (loading) {
    return (
      <div className="animate-fade-in">
        <h1 className="text-3xl font-bold tracking-tight text-white">SMS Notifications</h1>
        <div className="mt-6 space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="glass-card p-5" style={{ transform: "none" }}>
              <LoadingSkeleton className="h-4 w-48" />
              <LoadingSkeleton className="mt-3 h-4 w-full" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  const tabs: { key: Tab; label: string }[] = [
    { key: "notifications", label: "History" },
    { key: "send", label: "Send SMS" },
    { key: "templates", label: "Templates" },
    { key: "preferences", label: "My Preferences" },
  ];

  return (
    <div className="animate-fade-in">
      <div className="mb-8">
        <div className="flex items-center gap-3">
          <MessageSquare className="h-7 w-7 text-brand-400" />
          <h1 className="text-3xl font-bold tracking-tight text-white">SMS Notifications</h1>
        </div>
        <p className="mt-2 text-slate-400">Manage SMS notifications, templates, and preferences</p>
      </div>

      {/* Stats */}
      {stats && (
        <div className="mb-8 grid gap-4 sm:grid-cols-4">
          {[
            { label: "Total Sent", value: stats.total_sent, icon: Send, color: "text-blue-400" },
            { label: "Delivered", value: stats.total_delivered, icon: CheckCircle2, color: "text-emerald-400" },
            { label: "Failed", value: stats.total_failed, icon: XCircle, color: "text-red-400" },
            { label: "Pending", value: stats.total_pending, icon: Clock, color: "text-amber-400" },
          ].map((s) => {
            const Icon = s.icon;
            return (
              <div key={s.label} className="glass-card p-5" style={{ transform: "none" }}>
                <div className="flex items-center gap-2">
                  <Icon className={`h-4 w-4 ${s.color}`} />
                  <p className="text-sm text-slate-400">{s.label}</p>
                </div>
                <p className="mt-2 text-2xl font-bold text-white">{s.value}</p>
              </div>
            );
          })}
        </div>
      )}

      {/* Tabs */}
      <div className="mb-6 flex gap-1 rounded-2xl border border-white/[0.06] bg-white/[0.02] p-1.5">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`flex-1 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
              tab === t.key
                ? "bg-brand-500/15 text-brand-300 shadow-glow-sm"
                : "text-slate-400 hover:bg-white/[0.04] hover:text-slate-200"
            }`}
          >
            {t.label}
          </button>
        ))}
      </div>

      {/* Notifications History */}
      {tab === "notifications" && (
        <div className="overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
          {notifications.length === 0 ? (
            <p className="p-8 text-center text-sm text-slate-500">No SMS notifications yet.</p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-white/[0.06] bg-white/[0.02]">
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">Phone</th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">Message</th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">Category</th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">Status</th>
                    <th className="px-5 py-3.5 text-left text-xs font-semibold uppercase tracking-wider text-slate-400">Date</th>
                  </tr>
                </thead>
                <tbody>
                  {notifications.map((n) => (
                    <tr key={n.id} className="border-b border-white/[0.04] transition-colors hover:bg-white/[0.02]">
                      <td className="px-5 py-3.5 font-medium text-slate-200">{n.phone_number}</td>
                      <td className="max-w-xs truncate px-5 py-3.5 text-slate-300">{n.message}</td>
                      <td className="px-5 py-3.5"><span className="badge badge-info">{n.category}</span></td>
                      <td className="px-5 py-3.5"><StatusBadge status={n.status} /></td>
                      <td className="px-5 py-3.5 text-slate-500">{new Date(n.created_at).toLocaleString()}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Send SMS */}
      {tab === "send" && (
        <div className="max-w-lg glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-5 text-lg font-semibold text-white">Send SMS</h2>
          <div className="space-y-4">
            <div>
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">User ID</label>
              <input
                type="number"
                value={sendUserId}
                onChange={(e) => setSendUserId(e.target.value)}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="Enter user ID"
              />
            </div>
            <div>
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">Phone Number</label>
              <input
                type="tel"
                value={sendPhone}
                onChange={(e) => setSendPhone(e.target.value)}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="+1234567890"
              />
            </div>
            <div>
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">Message</label>
              <textarea
                value={sendMessage}
                onChange={(e) => setSendMessage(e.target.value)}
                rows={3}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="Enter message..."
              />
            </div>
            <div>
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">Category</label>
              <select
                value={sendCategory}
                onChange={(e) => setSendCategory(e.target.value)}
                className="glass-input w-full appearance-none px-4 py-2.5 text-sm"
              >
                <option value="general" className="bg-navy-800">General</option>
                <option value="attendance" className="bg-navy-800">Attendance</option>
                <option value="reminder" className="bg-navy-800">Reminder</option>
                <option value="absentee" className="bg-navy-800">Absentee</option>
              </select>
            </div>
            <button
              onClick={handleSend}
              disabled={sending || !sendUserId || !sendPhone || !sendMessage}
              className="btn-primary flex w-full items-center justify-center gap-2 py-2.5 text-sm"
            >
              <Send className="h-4 w-4" />
              {sending ? "Sending..." : "Send SMS"}
            </button>
            {sendResult && (
              <div className={`flex items-center gap-2 rounded-xl border px-4 py-3 text-sm font-medium ${
                sendResult.startsWith("Error")
                  ? "border-red-500/20 bg-red-500/10 text-red-300"
                  : "border-emerald-500/20 bg-emerald-500/10 text-emerald-300"
              }`}>
                {sendResult.startsWith("Error") ? <XCircle className="h-4 w-4" /> : <CheckCircle2 className="h-4 w-4" />}
                {sendResult}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Templates */}
      {tab === "templates" && (
        <div className="space-y-6">
          <div className="max-w-lg glass-card p-6" style={{ transform: "none" }}>
            <h2 className="mb-5 text-lg font-semibold text-white">Create Template</h2>
            <div className="space-y-4">
              <input
                value={tplName}
                onChange={(e) => setTplName(e.target.value)}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="Template name"
              />
              <textarea
                value={tplBody}
                onChange={(e) => setTplBody(e.target.value)}
                rows={3}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="Template body..."
              />
              <input
                value={tplCategory}
                onChange={(e) => setTplCategory(e.target.value)}
                className="glass-input w-full px-4 py-2.5 text-sm"
                placeholder="Category"
              />
              <button
                onClick={handleCreateTemplate}
                disabled={tplSaving || !tplName || !tplBody}
                className="btn-primary flex items-center gap-2 px-5 py-2.5 text-sm"
              >
                <Plus className="h-4 w-4" />
                {tplSaving ? "Saving..." : "Create Template"}
              </button>
            </div>
          </div>

          <div className="overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
            <h2 className="border-b border-white/[0.06] px-6 py-4 text-lg font-semibold text-white">
              Existing Templates
            </h2>
            {templates.length === 0 ? (
              <p className="p-8 text-center text-sm text-slate-500">No templates yet.</p>
            ) : (
              <div className="divide-y divide-white/[0.04]">
                {templates.map((t) => (
                  <div key={t.id} className="flex items-start justify-between px-6 py-4 transition-colors hover:bg-white/[0.02]">
                    <div>
                      <p className="font-medium text-white">{t.name}</p>
                      <p className="mt-1 text-sm text-slate-400">{t.body}</p>
                      <span className="badge badge-info mt-2">{t.category}</span>
                    </div>
                    <button
                      onClick={() => handleDeleteTemplate(t.id)}
                      className="ml-4 flex items-center gap-1.5 rounded-lg border border-white/[0.06] px-3 py-1.5 text-xs font-medium text-slate-400 transition-all hover:border-red-500/30 hover:bg-red-500/10 hover:text-red-400"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                      Delete
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Preferences */}
      {tab === "preferences" && (
        <div className="max-w-lg glass-card p-6" style={{ transform: "none" }}>
          <h2 className="mb-5 text-lg font-semibold text-white">SMS Preferences</h2>
          <div className="space-y-5">
            <div>
              <label className="mb-2 block text-xs font-semibold uppercase tracking-wider text-slate-400">Phone Number</label>
              <div className="relative">
                <Phone className="pointer-events-none absolute left-4 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-500" />
                <input
                  type="tel"
                  value={prefPhone}
                  onChange={(e) => setPrefPhone(e.target.value)}
                  className="glass-input w-full py-2.5 pl-11 pr-4 text-sm"
                  placeholder="+1234567890"
                />
              </div>
            </div>
            <div className="space-y-3 rounded-xl border border-white/[0.06] bg-white/[0.02] p-4">
              {[
                { label: "Attendance Alerts", desc: "Get notified when attendance is marked", value: prefAttendance, setter: setPrefAttendance },
                { label: "Session Reminders", desc: "Reminders before sessions start", value: prefReminders, setter: setPrefReminders },
                { label: "Absentee Alerts", desc: "Alert when marked absent", value: prefAbsentee, setter: setPrefAbsentee },
                { label: "SMS Enabled", desc: "Master switch for all SMS", value: prefEnabled, setter: setPrefEnabled },
              ].map((item) => (
                <label key={item.label} className="flex cursor-pointer items-center justify-between rounded-lg px-3 py-2.5 transition-colors hover:bg-white/[0.03]">
                  <div>
                    <span className="text-sm font-medium text-slate-200">{item.label}</span>
                    <p className="text-xs text-slate-500">{item.desc}</p>
                  </div>
                  <div className="relative">
                    <input
                      type="checkbox"
                      checked={item.value}
                      onChange={(e) => item.setter(e.target.checked)}
                      className="peer sr-only"
                    />
                    <div className="h-6 w-11 rounded-full bg-white/10 transition-colors peer-checked:bg-brand-500/60" />
                    <div className="absolute left-0.5 top-0.5 h-5 w-5 rounded-full bg-slate-300 shadow transition-all peer-checked:translate-x-5 peer-checked:bg-white" />
                  </div>
                </label>
              ))}
            </div>
            <button
              onClick={handleSavePreferences}
              disabled={prefSaving}
              className="btn-primary flex items-center gap-2 px-5 py-2.5 text-sm"
            >
              <Save className="h-4 w-4" />
              {prefSaving ? "Saving..." : "Save Preferences"}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
