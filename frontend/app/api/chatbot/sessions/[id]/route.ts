import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

function getAuthHeader(request: NextRequest) {
  const token = request.cookies.get(COOKIE_ACCESS)?.value;
  return token ? { Authorization: `Bearer ${token}` } : undefined;
}

export async function GET(request: NextRequest, { params }: { params: { id: string } }) {
  try {
    const res = await fetch(backendUrl(`/api/chatbot/sessions/${params.id}`), {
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

export async function DELETE(request: NextRequest, { params }: { params: { id: string } }) {
  try {
    const res = await fetch(backendUrl(`/api/chatbot/sessions/${params.id}`), {
      method: "DELETE",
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
