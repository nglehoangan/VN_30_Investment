import { loadCompanyAssessment } from "../../../server/company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET(_request: Request, { params }: { params: Promise<{ ticker: string }> }) {
  const views = new URL(_request.url).searchParams.getAll("view");
  const data = views.length > 1 ? null : await loadCompanyAssessment((await params).ticker,views[0]);
  const headers = { "Cache-Control": "no-store" };
  return data ? Response.json(data, { headers }) :
    Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
