import { describe, expect, it } from "vitest";
import { assessPublicInformation, classifyPublicEventReview, RISK_CHANNELS } from "@/domain/current-scoring/public-information-assessment";

const no = { points: null };
const prior = { detailed: no, methodA: no, reasoned: no };
const evidence = { ref: "public", finding: "Observed public evidence" };
type Packet = Parameters<typeof assessPublicInformation>[1];
const digest = JSON.stringify;
const make = (changes: Partial<Omit<Packet, "review">> = {}): Packet => {
  const request: Omit<Packet,"review"> = {
    purpose:"ISOLATED_RESEARCH",sector:"BANK",cutoff:"2026-11-30",rubric:"CA-DIST",
    exactResearchScope:true,approvedPredecessor:false,candidate:null,support:[evidence],counterevidence:[evidence],
    rationale:"Reviewed",higher:"Higher evidence",lower:"Lower evidence",confidence:[2,1,1,1,1],
    distributionEvidence:evidence,latestCapitalEvidence:evidence,
    continuity:{latestValidEligible:true,noBandReversingChange:true,review:evidence}, ...changes
  };
  return {...request,review:{proposalSha256:digest(request),checks:Array(6).fill("Reviewed")}};
};
const score = (packet: Packet, usable = () => true) => assessPublicInformation(prior,packet,usable,digest);
describe("public information successor", () => {
  it("qualifies no-event only when coverage is verified", () => {
    const review = {eventConfirmed:false,qualifiedCoverage:true,contradiction:false,explicitNoEvent:false};
    expect(classifyPublicEventReview(review)).toBe("NO_EVENT_OBSERVED_QUALIFIED");
    expect(classifyPublicEventReview({...review,qualifiedCoverage:false})).toBe("COVERAGE_INCOMPLETE");
    expect(classifyPublicEventReview({...review,contradiction:true})).toBe("COVERAGE_INCOMPLETE");
  });
  it("preserves the exact numeric zero and detailed priority", () => {
    const zero = { points: 0, qualifier: "approved" };
    expect(assessPublicInformation({...prior,methodA:zero},make({candidate:1}),()=>true,digest).selected).toBe(zero);
    expect(assessPublicInformation({...prior,detailed:zero,methodA:{points:1}},make(),()=>true,digest).selected).toBe(zero);
  });
  it("uses eligible latest evidence and rejects cutoff leakage or adverse continuity", () => {
    expect(score(make()).continuedApplicability).toBe(true);
    expect(score(make(),()=>false).continuedApplicability).toBe(false);
    const adverse = score(make({materialReversal:evidence}));
    expect(adverse.continuedApplicability).toBe(false);
    expect(adverse.gaps).toContain("MATERIAL_BAND_REVERSAL");
    expect(score(make({candidate:0})).gaps).toContain("AFFIRMATIVE_WEAK_DISCIPLINE_REQUIRED");
  });
  it("retains formal and non-retroactive restrictions", () => {
    expect(score(make({purpose:"FORMAL"})).gaps).toContain("RESEARCH_SCOPE_REQUIRED");
    expect(score(make({approvedPredecessor:true})).gaps).toContain("NON_RETROACTIVE_APPROVED_PREDECESSOR");
  });
  it("distinguishes emerging monitoring from band-reversing and missing-only risk", () => {
    const channels = RISK_CHANNELS.map(channel=>({channel,
      disposition:channel==="regulatory"?"MATERIAL_RISK_OBSERVED" as const:"EMERGING_RISK_MONITOR" as const,
      evidence,lossMechanism:"Defined",exposure:"Reviewed",materiality:"Explained",mitigation:"Reported",
      controlLimitation:"Effectiveness unknown",counterevidence:"Reviewed",owner:"RG-RISK",
      freshness:"2026-09-30",trigger:"Material incident"}));
    const packet = make({rubric:"RG-RISK",candidate:2,channels,mitigationEvidence:evidence});
    expect(score(packet).selected).toMatchObject({points:2,formalResidualRisk:"NOT_RATED",publicationAuthorized:false});
    expect(score(make({rubric:"RG-RISK",candidate:2,channels:[]})).selected).toBeNull();
    expect(score(make({rubric:"RG-RISK",candidate:2,channels:channels.map((c,i)=>i===1?
      {...c,disposition:"MATERIAL_UNCERTAINTY"}:c),mitigationEvidence:evidence})).selected).toBeNull();
  });
});
