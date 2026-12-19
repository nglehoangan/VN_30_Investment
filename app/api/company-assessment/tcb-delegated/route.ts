import { loadTcbDelegatedPublication } from "../../../server/tcb-delegated-publication";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  const data = await loadTcbDelegatedPublication();
  const headers = { "Cache-Control": "no-store" };
  return data ? Response.json(data, { headers }) :
    Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
