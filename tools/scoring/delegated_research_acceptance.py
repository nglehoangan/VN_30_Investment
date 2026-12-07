"""Accept a persisted WR01 result under a signed research-only fixture grant."""
from contextlib import nullcontext
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from tools.maintenance.campaign_retention import isolated_store

from tools.maintenance.common import atomic_json, digest_json, sha256_file
from tools.scoring.delegated_approval import ISOLATED_RESEARCH_ACCEPT, instant, require, resolve_delegated
from tools.scoring import vn30_research_readiness as research

CRITERIA = "isolated-wr01-acceptance-v1"


def accept(*, args, rollout, operator, delegation_id, executor, select=None, standing=None):
    store = rollout.store
    require(isolated_store(research.ROOT, args.store)
            and Path(args.store).resolve() == store and args.result_readback
            and not args.analyst and not args.reviewer,
            "ISOLATED_COMPLETED_WR01_READBACK_REQUIRED")
    require(operator is not None or select is not None, "OPERATOR_STORE_REQUIRED")
    require(standing is None or standing.operator is operator, "STANDING_ACCEPTANCE_OPERATOR_MISMATCH")
    with operator.lock() if operator is not None else nullcontext():
        signed = operator.load(delegation_id) if select is None else None
        result = standing.run_locked(args) if standing else research.run(args)
        require(result["status"] == "COMPLETED", "RESEARCH_RESULT_NOT_COMPLETE")
        execution = result["executionId"]
        require(re.fullmatch(r"exec-[a-f0-9]{24}", execution), "INVALID_WR01_EXECUTION_ID")
        symbol = args.ticker[0]
        queue_id = result["queueId"]
        with rollout.lock():
            jobs = rollout.jobs(queue_id)
            require(len(jobs) == 1 and jobs[0]["executionId"] == execution
                    and jobs[0]["request"]["ticker"] == symbol, "EXACT_WR01_EXECUTION_REQUIRED")
            job = jobs[0]
            home = rollout.home(job)
            state = rollout.state(job)
            require(state["status"] == "COMPLETED" and state["resultHash"] ==
                    digest_json({k: v for k, v in result.items() if k not in {"queueId", "dispatchHash"}}),
                    "WR01_PERSISTED_RESULT_CHANGED")
            output = [row["result"] for row in result["evidence"] if row["stage"] == "SCORING"]
            require(len(output) == 1, "WR01_SCORECARD_REQUIRED")
            card = output[0]
            identity = card["identity"]
            require(card["contract"] == "vn30-wr01-scorecard-v1"
                    and card["status"] == "PENDING_OWNER_ACCEPTANCE"
                    and card["scope"] == "ISOLATED_RESEARCH_ONLY" and card["formalScore"] is None
                    and card["publicationAuthorized"] is False and card["executionId"] == execution
                    and identity["universe"] == rollout.universe.pin, "RESEARCH_ONLY_SCOPE_REQUIRED")
            research.validate_coverage(card["rubrics"], card["coverage"], card["researchScore"])
            result_path = home / state["resultFile"]
            analyst_path = home / ("REVISION.json" if (home / "REVISION.json").is_file() else "ANALYST.json")
            evidence = {"workerResult": result_path, "dispatch": home / "DISPATCH.json",
                        "analyst": analyst_path, "review": home / "REVIEW.json"}
            require(all(file.resolve() == file and file.is_file() for file in evidence.values()),
                    "WR01_ACCEPTANCE_ARTIFACT_MISSING_OR_ALIASED")
            for key, expected in (("dispatch", card["dispatchHash"]), ("analyst", card["analystHash"]),
                                  ("review", card["reviewHash"])):
                require(digest_json(json.loads(evidence[key].read_text())) == expected,
                        "WR01_ACCEPTANCE_PREREQUISITE_DRIFT")
            artifacts = {key: {"path": str(file), "sha256": sha256_file(file)}
                         for key, file in evidence.items()}
            subject = {"artifacts": artifacts, "scorecardHash": digest_json(card), "executionId": execution}
            request = {"ticker": symbol, "cutoff": identity["cutoff"], "sector": identity["sector"],
                       "universe": identity["universe"], "purpose": "RETROSPECTIVE_RESEARCH",
                       "environment": "ISOLATED_FIXTURE", "operation": ISOLATED_RESEARCH_ACCEPT,
                       "methodology": identity["methodology"], "subjectId": execution,
                       "subjectHash": digest_json(subject)}
            previous = {"executionGrant": card["authorization"]["sha256"], "review": card["reviewHash"],
                        "workerResult": state["resultHash"]}
            path = home / "DELEGATED_RESEARCH_ACCEPTANCE.json"
            require(not path.is_symlink(), "EXECUTION_PATH_ALIAS_REJECTED")
            receipt = json.loads(path.read_text()) if path.exists() else None
            if select:
                member = rollout.universe.eligible(symbol, identity["cutoff"])
                selected = select(
                    request, member["securityId"], {ISOLATED_RESEARCH_ACCEPT},
                    identity["methodology"], CRITERIA, receipt["approval"] if receipt else None,
                )
                delegation_id = selected["delegationId"]
                signed = operator.load(delegation_id)
                require(signed["sha256"] == selected["delegationHash"], "SELECTION_HASH_CHANGED")
            approval = resolve_delegated(
                signed, public_key=operator.key, executor=executor, request=request,
                criteria={"version": CRITERIA, "reviewerMode": "SCOPED_DELEGATED_AI",
                          "requiredPriorReceipts": list(previous), "checks": ["persistedResult"]},
                revocation_lookup=operator.revoked, attempted=lambda _: 0, consumed=lambda _: False,
                prior_receipts=lambda _: previous,
                validate=lambda _: {"persistedResult": all(sha256_file(file) == artifacts[key]["sha256"]
                                                            for key, file in evidence.items())},
            )
            require(not operator.revoked(delegation_id, signed["sha256"])
                    and datetime.now(timezone.utc) < instant(approval["expiresAt"]),
                    "RESEARCH_DELEGATION_NOT_ACTIVE_AT_WRITE")
            if receipt is not None:
                require(receipt["approval"]["request"] == request
                        and receipt["approval"]["delegationHash"] == signed["sha256"]
                        and receipt["state"] == "ACCEPTED_RESEARCH_ONLY"
                        and receipt["approval"]["operationId"] == approval["operationId"]
                        and receipt["identity"] == identity and receipt["subject"] == subject
                        and receipt["parentCheckpointHash"] == state["resultHash"],
                        "RESEARCH_ACCEPTANCE_CHECKPOINT_CONFLICT")
                return receipt
            receipt = {"contract": "vn30-isolated-research-acceptance-v1", "state": "ACCEPTED_RESEARCH_ONLY",
                       "campaignId": execution, "parentCheckpointHash": state["resultHash"],
                       "subject": subject, "approval": approval, "identity": identity,
                       "nextStage": "SOURCE_ADMISSION", "formalAuthority": False}
            atomic_json(path, receipt, immutable=True)
            return receipt


def prepare_formal_lineage(**options):
    """Reconcile exact acceptance, then prepare an isolated admission handoff."""
    receipt = accept(**options)
    artifacts = receipt["subject"]["artifacts"]
    worker_path = Path(artifacts["workerResult"]["path"])
    require(sha256_file(worker_path) == artifacts["workerResult"]["sha256"],
            "WR01_FORMAL_PREDECESSOR_CHANGED")
    result = json.loads(worker_path.read_text())
    require(digest_json(result) == receipt["parentCheckpointHash"], "WR01_FORMAL_PREDECESSOR_CHANGED")
    cards = [row["result"] for row in result["evidence"] if row["stage"] == "SCORING"]
    require(len(cards) == 1, "WR01_SCORECARD_REQUIRED")
    card = cards[0]
    require(card["identity"] == receipt["identity"] and card["executionId"] == receipt["campaignId"]
            and digest_json(card) == receipt["subject"]["scorecardHash"],
            "WR01_FORMAL_PREDECESSOR_CHANGED")
    identity = receipt["identity"]
    member = options["rollout"].universe.eligible(identity["ticker"], identity["cutoff"])
    lineage = {
        "contract": "vn30-wr01-formal-lineage-candidate-v1",
        "state": "PENDING_PURPOSE_SPECIFIC_ADMISSION",
        "environment": "ISOLATED_FIXTURE",
        "identity": {**identity, "securityId": member["securityId"], "exchange": member["exchange"]},
        "research": {"acceptanceHash": digest_json(receipt), "executionId": card["executionId"],
                     "resultHash": receipt["parentCheckpointHash"], "scorecardHash": digest_json(card),
                     "dispatchHash": card["dispatchHash"], "analystHash": card["analystHash"],
                     "reviewHash": card["reviewHash"], "freeze": card["freeze"],
                     "methodologyPins": card["methodologyPins"]},
        "formalAuthority": False,
    }
    target = next((parent for parent in worker_path.parents if parent.name == receipt["campaignId"]), None)
    require(target is not None and target.is_relative_to(options["rollout"].store),
            "WR01_FORMAL_LINEAGE_STORE_SCOPE")
    path = target / "FORMAL_LINEAGE_CANDIDATE.json"
    with options["rollout"].lock():
        require(not path.is_symlink(), "EXECUTION_PATH_ALIAS_REJECTED")
        atomic_json(path, lineage, immutable=True)
    return lineage


def read_formal_predecessor(candidate, rollout, operator):
    """Verify archived fixture lineage without renewing or consuming any authority."""
    from tools.scoring.delegated_approval import HEX
    from tools.scoring.vn30_standing_research import verify_reviewer_submission

    path = Path(candidate).absolute()
    require(path.resolve() == path and path.is_relative_to(rollout.store)
            and isolated_store(research.ROOT, rollout.store)
            and path.name == "FORMAL_LINEAGE_CANDIDATE.json", "WR01_FORMAL_LINEAGE_STORE_SCOPE")
    lineage = json.loads(path.read_text())
    identity = lineage["identity"]
    ref = lineage["research"]
    execution = ref["executionId"]
    require(lineage["contract"] == "vn30-wr01-formal-lineage-candidate-v1"
            and lineage["formalAuthority"] is False and lineage["environment"] == "ISOLATED_FIXTURE"
            and re.fullmatch(r"exec-[a-f0-9]{24}", execution)
            and path.parent == rollout.store / "executions" / identity["ticker"] / execution,
            "WR01_FORMAL_LINEAGE_IDENTITY")
    member = rollout.universe.eligible(identity["ticker"], identity["cutoff"], identity["exchange"])
    require(identity["universe"] == rollout.universe.pin and identity["securityId"] == member["securityId"],
            "WR01_FORMAL_LINEAGE_IDENTITY")
    home = path.parent
    receipt_path = home / "DELEGATED_RESEARCH_ACCEPTANCE.json"
    require(not receipt_path.is_symlink(), "WR01_ACCEPTANCE_ARTIFACT_MISSING_OR_ALIASED")
    receipt = json.loads(receipt_path.read_text())
    request = receipt["approval"]["request"]
    require(digest_json(receipt) == ref["acceptanceHash"]
            and receipt["contract"] == "vn30-isolated-research-acceptance-v1"
            and receipt["state"] == "ACCEPTED_RESEARCH_ONLY" and receipt["formalAuthority"] is False
            and receipt["campaignId"] == request["subjectId"] == execution
            and request["subjectHash"] == digest_json(receipt["subject"])
            and request["operation"] == ISOLATED_RESEARCH_ACCEPT and request["environment"] == "ISOLATED_FIXTURE"
            and request["purpose"] == "RETROSPECTIVE_RESEARCH", "WR01_FORMAL_ACCEPTANCE_BINDING")
    require(receipt["identity"] == {k: v for k, v in identity.items() if k not in {"securityId", "exchange"}}
            and all(request[k] == identity[k] for k in ("ticker", "sector", "cutoff", "universe", "methodology")),
            "WR01_FORMAL_ACCEPTANCE_BINDING")

    approval = receipt["approval"]
    signed = operator.load(approval["delegationId"])
    parent = signed["payload"]
    require(signed["sha256"] == approval["delegationHash"]
            and approval["acceptanceCriteria"] == parent["acceptanceCriteriaVersion"] == CRITERIA
            and approval["executor"] == parent["executor"] and approval["policyResult"] == "APPROVED"
            and ISOLATED_RESEARCH_ACCEPT in parent["allowedOperations"]
            and all(request[k] == v for k, v in parent["scope"].items())
            and request["methodology"] in parent["methodologyVersions"]
            and instant(parent["validFrom"]) <= instant(approval["approvedAt"]) < instant(parent["expiresAt"]),
            "WR01_FORMAL_ACCEPTANCE_AUTHORITY")
    require(not operator.revoked(approval["delegationId"], signed["sha256"]), "WR01_FORMAL_ACCEPTANCE_REVOKED")

    artifacts = receipt["subject"]["artifacts"]
    require(set(artifacts) == {"workerResult", "dispatch", "analyst", "review"}, "WR01_FORMAL_ARTIFACT_SET")
    bodies = {}
    for kind, pin in artifacts.items():
        file = Path(pin["path"])
        require(file.resolve() == file and file.is_relative_to(home)
                and sha256_file(file) == pin["sha256"], "WR01_FORMAL_PREDECESSOR_CHANGED")
        bodies[kind] = json.loads(file.read_text())
    result = bodies["workerResult"]
    cards = [row["result"] for row in result["evidence"] if row["stage"] == "SCORING"]
    require(result["status"] == "COMPLETED" and digest_json(result) == ref["resultHash"]
            == receipt["parentCheckpointHash"] and len(cards) == 1, "WR01_FORMAL_PREDECESSOR_CHANGED")
    card = cards[0]
    require(digest_json(card) == ref["scorecardHash"] == receipt["subject"]["scorecardHash"]
            and card["identity"] == receipt["identity"] and card["executionId"] == execution
            and card["freeze"] == ref["freeze"] and card["methodologyPins"] == ref["methodologyPins"]
            and all(digest_json(bodies[k]) == ref[k + "Hash"] == card[k + "Hash"]
                    for k in ("dispatch", "analyst", "review")), "WR01_FORMAL_PREDECESSOR_CHANGED")
    research.validate_coverage(card["rubrics"], card["coverage"], card["researchScore"])
    require(HEX.fullmatch(ref["reviewHash"]), "WR01_FORMAL_REVIEW_DIGEST")
    proof_path = home / ("signed-review-" + ref["reviewHash"] + ".json")
    require(proof_path.resolve() == proof_path, "WR01_FORMAL_REVIEW_PATH")
    proof = json.loads(proof_path.read_text())
    review_auth = proof["authorization"]
    review_grant = operator.load(review_auth["delegationId"])
    require(review_grant["sha256"] == review_auth["delegationHash"]
            and review_auth["reviewerKeyHash"] == review_grant["payload"]["research"]["reviewerKeyHash"]
            and not operator.revoked(review_auth["delegationId"], review_auth["delegationHash"]),
            "WR01_FORMAL_REVIEW_AUTHORITY")
    verify_reviewer_submission(proof["envelope"], operator.key, review_auth, bodies["dispatch"], bodies["analyst"])
    freeze = research.document(ref["freeze"])
    require(freeze["identity"] == receipt["identity"], "WR01_FORMAL_FREEZE_SCOPE")
    for source in freeze["sources"].values():
        research.pinned(research.ROOT, source["pin"])
    return lineage
