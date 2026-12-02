"""Single-ticker lifecycle entry point with governed retained-publication replay."""
import argparse
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

from tools.scoring import vn30_company_assessment_release as release
from tools.scoring import vn30_rubric_registry
from tools.scoring import vn30_research_readiness as research
from tools.scoring.vn30_company_assessment import ROOT
from control import day, pinned, ticker
from membership_lifecycle import resolve_universe

INDEX = ROOT / "docs/fundamental-data-engine/vn30-research-consolidation/VN30_TICKER_LIFECYCLE_INDEX.json"
STAGES = (
    "initialize", "membership", "security_sector", "delegation", "reconcile",
    "inventory", "acquire", "normalize", "market", "corporate_actions", "assess",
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
    return {"status": "PASS", "lifecycle": entry["lifecycle"], "card": card,
            "publication": result["publication"], "publicationHash": result["publicationHash"],
            "databaseIntegrity": "ok", "artifacts": entry["artifacts"]}


def staged_research(args, universe, symbol, cutoff):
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
    return research.run(SimpleNamespace(
        ticker=[symbol], cutoff=cutoff, universe_version=universe.pin["version"], mode=mode,
        sector=args.sector, methodology_version=research.METHOD, authorization=args.research_authorization,
        store=args.store, analyst=args.analyst, reviewer=args.reviewer,
        result_readback=args.research_result_readback,
    ))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--ticker", action="append", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument("--universe-version", default="effective")
    parser.add_argument("--mode", required=True, choices=("replay", "status", "new", "resume",
                                                          "incremental", "publication-resume", "maintenance"))
    parser.add_argument("--target-stage", choices=STAGES, default="report")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--safe-retry", action="store_true")
    parser.add_argument("--delegation-id")
    parser.add_argument("--research-authorization", help="SHA-256 of a registered isolated WR01 owner grant")
    parser.add_argument("--research-mode", choices=("full", "incremental"))
    parser.add_argument("--store", help="WR01 isolated temporary directory")
    parser.add_argument("--sector")
    parser.add_argument("--analyst", type=Path)
    parser.add_argument("--reviewer", type=Path)
    parser.add_argument("--research-result-readback", action="store_true")
    parser.add_argument("--database", type=Path, default=ROOT / "data/vn30.sqlite")
    args = parser.parse_args(argv)
    try:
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
        research_options = any((args.research_authorization, args.research_mode, args.store, args.sector,
                                args.analyst, args.reviewer, args.research_result_readback))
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
            else:
                history = [row for row in index["historicalRecords"]
                           if (row["ticker"], row["cutoff"]) == (symbol, cutoff)]
                for row in history:
                    pinned(ROOT, row["reference"])
                report.update(status="READ_ONLY", indexedLifecycle=entry, historicalRecords=history,
                              dryRun=args.dry_run)
        elif not entry and not args.dry_run and research_options:
            if args.delegation_id or args.safe_retry:
                raise ValueError("WR01_REQUIRES_EXACT_DIRECT_RESEARCH_GRANT_AND_NATIVE_RETRY")
            result = staged_research(args, universe, symbol, cutoff)
            report.update(status=result["status"], research=result, outputScope="ISOLATED_RESEARCH_ONLY")
        else:
            report.update(status="BLOCKED_WITH_EXACT_DEPENDENCIES", resumeAt="reconcile",
                          blockers=["FROZEN_LIFECYCLE_REQUIRES_SEPARATE_REASSESSMENT_CAMPAIGN"]
                          if entry else ["NO_QUALIFIED_LIFECYCLE_MUTATION_HOST_OR_STAGE_ADAPTERS"],
                          dryRun=args.dry_run)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return int(report["status"].startswith("BLOCKED") and not args.dry_run)
    except (KeyError, OSError, TypeError, ValueError, sqlite3.Error, AttributeError) as error:
        print(json.dumps({"status": "BLOCKED_WITH_EXACT_DEPENDENCIES", "reason": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
