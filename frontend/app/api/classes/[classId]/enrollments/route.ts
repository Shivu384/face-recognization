import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function auth(request: NextRequest) {
  const t = request.cookies.get(COOKIE_ACCESS)?.value;
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export async function GET(
  request: NextRequest,
  ctx: { params: Promise<{ classId: string }> }
) {
  const { classId } = await ctx.params;
  try {
    const res = await fetch(backendUrl("/api/classes/" + classId + "/enrollments"), { headers: auth(request) });
    const data = await res.json();
    if (!res.ok) return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}

export async function POST(
  request: NextRequest,
  ctx: { params: Promise<{ classId: string }> }
) {
  const { classId } = await ctx.params;
  try {
    const body = await request.json();
    const isBulk = Array.isArray(body.user_ids);
    const url = backendUrl(
      "/api/classes/" + classId + (isBulk ? "/enrollments/bulk" : "/enrollments")
    );
    const payload = isBulk ? { user_ids: body.user_ids } : { user_id: body.user_id };
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...auth(request) },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
