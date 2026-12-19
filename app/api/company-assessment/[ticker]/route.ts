import { loadCompanyAssessment } from "../../../server/company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET(_request: Request, { params }: { params: Promise<{ ticker: string }> }) {
  const data = await loadCompanyAssessment((await params).ticker);
  const headers = { "Cache-Control": "no-store" };
  return data ? Response.json(data, { headers }) :
    Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
