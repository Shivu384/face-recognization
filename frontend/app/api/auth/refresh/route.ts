import { NextRequest, NextResponse } from "next/server";
import { backendUrl, setTokenCookies, COOKIE_REFRESH } from "@/lib/api";

export async function POST(request: NextRequest) {
  const refreshToken = request.cookies.get(COOKIE_REFRESH)?.value;
  if (!refreshToken) {
    return NextResponse.json(
      { detail: "Refresh token required" },
      { status: 401 }
    );
  }
  try {
    const res = await fetch(backendUrl("/api/auth/refresh"), {
      method: "POST",
      headers: { Cookie: `${COOKIE_REFRESH}=${refreshToken}` },
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Refresh failed" },
        { status: res.status }
      );
    }
    const response = NextResponse.json({ user: data.user });
    setTokenCookies(response, data.access_token, data.refresh_token);
    return response;
  } catch (e) {
    return NextResponse.json(
      { detail: "Refresh failed" },
      { status: 500 }
    );
  }
}
