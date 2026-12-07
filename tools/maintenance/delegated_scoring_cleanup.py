"""Trusted-host successor for exact, reversible scoring cleanup."""
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import stat
import subprocess

from tools.maintenance import scoring_cleanup as cleanup
from tools.maintenance.common import atomic_json, digest_json
from tools.scoring.delegated_approval import instant, require, resolve_delegated
from tools.scoring.vn30_delegation_discovery import discover

CRITERIA = {"version": "scoring-cleanup-v1", "reviewerMode": "SCOPED_DELEGATED_AI",
            "requiredPriorReceipts": ["websiteReadback"],
            "checks": ["eligiblePlan", "exactPlan", "archiveOutsideRepository", "publicationScope", "historicalReferences"]}


def historical_references(root, row):
    candidate = Path(row["path"])
    refs = set()
    for token in (candidate.name, row["sha256"]):
        history = subprocess.check_output(
            ["git", "log", "--all", "--format=", "--name-only", "--full-history",
             "--root", "-m", "-S", token, "--", "."], cwd=root, text=True,
        )
        refs.update(name for name in history.splitlines() if name and name != candidate.as_posix())
    return sorted(refs)


def apply_delegated(*, rollout, scope, inventory, database, archive, envelope, public_key,
                    executor, environment, revocation_lookup, expected_plan_hash, auto_operator=None):
    """Apply only from an operator-installed host using its configured lock and trust store.

    The execution store must be private to the host. A pending receipt fences
    uncertain effects until an operator reconciles the archive and source.
    """
    root = cleanup.ROOT.resolve()
    member = rollout.universe.eligible(scope["ticker"], scope["cutoff"])
    require(scope["universe"] == rollout.universe.pin and scope["sector"] in rollout.universe.sectors
            and scope["environment"] == environment,
            "RESOLVED_SCOPE_MISMATCH")
    archive = Path(archive).resolve()
    store = rollout.store / "delegation-receipts"
    require(not store.is_relative_to(root), "PRIVATE_EXECUTION_STORE_REQUIRED")
    require(not archive.is_relative_to(rollout.store), "ARCHIVE_MUST_BE_OUTSIDE_EXECUTION_STORE")
    require(not archive.is_relative_to(root), "ARCHIVE_MUST_BE_OUTSIDE_REPOSITORY")
    with rollout.lock():
        require(store.resolve() == store, "DELEGATION_RECEIPT_PATH_ALIAS")
        store.mkdir(mode=0o700, exist_ok=True)
        require(not stat.S_IMODE(store.stat().st_mode) & 0o077, "PRIVATE_EXECUTION_STORE_REQUIRED")
        report = cleanup.plan(root, scope["ticker"], inventory, Path(database))
        plan_hash = digest_json(report)
        database = Path(database).resolve()
        require(not report["blocker"], report["blocker"])
        readback = json.loads(cleanup.file_at(root, inventory["websiteReadback"]["path"]).read_text())
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute("SELECT body FROM current_score_artifact WHERE id=?",
                             (readback["scorecardId"],)).fetchone()
        require(row is not None, "PUBLISHED_ARTIFACT_REQUIRED")
        stored = json.loads(row[0])
        card = stored["card"]
        publication_scope = (
            card["securityId"] == member["securityId"] and readback["cutoff"] == scope["cutoff"]
            and card["input"]["normalization"]["sector"] == scope["sector"]
            and card["input"]["reference"]["data"]["version"] == scope["universe"]["version"]
            and stored["authorization"]["purpose"] == scope["purpose"]
        )
        request = {**scope, "operation": "REVERSIBLE_CLEANUP", "methodology": "scoring-cleanup-v1",
                   "subjectId": f"cleanup:{scope['ticker']}:{plan_hash}",
                   "subjectHash": digest_json({"planHash": plan_hash, "archive": str(archive),
                                               "database": str(database)})}
        if auto_operator is not None:
            require(publication_scope, "CLEANUP_PUBLICATION_SCOPE_MISMATCH")
            decision = discover(auto_operator, universe=rollout.universe, security_id=card["securityId"],
                                scope=scope, executor=executor, operations={request["operation"]},
                                methodology=request["methodology"], criteria=CRITERIA["version"])
            require(decision["status"] == "SELECTED", decision["status"])
            envelope = auto_operator.load(decision["delegationId"])
        receipt = resolve_delegated(
            envelope, public_key=public_key, executor=executor, request=request, criteria=CRITERIA,
            revocation_lookup=revocation_lookup, attempted=lambda _: 0,
            consumed=lambda op: (store / f"{op}.json").exists(),
            prior_receipts=lambda _: {"websiteReadback": inventory["websiteReadback"]["sha256"]},
            validate=lambda _: {"eligiblePlan": bool(report["eligible"]) and not report["blocker"],
                                "exactPlan": plan_hash == expected_plan_hash,
                                "archiveOutsideRepository": not archive.is_relative_to(root),
                                "publicationScope": publication_scope,
                                "historicalReferences": not any(historical_references(root, row)
                                                                  for row in report["eligible"])},
        )
        if auto_operator is not None:
            require(receipt["delegationHash"] == decision["delegationHash"], "SELECTION_HASH_CHANGED")
            receipt["delegationResolution"] = decision
        require(digest_json(cleanup.plan(root, scope["ticker"], inventory, database)) == plan_hash,
                "CLEANUP_PLAN_CHANGED_BEFORE_APPLY")
        require(datetime.now(timezone.utc) < instant(receipt["expiresAt"]), "DELEGATION_INACTIVE")
        require(revocation_lookup(receipt["delegationId"], receipt["delegationHash"]) is False,
                "DELEGATION_REVOKED_OR_STATUS_UNKNOWN")
        path = store / f"{receipt['operationId']}.json"
        atomic_json(path, {**receipt, "executionOutcome": "PENDING_RECONCILIATION"}, immutable=True)
        cleanup.apply(root, archive, report, plan_hash)
        outcome = {**receipt, "executionOutcome": "APPLIED", "planHash": plan_hash,
                   "archive": str(archive)}
        atomic_json(path, outcome)
        return outcome


def apply_registered(*, operator_store, delegation_id, auto=False, **kwargs):
    """Use the host-configured store; serialize protected writes with revocation."""
    with operator_store.lock():
        require(not auto or delegation_id is None, "AUTO_AND_EXPLICIT_DELEGATION_CONFLICT")
        signed = None if auto else operator_store.load(delegation_id)
        return apply_delegated(
            envelope=signed, auto_operator=operator_store if auto else None,
            public_key=operator_store.key,
            revocation_lookup=operator_store.revoked,
            **kwargs,
        )
