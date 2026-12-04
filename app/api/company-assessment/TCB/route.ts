import { loadPartialCompanyAssessment } from "../../../server/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  const data = await loadPartialCompanyAssessment("TCB");
  const headers = { "Cache-Control": "no-store" };
  return data ? Response.json(data, { headers }) :
    Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
