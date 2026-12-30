"""Generate a reviewable patch only. Never change a registered source."""
from pathlib import Path
from difflib import unified_diff
from hashlib import sha256
import json

dest = Path(__file__).parent
patch = []
profile = {}
def change(path, edits):
    before = Path(path).read_bytes()
    text = before.decode()
    for old, new in edits:
        assert text.count(old) == 1, old
        text = text.replace(old, new)
    if path.endswith('.py'):
        compile(text, path, 'exec')
    patch.extend(unified_diff(before.decode().splitlines(True),text.splitlines(True),'a/'+path,'b/'+path))
    profile[path] = dict(original=sha256(before).hexdigest(), staged=sha256(text.encode()).hexdigest())

change('tools/scoring/vn30_current_snapshot.py', [
('    source = preview["companyAndPublicationPreview"]', '''    if (bundle["identity"]["ticker"], bundle["identity"]["cutoff"]) == ("VCB", "2026-11-30"):
        # No v1 receipt may erase a provisional origin, even on same-cutoff replay.
        raise ValueError("VCB_VERSIONED_FINANCIAL_SNAPSHOT_REQUIRED")
    source = preview["companyAndPublicationPreview"]''')])
change('tools/scoring/vn30_snapshot_release.py', [
('    native, subject_path, candidate, review, approval = authorize(entry, database)', '''    native, subject_path, candidate, review, approval = authorize(entry, database)
    require((candidate["identity"]["ticker"], candidate["identity"]["cutoff"]) != ("VCB", "2026-11-30"), "VCB_VERSIONED_FINANCIAL_SNAPSHOT_REQUIRED")''')])
change('tools/scoring/vn30_company_assessment_prepare.py', [
('    rated = sum(row["weight"] for row in rows if row["effectivePoints"] is not None)', '''    if identity["ticker"] == "VCB" and identity["cutoff"] == "2026-11-30":
        from tools.scoring.vn30_current_snapshot_v2 import bind_financial_execution
        # Only after native predecessor, applicability and expiry verification.
        subject["effectiveSnapshot"] = bind_financial_execution(research, registration["financialReporting"])
    rated = sum(row["weight"] for row in rows if row["effectivePoints"] is not None)''')])
change('src/ui/company-assessment.tsx',[
('    <h2>Rubric assessments</h2>', '''    <RubricTable card={card} />
  </main>;
}

type CandidateSnapshot = {
  contract: "vcb-effective-snapshot-preview-v2";
  identity: { ticker: string; cutoff: string };
  researchEffectiveScore: number;
  companyAssessmentScore: null;
  publicationAuthorized: false;
  coverage: CompanyAssessmentPublication["card"]["coverage"] & { provisionalCurrent: Coverage };
  rubrics: Rubric[];
};

export function EffectiveReviewView({ candidate }: { candidate: { effectiveSnapshot: CandidateSnapshot } }) {
  const card = candidate.effectiveSnapshot;
  if (card.contract !== "vcb-effective-snapshot-preview-v2" || card.companyAssessmentScore !== null ||
      card.publicationAuthorized !== false) throw Error("INVALID_RESEARCH_PREVIEW");
  const c = card.coverage;
  return <main>
    <h1>{card.identity.ticker} · Research only · {card.researchEffectiveScore}/100</h1>
    <p>{card.identity.cutoff} · Unpublished · Coverage {c.effective.weight}/100</p>
    <p>Direct provisional {c.provisionalCurrent.count} · Inherited provisional {c.provisional.count}</p>
    <p>{c.confirmedCurrent.count ? c.confirmedCurrent.points : "No confirmed score"}</p>
    <RubricTable card={card} />
  </main>;
}

function RubricTable({ card }: { card: { rubrics: Rubric[] } }) {
  return <section>
    <h2>Rubric assessments</h2>'''),
('    </table>\n  </main>;', '    </table>\n  </section>;'),
('provisional: Coverage; genuineNR:', 'provisional: Coverage; provisionalCurrent?: Coverage; genuineNR:'),
('      <dt>Provisional</dt>', '''      {coverage.provisionalCurrent && <>
        <dt>Direct provisional</dt><dd>{coverage.provisionalCurrent.count}, weight {coverage.provisionalCurrent.weight}/100</dd>
        <dt>Confirmed-current points</dt><dd>{coverage.confirmedCurrent.count ? coverage.confirmedCurrent.points : "No confirmed score"}</dd>
      </>}
      <dt>{coverage.provisionalCurrent ? "Inherited provisional" : "Provisional"}</dt>'''),
('row.directCurrentPoints ?? "N/R"', 'row.directCurrentPoints ?? (row.historicalOrigin ? "No direct score" : "N/R")')])
(dest/'integration.patch').write_text(''.join(patch))
(dest/'staged-files.json').write_text(json.dumps(profile,indent=2))
