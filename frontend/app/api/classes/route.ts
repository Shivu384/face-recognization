import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function getAuthHeader(request: NextRequest) {
  const token = request.cookies.get(COOKIE_ACCESS)?.value;
  return token ? { Authorization: `Bearer ${token}` } : undefined;
}

export async function GET(request: NextRequest) {
  try {
    const res = await fetch(backendUrl("/api/classes/"), {
      headers: getAuthHeader(request),
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Failed" },
        { status: res.status }
      );
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const res = await fetch(backendUrl("/api/classes/"), {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...getAuthHeader(request),
      },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Failed" },
        { status: res.status }
      );
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
