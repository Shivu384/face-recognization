import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

const ACCESS_COOKIE = "access_token";
const PUBLIC_PATHS = ["/login", "/register"];

export function middleware(request: NextRequest) {
  const hasToken = request.cookies.has(ACCESS_COOKIE);
  const path = request.nextUrl.pathname;

  if (PUBLIC_PATHS.some((p) => path === p || path.startsWith(p + "/"))) {
    if (hasToken) {
      return NextResponse.redirect(new URL("/dashboard", request.url));
    }
    return NextResponse.next();
  }

  const protectedPaths = ["/dashboard", "/faces", "/live", "/users", "/classes", "/"];
  if (protectedPaths.some((p) => path === p || (p === "/" && path === ""))) {
    if (!hasToken) {
      return NextResponse.redirect(new URL("/login", request.url));
    }
    if (path === "/") {
      return NextResponse.redirect(new URL("/dashboard", request.url));
    }
    return NextResponse.next();
  }

  return NextResponse.next();
}

export const config = {
  matcher: ["/", "/login", "/register", "/dashboard", "/faces", "/live", "/users", "/classes"],
};
