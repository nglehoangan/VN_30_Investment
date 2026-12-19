"""Prospective signed consumption of the existing Company Assessment release services in isolation."""
from contextlib import closing, nullcontext
from datetime import datetime, timezone
import json
from pathlib import Path
from tools.maintenance.campaign_retention import durable_store, isolated_store

from tools.maintenance.common import atomic_json, digest_json
from tools.scoring import vn30_company_assessment_release as release
from tools.scoring.delegated_approval import instant, require, resolve_delegated

MATERIALIZE = "ISOLATED_COMPANY_MATERIALIZE"
PUBLISH = "ISOLATED_COMPANY_PUBLISH"
CRITERIA = "isolated-company-release-v1"


def run_registered(*, rollout, operator, delegation_id, executor, entry, database, select=None):
    """Run materialize, publish and readback with exact subjects and durable retry state.

    The historical gates still enforce their direct source, review and executable
    authority. The signed grant controls consumption of those services.
    """
    database = Path(database).resolve(strict=True)
    retained = durable_store(release.ROOT, rollout.store)
    target_isolated = (database.is_relative_to(rollout.store / "disposable") if retained
                       else isolated_store(release.ROOT, database))
    require(isolated_store(release.ROOT, rollout.store) and target_isolated
            and database.stat().st_nlink == 1, "DISPOSABLE_RELEASE_TARGET_REQUIRED")
    release.check_target(entry, database)
    card = release.qualify(entry)
    identity = card["identity"]
    member = rollout.universe.eligible(identity["ticker"], identity["cutoff"])
    require(member["securityId"] == identity["securityId"]
            and rollout.universe.pin["version"] == identity["universeVersion"],
            "ISOLATED_RELEASE_UNIVERSE_SCOPE")
    scope = {key: identity[key] for key in ("ticker", "sector", "cutoff")}
    scope.update(universe=rollout.universe.pin, purpose=release.ca.PURPOSE, environment="ISOLATED_FIXTURE")
    release_approval = release.release_approval(entry, card)
    subject = release.release_subject(card)
    subject.update(database=str(database), publicationAuthority=release_approval["sha256"])
    subject_hash = digest_json(subject)
    release_store = rollout.store / "delegated-release"
    require(operator is not None or select is not None, "OPERATOR_STORE_REQUIRED")
    operator_lock = operator.lock() if operator is not None else nullcontext()
    with operator_lock, rollout.lock():
        if select:
            require(release_store.resolve() == release_store, "EXECUTION_PATH_ALIAS_REJECTED")
            pins = set()
            for path in sorted(release_store.glob("*/*.json")):
                operation = path.stem
                if operation not in (MATERIALIZE, PUBLISH):
                    continue
                require(path.resolve() == path, "EXECUTION_PATH_ALIAS_REJECTED")
                approval = json.loads(path.read_text())["approval"]
                if approval["request"] == {**scope, "operation": operation,
                                           "methodology": card["methodologyId"],
                                           "subjectId": card["id"], "subjectHash": subject_hash}:
                    checkpoint_id = approval["delegationId"]
                    expected_run = digest_json({"scope": scope, "subject": subject,
                                                "delegationId": checkpoint_id})
                    require(path.parent.name == expected_run, "ISOLATED_RELEASE_CHECKPOINT_CONFLICT")
                    pins.add((checkpoint_id, approval["delegationHash"]))
            require(len(pins) <= 1, "AMBIGUOUS_DELEGATED_RELEASE_CHECKPOINT")
            checkpoint = dict(zip(("delegationId", "delegationHash"), next(iter(pins)))) if pins else None
            selected = select({**scope, "subjectId": card["id"], "subjectHash": subject_hash},
                              identity["securityId"], {MATERIALIZE, PUBLISH},
                              card["methodologyId"], CRITERIA, checkpoint)
            delegation_id = selected["delegationId"]
        run_id = digest_json({"scope": scope, "subject": subject, "delegationId": delegation_id})
        home = release_store / run_id
        require(home.resolve() == home, "EXECUTION_PATH_ALIAS_REJECTED")
        signed = operator.load(delegation_id)
        if select:
            require(signed["sha256"] == selected["delegationHash"], "SELECTION_HASH_CHANGED")
        previous = {"executable": card["formalAuthority"]["sha256"], "review": card["formalReview"]["sha256"]}
        receipts = {}
        for operation, service in ((MATERIALIZE, release.materialize), (PUBLISH, release.publish)):
            path = home / f"{operation}.json"
            request = {**scope, "operation": operation, "methodology": card["methodologyId"],
                       "subjectId": card["id"], "subjectHash": subject_hash}
            if path.exists():
                require(not path.is_symlink(), "EXECUTION_PATH_ALIAS_REJECTED")
                pending = json.loads(path.read_text())
                require(pending["approval"]["request"] == request
                        and pending["approval"]["previousReceipts"] == previous
                        and pending["approval"]["delegationHash"] == signed["sha256"],
                        "ISOLATED_RELEASE_CHECKPOINT_CONFLICT")
                if pending["status"] == "COMPLETED":
                    # Corroborate the checkpoint against the actual persisted results.
                    if operation == MATERIALIZE:
                        with closing(release.open_db(database)) as db:
                            observed = release.score_row(db, card)
                        require(observed == pending["result"]["scorecardHash"] == subject["scorecardHash"],
                                "ISOLATED_MATERIALIZATION_CHECKPOINT_DRIFT")
                    else:
                        observed = release.published(entry, database)
                        require(observed and observed["publicationHash"] == pending["result"]["publicationHash"],
                                "ISOLATED_PUBLICATION_CHECKPOINT_DRIFT")
                    receipts[operation] = pending
                    previous = {**previous, "materialization": digest_json(pending)}
                    continue
                require(pending["status"] == "PENDING", "UNKNOWN_RELEASE_CHECKPOINT_STATE")
                attempts = pending["attempt"] + 1
            else:
                attempts = 0
            approval = resolve_delegated(
                signed, public_key=operator.key, executor=executor, request=request,
                criteria={"version": CRITERIA, "reviewerMode": "SCOPED_DELEGATED_AI",
                          "requiredPriorReceipts": list(previous), "checks": ["exactServiceQualification"]},
                revocation_lookup=operator.revoked, attempted=lambda _: attempts, consumed=lambda _: False,
                prior_receipts=lambda _: previous,
                validate=lambda _: {"exactServiceQualification": release.qualify(entry) == card
                                     and release.release_approval(entry, card) == release_approval},
            )
            atomic_json(path, {"status": "PENDING", "approval": approval, "attempt": attempts})
            require(not operator.revoked(delegation_id, signed["sha256"])
                    and datetime.now(timezone.utc) < instant(approval["expiresAt"]),
                    "DELEGATED_RELEASE_NOT_ACTIVE_AT_WRITE")
            result = service(entry, database)
            receipt = {"status": "COMPLETED", "approval": approval, "attempt": attempts, "result": result}
            atomic_json(path, receipt)
            receipts[operation] = receipt
            previous = {**previous, "materialization": digest_json(receipt)}
        observed = release.published(entry, database)
        require(observed and observed["card"] == card, "ISOLATED_RELEASE_READBACK_REQUIRED")
        return {"status": "ISOLATED_RELEASE_VERIFIED", "runId": run_id, "operations": receipts,
                "readback": observed["publicationHash"]}
