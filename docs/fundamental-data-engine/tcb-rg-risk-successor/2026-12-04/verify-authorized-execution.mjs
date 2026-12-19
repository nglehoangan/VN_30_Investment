import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync, realpathSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const root = fileURLToPath(new URL("../../../../", import.meta.url));
const fromHere = name => fileURLToPath(new URL(name, import.meta.url));
const sha = raw => createHash("sha256").update(raw).digest("hex");
const read = path => JSON.parse(readFileSync(resolve(root, path)));
const pinned = ({ path, sha256 }) => {
  const raw = readFileSync(resolve(root, path));
  assert.equal(sha(raw), sha256, path);
  return JSON.parse(raw);
};
const vr = createRequire(realpathSync(resolve(root, "node_modules/vitest/package.json")));
const vite = createRequire(vr.resolve("vite/package.json"));
const { createJiti } = await import(pathToFileURL(vite.resolve("jiti")).href);
const jiti = createJiti(import.meta.url, { alias: { "@": resolve(root, "src") }, fsCache: false });
const load = path => jiti.import(resolve(root, "src", path));
const { snapshotHash: digest } = await load("infrastructure/fundamentals/snapshot-hash.ts");
const { bankRiskFreshnessTrust } = await load("infrastructure/source-admission/bank-risk-freshness-authority.ts");
const { evaluateRiskGovernance } = await load("domain/current-scoring/risk-governance-research.ts");
const { resolveBankRiskFreshnessCarry } = await load("domain/current-scoring/bank-risk-freshness-carry.ts");
const revision = process.argv[2] === "--revision-1";
const suffix = revision ? "_REV1" : "";
const request = read(fromHere(`TCB_RG_RISK_EXECUTION_AUTHORIZATION_REQUEST${suffix}.json`));
const run = read(fromHere(`TCB_RG_RISK_EXECUTION_AUTHORITY_BINDING${suffix}.json`));
const originalRequest = revision ? pinned(request.previousRequest) : request;
const grant = pinned(run.grant);
assert.equal(digest(request.payload), request.executionSubject);
assert.equal(grant.subject, request.executionSubject);
assert.deepEqual(grant.payload, request.payload);
assert.equal(readFileSync(resolve(root, grant.ownerDirection.path), "utf8").replaceAll("`", "").trim(),
  request.ownerStatement);
assert.equal(sha(readFileSync(resolve(root, grant.ownerDirection.path))), grant.ownerDirection.sha256);
assert.equal(pinned(run.registry).entries.filter(x => x.kind === "execution").length, 1);
const trust = bankRiskFreshnessTrust(root, run.registry, () => false);
const { scope, manifest, executable, registration } = grant.payload;
assert.ok(trust.registeredAt("registration", registration));
assert.equal(trust.registeredAt("execution", grant.subject), grant.recordedAt);

const source = pinned(request.manifest);
const reviewerPacket = pinned(originalRequest.reviewPacket);
const revisedReview = revision ? pinned(request.revisionPacket) : null;
if (revisedReview) {
  assert.deepEqual(revisedReview.previousPreparedPacket, originalRequest.reviewPacket);
  assert.deepEqual(revisedReview.manifest, request.manifest);
  assert.equal(revisedReview.executionSubject, grant.subject);
  assert.equal(trust.registeredAt("execution", originalRequest.executionSubject), null);
}
const accepted = pinned(originalRequest.predecessor.receipt);
assert.equal(digest(pinned(accepted.candidate).candidate), originalRequest.predecessor.canonicalHash);
pinned(source.sourceArtifacts.issuerReadback);
const wr01 = pinned(source.sourceArtifacts.acceptedWR01);
pinned(wr01.result);
pinned(wr01.executionAuthorization);
const original = pinned(source.sourceArtifacts.originalRiskPacketCarrier).candidate.inputs;
const bounded = pinned(source.sourceArtifacts.boundedRiskAndPA05Carrier).candidate;
const confirmation = pinned(originalRequest.annualReceipt);
assert.equal(digest(original.riskHistorical), confirmation.evidence.packetSha256);
assert.equal(digest(original.riskCurrent), source.inputs.directPacketSha256);
assert.equal(digest(bounded.packets.riskPA), source.inputs.pa05PacketSha256);
// Mechanical manifest binding for the isolated current probe only. This grants no independent review status.
const currentFreeze = { ...original.freeze, sha256: manifest };
const historicalFreeze = { ...original.freeze, cutoff: confirmation.economicCutoff };
const currentPacket = structuredClone(original.riskCurrent);
currentPacket.initial.freeze = manifest;
for (const key of ["initialReview", "finalReview"]) {
  currentPacket[key].freeze = manifest;
  currentPacket[key].proposal = digest(currentPacket.initial);
}
const known = (source, pointer) => original.freeze.facts.some(fact => fact.source === source && fact.pointer === pointer);
const sensitivity = { rows: [], joint: {} };
const currentInputs = [currentFreeze, currentPacket, sensitivity, digest, known];
const historicalInputs = [historicalFreeze, original.riskHistorical, sensitivity, digest, known];
const rgRisk = inputs => evaluateRiskGovernance(...inputs).find(row => row.id === scope.rubric);
const current = rgRisk(currentInputs);
const historical = rgRisk(historicalInputs);
assert.equal(digest(historical), source.annual.assessmentSha256);
assert.equal(current.points, null);
assert.deepEqual(current.routes.A.gaps, reviewerPacket.retainedResults.novemberDirect.routes.A.gaps);
assert.deepEqual(current.routes.B.gaps, reviewerPacket.retainedResults.novemberDirect.routes.B.gaps);
const result = resolveBankRiskFreshnessCarry(currentInputs, historicalInputs, {
  scope, manifest, executable, evaluatedAt: run.evaluatedAt, pa05: bounded.packets.riskPA,
  reasoned: reviewerPacket.retainedResults.reasoned,
  annual: {
    scope: { ...scope, cutoff: confirmation.economicCutoff },
    assessment: digest(historical), evidence: historicalFreeze.sha256,
    methodology: "wp6-risk-governance-research-v1.0.0", executable: confirmation.evidence.executable.sha256,
    approvedAt: source.annual.approvedAt, period: confirmation.period, status: confirmation.status,
  },
  review: {
    analyst: "TCB research preparation", reviewer: (revisedReview ?? reviewerPacket.review).reviewer,
    reviewedAt: (revisedReview ?? reviewerPacket.review).reviewedAt,
    validUntil: (revisedReview ?? reviewerPacket.review).validUntil,
    revision: (revisedReview ?? reviewerPacket.review).revision, dimensions: [], blockers: [], controls: [], adverse: [],
  },
}, trust);
assert.equal(result.freshnessGap, "INVALID_FRESHNESS_PACKET");
assert.equal(result.currentReassessmentPoints, null);
assert.equal(result.points, null);
assert.equal(result.lifecycle, "CURRENT_N/R");
console.log(JSON.stringify({
  status: "AUTHORIZED_EXECUTION_BLOCKED_AT_ELIGIBILITY",
  subject: grant.subject, registeredAt: trust.registeredAt("registration", registration),
  grantedAt: grant.recordedAt, evaluatedAt: run.evaluatedAt, direct: {
    points: current.points, methodAGaps: current.routes.A.gaps, detailedGaps: current.routes.B.gaps,
  }, historical: { points: historical.points, confidence: historical.confidence.total },
  retainedPA05: reviewerPacket.retainedResults.pa05, successorPA05Executed: false,
  effectivePoints: result.points, validatorGap: result.freshnessGap,
  firstRejectedField: "review.reviewedAt",
  unresolved: revisedReview ? [
    "Signed independent decision and authenticated revision lineage unavailable",
    "Historical approval and key source receipts lack supported precision; first-public dates unresolved",
    "Enterprise control-population comparability unverified",
    "Incremental depository conflict and ecosystem exposure remain unbounded",
    "Evidence-backed validity horizon remains unset",
  ] : reviewerPacket.review.blockedBy, successorCandidate: null,
  acceptedPredecessor: { canonicalHash: accepted.candidate.canonicalHash, coverage: accepted.coverage },
}, null, 2));
