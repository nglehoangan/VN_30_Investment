import { notFound } from "next/navigation";
import { loadCompanyAssessment } from "../../server/company-assessment";
import { CompanyAssessmentView, EffectiveReviewView } from "@/ui/company-assessment";
import { PartialCompanyAssessmentView } from "@/ui/partial-company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page({params,searchParams}: {
  params: Promise<{ticker:string}>; searchParams: Promise<{view?:string|string[]}>
}) {
  const {view} = await searchParams;
  if (Array.isArray(view)) notFound();
  const result = await loadCompanyAssessment((await params).ticker,view);
  if (!result) return <main><h1>No eligible publication</h1></main>;
  return <>
    <p>{result.kind} · Display only · No investment actionability</p>
    {result.kind === "research" ? <EffectiveReviewView candidate={result.data} published /> :
      result.kind === "partial" ? <PartialCompanyAssessmentView data={result.data} /> :
      <CompanyAssessmentView data={result.data} />}
  </>;
}
