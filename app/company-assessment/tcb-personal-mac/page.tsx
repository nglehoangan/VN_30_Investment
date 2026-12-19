import { notFound } from "next/navigation";
import { loadTcbPersonalMacPublication } from "../../server/tcb-personal-mac-publication";
import { PartialCompanyAssessmentView } from "@/ui/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page() {
  const data = await loadTcbPersonalMacPublication();
  if (!data) notFound();
  return <PartialCompanyAssessmentView data={data} />;
}
