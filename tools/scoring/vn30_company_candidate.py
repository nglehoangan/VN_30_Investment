"""Prepare an exact, non-publishable Company candidate from verified proposals."""

from hashlib import sha256
import json

from tools.maintenance.common import digest_json
from tools.scoring.annual_reassessment import financial_reporting_plan
from tools.scoring.delegated_approval import require
from tools.scoring.vn30_personal_stages import read_pin
from tools.scoring.wp5_bank_host import ROOT, pin


def prepare(activation, proposal, review_path, verified_review):
    raw = review_path.read_bytes()
    require(sha256(raw).hexdigest() == verified_review["sha256"], "COMPANY_PREVIEW_REVIEW_CHANGED")
    review = json.loads(raw)
    bundle = read_pin(proposal["exactProposalSubject"])
    identity = bundle["identity"]
    execution_pins = [row["execution"] for row in bundle["rows"].values()
                      if row["kind"] == "WP5_V30_ISOLATED_NATIVE"]
    require(execution_pins and all(item == execution_pins[0] for item in execution_pins),
            "COMPANY_PREVIEW_VALUATION_TRACE_SCOPE")
    execution = read_pin(execution_pins[0])
    trace = execution["trace"]
    events = [event for entry in trace["checkpoints"] for event in entry["events"]]
    for event in events:
        pin(ROOT, event["source"])
    plan = financial_reporting_plan(
        {**identity, "referenceDate": identity["cutoff"]},
        {"ticker": identity["ticker"], "sector": identity["sector"],
         "cutoff": identity["cutoff"], "events": events},
    )
    require(plan["baseline"] == trace["baseline"] and
            len(plan["checkpoints"]) == len(trace["checkpoints"]) and
            all(all(entry.get(key) == value for key, value in planned.items())
                for planned, entry in zip(plan["checkpoints"], trace["checkpoints"])),
            "COMPANY_PREVIEW_RETAINED_PLAN_DRIFT")
    uncovered = {}
    for entry in trace["checkpoints"]:
        rows = {row["rubric"]: row for row in entry["rows"]}
        missing = [rubric for rubric in entry["rubrics"]
                   if rows[rubric]["current"]["status"] == "OUTSIDE_WP5_SCOPE"]
        if missing:
            uncovered[entry["date"]] = missing
    rows = review["rows"]
    points = sum(row["points"] for row in rows.values())
    weight = sum(row["weight"] for row in rows.values())
    require(points == proposal["proposedPoints"] and weight == proposal["ratedWeight"],
            "COMPANY_PREVIEW_PROPOSAL_TOTAL")
    candidate = {
        "contract": "vn30-company-publication-preview-v1", "state": "PROVISIONAL_CANDIDATE_ONLY",
        "identity": identity, "reviewSha256": verified_review["sha256"], "proposedRows": rows,
        "proposedPoints": points, "proposedRatedWeight": weight,
        "effectivePoints": None, "officialScore": None, "publicationAuthorized": False,
        "investmentActionability": "BLOCKED", "historicalPit": "BLOCKED",
        "historicalOpen": review["historicalOpen"],
        "juneConsolidatedCARCET1": review["juneConsolidatedCARCET1"],
        "destination": activation["subject"]["scope"]["destination"],
    }
    return {
        "mixedLineage": {"state": "VERIFIED_PROVISIONAL", "proposalSubject": proposal["exactProposalSubject"],
                         "reviewSources": review["sources"]},
        "financialReporting": {
            "state": "RETAINED_WP5_PLAN_VERIFIED", "plan": plan, "retainedExecution": execution_pins[0],
            "requiredHistoricalRowsOutsideRetainedTrace": uncovered,
            "acceptedPredecessorsVerified": False, "trustedProductionReceiptIssued": False,
        },
        "effectiveScoreCandidate": {"state": "PROVISIONAL", "pointsIfAdmitted": points, "weightIfAdmitted": weight},
        "companyAndPublicationPreview": candidate, "previewHash": digest_json(candidate),
    }
