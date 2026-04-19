"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import Link from "next/link";

const ANGLES = [
  { index: 0, label: "Center", prompt: "Look straight at the camera" },
  { index: 1, label: "Slight left", prompt: "Turn your face slightly left" },
  { index: 2, label: "Slight right", prompt: "Turn your face slightly right" },
  { index: 3, label: "Left", prompt: "Turn your face more to the left" },
  { index: 4, label: "Right", prompt: "Turn your face more to the right" },
];

type Registration = {
  id: number;
  user_id: number;
  image_path: string;
  angle_index: number;
  image_url: string | null;
};

type RegisterResult = {
  success: boolean;
  message: string;
  angle_index?: number;
  registration?: Registration;
  bbox?: [number, number, number, number];
};

export default function FaceRegistrationPage() {
  const videoRef = useRef<HTMLVideoElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const [ready, setReady] = useState(false);
  const [selectedAngle, setSelectedAngle] = useState(0);
  const [capturedBlob, setCapturedBlob] = useState<Blob | null>(null);
  const [result, setResult] = useState<RegisterResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [registrations, setRegistrations] = useState<Registration[]>([]);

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
      setResult({ success: false, message: "Could not access camera" });
    }
  }, []);

  useEffect(() => {
    startCamera();
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((t) => t.stop());
      }
    };
  }, [startCamera]);

  const fetchRegistrations = useCallback(async () => {
    const res = await fetch("/api/faces", { credentials: "include" });
    if (res.ok) {
      const data = await res.json();
      setRegistrations(data);
    }
  }, []);

  useEffect(() => {
    fetchRegistrations();
  }, [fetchRegistrations]);

  const capture = useCallback(() => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas || !streamRef.current || video.readyState < 2) return null;
    const ctx = canvas.getContext("2d");
    if (!ctx) return null;
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    return new Promise<Blob | null>((resolve) => {
      canvas.toBlob(
        (blob) => resolve(blob ?? null),
        "image/jpeg",
        0.92
      );
    });
  }, []);

  const bboxPreviewRef = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    if (!result?.bbox || !capturedBlob || !bboxPreviewRef.current) return;
    const img = new Image();
    img.onload = () => {
      const canvas = bboxPreviewRef.current;
      if (!canvas) return;
      canvas.width = img.width;
      canvas.height = img.height;
      const ctx = canvas.getContext("2d");
      if (!ctx) return;
      ctx.drawImage(img, 0, 0);
      const [x1, y1, x2, y2] = result.bbox;
      ctx.strokeStyle = "#22c55e";
      ctx.lineWidth = 3;
      ctx.strokeRect(x1, y1, x2 - x1, y2 - y1);
    };
    img.src = URL.createObjectURL(capturedBlob);
    return () => URL.revokeObjectURL(img.src);
  }, [result?.bbox, capturedBlob]);

  const submitCapture = useCallback(async () => {
    const blob = await capture();
    if (!blob) {
      setResult({ success: false, message: "Capture failed" });
      return;
    }
    setCapturedBlob(blob);
    setResult(null);
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("file", blob, "capture.jpg");
      formData.append("angle_index", String(selectedAngle));
      const res = await fetch("/api/faces/register", {
        method: "POST",
        credentials: "include",
        body: formData,
      });
      const data: RegisterResult = await res.json();
      setResult(data);
      if (data.success && data.registration) {
        await fetchRegistrations();
      }
    } catch {
      setResult({ success: false, message: "Upload failed" });
    } finally {
      setLoading(false);
    }
  }, [capture, selectedAngle, fetchRegistrations]);

  const currentAngle = ANGLES[selectedAngle];

  return (
    <div>
      <h1 className="text-3xl font-bold tracking-tight text-white">
        Face Registration
      </h1>
      <p className="mt-2 text-slate-400">
        Register up to 5 angles. Quality is validated by the server.
      </p>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <div className="space-y-4">
          <div className="relative inline-block overflow-hidden rounded-2xl border border-white/[0.08] bg-navy-900">
            {!ready && (
              <div className="flex h-64 w-full items-center justify-center text-slate-500">
                Starting camera…
              </div>
            )}
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="block h-auto w-full max-w-[640px]"
              style={{ display: ready ? "block" : "none" }}
            />
            <canvas ref={canvasRef} className="absolute left-0 top-0 hidden" />
          </div>

          <div className="glass-card p-4" style={{ transform: "none" }}>
            <p className="text-sm font-medium text-slate-200">
              Angle: <span className="text-brand-400">{currentAngle.label}</span>
            </p>
            <p className="mt-1 text-sm text-slate-400">
              {currentAngle.prompt}
            </p>
            <div className="mt-3 flex flex-wrap gap-2">
              {ANGLES.map((a) => (
                <button
                  key={a.index}
                  type="button"
                  onClick={() => {
                    setSelectedAngle(a.index);
                    setResult(null);
                    setCapturedBlob(null);
                  }}
                  className={`rounded-xl px-3 py-1.5 text-sm font-medium transition-all ${
                    selectedAngle === a.index
                      ? "bg-brand-500/20 text-brand-300 shadow-glow-sm"
                      : "bg-white/[0.04] text-slate-400 hover:bg-white/[0.08] hover:text-slate-200"
                  }`}
                >
                  {a.label}
                </button>
              ))}
            </div>
            <button
              type="button"
              onClick={submitCapture}
              disabled={loading || !ready}
              className="btn-primary mt-4 w-full py-2.5 text-sm"
            >
              {loading ? "Checking…" : "Capture & register"}
            </button>
          </div>

          {result?.success && result.bbox && capturedBlob && (
            <div className="overflow-hidden rounded-2xl border border-white/[0.06] bg-white/[0.02]">
              <p className="p-3 text-xs font-medium text-slate-400">
                Last capture (face detected)
              </p>
              <div className="relative inline-block max-h-48 overflow-hidden rounded-b-lg">
                <canvas
                  ref={bboxPreviewRef}
                  className="block max-h-48 w-auto"
                />
              </div>
            </div>
          )}

          {result !== null && (
            <div
              className={`flex items-center gap-2 rounded-xl border px-4 py-3 ${
                result.success
                  ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-300"
                  : "border-red-500/20 bg-red-500/10 text-red-300"
              }`}
            >
              <span className="text-lg">
                {result.success ? "✓" : "✗"}
              </span>
              <span className="text-sm font-medium">{result.message}</span>
            </div>
          )}
        </div>

        <div>
          <h2 className="text-lg font-semibold text-white">
            Saved angles
          </h2>
          <p className="mt-1 text-sm text-slate-400">
            Thumbnails of registered faces (<span className="text-brand-400">{registrations.length}/5</span>)
          </p>
          <div className="mt-3 flex flex-wrap gap-3">
            {registrations.length === 0 ? (
              <p className="text-sm text-slate-500">
                No faces registered yet. Capture an angle above.
              </p>
            ) : (
              registrations.map((r) => {
                const angle = ANGLES[r.angle_index];
                return (
                  <div
                    key={r.id}
                    className="flex flex-col items-center rounded-2xl border border-white/[0.06] bg-white/[0.03] p-2"
                  >
                    {r.image_url ? (
                      <img
                        src={r.image_url}
                        alt={`Angle ${angle?.label ?? r.angle_index}`}
                        className="h-24 w-24 rounded object-cover"
                      />
                    ) : (
                      <div className="flex h-24 w-24 items-center justify-center rounded-xl bg-white/[0.04] text-xs text-slate-500">
                        No preview
                      </div>
                    )}
                    <span className="mt-1 text-xs text-slate-400">
                      {angle?.label ?? `Angle ${r.angle_index}`}
                    </span>
                  </div>
                );
              })
            )}
          </div>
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
