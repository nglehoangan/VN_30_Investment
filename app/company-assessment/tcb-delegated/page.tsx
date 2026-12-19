import { notFound } from "next/navigation";
import { loadTcbDelegatedPublication } from "../../server/tcb-delegated-publication";
import { PartialCompanyAssessmentView } from "@/ui/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page() {
  const data = await loadTcbDelegatedPublication();
  if (!data) notFound();
  return <PartialCompanyAssessmentView data={data} />;
}
