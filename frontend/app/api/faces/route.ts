import { NextRequest, NextResponse } from "next/server";
import { backendUrl, COOKIE_ACCESS } from "@/lib/api";

export async function GET(request: NextRequest) {
  const accessToken = request.cookies.get(COOKIE_ACCESS)?.value;
  if (!accessToken) {
    return NextResponse.json({ detail: "Not authenticated" }, { status: 401 });
  }
  try {
    const res = await fetch(backendUrl("/api/faces/"), {
      headers: { Authorization: `Bearer ${accessToken}` },
    });
    const data = await res.json();
    if (!res.ok) {
      return NextResponse.json(
        { detail: data.detail ?? "Request failed" },
        { status: res.status }
      );
    }
    return NextResponse.json(data);
  } catch {
    return NextResponse.json(
      { detail: "Request failed" },
      { status: 500 }
    );
  }
}
