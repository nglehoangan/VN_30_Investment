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


def accept(*, args, rollout, operator, delegation_id, executor, select=None):
    store = rollout.store
    require(isolated_store(research.ROOT, args.store)
            and Path(args.store).resolve() == store and args.result_readback
            and not args.analyst and not args.reviewer,
            "ISOLATED_COMPLETED_WR01_READBACK_REQUIRED")
    require(operator is not None or select is not None, "OPERATOR_STORE_REQUIRED")
    with operator.lock() if operator is not None else nullcontext():
        signed = operator.load(delegation_id) if select is None else None
        result = research.run(args)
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
            if receipt is not None:
                require(receipt["approval"]["request"] == request
                        and receipt["approval"]["delegationHash"] == signed["sha256"]
                        and receipt["state"] == "ACCEPTED_RESEARCH_ONLY",
                        "RESEARCH_ACCEPTANCE_CHECKPOINT_CONFLICT")
                return receipt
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
            receipt = {"contract": "vn30-isolated-research-acceptance-v1", "state": "ACCEPTED_RESEARCH_ONLY",
                       "campaignId": execution, "parentCheckpointHash": state["resultHash"],
                       "subject": subject, "approval": approval, "identity": identity,
                       "nextStage": "SOURCE_ADMISSION", "formalAuthority": False}
            atomic_json(path, receipt, immutable=True)
            return receipt
