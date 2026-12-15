"""Registered Current Snapshot publication using the existing Company tables."""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
from urllib.request import urlopen

from tools.maintenance.common import digest_json, require_ticker
from tools.scoring import vn30_company_assessment_release as company
from tools.scoring import vn30_personal_owner_user as owner
from tools.scoring import vn30_user_snapshot_successor as successor
from tools.scoring.delegated_approval import require
from tools.scoring.wp5_bank_host import ROOT, pin

RELEASE = "vn30-current-snapshot-company-release-v1"
OPERATIONS = {"MATERIALIZE_COMPANY_ASSESSMENT", "PUBLISH_COMPANY_ASSESSMENT", "VERIFY_PUBLICATION_READBACK"}
PRODUCTION = ROOT / "data/vn30.sqlite"
PRODUCTION_KEY = "e7c12938eaf43333f45de3f09347c15cd0d3708c3ebb22ec9147d0f3c6cca542"
REGISTRATION_OPERATION = "ACTIVATE_PERSONAL_OWNER_USER"


def production_entry_path(ticker):
    return owner.STORE / f"snapshot-release-{require_ticker(ticker)}.json"



def configured_entry(ticker):
    path = os.environ.get("VN30_SNAPSHOT_RELEASE_REGISTRY")
    expected = os.environ.get("VN30_SNAPSHOT_RELEASE_REGISTRY_SHA256")
    if path is None and expected is None:
        registered = production_entry_path(ticker)
        if not os.path.lexists(registered):
            return None
        owner.check_private(owner.STORE, directory=True)
        owner.check_private(registered)
        entry = json.loads(registered.read_bytes())
        require(entry["registration"]["environment"] == "PRODUCTION"
                and entry["registration"]["identity"]["ticker"] == ticker, "SNAPSHOT_PRODUCTION_REGISTRY_SCOPE")
        return entry
    require(path and expected, "SNAPSHOT_RELEASE_REGISTRY_REQUIRED")
    raw = Path(path).read_bytes()
    require(owner.digest(raw) == expected, "SNAPSHOT_RELEASE_REGISTRY_DRIFT")
    registry = json.loads(raw)
    require(registry["contract"] == RELEASE, "SNAPSHOT_RELEASE_REGISTRY_CONTRACT")
    matches = [entry for entry in registry["entries"] if entry["registration"]["identity"]["ticker"] == ticker]
    require(len(matches) <= 1, "SNAPSHOT_RELEASE_AMBIGUOUS")
    require(all(entry["registration"]["environment"] == "ISOLATED_FIXTURE" for entry in registry["entries"]),
            "SNAPSHOT_FIXTURE_REGISTRY_SCOPE")
    return matches[0] if matches else None


def authorize(entry, database):
    registration = entry["registration"]
    require(registration["contract"] == RELEASE, "SNAPSHOT_RELEASE_REGISTRATION")
    database = Path(database)
    require(database == database.resolve() and database.is_file() and database.stat().st_nlink == 1
            and str(database) == registration["destination"], "SNAPSHOT_RELEASE_DESTINATION")
    store = Path(registration["approvalStore"])
    if registration["environment"] == "PRODUCTION":
        require(database == PRODUCTION and store == owner.STORE
                and registration["credentialPublicKeySha256"] == PRODUCTION_KEY
                and registration["websiteOrigin"] == "http://127.0.0.1:3000",
                "SNAPSHOT_PRODUCTION_SCOPE")
    else:
        require(registration["environment"] == "ISOLATED_FIXTURE"
                and database.is_relative_to(Path("/private/tmp"))
                and store.is_relative_to(database.parent)
                and database != PRODUCTION and not database.samefile(PRODUCTION),
                "SNAPSHOT_ISOLATED_SCOPE")

    candidate = json.loads(pin(ROOT, registration["candidate"])[1])
    review = json.loads(pin(ROOT, registration["review"])[1])
    require(registration["publishedContract"] == company.PUBLICATION
            and registration["review"]["sha256"] == candidate["reviewSha256"]
            and registration["releaseExecutable"] in registration["executablePins"]
            and pin(ROOT, registration["releaseExecutable"])[0] == Path(__file__).resolve(),
            "SNAPSHOT_RELEASE_EXECUTABLE_OR_REVIEW_SCOPE")
    subject_path, _ = pin(ROOT, entry["approvalSubject"])
    native_registration = {
        "profile": successor.PROFILE, "identity": registration["identity"],
        "destination": str(database), "candidateSha256": registration["candidateSha256"],
        "credentialPublicKeySha256": registration["credentialPublicKeySha256"],
        "successorExecutable": registration["successorExecutable"],
        "releaseRegistrationSha256": digest_json(registration),
    }
    approval = successor.authorize(native_registration, subject_path, entry["approvalId"], candidate, store=store)
    subject = approval["subject"]
    require(OPERATIONS <= set(subject["operations"]) and
            subject["executablePins"] == registration["executablePins"],
            "SNAPSHOT_RELEASE_OPERATION_OR_EXECUTABLE_SCOPE")
    if registration["environment"] == "PRODUCTION":
        require(REGISTRATION_OPERATION in subject["operations"], "SNAPSHOT_PRODUCTION_REGISTRATION_AUTHORITY")
    return native_registration, subject_path, candidate, review, approval


def formal_card(registration, candidate, review, approval, receipt):
    project = successor.snapshot._company_candidate(candidate, receipt)
    rows, categories = [], {}
    for row in project["candidate"]["rubrics"]:
        key = row["id"]
        reviewed = review["rows"][key]
        native = row["effectiveLineage"]["nativeLineage"]
        require(reviewed["points"] == row["effectivePoints"] and reviewed["weight"] == row["weight"]
                and reviewed["disposition"] == row["disposition"]
                and reviewed["proposalSha256"] == native.get("proposalHash", native["nativeOutputHash"]),
                "SNAPSHOT_RELEASE_REVIEW_ROW")
        rows.append({
            "id": key, "max": row["weight"], "effectivePoints": row["effectivePoints"],
            "directCurrentPoints": row["effectivePoints"], "status": "CONFIRMED_CURRENT",
            "historicalOrigin": None, "applicability": None, "methodology": native["kind"],
            "confidence": None, "limitations": [reviewed.get("rationale"),
                "CIO substantive review with limitations, Owner-attested. See linked review sources."],
            "effectiveLineage": row["effectiveLineage"],
        })
        category = key.split("-")[0]
        total = categories.setdefault(category, {"id": category, "max": 0, "points": 0})
        total["max"] += row["weight"]
        total["points"] += row["effectivePoints"]
    coverage = {"count": len(rows), "weight": sum(row["max"] for row in rows),
                "points": sum(row["effectivePoints"] for row in rows)}
    require(set(review["rows"]) == {row["id"] for row in rows}
            and coverage == {"count": review["coverage"], "weight": review["ratedWeight"],
                             "points": review["proposedPoints"]}
            and coverage["count"] == 23 and coverage["weight"] == 100,
            "SNAPSHOT_RELEASE_COVERAGE")
    lineage = digest_json(registration)
    clock = approval["approvedAt"]
    identity = candidate["identity"]
    version = "1.0.0"
    method_id = "current-snapshot-" + lineage[:24]
    methodology = {
        "methodology_id": method_id, "family": "SCORING", "semantic_version": version,
        "approval_reference": approval["subjectSha256"], "effective_date": clock[:10],
        "configuration_reference": lineage, "implementation_identity": RELEASE,
        "governing_document_reference": "VN30_CURRENT_SNAPSHOT_SCORING.md", "recorded_at": clock,
        "governance_status": "APPROVED",
        "intended_use": "PRODUCTION" if registration["environment"] == "PRODUCTION" else "TEST",
    }
    empty = {"count": 0, "points": 0, "weight": 0}
    return {
        "contract": "formal-company-assessment-v1", "scoringMode": candidate["mode"],
        "id": f"{identity['ticker'].lower()}-snapshot-{identity['cutoff']}-{approval['approvalId']}",
        "identity": identity, "calculatedAt": clock, "methodology": methodology,
        "methodologyId": method_id, "methodologyVersion": version,
        "methodologyHash": digest_json(methodology), "executablePayloadHash": lineage,
        "datasetHash": digest_json(receipt), "reviewHash": candidate["reviewSha256"],
        "formalReview": registration["review"], "formalAuthority": {"sha256": approval["subjectSha256"]},
        "reviewPolicy": {"sha256": lineage}, "reviewSources": review["sources"],
        "reviewMode": "OWNER_ATTESTED_CIO_REVIEW", "reviewDisposition": review["disposition"],
        "reviewLimitations": review["campaignV2Limitations"],
        "historicalOpen": candidate["historicalOpen"], "juneConsolidatedCARCET1": candidate["juneConsolidatedCARCET1"],
        "companyAssessmentScore": coverage["points"], "scoringValidity": "VALID",
        "investmentActionability": "BLOCKED", "historicalPIT": "BLOCKED", "rankingEligibility": "INELIGIBLE",
        "coverage": {"effective": coverage, "confirmedCurrent": coverage, "provisional": empty,
                     "genuineNR": empty, "completedAssessments": coverage["count"]},
        "categories": list(categories.values()), "rubrics": rows,
        "riskAssessment": {"stage0": "NOT_ASSESSED", "externalStage0": "NOT_ASSESSED",
                           "hardVeto": "NOT_ASSESSED", "financialSurvivability": "NOT_ASSESSED",
                           "formalResidualRisk": "NOT_ASSESSED", "analystResidualRisk": "See RG-RISK",
                           "m1Review": "NOT_ASSESSED", "unresolved": "Company Assessment only."},
    }


def execute(entry, database, *, write=False):
    registration = entry["registration"]
    native, subject_path, candidate, review, approval = authorize(entry, database)
    store = Path(registration["approvalStore"])
    receipt = successor.receipt_body(approval, candidate)
    if write:
        result = successor.run(native, subject_path, entry["approvalId"], candidate, store=store)
        require(result["receipt"] == receipt, "SNAPSHOT_RELEASE_RECEIPT_DRIFT")
    card = formal_card(registration, candidate, review, approval, receipt)
    envelope = company.publication_envelope(card, card["formalAuthority"])
    envelope.update(scoringMode=candidate["mode"], reviewDisposition=review["disposition"], historicalPIT="BLOCKED")
    target = company.catalog_tuple(card, envelope)
    with closing(company.open_db(database, write)) as db, db:
        db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
        company.check_scoring_revocation(db, card)
        company.not_revoked(db, approval["approvalId"])
        rows = company.catalog_rows(db, card)
        if not write and (not rows or rows[0][0] != card["id"]):
            return None
        if write:
            require(db.execute("PRAGMA quick_check").fetchone() == ("ok",), "SNAPSHOT_RELEASE_DB_INTEGRITY")
            if company.stored_methodology(db, card) is None:
                method = card["methodology"]
                db.execute(f"INSERT INTO methodology_record ({','.join(method)}) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                           tuple(method.values()))
            if company.score_row(db, card) is None:
                db.execute("INSERT INTO current_score_artifact VALUES (?,?,?,?,?)",
                           (card["id"], card["datasetHash"], card["reviewHash"], company.canonical(card),
                            company.digest(card)))
            if not rows or rows[0][0] != card["id"]:
                require(not rows or rows[0][4:6] < target[4:6], "SNAPSHOT_RELEASE_STALE_PUBLICATION")
                db.execute("INSERT INTO analytical_artifact (id,body,body_hash,methodology_id,as_of,calculated_at,kind) "
                           "VALUES (?,?,?,?,?,?,'SCORECARD')", target)
        require(company.catalog_rows(db, card)[0] == target and company.score_row(db, card) is not None,
                "SNAPSHOT_RELEASE_READBACK")
        # Recheck before committing. Authorizations and pins are also replayed on website reads.
        if write:
            authorize(entry, database)
    return {"card": card, "publication": envelope, "publicationHash": target[2]}


def verify_website(origin, ticker, published):
    from urllib.parse import urlsplit

    parsed = urlsplit(origin)
    require(parsed.scheme == "http" and parsed.hostname == "127.0.0.1"
            and parsed.port is not None and origin == f"http://127.0.0.1:{parsed.port}",
            "SNAPSHOT_WEBSITE_ORIGIN")
    url = f"{origin}/api/company-assessment/{require_ticker(ticker)}"
    with urlopen(url, timeout=25) as response:
        require(response.status == 200 and response.geturl() == url and json.load(response) == published,
                "SNAPSHOT_PRODUCTION_WEBSITE_READBACK")
    return "VERIFIED"


def close_production(registration, approval_subject, approval_id, identity, database):
    require(registration["environment"] == "PRODUCTION"
            and registration["identity"] == identity, "SNAPSHOT_PRODUCTION_LIFECYCLE_IDENTITY")
    entry = {"registration": registration, "approvalSubject": approval_subject, "approvalId": approval_id}
    authorize(entry, database)
    path = production_entry_path(identity["ticker"])
    owner.check_private(owner.STORE, directory=True)
    raw = owner.canonical(entry)
    try:
        owner.save(path, raw)
    except FileExistsError:
        pass
    owner.check_private(path)
    require(path.read_bytes() == raw, "SNAPSHOT_PRODUCTION_REGISTRATION_CONFLICT")
    published = execute(entry, database, write=True)
    require(execute(entry, database) == published, "SNAPSHOT_PRODUCTION_SQLITE_READBACK")
    readback = verify_website(registration["websiteOrigin"], identity["ticker"], published)
    return {"status": "PRODUCTION_CLOSED", "scorecardId": published["card"]["id"],
            "effectivePoints": published["card"]["companyAssessmentScore"],
            "publicationHash": published["publicationHash"],
            "readback": {"sqlite": "VERIFIED", "website": readback}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", required=True, choices=("read",))
    parser.add_argument("--ticker", required=True, action="append")
    parser.add_argument("--database", required=True)
    args = parser.parse_args()
    try:
        require(len(args.ticker) == 1, "EXACTLY_ONE_TICKER_REQUIRED")
        entry = configured_entry(require_ticker(args.ticker[0]))
        print(json.dumps({"registered": bool(entry), "result": execute(
            entry, args.database) if entry else None}, ensure_ascii=False))
        return 0
    except (ValueError, TypeError, KeyError, OSError, sqlite3.Error) as error:
        print(json.dumps({"status": "BLOCKED", "reason": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
