import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function getAuthHeader(request: NextRequest) {
  const token = request.cookies.get(COOKIE_ACCESS)?.value;
  return token ? { Authorization: `Bearer ${token}` } : undefined;
}

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  try {
    const res = await fetch(backendUrl("/api/chatbot/faqs?" + searchParams.toString()), {
      headers: getAuthHeader(request),
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const res = await fetch(backendUrl("/api/chatbot/faqs"), {
      method: "POST",
      headers: { "Content-Type": "application/json", ...getAuthHeader(request) },
      body: JSON.stringify(body),
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
