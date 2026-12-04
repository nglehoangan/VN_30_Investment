import { NextResponse, type NextRequest } from "next/server";

export function proxy(request: NextRequest) {
  if (!process.env.VN30_TCB_LIFECYCLE_HOST) return NextResponse.next();
  const destination = request.nextUrl.clone();
  destination.pathname = destination.pathname.replace(/\/TCB$/, "/tcb-delegated");
  return NextResponse.rewrite(destination);
}

export const config = { matcher: ["/api/company-assessment/TCB", "/company-assessment/TCB"] };
