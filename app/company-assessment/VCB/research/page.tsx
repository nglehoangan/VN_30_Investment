import { notFound } from "next/navigation";
import { loadResearchDisplay } from "../../../server/company-assessment";
import { EffectiveReviewView } from "@/ui/company-assessment";

export const dynamic = "force-dynamic";
export const runtime = "nodejs";

export default async function Page() {
  const publication = await loadResearchDisplay();
  if (!publication) notFound();
  return <EffectiveReviewView candidate={publication} published />;
}
