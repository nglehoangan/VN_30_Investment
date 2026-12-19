import { notFound } from "next/navigation";
import { loadLegacyCompanyPublication } from "../../../server/legacy-company-publication";
import { CompanyAssessmentView } from "@/ui/company-assessment";
import { PartialCompanyAssessmentView } from "@/ui/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page({ params }: { params: Promise<{ ticker: string }> }) {
  const result = await loadLegacyCompanyPublication((await params).ticker);
  if (!result) notFound();
  return result.kind === "partial" ? <PartialCompanyAssessmentView data={result.data} />
    : <CompanyAssessmentView data={result.data} />;
}
