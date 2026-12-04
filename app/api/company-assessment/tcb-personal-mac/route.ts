import { loadTcbPersonalMacPublication } from "../../../server/tcb-personal-mac-publication";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  const data = await loadTcbPersonalMacPublication();
  const headers = { "Cache-Control": "no-store", "X-VN30-TCB-Authority": "personal-mac-v1" };
  return data ? Response.json(data, { headers }) :
    Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
