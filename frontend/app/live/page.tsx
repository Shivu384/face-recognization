"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { wsUrl } from "@/lib/api";
import { useAuthStore } from "@/store/authStore";

type Session = { id: number; name: string; started_at: string; ended_at: string | null } | null;
type AttendanceEvent = {
  session_id: number;
  user_id: number;
  email: string;
  recognized_at: string;
  attendance_id: number;
};

const CAPTURE_INTERVAL_MS = 500;

export default function LiveRecognitionPage() {
  const user = useAuthStore((s) => s.user);
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const [ready, setReady] = useState(false);
  const [session, setSession] = useState<Session>(null);
  const [feed, setFeed] = useState<AttendanceEvent[]>([]);
  const [lastMatch, setLastMatch] = useState<string | null>(null);
  const [wsConnected, setWsConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [sessionLoading, setSessionLoading] = useState(true);
  const canMarkRef = useRef(true);

  const fetchActiveSession = useCallback(async () => {
    const res = await fetch("/api/sessions/active", { credentials: "include" });
    if (res.ok) {
      const data = await res.json();
      setSession(data);
      if (data?.id) {
        const listRes = await fetch(`/api/attendance/session/${data.id}`, {
          credentials: "include",
        });
        if (listRes.ok) {
          const list = await listRes.json();
          setFeed((prev) => {
            const byId = new Map(prev.map((e) => [e.attendance_id, e]));
            list.forEach((e: AttendanceEvent) => byId.set(e.attendance_id, e));
            return Array.from(byId.values()).sort(
              (a, b) => new Date(b.recognized_at).getTime() - new Date(a.recognized_at).getTime()
            );
          });
        }
      }
    }
    setSessionLoading(false);
  }, []);

  useEffect(() => {
    fetchActiveSession();
  }, [fetchActiveSession]);

  const connectWs = useCallback(() => {
    const url = wsUrl("/api/ws");
    const ws = new WebSocket(url);
    ws.onopen = () => setWsConnected(true);
    ws.onclose = () => {
      setWsConnected(false);
      setTimeout(connectWs, 2000);
    };
    ws.onerror = () => {};
    ws.onmessage = (event) => {
      try {
        const msg = JSON.parse(event.data);
        if (msg.type === "attendance" && msg.payload) {
          const p = msg.payload;
          setFeed((prev) => [
            {
              session_id: p.session_id,
              user_id: p.user_id,
              email: p.email,
              recognized_at: p.recognized_at,
              attendance_id: p.attendance_id,
            },
            ...prev,
          ]);
        }
      } catch {}
    };
    wsRef.current = ws;
  }, []);

  useEffect(() => {
    connectWs();
    return () => {
      if (wsRef.current) wsRef.current.close();
    };
  }, [connectWs]);

  const startCamera = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480, facingMode: "user" },
      });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
        await new Promise<void>((resolve) => {
          if (!videoRef.current) return resolve();
          videoRef.current.onloadedmetadata = () => resolve();
        });
      }
      setReady(true);
    } catch (e) {
      setError("Could not access camera");
    }
  }, []);

  useEffect(() => {
    startCamera();
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
      if (intervalRef.current) clearInterval(intervalRef.current);
    };
  }, [startCamera]);

  const captureAndRecognize = useCallback(async () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas || !session?.id || !canMarkRef.current) return;
    if (video.readyState < 2) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    const blob = await new Promise<Blob | null>((resolve) => {
      canvas.toBlob((b) => resolve(b ?? null), "image/jpeg", 0.85);
    });
    if (!blob) return;
    try {
      const formData = new FormData();
      formData.append("file", blob, "frame.jpg");
      const res = await fetch("/api/recognition/recognize", {
        method: "POST",
        credentials: "include",
        body: formData,
      });
      const data = await res.json();
      if (data.matched && data.user_id) {
        canMarkRef.current = false;
        setLastMatch(data.email ?? String(data.user_id));
        const markRes = await fetch("/api/attendance/mark", {
          method: "POST",
          credentials: "include",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ session_id: session.id, user_id: data.user_id }),
        });
        const markData = await markRes.json();
        if (markData.already_marked) {
          setTimeout(() => {
            canMarkRef.current = true;
          }, 2000);
        } else {
          setTimeout(() => {
            canMarkRef.current = true;
          }, 3000);
        }
      }
    } catch {
      // ignore
    }
  }, [session?.id]);

  useEffect(() => {
    if (!ready || !session?.id) return;
    intervalRef.current = setInterval(captureAndRecognize, CAPTURE_INTERVAL_MS);
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
        intervalRef.current = null;
      }
    };
  }, [ready, session?.id, captureAndRecognize]);

  const startSession = async () => {
    setError(null);
    try {
      const res = await fetch("/api/sessions", {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name: "Session " + new Date().toLocaleTimeString() }),
      });
      if (res.ok) {
        await fetchActiveSession();
      } else if (res.status === 403) {
        setError("Only admin or teacher accounts can start a session. Please ask your teacher to start one.");
      } else {
        const data = await res.json().catch(() => null);
        setError(data?.detail || `Failed to start session (${res.status})`);
      }
    } catch {
      setError("Network error — could not start session");
    }
  };

  return (
    <div>
      <h1 className="text-3xl font-bold tracking-tight text-white">
        Live Recognition
      </h1>
      <p className="mt-2 text-slate-400">
        Camera feed runs recognition every 500ms. Attendance is marked once per 30 minutes per user.
      </p>

      <div className="mt-4 flex flex-wrap items-center gap-3">
        <span
          className={`inline-flex h-2.5 w-2.5 rounded-full ${wsConnected ? "bg-emerald-500 shadow-lg shadow-emerald-500/30" : "bg-slate-500"}`}
          aria-hidden
        />
        <span className="text-sm text-slate-400">
          WebSocket {wsConnected ? "connected" : "reconnecting…"}
        </span>
        {session ? (
          <span className="badge badge-info">
            Session: {session.name} (ID: {session.id})
          </span>
        ) : !sessionLoading ? (
          user?.role === "admin" || user?.role === "teacher" ? (
            <button
              type="button"
              onClick={startSession}
              className="btn-primary px-4 py-2 text-sm"
            >
              Start session
            </button>
          ) : (
            <span className="text-sm text-amber-400">
              No active session. Ask your teacher/admin to start one.
            </span>
          )
        ) : null}
      </div>

      {error && (
        <div className="mt-3 flex items-center gap-2 rounded-xl border border-red-500/20 bg-red-500/10 px-4 py-3 text-sm font-medium text-red-300">
          {error}
        </div>
      )}

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div>
          <h2 className="text-lg font-semibold text-white">
            Camera
          </h2>
          <div className="mt-2 overflow-hidden rounded-2xl border border-white/[0.08] bg-navy-900">
            {!ready && (
              <div className="flex h-64 items-center justify-center text-slate-500">
                Starting camera…
              </div>
            )}
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              aria-label="Camera feed for face recognition"
              className="block h-auto w-full max-w-[640px]"
              style={{ display: ready ? "block" : "none" }}
            />
            <canvas ref={canvasRef} className="hidden" />
          </div>
          {lastMatch && (
            <div className="mt-3 flex items-center gap-2 rounded-xl border border-emerald-500/20 bg-emerald-500/10 px-4 py-2.5 text-sm font-medium text-emerald-300">
              Last match: {lastMatch}
            </div>
          )}
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Attendance Feed
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Real-time updates via WebSocket
          </p>
          <ul className="mt-3 max-h-96 space-y-2 overflow-y-auto rounded-2xl border border-white/[0.06] bg-white/[0.02] p-3">
            {feed.length === 0 ? (
              <li className="p-4 text-center text-sm text-slate-500">
                No attendance yet. Start a session and look at the camera.
              </li>
            ) : (
              feed.map((e) => (
                <li
                  key={e.attendance_id}
                  className="flex justify-between rounded-xl border border-white/[0.04] py-2.5 px-4 text-sm transition-colors hover:bg-white/[0.02]"
                >
                  <span className="font-medium text-slate-200">
                    {e.email}
                  </span>
                  <span className="text-slate-500">
                    {new Date(e.recognized_at).toLocaleTimeString()}
                  </span>
                </li>
              ))
            )}
          </ul>
        </div>
      </div>

      <p className="mt-6 text-sm text-slate-500">
        <Link href="/dashboard" className="text-brand-400 hover:text-brand-300 transition-colors">
          Back to dashboard
        </Link>
      </p>
    </div>
  );
}
