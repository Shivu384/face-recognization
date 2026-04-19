import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function auth(request: NextRequest) {
  const t = request.cookies.get(COOKIE_ACCESS)?.value;
  return t ? { Authorization: `Bearer ${t}` } : {};
}

export async function GET(request: NextRequest, { params }: { params: { classId: string } }) {
  try {
    const res = await fetch(backendUrl("/api/classes/" + params.classId), { headers: auth(request) });
    const data = await res.json();
    if (!res.ok) return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
    return NextResponse.json(data);
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}

export async function PATCH(request: NextRequest, { params }: { params: { classId: string } }) {
  try {
    const body = await request.json();
    const res = await fetch(backendUrl("/api/classes/" + params.classId), {
      method: "PATCH",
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

export async function DELETE(request: NextRequest, { params }: { params: { classId: string } }) {
  try {
    const res = await fetch(backendUrl("/api/classes/" + params.classId), { method: "DELETE", headers: auth(request) });
    if (res.status === 204) return new NextResponse(null, { status: 204 });
    const data = await res.json();
    return NextResponse.json({ detail: data.detail ?? "Failed" }, { status: res.status });
  } catch {
    return NextResponse.json({ detail: "Failed" }, { status: 500 });
  }
}
