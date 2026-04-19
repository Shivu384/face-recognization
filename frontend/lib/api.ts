const getBackendUrl = () =>
  process.env.BACKEND_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  "http://localhost:8000";

export function backendUrl(path: string): string {
  const base = getBackendUrl().replace(/\/$/, "");
  const p = path.startsWith("/") ? path : `/${path}`;
  return `${base}${p}`;
}

export function wsUrl(path: string): string {
  const base =
    (typeof window !== "undefined"
      ? process.env.NEXT_PUBLIC_WS_URL ||
        (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/^http/, "ws")
      : "ws://localhost:8000"
    ).replace(/\/$/, "");
  const p = path.startsWith("/") ? path : `/${path}`;
  return `${base}${p}`;
}

export const COOKIE_ACCESS = "access_token";
export const COOKIE_REFRESH = "refresh_token";

export function setTokenCookies(
  res: { cookies: { set: (name: string, value: string, opts?: Record<string, unknown>) => void } },
  accessToken: string,
  refreshToken: string
) {
  res.cookies.set(COOKIE_ACCESS, accessToken, {
    path: "/",
    httpOnly: true,
    sameSite: "lax" as const,
    maxAge: 15 * 60,
  });
  res.cookies.set(COOKIE_REFRESH, refreshToken, {
    path: "/",
    httpOnly: true,
    sameSite: "lax" as const,
    maxAge: 7 * 24 * 60 * 60,
  });
}

export function clearTokenCookies(res: {
  cookies: { set: (name: string, value: string, opts?: Record<string, unknown>) => void };
}) {
  res.cookies.set(COOKIE_ACCESS, "", { path: "/", httpOnly: true, sameSite: "lax" as const, maxAge: 0 });
  res.cookies.set(COOKIE_REFRESH, "", { path: "/", httpOnly: true, sameSite: "lax" as const, maxAge: 0 });
}
