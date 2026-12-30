"""Staged VCB snapshot projection. No signer, admission, publication or registration."""
import json
from hashlib import sha256
from tools.scoring.vn30_company_assessment import check_lifecycle
from tools.scoring.vn30_research_worker import aggregate
from tools.scoring.vn30_current_snapshot import ROOT, require

CONTRACT = "vcb-effective-snapshot-preview-v2"
REVIEW = "outputs/vn30-rollout/acceptance/resume-20261229/VCB/applicability-review.json"
REVIEW_HASH = "1eeee9436bd4344494b273426744debb76db54daaf03635e8d9c7e52cda8a46b"
BASE = "docs/maintenance/vcb-20261130/research/fy2025-effective/"
RECEIPT = "4bef9189c2235afd1191b421dea1cb543785d1e50a1a4774120fbcdaeeb3bbc8"


def _read(path, expected):
    raw = (ROOT / path).read_bytes()
    require(sha256(raw).hexdigest() == expected, "SNAPSHOT_V2_PIN:" + path)
    return json.loads(raw)


def _project(item, history, finding, cutoff):
    points, weight = item["points"], item["weight"]
    require(item["status"] == "PROVISIONAL" and type(points) is int and
            type(weight) is int and 0 <= points <= weight, "SNAPSHOT_V2_RANGE")
    inherited = item["origin"] == "LATEST_VALID_HISTORICAL_ASSESSMENT"
    require(inherited == (history is not None) == (finding is not None), "SNAPSHOT_V2_SOURCE")
    row = dict(id=item["id"], category=item["id"].split("-")[0], max=weight,
               effectivePoints=points, directCurrentPoints=None if inherited else points,
               status="PROVISIONAL" if inherited else "PROVISIONAL_CURRENT",
               basis="INHERITED" if inherited else "DIRECT_CUTOFF", assessmentCutoff=cutoff,
               historicalOrigin=None, applicability=None, evidence=item)
    if inherited:
        origin = history["underlyingAssessmentCutoff"]
        review = history["applicabilityReview"]
        require(history["id"] == finding["id"] == row["id"] and
                history["basis"] == item["origin"] and history["validity"] == "PROVISIONAL" and
                history["currentReassessmentPoints"] is finding["currentReassessmentPoints"] is None and
                history["points"] == history["historicalAssessmentPoints"] ==
                history["latestEligiblePoints"] == finding["historicalPoints"] == points and
                origin == finding["baseline"] == history["latestEligibleCutoff"] and
                history["reviewCutoff"] == review["reviewThrough"] == cutoff and
                history["updateStatus"] == finding["status"] == review["status"] == "MATERIAL_REVIEW_PENDING"
                and review["applicable"] is True and review["refs"] and review["validUntil"] >= cutoff,
                "SNAPSHOT_V2_APPLICABILITY")
        row.update(historicalOrigin=origin, applicability=review, independentAnalysis=finding,
                   effectiveLineage=history)
        check_lifecycle(row, cutoff)
    return row


def _backfill(rows, subject):
    """Resolve the two same-cutoff decision links. Never infer current basis from a point alone."""
    root = "docs/maintenance/vcb-20261130/research/exec-531777fb479d96fa2354e7e0/"
    five = root + "five-final/"
    second = _read(five + "OWNER_PARTIAL_CLOSURE_ACCEPTANCE.json", subject["priorReceipt"])
    closure = _read(five + second["candidate"], second["candidateSha256"])
    first = _read(root + "OWNER_RESEARCH_ACCEPTANCE.json", second["priorReceipt"])
    baseline = _read(root + first["scorecard"], first["scorecardSha256"])
    require(second["candidateSha256"] == subject["prior"] and
            all((x["ticker"], x["cutoff"]) == (subject["ticker"], subject["cutoff"])
                for x in (first, second, baseline, closure)), "SNAPSHOT_V2_PREDECESSOR")
    prior = {i["id"]: i for i in closure["rows"]}
    initial = {i["id"]: i for i in baseline["rows"]}
    for row in rows:
        item = row["evidence"]
        if item["origin"] == "LATEST_VALID_HISTORICAL_ASSESSMENT":
            continue
        if item["origin"] == "CURRENT_DIRECT_RESEARCH":
            require(row["id"] == "CA-REINV", "SNAPSHOT_V2_CURRENT")
            continue
        require(prior[row["id"]] == item, "SNAPSHOT_V2_ROW_DRIFT")
        if item["origin"] == "ACCEPTED_BASELINE":
            source = initial[row["id"]]
            require(source["status"] == "PROVISIONAL_RESEARCH" and
                    source["weight"] == row["max"] and source["researchPoints"] == row["effectivePoints"],
                    "SNAPSHOT_V2_BASELINE_ROW")
            row["effectiveLineage"] = source
        else:
            require(item["origin"] == "REVIEWED_CANDIDATE", "SNAPSHOT_V2_UNKNOWN_ORIGIN")
    return {root + first["scorecard"]: first["scorecardSha256"],
            five + second["candidate"]: second["candidateSha256"],
            root + "OWNER_RESEARCH_ACCEPTANCE.json": second["priorReceipt"],
            five + "OWNER_PARTIAL_CLOSURE_ACCEPTANCE.json": subject["priorReceipt"]}


def prepare():
    review = _read(REVIEW, REVIEW_HASH)
    for path, digest in review["sha256"].items():
        require(sha256((ROOT / path).read_bytes()).hexdigest() == digest, "SNAPSHOT_V2_REVIEW_DRIFT")
    receipt = _read(BASE + "OWNER_RESEARCH_ACCEPTANCE.json", RECEIPT)
    subject = _read(BASE + receipt["subject"], receipt["subjectSha256"])
    paper = _read(BASE + receipt["candidate"], receipt["candidateSha256"])
    cutoff = receipt["cutoff"]
    require(receipt["scope"] == "RESEARCH_ONLY" and receipt["validThrough"] >= cutoff and
            all(subject[k] == review[k] for k in ("ticker", "securityId", "universe", "cutoff")),
            "SNAPSHOT_V2_SCOPE")
    history = {r["id"]: r for r in paper["effective"] if r["basis"] == "LATEST_VALID_HISTORICAL_ASSESSMENT"}
    findings = {r["id"]: r for r in review["findings"]}
    require(history.keys() == findings.keys() == {"CA-DIL", "CA-PSV"}, "SNAPSHOT_V2_REVIEW")
    rows = [_project(i, history.get(i["id"]), findings.get(i["id"]), cutoff) for i in subject["rows"]]
    chain = _backfill(rows, subject)
    for row in rows:
        source = row.get("effectiveLineage", row["evidence"])
        if row["id"] == "CA-REINV":
            source = next(i for i in paper["effective"] if i["id"] == row["id"])
            require(source["points"] == row["directCurrentPoints"] and source["reviewCutoff"] == cutoff
                    and source["basis"] == "CURRENT_DIRECT_RESEARCH", "SNAPSHOT_V2_REINV")
            row["effectiveLineage"] = source
        row["confidence"] = source.get("confidence", source.get("confidenceDimensions"))
        row["methodology"] = source.get("method") or "See pinned research lineage"
        row["limitations"] = [source.get("basis"), "Provisional research only"]
        if row["historicalOrigin"]:
            row["limitations"].append(row["independentAnalysis"]["conclusion"])
    groups, total, categories = aggregate(rows, financial=True)
    require(total == receipt["assessedPoints"] and groups["confirmedCurrent"]["count"] == 0 and
            groups["provisional"]["count"] == 2, "SNAPSHOT_V2_TOTAL")
    return dict(contract=CONTRACT, identity={k: review[k] for k in
                ("ticker", "cutoff", "securityId", "sector", "universe")},
                researchReceipt=RECEIPT, reviewHash=REVIEW_HASH, evidence={**chain, **review["sha256"]},
                coverage=groups, categories=[dict(id=k, **v) for k, v in categories.items()],
                rubrics=rows, researchEffectiveScore=total,
                confirmedCurrentScore=None, companyAssessmentScore=None, publicationAuthorized=False,
                formalAdmissionGranted=False, historicalPitEligible=False, investmentActionability="BLOCKED")


def bind_financial_execution(identity, financial_pin):
    """Strict native replay before the Company preview can be submitted for review."""
    from tools.scoring.annual_reassessment import require_financial_execution
    projection = prepare()
    scope = projection["identity"]
    require(all(identity[k] == scope[k] for k in ("ticker", "sector", "cutoff")) and
            identity["universe"]["version"] == scope["universe"], "SNAPSHOT_V2_FR_SCOPE")
    trace = require_financial_execution(identity, financial_pin)
    require(trace["subject"]["securityId"] == scope["securityId"], "SNAPSHOT_V2_SECURITY")
    verified = {r["rubric"]: r for r in trace["rows"]}
    require(len(verified) == len(trace["rows"]) == 23, "SNAPSHOT_V2_FR_COUNT")
    for row in projection["rubrics"]:
        result = verified[row["id"]]
        eff = result["effective"]
        inherited = row["basis"] == "INHERITED"
        require(result["weight"] == row["max"] and eff and eff["basis"] == ("INHERITED" if inherited else "PROVISIONAL")
                and eff["original"]["points"] == row["effectivePoints"]
                and eff["original"]["cutoff"] == (row["historicalOrigin"] or scope["cutoff"])
                and (not inherited or result["historicalApplicability"][-1] ==
                     {"id": eff["original"]["id"], "reason": "APPLICABLE"}),
                "SNAPSHOT_V2_FR_LINEAGE")
        row["nativeExecution"] = result
    return {**projection, "financialExecution": financial_pin, "reviewRequired": True}


if __name__ == "__main__":
    print(json.dumps(prepare(), ensure_ascii=False, sort_keys=True))
