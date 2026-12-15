import { loadLegacyCompanyPublication } from "../../../../server/legacy-company-publication";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET(_request: Request, { params }: { params: Promise<{ ticker: string }> }) {
  const result = await loadLegacyCompanyPublication((await params).ticker);
  const headers = new Headers({ "Cache-Control": "no-store" });
  if (result?.kind === "partial") headers.set("X-VN30-TCB-Authority", "personal-mac-v1");
  return result ? Response.json(result.data, { headers })
    : Response.json({ status: "NOT_FOUND" }, { status: 404, headers });
}
