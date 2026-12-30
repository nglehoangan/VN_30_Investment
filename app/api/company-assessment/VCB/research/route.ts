import { loadResearchDisplay } from "../../../../server/company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export async function GET() {
  const data = await loadResearchDisplay();
  return Response.json(data ?? {status: "NOT_FOUND"}, {
    status: data ? 200 : 404, headers: {"Cache-Control": "private, no-store"}
  });
}
