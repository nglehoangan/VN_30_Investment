"""Single-ticker lifecycle entry point with governed retained-publication replay."""
import argparse
from contextlib import closing
from hashlib import sha256
from http.client import HTTPConnection, HTTPException
import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from types import SimpleNamespace
from tempfile import gettempdir
from tools.maintenance.campaign_retention import durable_store

from tools.scoring import vn30_company_assessment_release as release
from tools.scoring import vn30_rubric_registry
from tools.scoring.delegated_approval import SCOPE
from tools.scoring.vn30_delegation_discovery import discover
from tools.scoring.vn30_delegation_operator import OperatorStore
from tools.scoring import vn30_research_readiness as research
from tools.scoring.vn30_company_assessment import ROOT
from control import Rollout, day, digest, pinned, ticker
from membership_lifecycle import resolve_universe

INDEX = ROOT / "docs/fundamental-data-engine/vn30-research-consolidation/VN30_TICKER_LIFECYCLE_INDEX.json"
STAGES = (
    "initialize", "membership", "security_sector", "delegation", "reconcile",
    "inventory", "acquire", "normalize", "annual_baseline", "incremental_assessment",
    "market", "corporate_actions", "assess",
    "effective_scores", "evidence_improvement", "challenge", "research_adoption",
    "dataset_admission", "consumer", "formal_prepare", "CA01", "register_executable",
    "CA02", "official_score", "persist_scorecard", "materialize", "qualify_release",
    "CA03", "publish", "deploy", "api_verify", "website_verify", "historical_verify",
    "database_integrity", "cleanup", "close", "report",
)


def publication(entry, database):
    if entry["adapter"] == "company_assessment":
        return release.published(release.registry_entry(entry["ticker"]), str(database))
    if entry["adapter"] == "bank_company_publication":
        sys.path.insert(0, str(ROOT / "tools/scoring"))
        from tools.scoring import bank_company_publication
        return bank_company_publication.check("read", str(database))
    raise ValueError("UNREGISTERED_PUBLICATION_ADAPTER")


def replay(entry, database, member):
    for name, pin in entry["artifacts"].items():
        try:
            pinned(ROOT, pin)
        except ValueError as error:
            raise ValueError(f"LIFECYCLE_ARTIFACT_DRIFT: {name}") from error
    result = publication(entry, database)
    if not result:
        raise ValueError("VERIFIED_PUBLICATION_REQUIRED")
    card = result["card"]
    identity = card["identity"]
    if (identity["ticker"], identity["cutoff"], identity["securityId"], identity["sector"],
            identity["universeVersion"]) != (entry["ticker"], entry["cutoff"], member["securityId"],
                                               entry["sector"], entry["universeVersion"]):
        raise ValueError("PUBLICATION_SCOPE_MISMATCH")
    if (card["id"] != entry["scorecardId"] or result["publication"]["scorecardHash"] != entry["scorecardHash"]
            or result["publicationHash"] != entry["publicationHash"]):
        raise ValueError("PUBLICATION_INDEX_MISMATCH")
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
        if db.execute("PRAGMA integrity_check").fetchall() != [("ok",)]:
            raise ValueError("DATABASE_INTEGRITY_FAILURE")
    frozen_count = 0
    if entry["ticker"] == "FPT":
        frozen = json.loads(pinned(ROOT, entry["artifacts"]["closureReceipt"]))["frozenArtifacts"]
        if len(frozen) != 25 or len({ref["path"] for ref in frozen}) != 25:
            raise ValueError("FPT_FROZEN_ARTIFACT_COUNT")
        for ref in frozen:
            pinned(ROOT, ref)
        frozen_count = len(frozen)
    return {"status": "PASS", "lifecycle": entry["lifecycle"], "card": card,
            "frozenArtifactsVerified": frozen_count,
            "publication": result["publication"], "publicationHash": result["publicationHash"],
            "databaseIntegrity": "ok", "artifacts": entry["artifacts"]}


class ReadbackFailure(ValueError):
    def __init__(self, stage, reason):
        super().__init__(reason)
        self.stage = stage


def loopback_read(port, path, stage):
    try:
        with closing(HTTPConnection("127.0.0.1", port, timeout=15)) as connection:
            connection.request("GET", path)
            response = connection.getresponse()
            body = response.read(2_000_001)
            if response.status != 200 or len(body) > 2_000_000:
                raise ReadbackFailure(stage, f"HTTP_READBACK_FAILURE: {path} ({response.status})")
    except (OSError, HTTPException) as error:
        raise ReadbackFailure(stage, f"HTTP_READBACK_UNAVAILABLE: {path}: {error}") from error
    return body, {"path": path, "status": 200, "sha256": sha256(body).hexdigest()}


def verify_http(port, entry, replayed):
    symbol = entry["ticker"]
    card = replayed["card"]
    api, api_receipt = loopback_read(port, f"/api/company-assessment/{symbol}", "api_verify")
    try:
        content = json.loads(api)
    except (UnicodeError, json.JSONDecodeError) as error:
        raise ReadbackFailure("api_verify", "PUBLICATION_API_INVALID_JSON") from error
    if content != {key: replayed[key] for key in ("card", "publication", "publicationHash")}:
        raise ReadbackFailure("api_verify", "PUBLICATION_API_READBACK_MISMATCH")
    page, website_receipt = loopback_read(port, f"/company-assessment/{symbol}", "website_verify")
    text = re.sub(r"<!--.*?-->", "", page.decode(), flags=re.S)
    if (f"<h1>{symbol} — Company Assessment Score</h1>" not in text
            or f"<strong>{card['companyAssessmentScore']}/100</strong>" not in text
            or card["identity"]["cutoff"] not in text):
        raise ReadbackFailure("website_verify", "PUBLICATION_WEBSITE_READBACK_MISMATCH")
    result = {"api": api_receipt, "website": website_receipt}
    if symbol == "ACB":
        legacy = json.loads(pinned(ROOT, entry["artifacts"]["historicalRelease"]))["published"]["id"]
        page, historical_receipt = loopback_read(port, "/acb-scoring", "historical_verify")
        if f'href="/scoring/{legacy}">Published V4 scorecard</a>'.encode() not in page:
            raise ReadbackFailure("historical_verify", "HISTORICAL_WEBSITE_READBACK_MISMATCH")
        result["historical"] = historical_receipt
    return result


def codex_handoff(result, store, symbol):
    phase = result["status"]
    if phase not in ("AWAITING_ANALYST", "AWAITING_REVIEWER", "REVIEW_CHALLENGE_RECORDED"):
        return None
    execution = result["executionId"]
    if not re.fullmatch(r"exec-[a-f0-9]{24}", execution):
        raise ValueError("INVALID_WR01_EXECUTION_ID")
    home = Path(store).resolve() / "executions" / symbol / execution
    dispatch = json.loads((home / "DISPATCH.json").read_text())
    if digest(dispatch) != result["dispatchHash"] or dispatch["identity"]["ticker"] != symbol:
        raise ValueError("WR01_DISPATCH_HASH_MISMATCH")
    freeze = json.loads(pinned(ROOT, dispatch["freeze"]))
    if freeze["identity"] != dispatch["identity"]:
        raise ValueError("WR01_FREEZE_SCOPE_MISMATCH")
    reviewing = phase == "AWAITING_REVIEWER"
    submission = {
        "contract": "vn30-wr01-review-v1" if reviewing else "vn30-wr01-analyst-v1",
        "dispatchHash": result["dispatchHash"], "identity": dispatch["identity"],
        "author": dispatch["reviewer"] if reviewing else dispatch["analyst"],
    }
    if reviewing:
        submission["analystHash"] = result["analystHash"]
    elif phase == "REVIEW_CHALLENGE_RECORDED":
        challenge = json.loads((home / "CHALLENGE.json").read_text())
        submission["supersedes"] = challenge["analystHash"]
    from tools.scoring.vn30_wr01_native import draft_rows

    native_results = dispatch.get("nativeResults", {})
    native_drafts = {} if reviewing else draft_rows(native_results, dispatch["alternateRoutes"])
    native_header = None
    if phase == "AWAITING_ANALYST" and set(native_drafts) == set(dispatch["rubricIds"]):
        native_header = {**submission, "contract": "vn30-wr01-native-judgments-v1",
                         "judgments": {key: {field: item[field] for field in ("inputHash", "outputHash")}
                                       for key, item in native_results.items()}}
    return {"contract": "vn30-codex-handoff-v1", "phase": phase, "rubrics": dispatch["rubricIds"],
            "dispatch": dispatch, "evidence": freeze, "submissionHeader": submission,
            "submitFlag": "--reviewer" if reviewing else "--analyst",
            "independentReviewClaimed": False, "nativeDraftRows": native_drafts,
            "nativeJudgmentHeader": native_header,
            "completionInstructions": "Run FR01–FR12 automatically. Reuse the accepted baseline or assess missing "
            "rows at disclosure, process changes chronologically, prefer current numbers including zero, "
            "and document inheritance or its exact blocker for each unresolved row. "
            "Annual Baseline First is mandatory: establish or reuse the latest eligible audited annual baseline "
            "for all 23 rubrics before any cutoff-specific reassessment. Resolve or document every annual rubric "
            "disposition, then process intermediate disclosures chronologically and reassess affected rubrics only. "
            "Return annual baseline, direct current, inherited, intermediate and final Effective Score fields separately. "
            "Check every eligible native, alternate and historical route against "
            "the pinned dispatch. Record results, evidence, unused-route reasons and residual dependencies. "
            "Missing execution, simulated packets and readiness never establish economic N/R."}


def research_arguments(args, universe, symbol, cutoff):
    if args.research_mode is None:
        raise ValueError("EXPLICIT_RESEARCH_MODE_REQUIRED")
    if not args.research_authorization or not args.store:
        raise ValueError("REGISTERED_RESEARCH_GRANT_AND_ISOLATED_STORE_REQUIRED")
    if args.research_result_readback and (args.analyst or args.reviewer):
        raise ValueError("READBACK_WITH_SUBMISSION_DENIED")
    if args.mode == "new" and args.research_mode != "full":
        raise ValueError("NEW_LIFECYCLE_REQUIRES_FULL_RESEARCH_MODE")
    if args.mode == "incremental" and args.research_mode != "incremental":
        raise ValueError("INCREMENTAL_LIFECYCLE_REQUIRES_INCREMENTAL_RESEARCH_MODE")
    mode = ("full-research-assessment" if args.research_mode == "full"
            else "incremental-research-assessment")
    return SimpleNamespace(
        ticker=[symbol], cutoff=cutoff, universe_version=universe.pin["version"], mode=mode,
        sector=args.sector, methodology_version=research.METHOD, authorization=args.research_authorization,
        store=args.store, analyst=args.analyst, reviewer=args.reviewer,
        result_readback=args.research_result_readback,
    )


def auto_context(args, report, universe):
    configured = os.environ.get("VN30_OPERATOR_STORE") or args.isolated_operator_store
    executor = os.environ.get("VN30_DELEGATION_EXECUTOR") or args.isolated_executor
    resolution = {"mode": "auto", "status": "OPERATOR_STORE_NOT_CONFIGURED"}
    report["delegationResolution"] = resolution
    operator = None
    if configured:
        try:
            candidate = OperatorStore(configured)
            # Verify directory enumeration even when no qualified subject exists yet.
            list(candidate.directory.iterdir())
            operator = candidate
            resolution["status"] = ("AWAITING_QUALIFIED_STAGE_SUBJECT" if executor
                                    else "EXECUTOR_NOT_CONFIGURED")
        except (OSError, ValueError) as error:
            resolution.update(status="OPERATOR_STORE_UNAVAILABLE", reason=str(error))

    def select(scope, security_id, operations, methodology, criteria, checkpoint):
        exact_scope = {key: scope[key] for key in SCOPE}
        subject = {key: scope[key] for key in ("subjectId", "subjectHash")}
        if operator is None or not executor:
            decision = resolution | {
                "scope": exact_scope, "securityId": security_id, "executor": executor,
                "requiredOperations": sorted(operations), "methodology": methodology,
                "criteria": criteria, "checkpoint": checkpoint,
            }
        else:
            decision = discover(operator, universe=universe, security_id=security_id,
                                scope=exact_scope, executor=executor, operations=operations,
                                methodology=methodology, criteria=criteria, checkpoint=checkpoint)
        decision["subject"] = subject
        proposal_statuses = {"NO_MATCH", "OPERATOR_STORE_NOT_CONFIGURED", "OPERATOR_STORE_UNAVAILABLE"}
        if executor and not checkpoint and decision["status"] in proposal_statuses:
            decision["unsignedProposal"] = {
                "contract": "vn30-owner-delegation-v1", "id": None,
                "ownerAuthorizationReference": None, "executor": executor, "scope": decision["scope"],
                "allowedOperations": decision["requiredOperations"], "forbiddenOperations": [],
                "acceptanceCriteriaVersion": criteria, "methodologyVersions": [methodology],
                "revoked": False, "maximumRetries": 0,
                "materialChangePolicy": "EXACT_SUBJECT_REVALIDATION_REQUIRED",
                "validFrom": None, "expiresAt": None,
            }
        report["delegationResolution"] = decision
        if decision["status"] != "SELECTED":
            raise ValueError(decision["status"])
        report["delegationId"] = decision["delegationId"]
        return decision

    return operator, executor, select


def resume_personal_owner(args, report, *, universe, member, symbol, cutoff, indexed_entry):
    """Resolve the verified local Owner lane before the external operator lane."""
    from datetime import datetime
    from zoneinfo import ZoneInfo

    from tools.scoring import vn30_personal_host as host
    from tools.scoring.vn30_goal import qualified_sector

    if (not args.personal_owner_subject or not args.personal_owner_approval or
            args.mode != "resume" or args.delegation != "auto" or args.dry_run or
            args.safe_retry or any((args.research_authorization, args.research_mode,
                args.research_result_readback, args.store, args.sector, args.analyst,
                args.reviewer, args.standing_subject, args.formal_lineage, args.signed_review,
                args.reviewer_public_key, args.isolated_release_entry,
                args.isolated_operator_store, args.isolated_executor, args.verify_port))):
        raise ValueError("PERSONAL_OWNER_EXACT_RESUME_OPTIONS_REQUIRED")
    if indexed_entry:
        raise ValueError("FROZEN_LIFECYCLE_REQUIRES_SEPARATE_REASSESSMENT_CAMPAIGN")
    activation = host.active(args.personal_owner_subject, args.personal_owner_approval)
    request = {
        "ticker": symbol, "cutoff": cutoff, "securityId": member["securityId"],
        "exchange": member["exchange"], "sector": qualified_sector(symbol, member),
        "universe": universe.pin, "purpose": "RETROSPECTIVE_RESEARCH",
    }
    scope = activation["subject"]["scope"]
    if request["sector"] != "BANK":
        raise ValueError("PERSONAL_OWNER_BANK_RESUME_SCOPE_REQUIRED")
    if not Path(args.database).is_absolute():
        raise ValueError("PERSONAL_OWNER_EXACT_DATABASE_PATH_REQUIRED")
    if str(args.database) != scope["destination"] or args.database.resolve() != args.database:
        raise ValueError("COMPANY_DATABASE_SCOPE")
    binding = host.bank_binding(activation, request,
                                datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date())
    report.update(
        status="BLOCKED_WITH_EXACT_DEPENDENCIES", resumeAt="challenge",
        completedStages=["initialize", "membership", "security_sector", "delegation"],
        delegationResolution={"mode": "auto", "status": "PERSONAL_OWNER_APPROVAL_VERIFIED",
                              "approvalId": activation["approvalId"]},
        personalOwner={"status": "PERSONAL_OWNER_MODE_ACTIVE", "binding": binding,
                       "subjectSha256": activation["subjectSha256"]},
        blockers=["PERSONAL_OWNER_MIXED_LINEAGE_ACCEPTANCE_REQUIRED",
                  "FR_COMPANY_TRUSTED_EXECUTION_RECEIPT_REQUIRED"],
        effectivePoints=None, publicationAuthorized=False,
    )
    from tools.scoring.vn30_personal_stages import proposal_checkpoint, stages, verify_consolidation

    proposal = proposal_checkpoint(activation, request)
    report["userFacingStages"] = stages(proposal)
    if proposal:
        report["verifiedProposalCheckpoint"] = proposal
        report["blockers"].insert(0, "PERSONAL_OWNER_COMPLETE_SUBSTANTIVE_CIO_REVIEW_REQUIRED")
        report["failureClass"] = "AUTHORIZATION_REQUIRED"
    if args.personal_owner_consolidated_review:
        if not proposal:
            raise ValueError("PERSONAL_OWNER_PROPOSAL_CHECKPOINT_REQUIRED")
        report["substantiveReviewIntake"] = verify_consolidation(
            activation, proposal, args.personal_owner_consolidated_review)
        report["blockers"][0] = "PERSONAL_OWNER_EXACT_REVIEW_ATTESTATION_AND_SUCCESSOR_INTAKE_REQUIRED"
        report["userFacingStages"][2]["status"] = "SUBSTANTIVE_SOURCE_LINEAGE_VERIFIED"
        from tools.scoring.vn30_company_candidate import prepare as prepare_preview

        report["provisionalCompanyPreparation"] = prepare_preview(
            activation, proposal, args.personal_owner_consolidated_review, report["substantiveReviewIntake"])
        report["userFacingStages"][3]["status"] = "PROVISIONAL_COMPANY_PREVIEW_PREPARED"
        from tools.scoring.vn30_current_snapshot import prepare as prepare_snapshot
        from tools.maintenance.common import digest_json

        snapshot = prepare_snapshot(proposal, report["substantiveReviewIntake"],
                                    report["provisionalCompanyPreparation"])
        report["currentSnapshotCandidate"] = snapshot
        report["currentSnapshotCandidateSha256"] = digest_json(snapshot)
        report["blockers"] = [
            "SNAPSHOT_EXACT_REVIEW_ATTESTATION_AND_SUCCESSOR_INTAKE_REQUIRED",
            "SNAPSHOT_TRUSTED_RECEIPT_ISSUANCE_REQUIRED",
        ]
    if args.snapshot_release_registration:
        from tools.scoring.vn30_snapshot_release import close_production
        from tools.maintenance.common import sha256_file

        if not args.snapshot_release_subject or not args.snapshot_release_approval or args.target_stage != "close":
            raise ValueError("SNAPSHOT_EXACT_FINAL_APPROVAL_REQUIRED")
        registration = json.loads(args.snapshot_release_registration.read_bytes())
        subject = {"path": str(args.snapshot_release_subject.resolve().relative_to(ROOT)),
                   "sha256": sha256_file(args.snapshot_release_subject)}
        identity = {key: request[key] for key in ("ticker", "cutoff", "exchange", "sector", "securityId", "universe")}
        result = close_production(registration, subject, args.snapshot_release_approval, identity, args.database)
        report.update(result, publicationAuthorized=True, blockers=[], resumeAt=None)
        return report
    if args.personal_owner_caller_subject or args.personal_owner_caller_approval or args.personal_owner_company_input:
        from tools.scoring.vn30_personal_owner import load_approval

        if not args.personal_owner_caller_subject or not args.personal_owner_caller_approval:
            raise ValueError("PERSONAL_OWNER_EXACT_CALLER_APPROVAL_REQUIRED")
        caller = load_approval(args.personal_owner_caller_approval, args.personal_owner_caller_subject,
                               "PREPARE_COMPANY_ASSESSMENT")
        caller_scope = caller["subject"]["scope"]
        if (caller_scope["activationSubjectSha256"] != activation["subjectSha256"] or
                caller_scope["repository"] != str(ROOT) or
                caller_scope["destination"] != scope["destination"] or
                caller_scope["caller"] != {"path":"tools/scoring/vn30_lifecycle.py",
                                            "sha256":sha256(Path(__file__).read_bytes()).hexdigest()}):
            raise ValueError("PERSONAL_OWNER_CALLER_BINDING")
        report["personalOwner"]["callerApprovalId"] = caller["approvalId"]
    if args.personal_owner_company_input:
        from tools.scoring.vn30_company_assessment import PURPOSE

        company = json.loads(args.personal_owner_company_input.read_bytes())
        identity = {key: value for key, value in request.items() if key != "purpose"}
        identity.update(purpose=PURPOSE, universeVersion=universe.pin["version"])
        registration = company["registration"]
        if registration["profile"] == "CURRENT_SNAPSHOT_SCORING":
            from tools.scoring.vn30_current_snapshot import prepare_company as prepare_snapshot_company

            if not args.personal_owner_consolidated_review:
                raise ValueError("SNAPSHOT_COMPANY_REVIEW_INPUT_REQUIRED")
            prepared = prepare_snapshot_company(
                snapshot, registration["receipt"], company["receiptApprovalSubject"],
                company["receiptApprovalId"], activation,
            )
            prepared["blockers"] = ["COMPANY_INDEPENDENT_FORMAL_REVIEW_REQUIRED",
                                     "COMPANY_EXACT_EXECUTABLE_OWNER_AUTHORIZATION_REQUIRED"]
        elif registration["profile"] == "FR_COMPANY_ASSESSMENT":
            prepared = host.prepare_company(
                args.personal_owner_subject, args.personal_owner_approval,
                identity=identity, registration=registration,
                receipt_approval_subject=company["receiptApprovalSubject"],
                receipt_approval_id=company["receiptApprovalId"],
            )
        else:
            raise ValueError("PERSONAL_OWNER_COMPANY_PROFILE_REQUIRED")
        report.update(companyPrepare=prepared, resumeAt="CA01",
                      blockers=prepared["blockers"])
        report["completedStages"].append("formal_prepare")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser.add_argument("--ticker", action="append", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument("--universe-version", default="effective")
    parser.add_argument("--mode", required=True, choices=("replay", "status", "goal", "new", "resume",
                                                          "incremental", "publication-resume", "maintenance"))
    parser.add_argument("--acquisition-start", help="Collect missing public research candidates from this ISO date through cutoff")
    parser.add_argument("--target-stage", choices=STAGES, default="report")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--safe-retry", action="store_true")
    delegation = parser.add_mutually_exclusive_group()
    delegation.add_argument("--delegation-id", help="Existing explicit delegation ID")
    delegation.add_argument("--delegation", help="auto, none, or an explicit delegation ID")
    parser.add_argument("--research-authorization", help="SHA-256 of a registered isolated WR01 owner grant")
    parser.add_argument("--research-mode", choices=("full", "incremental"))
    parser.add_argument("--store", help="WR01 isolated temporary directory")
    parser.add_argument("--sector")
    parser.add_argument("--analyst", type=Path)
    parser.add_argument("--reviewer", type=Path)
    parser.add_argument("--standing-subject", type=Path)
    parser.add_argument("--formal-lineage", type=Path)
    parser.add_argument("--signed-review", type=Path)
    parser.add_argument("--reviewer-public-key", type=Path)
    parser.add_argument("--research-result-readback", action="store_true")
    parser.add_argument("--isolated-release-entry", type=Path)
    parser.add_argument("--isolated-operator-store", type=Path)
    parser.add_argument("--isolated-executor")
    parser.add_argument("--database", type=Path, default=ROOT / "data/vn30.sqlite")
    parser.add_argument("--verify-port", type=int, help="Verify an already running loopback deployment in replay mode")
    parser.add_argument("--personal-owner-subject", type=Path)
    parser.add_argument("--personal-owner-approval")
    parser.add_argument("--personal-owner-company-input", type=Path)
    parser.add_argument("--personal-owner-consolidated-review", type=Path)
    parser.add_argument("--snapshot-release-registration", type=Path)
    parser.add_argument("--snapshot-release-subject", type=Path)
    parser.add_argument("--snapshot-release-approval")
    parser.add_argument("--personal-owner-caller-subject", type=Path)
    parser.add_argument("--personal-owner-caller-approval")
    args = parser.parse_args(argv)
    if args.acquisition_start is not None and args.mode != "goal":
        parser.error("--acquisition-start requires goal mode")
    auto = args.delegation == "auto"
    if args.delegation not in (None, "auto", "none"):
        args.delegation_id = args.delegation
    report = {}
    try:
        if args.standing_subject and (
            not auto or args.mode != "resume" or args.target_stage != "effective_scores"
            or not args.store or args.research_authorization or args.reviewer or args.dry_run
            or args.safe_retry or args.isolated_release_entry or args.research_mode not in (None, "full")
            or args.research_result_readback and (args.analyst or args.signed_review)
        ):
            raise ValueError("STANDING_SUBJECT_REQUIRES_EXACT_ISOLATED_WR01_RESUME")
        if args.signed_review or (args.reviewer_public_key and not args.standing_subject):
            if (not args.signed_review or not args.reviewer_public_key or not auto or args.mode != "resume"
                    or args.target_stage != "effective_scores" or args.dry_run or args.analyst or args.reviewer
                    or args.research_result_readback or args.isolated_release_entry):
                raise ValueError("SIGNED_REVIEW_REQUIRES_EXACT_WR01_RESUME")
        if args.verify_port is not None and (args.mode != "replay" or args.dry_run
                                              or not 1 <= args.verify_port <= 65535):
            raise ValueError("LOOPBACK_VERIFICATION_REQUIRES_REPLAY")
        if len(args.ticker) != 1:
            raise ValueError("EXACTLY_ONE_TICKER_REQUIRED")
        symbol, cutoff = ticker(args.ticker[0]), day(args.cutoff)
        universe = resolve_universe(args.universe_version, cutoff, ROOT)
        member = universe.eligible(symbol, cutoff)
        vn30_rubric_registry.load()
        index = json.loads(INDEX.read_text())
        if index["contract"] != "vn30-ticker-lifecycle-index-v1":
            raise ValueError("INVALID_LIFECYCLE_INDEX")
        entries = index["entries"]
        matches = [row for row in entries if (row["ticker"], row["cutoff"]) == (symbol, cutoff)]
        if len(matches) > 1:
            raise ValueError("AMBIGUOUS_LIFECYCLE_INDEX")
        entry = matches[0] if matches else None
        report = {"ticker": symbol, "cutoff": cutoff, "universe": universe.pin, "security": member,
                  "mode": args.mode, "stageGraph": STAGES, "targetStage": args.target_stage,
                  "delegationId": args.delegation_id}
        if any((args.personal_owner_subject, args.personal_owner_approval, args.personal_owner_company_input,
                args.personal_owner_caller_subject, args.personal_owner_caller_approval,
                args.personal_owner_consolidated_review, args.snapshot_release_registration,
                args.snapshot_release_subject, args.snapshot_release_approval)):
            result = resume_personal_owner(args, report, universe=universe, member=member,
                                           symbol=symbol, cutoff=cutoff, indexed_entry=entry)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0 if result["status"] == "PRODUCTION_CLOSED" else 1
        if args.formal_lineage:
            from tools.scoring.delegated_research_acceptance import read_formal_predecessor

            if (args.mode != "goal" or args.target_stage != "dataset_admission" or not args.store
                    or not args.isolated_operator_store or any((args.analyst, args.reviewer,
                    args.signed_review, args.standing_subject, args.isolated_release_entry,
                    args.research_authorization, args.delegation))):
                raise ValueError("FORMAL_LINEAGE_REQUIRES_ISOLATED_ADMISSION_GOAL")
            rollout = Rollout(args.store, universe)
            scope_store = args.isolated_operator_store.resolve(strict=True)
            if scope_store.parent != rollout.store:
                raise ValueError("FORMAL_LINEAGE_OPERATOR_STORE_SCOPE")
            lineage = read_formal_predecessor(args.formal_lineage, rollout, OperatorStore(scope_store))
            if (lineage["identity"]["ticker"], lineage["identity"]["cutoff"]) != (symbol, cutoff):
                raise ValueError("WR01_FORMAL_LINEAGE_IDENTITY")
            report.update(status="BLOCKED_WITH_EXACT_DEPENDENCIES", verifiedResearchPredecessor=lineage,
                          resumeAt="dataset_admission",
                          blockers=["COMPANY_ASSESSMENT_PURPOSE_SPECIFIC_DATASET_REQUIRED",
                                    "SAME_LINEAGE_COMPANY_ASSESSMENT_CONSUMER_UNREGISTERED"])
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 1
        if args.mode == "goal":
            from tools.scoring.vn30_goal import run_goal

            if any((args.dry_run, args.safe_retry, args.research_authorization,
                    args.research_mode, args.sector, args.analyst, args.reviewer,
                    args.research_result_readback, args.isolated_release_entry,
                    args.isolated_operator_store, args.isolated_executor)):
                raise ValueError("GOAL_MODE_USES_REGISTERED_ADAPTERS_ONLY")
            if (entry or symbol in {"ACB", "TCB", "FPT"}) and args.target_stage not in {
                "initialize", "membership", "security_sector", "inventory"
            }:
                raise ValueError("FROZEN_LIFECYCLE_REQUIRES_SEPARATE_REASSESSMENT_CAMPAIGN")
            goal = run_goal(args=args, universe=universe, member=member, symbol=symbol,
                            cutoff=cutoff, handoff=codex_handoff)
            print(json.dumps(goal, ensure_ascii=False, indent=2))
            return int(goal["status"] != "TARGET_REACHED")
        operator, executor, select = auto_context(args, report, universe) if auto else (None, None, None)
        research_options = any((args.research_authorization, args.research_mode, args.store, args.sector,
                                args.analyst, args.reviewer, args.research_result_readback))
        isolated_options = (args.isolated_release_entry, args.isolated_operator_store, args.isolated_executor)
        research_accept = args.target_stage == "research_adoption" and (
            any(isolated_options) or (auto and args.research_result_readback)
        )
        isolated_release = any(isolated_options) and not args.standing_subject
        configured_auto_store = auto and bool(os.environ.get("VN30_OPERATOR_STORE"))
        if research_accept:
            from tools.scoring import delegated_research_acceptance
            scratch = Path(gettempdir()).resolve()
            if (args.mode != "resume" or args.dry_run or args.safe_retry or args.isolated_release_entry
                    or (not auto and not all((args.isolated_operator_store, args.isolated_executor,
                                               args.delegation_id)))
                    or not args.research_result_readback):
                raise ValueError("EXACT_ISOLATED_RESEARCH_ACCEPTANCE_OPTIONS_REQUIRED")
            if not auto:
                operator = OperatorStore(args.isolated_operator_store)
            if operator is not None and not configured_auto_store:
                retained = durable_store(ROOT, args.store) and operator.directory.parent == Path(args.store).resolve()
                if not retained and (operator.directory == scratch or not operator.directory.is_relative_to(scratch)):
                    raise ValueError("ISOLATED_OPERATOR_STORE_REQUIRED")
            report["resumeAt"] = "research_adoption"
            receipt = delegated_research_acceptance.accept(
                args=research_arguments(args, universe, symbol, cutoff),
                rollout=Rollout(args.store, universe), operator=operator,
                delegation_id=args.delegation_id, executor=executor if auto else args.isolated_executor,
                select=select,
            )
            report.update(status=receipt["state"], campaignId=receipt["campaignId"],
                          researchAcceptance=receipt, resumeAt="source_admission")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        if isolated_release:
            from tools.scoring import delegated_company_release as delegated
            if (not args.isolated_release_entry or (not auto and not all(isolated_options))
                    or args.mode != "resume" or args.target_stage != "publish"
                    or args.dry_run or args.safe_retry or not args.store or (not auto and not args.delegation_id)
                    or any((args.research_authorization, args.research_mode, args.sector,
                            args.analyst, args.reviewer, args.research_result_readback))):
                raise ValueError("EXACT_ISOLATED_RELEASE_OPTIONS_REQUIRED")
            scratch = Path(gettempdir()).resolve()
            if not auto:
                operator = OperatorStore(args.isolated_operator_store)
            entry_path = args.isolated_release_entry.resolve(strict=True)
            store = Path(args.store).resolve()
            operator_path = operator.directory if operator is not None else None
            safe_operator = configured_auto_store or operator_path is None or (
                operator_path != scratch and operator_path.is_relative_to(scratch)
            )
            retained = (durable_store(ROOT, args.store) and entry_path.is_relative_to(store)
                        and (configured_auto_store or operator_path is None or operator_path.parent == store))
            if not retained and (not safe_operator or not entry_path.is_relative_to(scratch)):
                raise ValueError("ISOLATED_OPERATOR_AND_ENTRY_REQUIRED")
            isolated = json.loads(entry_path.read_text())
            if (isolated["ticker"], isolated["cutoff"], isolated["universeVersion"]) != (
                    symbol, cutoff, universe.pin["version"]):
                raise ValueError("ISOLATED_RELEASE_REQUEST_SCOPE_MISMATCH")
            report["resumeAt"] = "publish"
            report.update(delegated.run_registered(
                rollout=Rollout(args.store, universe), operator=operator,
                delegation_id=args.delegation_id, executor=executor if auto else args.isolated_executor,
                select=select,
                entry=isolated, database=args.database,
            ))
            report.pop("resumeAt")
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        if research_options and (args.mode not in ("new", "resume", "incremental")
                                 or args.target_stage != "effective_scores"):
            raise ValueError("RESEARCH_OPTIONS_REQUIRE_EFFECTIVE_SCORES_TARGET")
        if args.mode in ("replay", "status"):
            if args.target_stage != "report" or args.safe_retry or args.delegation_id:
                raise ValueError("REPLAY_AND_STATUS_REQUIRE_READ_ONLY_REPORT_SCOPE")
            if args.mode == "replay" and not args.dry_run:
                if not entry:
                    raise ValueError("NO_INDEXED_CLOSED_PUBLICATION_FOR_EXACT_CUTOFF")
                if entry["universeVersion"] != universe.pin["version"]:
                    raise ValueError("PINNED_PUBLICATION_UNIVERSE_REQUIRED")
                report.update(replay(entry, args.database.resolve(), member))
                if args.verify_port is not None:
                    report["httpVerification"] = verify_http(args.verify_port, entry, report)
            else:
                history = [row for row in index["historicalRecords"]
                           if (row["ticker"], row["cutoff"]) == (symbol, cutoff)]
                for row in history:
                    pinned(ROOT, row["reference"])
                report.update(status="READ_ONLY", indexedLifecycle=entry, historicalRecords=history,
                              dryRun=args.dry_run)
        elif args.standing_subject:
            fixture_store = ROOT / "outputs/vn30-rollout/acceptance/full-integration-acb-v1"
            isolated_acb = ((symbol, cutoff) == ("ACB", "2026-11-30")
                            and Path(args.store).absolute() == Path(args.store).resolve() == fixture_store
                            and operator is not None and operator.directory == fixture_store / "standing-operator")
            if (entry or symbol in {"ACB", "TCB", "FPT"}) and not isolated_acb:
                raise ValueError("FROZEN_LIFECYCLE_REQUIRES_SEPARATE_REASSESSMENT_CAMPAIGN")
            if operator is None or not executor:
                raise ValueError("STANDING_RESEARCH_OPERATOR_REQUIRED")
            from tools.scoring.vn30_goal import qualified_sector
            from tools.scoring.vn30_standing_research import StandingExecution

            sector = qualified_sector(symbol, member)
            if args.sector and args.sector != sector:
                raise ValueError("STANDING_WR01_SECTOR_MISMATCH")
            options = SimpleNamespace(
                ticker=[symbol], cutoff=cutoff, universe_version=universe.pin["version"],
                mode="full-research-assessment", sector=sector, methodology_version=research.METHOD,
                authorization=None, store=args.store, analyst=args.analyst, reviewer=None,
                result_readback=args.research_result_readback,
            )
            enrolled_subject = operator.path(f"wr01-{symbol}-{cutoff}", "subject")
            if args.standing_subject.absolute() != enrolled_subject or enrolled_subject.resolve() != enrolled_subject:
                raise ValueError("STANDING_WR01_OPERATOR_SUBJECT_REQUIRED")
            subject = json.loads(enrolled_subject.read_text())
            if isolated_acb:
                from tools.scoring.vn30_acb_fixture import prepare as verify_fixture_dataset

                fixture = verify_fixture_dataset()
                freeze_path = ROOT / subject["freeze"]["path"]
                freeze = json.loads(pinned(ROOT, subject["freeze"]))
                dataset_identity = fixture["dataset"]["manifest"]["identity"]
                if (not freeze_path.resolve().is_relative_to(fixture_store)
                        or any(freeze["identity"][key] != dataset_identity[key]
                               for key in ("ticker", "cutoff", "sector", "universe"))):
                    raise ValueError("ACB_WR01_FIXTURE_FREEZE_SCOPE")
            review = json.loads(args.signed_review.read_text()) if args.signed_review else None
            runner = StandingExecution(operator, executor, subject, review=review,
                                       reviewer_key=args.reviewer_public_key)
            result = runner.run(options)
            report.update(status=result["status"], research=result, outputScope="ISOLATED_RESEARCH_ONLY")
            handoff = codex_handoff(result, args.store, symbol)
            if handoff is not None:
                report["codexHandoff"] = handoff
        elif not entry and not args.dry_run and research_options:
            if args.delegation_id or args.safe_retry:
                raise ValueError("WR01_REQUIRES_EXACT_DIRECT_RESEARCH_GRANT_AND_NATIVE_RETRY")
            options = research_arguments(args, universe, symbol, cutoff)
            if args.signed_review:
                from tools.scoring.vn30_standing_research import submit_review

                result, provenance = submit_review(options, universe=universe, operator=operator, executor=executor,
                                                   envelope_path=args.signed_review,
                                                   reviewer_key=args.reviewer_public_key)
                report["reviewProvenance"] = provenance
            else:
                result = research.run(options)
            report.update(status=result["status"], research=result, outputScope="ISOLATED_RESEARCH_ONLY")
            handoff = codex_handoff(result, args.store, symbol)
            if handoff is not None:
                report["codexHandoff"] = handoff
        else:
            report.update(status="BLOCKED_WITH_EXACT_DEPENDENCIES", resumeAt="reconcile",
                          blockers=["FROZEN_LIFECYCLE_REQUIRES_SEPARATE_REASSESSMENT_CAMPAIGN"]
                          if entry else ["NO_QUALIFIED_LIFECYCLE_MUTATION_HOST_OR_STAGE_ADAPTERS"],
                          dryRun=args.dry_run)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(report["status"].startswith("BLOCKED") and not args.dry_run)
    except ReadbackFailure as error:
        print(json.dumps({"status": "BLOCKED_WITH_EXACT_DEPENDENCIES", "ticker": symbol,
                          "cutoff": cutoff, "resumeAt": error.stage, "reason": str(error)}))
        return 1
    except (KeyError, OSError, TypeError, ValueError, sqlite3.Error, AttributeError) as error:
        result = report if auto else {}
        print(json.dumps(result | {"status": "BLOCKED_WITH_EXACT_DEPENDENCIES", "reason": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
