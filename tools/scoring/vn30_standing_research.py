"""Signed standing research scope and attributable WR01 handoff verification."""
from hashlib import sha256

from tools.scoring.delegated_approval import HEX, instant, require, verify_signature
from tools.maintenance.common import digest_json

CONTRACT = "vn30-standing-research-v2"
CRITERIA = "vn30-isolated-standing-research-v2"
OPERATIONS = frozenset({
    "RESEARCH_PUBLIC_ACQUIRE", "RESEARCH_NORMALIZE", "RESEARCH_PREPARE",
    "RESEARCH_EVALUATE_ISOLATED", "RESEARCH_CHECKPOINT_RESUME",
})


def validate_policy(payload):
    from control import day

    policy = payload["research"]
    scope = payload["scope"]
    require(set(policy) == {"securityId", "through", "worker", "methodologyPinsHash",
                            "sourcePolicies", "analyst", "reviewer", "reviewerKeyHash"},
            "STANDING_RESEARCH_POLICY_FIELDS")
    require(payload["acceptanceCriteriaVersion"] == CRITERIA
            and scope["environment"] == "ISOLATED_RESEARCH" and scope["purpose"] == "RETROSPECTIVE_RESEARCH"
            and day(scope["cutoff"]) <= day(policy["through"])
            and set(payload["allowedOperations"]) <= OPERATIONS,
            "STANDING_RESEARCH_SCOPE")
    require(instant(payload["validFrom"]) < instant(payload["expiresAt"])
            and all(isinstance(policy[key], str) and policy[key].strip()
                    for key in ("securityId", "analyst", "reviewer"))
            and policy["analyst"] != policy["reviewer"], "STANDING_RESEARCH_ROLES")
    require(all(HEX.fullmatch(policy[key]) for key in ("worker", "methodologyPinsHash", "reviewerKeyHash")),
            "STANDING_RESEARCH_DIGESTS")
    policies = policy["sourcePolicies"]
    require(isinstance(policies, list) and policies and len(policies) == len(set(policies))
            and all(HEX.fullmatch(item) for item in policies), "STANDING_RESEARCH_SOURCE_POLICIES")


def select_operation(operator, *, universe, executor, binding, operation, checkpoint=None):
    """Resolve one active grant for one prepared operation. Never issues a grant."""
    from tools.scoring.vn30_delegation_discovery import least_privilege

    require(operation in OPERATIONS and executor and set(binding) == {
        "ticker", "cutoff", "securityId", "sector", "universe", "methodology", "methodologyPinsHash",
        "worker", "analyst", "reviewer", "sourcePolicyHash", "inputHash", "freezeHash",
    }, "EXACT_STANDING_OPERATION_REQUIRED")
    member = universe.eligible(binding["ticker"], binding["cutoff"])
    require(binding["universe"] == universe.pin and binding["securityId"] == member["securityId"]
            and HEX.fullmatch(binding["inputHash"]) and HEX.fullmatch(binding["sourcePolicyHash"])
            and (operation != "RESEARCH_EVALUATE_ISOLATED" or binding["freezeHash"] is not None)
            and (binding["freezeHash"] is None or HEX.fullmatch(binding["freezeHash"])),
            "STANDING_EXECUTION_BINDING")
    require(not checkpoint or (checkpoint["operation"] == operation
                              and checkpoint["bindingHash"] == digest_json(binding)),
            "STANDING_CHECKPOINT_BINDING_MISMATCH")
    candidates = []
    for path in sorted(operator.directory.glob("*.delegation.json")):
        identifier = path.name.removesuffix(".delegation.json")
        if checkpoint and identifier != checkpoint["delegationId"]:
            continue
        record = operator.inspect(identifier)
        payload = record["payload"]
        if payload["contract"] != CONTRACT or operation not in record["allowed"]:
            continue
        policy, scope = payload["research"], payload["scope"]
        if (payload["executor"] == executor and binding["methodology"] in payload["methodologyVersions"]
                and all(scope[key] == binding[key] for key in ("ticker", "sector", "universe"))
                and scope["cutoff"] <= binding["cutoff"] <= policy["through"]
                and all(policy[key] == binding[key] for key in (
                    "securityId", "worker", "methodologyPinsHash", "analyst", "reviewer"))
                and binding["sourcePolicyHash"] in policy["sourcePolicies"]
                and (not checkpoint or record["sha256"] == checkpoint["delegationHash"])):
            candidates.append(record)
    minimal = least_privilege(candidates, research=True)
    require(len(minimal) == 1, "STANDING_RESEARCH_AUTHORITY_AMBIGUOUS" if minimal
            else "STANDING_RESEARCH_AUTHORITY_UNAVAILABLE")
    selected = minimal[0]
    current = operator.inspect(selected["id"])
    require(current["status"] == "ACTIVE" and current["sha256"] == selected["sha256"],
            "STANDING_RESEARCH_AUTHORITY_CHANGED")
    return {"delegationId": selected["id"], "delegationHash": selected["sha256"],
            "operation": operation, "bindingHash": digest_json(binding),
            "reviewerKeyHash": selected["payload"]["research"]["reviewerKeyHash"]}


def verify_reviewer_submission(envelope, public_key, authorization, dispatch, analyst):
    """Check independent provenance before sending the body to the existing WR01 validator."""
    require(sha256(public_key.read_bytes()).hexdigest() == authorization["reviewerKeyHash"],
            "WR01_REVIEWER_KEY_UNREGISTERED")
    payload = envelope["payload"]
    require(digest_json(payload) == envelope["sha256"], "WR01_REVIEW_ENVELOPE_HASH")
    verify_signature(public_key, payload, envelope["signature"])
    require(payload["contract"] == "vn30-wr01-review-v1" and payload["identity"] == dispatch["identity"]
            and payload["dispatchHash"] == digest_json(dispatch) and payload["analystHash"] == digest_json(analyst)
            and payload["author"] == dispatch["reviewer"] != dispatch["analyst"],
            "WR01_SIGNED_REVIEW_SCOPE")
    return payload


def submit_review(args, *, universe, operator, executor, envelope_path, reviewer_key):
    """Ingest a signed independent submission without changing the exact WR01 v1 reader."""
    from pathlib import Path
    from tempfile import TemporaryDirectory

    from tools.maintenance.campaign_retention import isolated_store
    from tools.maintenance.common import atomic_json
    from tools.scoring import vn30_research_readiness as research
    from tools.scoring import vn30_research_worker as worker
    from control import Rollout, read

    require(isolated_store(research.ROOT, args.store) and not args.analyst and not args.reviewer
            and not args.result_readback, "WR01_SIGNED_REVIEW_REQUIRES_ISOLATED_SUBMISSION")
    require(operator is not None and executor, "STANDING_RESEARCH_OPERATOR_REQUIRED")
    envelope = read(envelope_path)
    with operator.lock():
        progress = research.run(args)
        require(progress["status"] in ("AWAITING_REVIEWER", "COMPLETED"), "WR01_ACTIVE_ANALYST_REQUIRED")
        completed = progress["status"] == "COMPLETED"
        if completed:
            card = next(row["result"] for row in progress["evidence"] if row["stage"] == "SCORING")
            require(card["reviewHash"] == envelope["sha256"], "WR01_COMPLETED_REVIEW_MISMATCH")
            analyst_hash = card["analystHash"]
        else:
            analyst_hash = progress["analystHash"]
        symbol = args.ticker[0]
        home = Path(args.store).resolve() / "executions" / symbol / progress["executionId"]
        dispatch = read(home / "DISPATCH.json")
        analyst = read(home / ("REVISION.json" if (home / "REVISION.json").exists() else "ANALYST.json"))
        require(digest_json(dispatch) == progress["dispatchHash"]
                and digest_json(analyst) == analyst_hash, "WR01_ACTIVE_HANDOFF_CHANGED")
        identity = dispatch["identity"]
        member = universe.eligible(symbol, args.cutoff)
        binding = {key: identity[key] for key in ("ticker", "cutoff", "sector", "universe", "methodology")}
        binding.update(securityId=member["securityId"], worker=digest_json(dispatch["worker"]),
                       methodologyPinsHash=digest_json(dispatch["methodologyPins"]),
                       analyst=dispatch["analyst"], reviewer=dispatch["reviewer"],
                       sourcePolicyHash=digest_json(worker.POLICY), inputHash=digest_json(analyst),
                       freezeHash=dispatch["freeze"]["sha256"])
        authorization = select_operation(operator, universe=universe, executor=executor, binding=binding,
                                         operation="RESEARCH_EVALUATE_ISOLATED")
        submission = verify_reviewer_submission(envelope, reviewer_key, authorization, dispatch, analyst)
        proof = home / ("signed-review-" + envelope["sha256"] + ".json")
        record = {"authorization": authorization, "binding": binding, "envelope": envelope}
        provenance = {"provenance": "ENROLLED_REVIEWER_SIGNATURE", "envelopeHash": envelope["sha256"],
                      "authorization": authorization}
        with Rollout(args.store, universe).lock():
            require(not proof.is_symlink(), "WR01_SIGNED_REVIEW_PATH_ALIAS")
            if completed:
                require(proof.is_file() and read(proof) == record, "WR01_SIGNED_REVIEW_RECEIPT_REQUIRED")
                return progress, provenance
            atomic_json(proof, record, True)
        with TemporaryDirectory(prefix="vn30-signed-review-") as scratch:
            path = Path(scratch) / "review.json"
            atomic_json(path, submission, True)
            active = operator.inspect(authorization["delegationId"])
            require(active["status"] == "ACTIVE" and active["sha256"] == authorization["delegationHash"],
                    "STANDING_RESEARCH_AUTHORITY_CHANGED")
            from types import SimpleNamespace
            result = research.run(SimpleNamespace(**(vars(args) | {"reviewer": path})))
        return result, provenance


class StandingExecution:
    """Adapt a verified standing authorization to the same WR01 transaction."""

    def __init__(self, operator, executor, subject, *, review=None, reviewer_key=None):
        self.operator = operator
        self.executor = executor
        self.subject = subject
        self.review = review
        self.reviewer_key = reviewer_key

    @staticmethod
    def worker_identity(worker):
        from pathlib import Path
        from tools.maintenance.common import sha256_file

        paths = ("vn30_research_worker.py", "vn30_standing_research.py",
                 "vn30_wr01_native.py", "vn30_wr01_native.mjs", "vn30_wr01_compatibility.py")
        return {**worker, "standingImplementation": {
            name: sha256_file(Path(__file__).with_name(name)) for name in paths}}

    def authorize(self, args, context, worker, universe):
        from pathlib import Path
        from tools.maintenance.campaign_retention import isolated_store
        from tools.maintenance.common import atomic_json
        from tools.scoring.vn30_research_worker import METHOD, MODES, POLICY, ROOT, methodology_pins
        from control import Rollout, pinned, read
        import json

        request = context["request"]
        require(args.mode == MODES[0] and isolated_store(ROOT, args.store), "STANDING_FULL_ISOLATED_SCOPE_REQUIRED")
        require((request["ticker"], request["referenceDate"]) != ("MBB", "2026-11-30"),
                "MBB_SUCCESSOR_REVIEWER_DISPOSITION_PENDING")
        retained_fields = {"retainedNativeCandidates", "signedEvidenceApplicability"}
        require(set(self.subject) - ({"nativeInputs", "historicalReplayInputs", "financialReporting"} | retained_fields)
                == {"contract", "freeze", "analyst", "reviewer"}
                and self.subject["contract"] == "vn30-standing-wr01-subject-v1", "STANDING_WR01_SUBJECT_FIELDS")
        retained = set(self.subject) & retained_fields
        require(not retained or retained == retained_fields, "STANDING_WR01_RETAINED_BINDINGS_REQUIRED")
        freeze_pin = self.subject["freeze"]
        freeze = json.loads(pinned(ROOT, freeze_pin))
        identity = {"ticker": request["ticker"], "cutoff": request["referenceDate"],
                    "sector": request["sector"], "universe": universe.pin, "mode": args.mode, "methodology": METHOD}
        require(freeze["identity"] == identity, "STANDING_WR01_FREEZE_SCOPE")
        if retained:
            self.retained = self.verify_retained_bindings(args.store, identity)
        require(all(freeze["dependencies"].values()), "WR01_REVIEW_REQUIRES_ELIGIBLE_REFERENCES")
        pins = methodology_pins()
        binding = {key: identity[key] for key in ("ticker", "cutoff", "sector", "universe", "methodology")}
        binding.update(securityId=request["securityId"], worker=digest_json(worker),
                       methodologyPinsHash=digest_json(pins), analyst=self.subject["analyst"],
                       reviewer=self.subject["reviewer"], sourcePolicyHash=digest_json(POLICY),
                       freezeHash=freeze_pin["sha256"], inputHash=digest_json(self.subject))
        rollout = Rollout(args.store, universe)
        path = Path(rollout.store) / "standing-authority" / (digest_json(binding) + ".json")
        with rollout.lock():
            require(path.resolve() == path, "STANDING_AUTHORITY_PATH_ALIAS")
            checkpoint = read(path) if path.exists() else None
            self.selected = select_operation(self.operator, universe=universe, executor=self.executor,
                                             binding=binding, operation="RESEARCH_EVALUATE_ISOLATED",
                                             checkpoint=checkpoint)
            if retained:
                require(self.selected["delegationHash"] == self.retained["authority"]["successorGrantHash"]
                        and self.selected["reviewerKeyHash"] == self.retained["authority"]["reviewerKey"]["sha256"],
                        "WR01_RETAINED_SUCCESSOR_AUTHORITY_MISMATCH")
            atomic_json(path, self.selected, immutable=True)
        grant = {**POLICY, "identity": identity, "freeze": freeze_pin, "analyst": binding["analyst"],
                 "reviewer": binding["reviewer"], "alternateRoutes": {}, "incremental": None}
        if "financialReporting" in self.subject:
            grant["financialReporting"] = self.subject["financialReporting"]
        return {"contract": CONTRACT, "sha256": digest_json(self.selected), **self.selected}, grant

    def verify_retained_bindings(self, store, identity):
        """Verify the original dispatch and exact independently reviewed carry inputs."""
        from pathlib import Path
        from re import fullmatch
        from tools.scoring.vn30_research_readiness import ROOT, document
        from tools.scoring.vn30_wr01_compatibility import verify_evidence_applicability

        index = document(self.subject["retainedNativeCandidates"])
        signed = document(self.subject["signedEvidenceApplicability"])
        predecessor = index["predecessor"]
        require(fullmatch(r"exec-[a-f0-9]{24}", predecessor), "WR01_RETAINED_PREDECESSOR_ID")
        path = Path(store).resolve() / "executions" / identity["ticker"] / predecessor / "DISPATCH.json"
        require(path.resolve() == path and path.is_file(), "WR01_RETAINED_PREDECESSOR_UNAVAILABLE")
        import json
        dispatch = json.loads(path.read_bytes())
        require(dispatch["identity"] == identity and dispatch["executionId"] == predecessor
                and digest_json(dispatch) == index["predecessorDispatchHash"]
                and set(index["candidates"]) == set(dispatch["rubricIds"])
                and all(dispatch[role] == self.subject[role] for role in ("analyst", "reviewer")),
                "WR01_RETAINED_DISPATCH_SCOPE")
        authority = self.operator.verify(document(signed["authority"]))
        require(authority["contract"] == "vn30-isolated-fixture-expiry-review-authority-v1"
                and authority["environment"] == "ISOLATED_FIXTURE"
                and authority["predecessorDispatchHash"] == index["predecessorDispatchHash"]
                and authority["predecessorGrantHash"] == dispatch["authorization"]["delegationHash"],
                "WR01_RETAINED_SIGNED_AUTHORITY_SCOPE")
        proposals = document(authority["proposals"])
        key_pin = authority["reviewerKey"]
        public = ROOT / key_pin["path"]
        require(public == self.operator.directory / "reviewer-public.pem"
                and sha256(public.read_bytes()).hexdigest() == key_pin["sha256"]
                and proposals["predecessorDispatchHash"] == index["predecessorDispatchHash"]
                and set(proposals["proposals"]) == set(signed["decisions"]) <= set(index["candidates"]),
                "WR01_RETAINED_APPLICABILITY_SCOPE")
        reviews = {}
        for rubric, proposal in proposals["proposals"].items():
            candidate = index["candidates"][rubric]
            require(proposal["rubric"] == rubric and proposal["identity"] == identity
                    and all(proposal[field] == candidate[field] for field in ("points", "band"))
                    and proposal["result"] == candidate["receipt"], "WR01_RETAINED_PROPOSAL_SCOPE")
            reviews[rubric] = verify_evidence_applicability(
                signed["decisions"][rubric], public, proposal,
                analyst=self.subject["analyst"], reviewer=self.subject["reviewer"])
        for candidate in index["candidates"].values():
            document(candidate["receipt"])
        return {"index": index, "reviews": reviews, "authority": authority}

    def recheck(self):
        record = self.operator.inspect(self.selected["delegationId"])
        require(record["status"] == "ACTIVE" and record["sha256"] == self.selected["delegationHash"]
                and self.selected["operation"] in record["allowed"], "STANDING_RESEARCH_AUTHORITY_CHANGED")

    def review_submission(self, dispatch, analyst, home):
        from tools.maintenance.common import atomic_json

        require(self.reviewer_key is not None, "STANDING_REVIEWER_KEY_REQUIRED")
        submission = verify_reviewer_submission(self.review, self.reviewer_key, self.selected, dispatch, analyst)
        path = home / ("signed-review-" + self.review["sha256"] + ".json")
        require(not path.is_symlink(), "WR01_SIGNED_REVIEW_PATH_ALIAS")
        self.recheck()
        atomic_json(path, {"authorization": self.selected, "envelope": self.review}, immutable=True)
        return submission

    def prepare_native(self, freeze, home, lease):
        from tools.maintenance.common import atomic_json
        from tools.scoring.vn30_wr01_native import execute
        from control import read

        require(not hasattr(self, "retained"), "WR01_RETAINED_DISPATCH_RECEIPTS_NOT_MATERIALIZED")
        inputs = self.subject.get("nativeInputs", {})
        if not inputs:
            return {}
        require(isinstance(inputs, dict), "WR01_NATIVE_INPUTS_REQUIRED")
        path = home / "NATIVE_EXECUTION.json"
        require(not path.is_symlink(), "WR01_NATIVE_CHECKPOINT_PATH_ALIAS")
        self.recheck()
        if path.exists():
            record = read(path)
            require(record["binding"] == self.selected and record["resultHash"] == digest_json(record["results"]),
                    "WR01_NATIVE_CHECKPOINT_BINDING_MISMATCH")
            return record["results"]
        results = execute(freeze, self.subject["analyst"], inputs, recheck=self.recheck, lease=lease,
                          reviewer=self.subject["reviewer"], reviewer_key=self.reviewer_key,
                          reviewer_key_hash=self.selected["reviewerKeyHash"])
        atomic_json(path, {"binding": self.selected, "resultHash": digest_json(results), "results": results}, True)
        return results

    def run_locked(self, args):
        from types import SimpleNamespace
        from tools.scoring import vn30_research_readiness as research

        return research.run(SimpleNamespace(**(vars(args) | {"_standing_execution": self})))

    def run(self, args):
        with self.operator.lock():
            return self.run_locked(args)
