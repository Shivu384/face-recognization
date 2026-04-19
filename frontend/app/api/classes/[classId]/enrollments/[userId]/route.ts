import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function auth(request: NextRequest) {
  const t = request.cookies.get(COOKIE_ACCESS)?.value;
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export async function DELETE(
  request: NextRequest,
  { params }: { params: { classId: string; userId: string } }
) {
  try {
    const res = await fetch(
      backendUrl("/api/classes/" + params.classId + "/enrollments/" + params.userId),
      { method: "DELETE", headers: auth(request) }
    );
    if (res.status === 204) return new NextResponse(null, { status: 204 });
    const data = await res.json();
    return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
