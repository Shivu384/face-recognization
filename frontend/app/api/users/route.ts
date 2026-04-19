import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function auth(request: NextRequest) {
  const t = request.cookies.get(COOKIE_ACCESS)?.value;
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export async function GET(request: NextRequest) {
  const u = new URL(request.url);
  const q = u.searchParams.toString();
  try {
    const res = await fetch(backendUrl("/api/users/" + (q ? "?" + q : "")), {
      headers: auth(request),
    });
    const data = await res.json();
    if (!res.ok) return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const res = await fetch(backendUrl("/api/users/"), {
      method: "POST",
      headers: { "Content-Type": "application/json", ...auth(request) },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
