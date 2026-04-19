import { NextRequest, NextResponse } from "next/server";
import { backendUrl, setTokenCookies } from "@/lib/api";

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const res = await fetch(backendUrl("/api/auth/login"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Login failed" },
        { status: res.status }
      );
    }
    const response = NextResponse.json({ user: data.user });
    setTokenCookies(response, data.access_token, data.refresh_token);
    return response;
  } catch (e) {
    return NextResponse.json(
      { detail: "Login failed" },
      { status: 500 }
    );
  }
}
