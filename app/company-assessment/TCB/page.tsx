import { notFound } from "next/navigation";
import { loadPartialCompanyAssessment } from "../../server/partial-company-assessment";
import { PartialCompanyAssessmentView } from "@/ui/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page() {
  const data = await loadPartialCompanyAssessment("TCB");
  if (!data) notFound();
  return <PartialCompanyAssessmentView data={data} />;
}
