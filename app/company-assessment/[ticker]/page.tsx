import { notFound } from "next/navigation";
import { loadCompanyAssessment } from "../../server/company-assessment";
import { CompanyAssessmentView } from "@/ui/company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page({ params }: { params: Promise<{ ticker: string }> }) {
  const data = await loadCompanyAssessment((await params).ticker);
  if (!data) notFound();
  return <CompanyAssessmentView data={data} />;
}
