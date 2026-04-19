import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

export async function POST(request: NextRequest) {
  const accessToken = request.cookies.get(COOKIE_ACCESS)?.value;
  if (!accessToken) {
    return NextResponse.json({ detail: "Not authenticated" }, { status: 401 });
  }
  try {
    const formData = await request.formData();
    const body = new FormData();
    const file = formData.get("file") as File | null;
    const angleIndex = formData.get("angle_index");
    if (!file) {
      return NextResponse.json(
        { detail: "file required" },
        { status: 400 }
      );
    }
    body.append("file", file);
    body.append("angle_index", String(angleIndex ?? 0));
    const res = await fetch(backendUrl("/api/faces/register"), {
      method: "POST",
      headers: { Authorization: `Bearer ${accessToken}` },
      body,
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Registration failed" },
        { status: res.status }
      );
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json(
      { detail: "Registration failed" },
      { status: 500 }
    );
  }
}
