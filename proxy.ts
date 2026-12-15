import { NextResponse, type NextRequest } from "next/server";

export function proxy(request: NextRequest) {
  const destination = request.nextUrl.clone();
  if (process.env.VN30_LEGACY_PUBLICATION_REPLAY === "1") {
    destination.pathname = destination.pathname.replace(/\/(ACB|FPT|TCB|tcb-personal-mac)$/,
      (_, ticker: string) => `/legacy/${ticker === "tcb-personal-mac" ? "TCB" : ticker}`);
    if (destination.pathname !== request.nextUrl.pathname) return NextResponse.rewrite(destination);
  }
  if (!process.env.VN30_TCB_LIFECYCLE_HOST || !/\/TCB$/.test(destination.pathname)) {
    return NextResponse.next();
  }
  destination.pathname = destination.pathname.replace(/\/TCB$/, "/tcb-delegated");
  return NextResponse.rewrite(destination);
}

export const config = { matcher: [
  "/api/company-assessment/ACB", "/api/company-assessment/FPT", "/api/company-assessment/TCB",
  "/api/company-assessment/tcb-personal-mac", "/company-assessment/ACB", "/company-assessment/FPT",
  "/company-assessment/TCB", "/company-assessment/tcb-personal-mac",
] };
