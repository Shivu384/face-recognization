import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function getAuthHeader(request: NextRequest) {
  const token = request.cookies.get(COOKIE_ACCESS)?.value;
  return token ? { Authorization: `Bearer ${token}` } : undefined;
}

export async function GET(request: NextRequest) {
  const { searchParams } = new URL(request.url);
  const params = new URLSearchParams();
  const user_id = searchParams.get("user_id");
  const class_id = searchParams.get("class_id");
  const session_id = searchParams.get("session_id");
  if (user_id) params.set("user_id", user_id);
  if (class_id) params.set("class_id", class_id);
  if (session_id) params.set("session_id", session_id);
  try {
    const res = await fetch(backendUrl("/api/attendance/history?" + params.toString()), {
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
