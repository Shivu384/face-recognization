import { NextRequest, NextResponse } from "next/server";
import { backendUrl, clearTokenCookies, COOKIE_REFRESH } from "@/lib/api";

export async function POST(request: NextRequest) {
  const refreshToken = request.cookies.get(COOKIE_REFRESH)?.value;
  try {
    if (refreshToken) {
      await fetch(backendUrl("/api/auth/logout"), {
        method: "POST",
        headers: { Cookie: `${COOKIE_REFRESH}=${refreshToken}` },
      });
    }
  } catch {
    // ignore
  }
  const response = NextResponse.json({ status: "ok" });
  clearTokenCookies(response);
  return response;
}
