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
  const start_date = searchParams.get("start_date");
  const end_date = searchParams.get("end_date");
  const limit = searchParams.get("limit") || "1000";
  const offset = searchParams.get("offset") || "0";
  
  if (user_id) params.set("user_id", user_id);
  if (class_id) params.set("class_id", class_id);
  if (session_id) params.set("session_id", session_id);
  if (start_date) params.set("start_date", start_date);
  if (end_date) params.set("end_date", end_date);
  params.set("limit", limit);
  params.set("offset", offset);
  
  try {
    const res = await fetch(
      backendUrl("/api/reports/attendance?" + params.toString()),
      {
        headers: getAuthHeader(request),
      }
    );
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
