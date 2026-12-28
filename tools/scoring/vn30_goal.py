"""Opt-in serial controller over repository-registered scoring operations."""
from dataclasses import dataclass
from enum import Enum
import json
import os
from pathlib import Path
from types import SimpleNamespace

from tools.scoring import vn30_sg01_release as release_pins
from tools.scoring import vn30_research_readiness as research
from tools.scoring import vn30_research_worker as worker
from tools.scoring.vn30_score import SECTORS
from runtime import SG01_CONTRACT, historical_wr01_source
from control import ROOT, Rollout, atomic, digest, pinned, prepare, read


class Blocker(str, Enum):
    AUTOMATIC = "AUTOMATICALLY_RESOLVABLE"
    ALTERNATE = "APPROVED_ALTERNATE_ROUTE_RECOVERY"
    ECONOMIC = "BOUNDED_UNRESOLVED_ECONOMIC_INPUT"
    IMPLEMENTATION = "IMPLEMENTATION_DEFECT"
    REVIEW = "INDEPENDENT_REVIEW_DEPENDENCY"
    AUTHORITY = "MANDATORY_EXTERNAL_AUTHORITY_DEPENDENCY"
    HARD = "GENUINE_HARD_BLOCKER"


@dataclass(frozen=True)
class Operation:
    dependencies: tuple[str, ...]
    run: object = None
    refresh: bool = False


def blocked(kind, code, **details):
    return {"status": "BLOCKED", "class": kind.value, "code": code, **details}


def complete(**details):
    return {"status": "COMPLETED", **details}


SHORT_DIGEST_CHARS = 16


def short_digest(value):
    return digest(value)[:SHORT_DIGEST_CHARS]


def migrate_legacy_goal_receipts(home):
    """Create short immutable names for legacy full-digest goal receipts."""
    for legacy in sorted(home.glob("*.json")):
        # Refresh snapshots are result-addressed. Never collapse two successive
        # preflight outcomes into the same input-addressed journal.
        if len(legacy.stem) not in (64, 129):
            continue
        try:
            receipt = read(legacy)
            inputs = receipt["inputs"]
            result = receipt["result"]
            require = receipt["resultHash"] == digest(result)
            if not require or receipt["inputs"] != inputs:
                continue
        except (OSError, ValueError, KeyError, TypeError):
            continue
        if len(legacy.stem) == 129:
            if legacy.stem != f"{digest(inputs)}-{digest(result)}":
                raise ValueError("GOAL_LEGACY_RECEIPT_INTEGRITY")
            short_name = f"r-{short_digest([inputs, result])}.json"
        else:
            short_name = f"{short_digest(inputs)}.json"
        target = home / short_name
        if not target.exists():
            atomic(target, receipt, True)
        elif read(target) != receipt:
            raise ValueError("GOAL_LEGACY_RECEIPT_NAME_CONFLICT")
        legacy.unlink()


def migrate_legacy_goal_folder(store, identity):
    """Move an existing full-digest goal folder to the short 16-character folder."""
    goals = store / "goals"
    legacy = goals / digest(identity)
    short = goals / short_digest(identity)
    if not legacy.exists():
        return
    if legacy.is_symlink() or not legacy.is_dir():
        raise ValueError("GOAL_LEGACY_FOLDER_PATH_ALIAS")
    short.mkdir(parents=True, exist_ok=True)
    migrate_legacy_goal_receipts(legacy)
    for receipt in sorted(legacy.iterdir()):
        if receipt.is_symlink():
            raise ValueError("GOAL_LEGACY_RECEIPT_PATH_ALIAS")
        if not receipt.is_file():
            continue
        target = short / receipt.name
        body = receipt.read_bytes()
        if target.exists():
            if target.read_bytes() != body:
                raise ValueError("GOAL_LEGACY_FOLDER_RECEIPT_CONFLICT")
        else:
            target.write_bytes(body)
        receipt.unlink()
    legacy.rmdir()


def drive(rollout, identity, graph, target, *, independent=()):
    """Reconcile a target's ancestor graph under one lease. Callbacks are trusted code."""
    ordered, visiting = {}, set()

    def visit(name):
        if name in ordered:
            return
        if name in visiting or name not in graph:
            raise ValueError("INVALID_GOAL_DEPENDENCY_GRAPH")
        visiting.add(name)
        for dependency in graph[name].dependencies:
            visit(dependency)
        visiting.remove(name)
        ordered[name] = graph[name]

    for stage in independent:
        visit(stage)
    visit(target)
    results, waiting = {}, {}
    reused = 0
    home = rollout.store / "goals" / short_digest(identity)
    if home.resolve() != home or (rollout.store / ".rollout.lock").is_symlink():
        raise ValueError("GOAL_STORE_PATH_ALIAS")
    with rollout.lock():
        migrate_legacy_goal_folder(rollout.store, identity)
        migrate_legacy_goal_receipts(home)
        for name, operation in ordered.items():
            dependencies = operation.dependencies
            unmet = [key for key in dependencies if results.get(key, {}).get("status") != "COMPLETED"]
            if unmet:
                waiting[name] = unmet
                continue
            inputs = {"identity": identity, "operation": name,
                      "dependencies": {key: digest(results[key]) for key in dependencies}}
            key = short_digest(inputs)
            journal = home / f"{key}.json"
            if journal.is_symlink():
                raise ValueError("GOAL_RECEIPT_PATH_ALIAS")
            if journal.exists() and not operation.refresh:
                receipt = read(journal)
                if (receipt["inputs"] != inputs or receipt["resultHash"] != digest(receipt["result"])):
                    raise ValueError("GOAL_RECEIPT_INTEGRITY")
                result = receipt["result"]
                reused += 1
            else:
                try:
                    result = (operation.run({key: results[key] for key in dependencies})
                              if operation.run else blocked(Blocker.IMPLEMENTATION, "GOAL_ADAPTER_UNREGISTERED"))
                except (OSError, ValueError, KeyError, TypeError) as error:
                    result = blocked(Blocker.IMPLEMENTATION, "GOAL_ADAPTER_REJECTED", detail=str(error))
                if result["status"] not in ("COMPLETED", "BLOCKED"):
                    raise ValueError("INVALID_GOAL_OPERATION_RESULT")
                if not operation.refresh:
                    atomic(journal, {"inputs": inputs, "result": result, "resultHash": digest(result)}, True)
                else:
                    snapshot = home / f"r-{short_digest([inputs, result])}.json"
                    if snapshot.is_symlink():
                        raise ValueError("GOAL_RECEIPT_PATH_ALIAS")
                    atomic(snapshot, {"inputs": inputs, "result": result, "resultHash": digest(result)}, True)
            results[name] = result
    reached = results.get(target, {}).get("status") == "COMPLETED"
    return {"status": "TARGET_REACHED" if reached else "BLOCKED_WITH_EXACT_DEPENDENCIES",
            "targetStage": target, "goalIdentity": identity, "concurrency": 1,
            "completedStages": [name for name, row in results.items() if row["status"] == "COMPLETED"],
            "blockers": {name: row for name, row in results.items() if row["status"] == "BLOCKED"},
            "waiting": waiting, "reusedReceipts": reused, "operations": results,
            "stopReason": "TARGET_REACHED" if reached else "NO_FURTHER_ELIGIBLE_OPERATIONS"}


MBB_SUCCESSOR = {
    "path": "outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_WR01_SUCCESSOR_REVIEW_PACKET.json",
    "sha256": "e670bd3160e8b94e9ed10cce6ad21f29e5801eba5e80f2b04823c413dec0996a",
}


def verify_packet_pins(value):
    if isinstance(value, dict):
        if {"path", "sha256"} <= value.keys():
            historical_wr01_source(ROOT, value)
        else:
            for item in value.values():
                verify_packet_pins(item)
    elif isinstance(value, list):
        for item in value:
            verify_packet_pins(item)


def mbb_resume(identity):
    packet = json.loads(pinned(ROOT, MBB_SUCCESSOR))
    expected = {key: identity[key] for key in ("ticker", "cutoff", "sector", "universe")}
    if any(packet["identity"][key] != value for key, value in expected.items()) or (
        packet["securityId"] != identity["securityId"]
    ):
        raise ValueError("MBB_GOAL_RESUME_IDENTITY")
    verify_packet_pins(packet)
    lineage = packet["lineage"]
    assignment = research.document(lineage["ownerAssignment"])
    if (assignment["identity"] != packet["identity"] or assignment["reviewRequest"] != lineage["originalRequest"]
            or (assignment["analyst"], assignment["reviewer"]) != ("Codex", "ChatGPT CIO")
            or lineage["correctionOrdinal"] != 1 or lineage["maxLinkedCorrections"] != 1):
        raise ValueError("MBB_GOAL_REVIEW_LINEAGE")
    return complete(packet=MBB_SUCCESSOR, reviewer=assignment["reviewer"], analyst=assignment["analyst"],
                    consumedCorrections=lineage["correctionOrdinal"], successorFreeze=lineage["successorFreeze"])


def qualified_sector(symbol, member):
    registry = research.document(SECTORS)
    rows = [row["sector"] for row in registry["content"]["sectors"]
            if (row["ticker"], row["securityId"]) == (symbol, member["securityId"])]
    if registry["status"] != "ACCEPTED" or len(rows) != 1:
        raise ValueError("QUALIFIED_SECTOR_MAPPING_MISSING")
    return rows[0]


def exact_grant(identity):
    registry = read(worker.WR01 / "RESEARCH_EXECUTION_AUTHORIZATIONS.json")
    if registry["contract"] != "vn30-wr01-owner-authorizations-v1":
        raise ValueError("OWNER_AUTHORITY_REGISTRY_INVALID")
    expected = {key: identity[key] for key in ("ticker", "cutoff", "sector", "universe")}
    expected.update(methodology=research.METHOD, mode=worker.MODES[0])
    matches = []
    for pin in registry["grants"]:
        grant = research.document(pin)
        if grant["identity"] == expected and grant["status"] == "OWNER_AUTHORIZED":
            matches.append(pin)
    if len(matches) != 1:
        return blocked(Blocker.AUTHORITY, "EXACT_WR01_GRANT_REQUIRED", matchingGrants=len(matches))
    return complete(grant=matches[0])


def research_preflight(identity, grant_pin):
    from control import Universe

    context = prepare({"ticker": identity["ticker"], "referenceDate": identity["cutoff"],
                       "sector": identity["sector"], "purpose": "RETROSPECTIVE_RESEARCH",
                       "skill": "equity-s1-s5-assessment"}, Universe(identity["universe"]["version"]))
    args = SimpleNamespace(mode=worker.MODES[0], authorization=grant_pin["sha256"])
    registered = worker.resolve_worker(args.mode, identity["sector"])
    _, grant = worker.authorization(args, context, registered)
    matrix = {row["rubric"]: row for row in read(
        research.DIRECTORY / "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json")["rubrics"]}
    freeze = worker.load_freeze(grant, context, matrix)
    scope, _, _ = worker.assessment_scope(grant, freeze, matrix)
    empty = [key for key in scope if not freeze["dependencies"][key]]
    if empty:
        return blocked(Blocker.IMPLEMENTATION, "WR01_REVIEW_REQUIRES_ELIGIBLE_REFERENCES",
                       rubrics=empty, freeze=grant["freeze"])
    policy = research.document(SG01_CONTRACT)
    catalog_pin = policy["wr01"]["researchCatalog"]
    catalog = research.document(catalog_pin)["rubrics"]
    if release_pins.applies(identity):
        catalog, release = release_pins.resolve(identity, catalog)
        if release["status"] != "REGISTERED_PREFLIGHT_ONLY":
            return blocked(Blocker.AUTHORITY, "SG01_RELEASE_REGISTRATION_REQUIRED", release=release)
    if set(catalog) != set(matrix):
        raise ValueError("WR01_NATIVE_CATALOG_SCOPE")
    bindings = {}
    for key in scope:
        entry = catalog[key]
        verify_packet_pins(entry["sourceModules"])
        verify_packet_pins(entry["lifecycleModules"])
        bindings[key] = {"catalogEntryHash": digest(entry), "evidence": freeze["dependencies"][key]}
    return complete(freeze=grant["freeze"], worker=digest(registered),
                    rubricIds=scope, nativeCatalog=catalog_pin, bindingCandidates=bindings)



def published_snapshot(identity, database):
    """Discover a committed snapshot from the trusted registry without mutating it."""
    from tools.scoring import vn30_snapshot_release as release

    entry = release.configured_entry(identity["ticker"])
    if entry is None or entry["registration"]["identity"]["cutoff"] != identity["cutoff"]:
        return None
    registered = entry["registration"]["identity"]
    if any(registered[key] != identity[key] for key in
           ("ticker", "cutoff", "exchange", "sector", "securityId", "universe")):
        raise ValueError("GOAL_PUBLISHED_SNAPSHOT_IDENTITY")
    published = release.execute(entry, database, write=False)
    report = {"status": "BLOCKED_WITH_EXACT_DEPENDENCIES", "targetStage": "close",
              "goalIdentity": identity, "approvalId": entry["approvalId"]}
    if published is None:
        return {**report, "lifecycleStatus": "REGISTERED_SNAPSHOT_PUBLICATION_PENDING"}
    card = published["card"]
    report.update(scorecardId=card["id"], effectivePoints=card["companyAssessmentScore"],
                  publicationHash=published["publicationHash"], readback={"sqlite": "VERIFIED"})
    try:
        report["readback"]["website"] = release.verify_website(
            entry["registration"]["websiteOrigin"], identity["ticker"], published)
    except (OSError, ValueError) as error:
        return {**report, "lifecycleStatus": "PUBLISHED_WEBSITE_READBACK_BLOCKED", "reason": str(error)}
    return {**report, "status": "TARGET_REACHED", "lifecycleStatus": "PRODUCTION_CLOSED",
            "closedPublicationReused": True}

def run_goal(*, args, universe, member, symbol, cutoff, handoff):
    sector = qualified_sector(symbol, member)
    identity = {"contract": "vn30-goal-v1", "ticker": symbol, "cutoff": cutoff, "sector": sector,
                "exchange": member["exchange"], "securityId": member["securityId"], "universe": universe.pin}
    if args.target_stage == "close":
        reused = published_snapshot(identity, args.database)
        if reused is not None:
            return reused
    store = Path(args.store or ROOT / "outputs/vn30-rollout" / "goal-campaigns").resolve()
    mbb = (symbol, cutoff) == ("MBB", "2026-11-30")

    def resolve_authority(_):
        direct = exact_grant(identity)
        if direct["status"] == "COMPLETED" or direct["matchingGrants"]:
            return direct
        directory = os.environ.get("VN30_OPERATOR_STORE")
        if not directory or not os.environ.get("VN30_DELEGATION_EXECUTOR"):
            return direct
        from tools.scoring.vn30_delegation_operator import OperatorStore
        from tools.maintenance.common import sha256_file

        operator = OperatorStore(directory)
        path = operator.path(f"wr01-{symbol}-{cutoff}", "subject")
        return complete(standingSubject={"path": str(path), "sha256": sha256_file(path)}) if path.is_file() else direct

    def standing_runner(authority):
        from tools.maintenance.common import sha256_file
        from tools.scoring.vn30_delegation_operator import OperatorStore
        from tools.scoring.vn30_standing_research import StandingExecution

        item = authority["standingSubject"]
        operator = OperatorStore(os.environ["VN30_OPERATOR_STORE"])
        path = operator.path(f"wr01-{symbol}-{cutoff}", "subject")
        if str(path) != item["path"] or sha256_file(path) != item["sha256"]:
            raise ValueError("WR01_STANDING_SUBJECT_CHANGED")
        return StandingExecution(operator, os.environ["VN30_DELEGATION_EXECUTOR"], read(path))

    def research_options(authority, *, readback=False):
        from tools.maintenance.campaign_retention import CAMPAIGNS

        campaign_hash = digest({"identity": identity, "authority": authority})
        work_store = (store / "research" / campaign_hash if args.store else
                      ROOT / CAMPAIGNS / ("goal-" + campaign_hash))
        if not args.store:
            if work_store.resolve() != work_store:
                raise ValueError("GOAL_RESEARCH_STORE_PATH_ALIAS")
            work_store.mkdir(parents=True, exist_ok=True)
        return SimpleNamespace(ticker=[symbol], cutoff=cutoff, sector=sector,
            universe_version=universe.pin["version"], mode=worker.MODES[0],
            methodology_version=research.METHOD, authorization=authority.get("grant", {}).get("sha256"),
            store=work_store, analyst=None, reviewer=None, result_readback=readback)

    def prepare_dated_research(authority, receipt, scope):
        """Only an existing standing evaluation grant can run its bound workpaper here."""
        from runtime import run_financial_research
        from tools.scoring.annual_reassessment import financial_reporting_plan
        record = research.document(receipt)
        if record.get("contract") != "vn30-fr-native-execution-v1" or record.get("identity") != scope:
            raise ValueError("FR_EXECUTION_RECEIPT_SCOPE")
        index = research.document(record["index"])
        raw = dict(ticker=symbol, referenceDate=cutoff, sector=sector,
                   purpose="RETROSPECTIVE_RESEARCH", skill="equity-s1-s5-assessment")
        plan = financial_reporting_plan(raw, index)
        if plan["blocker"]:
            return blocked(Blocker.IMPLEMENTATION, plan["blocker"])
        bundle_pin = record.get("nativeBundle") or record.get("trace", {}).get("nativeBundle")
        if not bundle_pin:
            return blocked(Blocker.IMPLEMENTATION, "FR_NATIVE_BUNDLE_REQUIRED", baseline=plan["baseline"])
        bundle = research.document(bundle_pin)
        runner = standing_runner(authority)
        if not bundle.get("analyst") or bundle.get("analyst") != runner.subject["analyst"] or "inputs" not in bundle:
            return blocked(Blocker.IMPLEMENTATION, "FR_DATED_NATIVE_INPUT_UNBOUND",
                           baseline=plan["baseline"], checkpoints=plan["checkpoints"])
        if record.get("trace", {}).get("nativeBundle", bundle_pin) != bundle_pin:
            raise ValueError("FR_BUNDLE_CONFLICT")
        options = research_options(authority)
        context = prepare(raw, universe)
        registered = runner.worker_identity(worker.resolve_worker(options.mode, sector))
        with runner.operator.lock():
            _, grant = runner.authorize(options, context, registered, universe)
            if grant.get("financialReporting") != receipt or grant["identity"] != scope:
                raise ValueError("FR_STANDING_BINDING_CHANGED")
            runner.recheck()
            result = run_financial_research(raw, universe, options.store, index, native_bundle=bundle_pin,
                                            recheck=runner.recheck)
            runner.recheck()
        if result["status"] != "COMPLETED":
            return blocked(Blocker.IMPLEMENTATION, "FR_QUEUE_INCOMPLETE", result=result)
        report = result["evidence"][0]["report"]
        from tools.scoring.vn30_campaign_review import financial_review_subject
        reviews = []
        for step in report["checkpoints"]:
            if any(row["rubric"] in step["rubrics"] and
                   ((row.get("current") or {}).get("native") or {}).get("status") == "NATIVE_NUMERIC"
                   for row in step["rows"]):
                reviews.append(financial_review_subject(report, bundle, step["date"],
                               analyst=runner.subject["analyst"], reviewer=runner.subject["reviewer"]))
        # The subject pins the old receipt. Never silently promote a replacement.
        return blocked(Blocker.REVIEW, "FR_REVIEWED_SUCCESSOR_RECEIPT_REQUIRED",
                       store=str(options.store), executionId=result["executionId"], traceHash=digest(report),
                       baseline=report["baseline"], coverage=report["coverage"],
                       dependencies=report["executionBlockers"], reviewSubjects=reviews,
                       effectiveScorecard=report["effectiveScorecard"])

    def financial_execution(deps):
        from tools.scoring.annual_reassessment import require_financial_execution
        authority = deps["execution_authority"]
        if "grant" in authority:
            subject = research.document(authority["grant"])
        else:
            subject = standing_runner(authority).subject
        scope = {k: identity[k] for k in ("ticker", "cutoff", "sector", "universe")}
        scope.update(mode=worker.MODES[0], methodology=research.METHOD)
        receipt = subject.get("financialReporting")
        try:
            trace = require_financial_execution(scope, receipt)
        except (ValueError, KeyError, OSError, TypeError) as error:
            if ("standingSubject" in authority and receipt and isinstance(error, ValueError)
                    and str(error).startswith(("FR_EXECUTION_RECEIPT_TRACE_REQUIRED", "FR_EXECUTION_INCOMPLETE:", "FR_REQUIRED_NATIVE_OPERATION_UNVERIFIED"))):
                try:
                    return prepare_dated_research(authority, receipt, scope)
                except (ValueError, KeyError, OSError, TypeError) as failure:
                    return blocked(Blocker.AUTHORITY if "AUTHORITY" in str(failure) else Blocker.IMPLEMENTATION,
                                   "FR_PREPARATION_BLOCKED", dependency=str(failure), receipt=receipt)
            return blocked(Blocker.REVIEW if 'REVIEW' in str(error) else Blocker.IMPLEMENTATION,
                           "FR_EXECUTION_REQUIRED", dependency=str(error), receipt=receipt)
        return complete(receipt=receipt, baseline=trace["baseline"], coverage=trace["coverage"],
                        effectiveScorecard=trace["effectiveScorecard"],
                        checkpoints=[step["assessmentId"] for step in trace["checkpoints"]])

    def dispatch(deps):
        from tools.maintenance.campaign_retention import isolated_store

        authority = deps["execution_authority"]
        research_args = research_options(authority)
        work_store = research_args.store
        if not isolated_store(ROOT, work_store):
            return blocked(Blocker.IMPLEMENTATION, "QUALIFIED_ISOLATED_WR01_STORE_REQUIRED")
        try:
            result = (standing_runner(authority).run(research_args) if "standingSubject" in authority
                      else research.run(research_args))
        except ValueError as error:
            if str(error) in {"STANDING_RESEARCH_AUTHORITY_UNAVAILABLE", "STANDING_RESEARCH_AUTHORITY_AMBIGUOUS",
                              "STANDING_RESEARCH_AUTHORITY_CHANGED"}:
                return blocked(Blocker.AUTHORITY, str(error))
            raise
        if result["status"] == "COMPLETED":
            card = next(row["result"] for row in result["evidence"] if row["stage"] == "SCORING")
            return complete(executionId=result["executionId"], resultHash=digest(result),
                            evaluated=card["coverage"]["completedAssessments"],
                            reviewedRows=card["coverage"]["completedAssessments"],
                            researchScorecards=1, independentReviewMode="TRUSTED_WR01_OPERATOR")
        phase = result["status"]
        kind = Blocker.REVIEW if phase == "AWAITING_REVIEWER" else Blocker.IMPLEMENTATION
        return blocked(kind, phase, handoff=handoff(result, work_store, symbol), store=str(work_store))

    def accept_research(deps):
        from tools.scoring.delegated_research_acceptance import prepare_formal_lineage
        from tools.scoring.vn30_lifecycle import auto_context

        options = SimpleNamespace(isolated_operator_store=None, isolated_executor=None)
        report = {}
        if not os.environ.get("VN30_OPERATOR_STORE") or not os.environ.get("VN30_DELEGATION_EXECUTOR"):
            return blocked(Blocker.AUTHORITY, "RESEARCH_ACCEPTANCE_OPERATOR_NOT_CONFIGURED")
        operator, executor, select = auto_context(options, report, universe)
        authority = deps["execution_authority"]
        research_args = research_options(authority, readback=True)
        standing = standing_runner(authority) if "standingSubject" in authority else None
        if standing is not None:
            operator = standing.operator
        try:
            lineage = prepare_formal_lineage(args=research_args, rollout=Rollout(research_args.store, universe),
                                             operator=operator, executor=executor, delegation_id=None, select=select, standing=standing)
        except ValueError as error:
            if "delegationResolution" not in report or report["delegationResolution"]["status"] == "SELECTED":
                raise
            return blocked(Blocker.AUTHORITY, str(error), delegation=report["delegationResolution"])
        if lineage["research"]["executionId"] != deps["effective_scores"]["executionId"]:
            raise ValueError("GOAL_RESEARCH_ACCEPTANCE_EXECUTION_CHANGED")
        return complete(lineage=lineage)

    from tools.scoring import vn30_goal_sources as sources

    def disclosure_inventory(_):
        from tools.scoring.annual_reassessment import financial_reporting_plan
        from tools.maintenance.common import sha256_file

        # These are retained discovery inputs, never authority for a worker.
        folder = ROOT / "outputs/vn30-rollout/acceptance" / f"{symbol.lower()}-{cutoff}"
        paths = [folder / f"{symbol}_FR_NATIVE_INDEX.json",
                 folder / f"{symbol}_FR_NATIVE_VALIDATION" / "DISCLOSURE_INDEX.json"]
        candidates = []
        for path in paths:
            if not path.is_file():
                continue
            pin = dict(path=str(path.relative_to(ROOT)), sha256=sha256_file(path))
            plan = financial_reporting_plan(dict(ticker=symbol, sector=sector, referenceDate=cutoff),
                                            research.document(pin))
            candidates.append(dict(index=pin, plan=plan))
        return complete(candidates=candidates, authorityGranted=False,
                        statusDetail="RETAINED_INDEX_ONLY" if candidates else "FR_BOUND_DISCLOSURE_INDEX_REQUIRED")

    def acquire_candidate(_):
        from tools.scoring.vn30_issuer_preparation import issuer_inventory

        return complete(inventory=issuer_inventory(symbol))

    def resolve_sources(deps, routes):
        results = sources.collect(identity, universe, store, deps["source_inventory"]["sources"],
                                  args.acquisition_start, routes)
        if any(row["result"] in ("SOURCE_UNRESOLVED", "PUBLIC_COLLECTION_WINDOW_NOT_SUPPLIED")
               for row in results.values()):
            failed = any(row["result"] == "SOURCE_UNRESOLVED" for row in results.values())
            return blocked(Blocker.IMPLEMENTATION if failed else Blocker.AUTOMATIC,
                           "SOURCE_COLLECTION_INCOMPLETE", attempts=results)
        return complete(attempts=results, qualification="CANDIDATE_ONLY")

    def financial_candidates(_):
        report = sources.financial(identity, universe, store)
        if any(a["result"] == "UNRESOLVED" for a in report["attempts"]):
            return blocked(Blocker.IMPLEMENTATION, "PROVIDER_NORMALIZATION_INCOMPLETE", **report)
        if not report["facts"]:
            return blocked(Blocker.IMPLEMENTATION, "NO_NORMALIZED_PROVIDER_CANDIDATES", **report)
        return complete(**report)

    scoped_release = release_pins.applies(identity)

    def prepare_candidate(deps):
        from tools.scoring.vn30_issuer_preparation import prepare_bank

        context = prepare({"ticker": symbol, "referenceDate": cutoff, "sector": sector,
                           "purpose": "RETROSPECTIVE_RESEARCH",
                           "skill": "equity-s1-s5-assessment"}, universe)
        if sector != "BANK":
            return blocked(Blocker.IMPLEMENTATION, "GOAL_SECTOR_NORMALIZATION_ADAPTER_UNREGISTERED")
        bank = prepare_bank(context, research.document(SG01_CONTRACT),
                            inventory=deps["inventory"]["inventory"],
                            preflight_identity=identity if scoped_release else None)
        release = bank.get("executableRelease")
        if release and release["status"] != "REGISTERED_PREFLIGHT_ONLY":
            return blocked(Blocker.AUTHORITY, "SG01_RELEASE_REGISTRATION_REQUIRED",
                           release=release, historicalDrift=bank["nativePinBlockers"])
        if bank["nativePinBlockers"]:
            return blocked(Blocker.IMPLEMENTATION, "SG01_NATIVE_CATALOG_PIN_DRIFT", preparation=bank)
        return complete(preparation=bank)

    graph = {
        "initialize": Operation((), lambda _: complete()),
        "membership": Operation(("initialize",), lambda _: complete(security=member)),
        "security_sector": Operation(("membership",), lambda _: complete(sector=sector)),
        "inventory": Operation(("security_sector",), (lambda _: mbb_resume(identity)) if mbb else acquire_candidate,
                               refresh=True),
        "normalize": Operation(("inventory",), (lambda _: complete(reused=MBB_SUCCESSOR)) if mbb else prepare_candidate, refresh=not mbb),
        "challenge": Operation(("normalize", "inventory"), lambda deps: blocked(
            Blocker.REVIEW, "MBB_SUCCESSOR_REVIEWER_DISPOSITION_PENDING",
            **{key: value for key, value in deps["inventory"].items() if key != "status"}), True) if mbb else
            Operation(("effective_scores",), lambda deps: complete(reviewed=deps["effective_scores"]["reviewedRows"])),
        "execution_authority": Operation(("challenge" if mbb else "security_sector",),
                                         resolve_authority, refresh=True),
        "assess": Operation(("execution_authority", "normalize") if scoped_release else ("execution_authority",),
                            lambda deps: (research_preflight(identity, deps["execution_authority"]["grant"])
                                          if "grant" in deps["execution_authority"] else
                                          complete(preflight="STANDING_WR01_VALIDATES_AT_DISPATCH")), True),
        "effective_scores": Operation(("assess", "execution_authority"), dispatch, True),
        "research_adoption": Operation(("effective_scores", "execution_authority", "challenge"), accept_research, True),
        "dataset_admission": Operation(("normalize",)),
        "consumer": Operation(("dataset_admission", "research_adoption")),
        "formal_prepare": Operation(("consumer",)),
    }
    if mbb:
        graph["dataset_admission"] = Operation(("normalize",), lambda _: blocked(
            Blocker.HARD, "MBB_FORMAL_CAPITAL_DEFERRAL",
            required="2026-06-30 consolidated regulatory CAR or qualifying CET1"))
    for name, previous in zip(
        ("CA01", "register_executable", "CA02", "official_score", "persist_scorecard", "materialize",
         "qualify_release", "CA03", "publish", "deploy", "api_verify", "website_verify", "historical_verify",
         "database_integrity", "close", "report"),
        ("formal_prepare", "CA01", "register_executable", "CA02", "official_score", "persist_scorecard",
         "materialize", "qualify_release", "CA03", "publish", "deploy", "api_verify", "website_verify",
         "historical_verify", "database_integrity", "close"),
    ):
        graph[name] = Operation((previous,))
    graph.update({
        "delegation": Operation(("security_sector",), lambda _: exact_grant(identity), True),
        "reconcile": Operation(("inventory",), lambda deps: complete(inventoryHash=digest(deps["inventory"]))),
        "acquire": Operation(("inventory",)),
        "market": Operation(("inventory",)),
        "corporate_actions": Operation(("inventory",)),
        "evidence_improvement": Operation(("normalize",)),
        "cleanup": Operation(("database_integrity",)),
    })
    if not mbb:
        # Historical MBB replay is terminally held by its existing review gate.
        graph["financial_execution"] = Operation(("execution_authority",), financial_execution, True)
        assess = graph["assess"]
        graph["annual_baseline"] = Operation(("normalize", "execution_authority", "financial_execution"),
                                             lambda deps: complete(
                                                 operatingModel="ANNUAL_BASELINE_FIRST",
                                                 baseline=deps["financial_execution"].get("baseline"),
                                                 coverage=deps["financial_execution"].get("coverage"),
                                                 effectiveScorecard=deps["financial_execution"].get("effectiveScorecard"),
                                                 rubricCount=23,
                                                 cutoffFirstForbidden=True),
                                             True)
        graph["incremental_assessment"] = Operation(
            ("annual_baseline", "acquire", "market", "corporate_actions"),
            lambda deps: complete(
                operatingModel="ANNUAL_BASELINE_FIRST",
                annualBaseline=deps["annual_baseline"]["baseline"],
                chronologicalSources={
                    "acquire": deps["acquire"],
                    "market": deps["market"],
                    "corporate_actions": deps["corporate_actions"],
                },
                affectedOnly=True,
                cutoff=identity["cutoff"]),
            True)
        graph["assess"] = Operation(
            ("incremental_assessment", "execution_authority", "normalize"),
            assess.run, True)
        effective_scores = graph["effective_scores"]
        graph["effective_scores"] = Operation(
            ("assess", "incremental_assessment", "execution_authority"),
            effective_scores.run, True)
        graph.update({
            "disclosure_inventory": Operation(("security_sector",), disclosure_inventory, True),
            "reconcile": Operation(("inventory", "source_inventory"), lambda deps: complete(
                inventoryHash=digest(deps["inventory"]), mapping=sources.reconcile(
                    identity, deps["inventory"]["inventory"], deps["source_inventory"]["sources"])), True),
            "share_review": Operation(("security_sector",),
                                      lambda _: complete(review=sources.share_review(identity, universe)), True),
            "evidence_improvement": Operation(("acquire", "normalize"), lambda deps: blocked(
                Blocker.REVIEW, "REVIEWED_MAPPING_AND_FREEZE_REQUIRED",
                requirements=deps["normalize"]["preparation"]["mappingReview"],
                sourceReceipt=digest(deps["acquire"])), True),
            "financial_candidates": Operation(("security_sector",), financial_candidates, True),
            "source_inventory": Operation(("security_sector",),
                                          lambda _: complete(sources=sources.retained(identity)), True),
            "requirements": Operation(("security_sector",),
                                      lambda _: complete(rubrics=sources.requirements(sector)), True),
            "market": Operation(("source_inventory",), lambda deps: resolve_sources(deps, ("price",)), True),
            "corporate_actions": Operation(("source_inventory",),
                                           lambda deps: resolve_sources(deps, ("dividend", "treasury")), True),
            "capital_inputs": Operation(("security_sector",), lambda _: complete(
                **sources.capital_evidence(identity, universe, store, args.acquisition_start)), True),
            "acquire": Operation(("capital_inputs", "reconcile", "requirements", "financial_candidates", "market", "corporate_actions", "share_review"),
                                 lambda deps: complete(scope="SOURCE_CANDIDATES_ONLY",
                                                       receipts={k: digest(v) for k, v in deps.items()}), True),
        })
    # Collection cannot amend a frozen grant. Continue independently of authority.
    independent = ()
    if not mbb and args.target_stage not in {
            "initialize", "membership", "security_sector", "inventory", "delegation",
            "reconcile", "market", "corporate_actions", "acquire"}:
        independent = ("disclosure_inventory", "acquire")
    report = drive(Rollout(store, universe), identity, graph, args.target_stage, independent=independent)
    operations = report["operations"]
    if "requirements" in operations:
        report["capabilityReview"] = sources.review(operations)
    report["operatingModel"] = "ANNUAL_BASELINE_FIRST"
    report["annualBaselineFirst"] = True
    report["lifecycleOrder"] = [
        "annual_baseline",
        "incremental_assessment",
        "assess",
        "effective_scores",
    ]
    return report
