"""Invoke approved rubric selectors with source-bound, attributable Analyst inputs."""
import json
import subprocess
from platform_lock import run_leased
from pathlib import Path

from tools.maintenance.common import digest_json, sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from control import ROOT, pinned, read
from runtime import SG01_CONTRACT

MODULES = {
    "BQ-EQ": ("bq-eq-research", "scoreEconomicQuality"),
    "BQ-MOAT": ("bq-moat-research", "scoreCompetitiveAdvantage"),
    "BQ-CASH": ("bq-cash-res-research", "scoreCashRealization"),
    "BQ-RES": ("bq-cash-res-research", "scoreBusinessResilience"),
    "FH-BS": ("fh-research", "scoreFinancialHealth"),
    "FH-LIQ": ("fh-analyst-risk", "scoreAnalystRisk"),
    "FH-STRESS": ("fh-analyst-risk", "scoreAnalystRisk"),
    "GQ-HIST": ("gq-research", "scoreGrowth"),
    "GQ-FWD": ("gq-research", "scoreGrowth"),
    "GQ-INC": ("gq-research", "scoreGrowth"),
    "IC-IND": ("ic-research", "scoreIndustry"),
    "IC-POS": ("ic-research", "scoreIndustry"),
    "IC-CYCLE": ("ic-research", "scoreIndustry"),
}
GROUPS = {
    "VAL": ("valuation-research-v20", "evaluateAnalystValuation", ("PRIMARY", "RET", "MOS")),
    "RG": ("risk-governance-research", "evaluateRiskGovernance", ("GOV", "RISK", "UNC")),
    "CA": ("capital-allocation-research", "assessCapitalAllocation", ("REINV", "DIST", "DIL", "PSV")),
}
MODULES.update({f"{family}-{suffix}": (module, entry)
                for family, (module, entry, suffixes) in GROUPS.items() for suffix in suffixes})


def verify_compound(packet, freeze, owner, reviewer, key, key_hash):
    require(reviewer and reviewer != owner and key and sha256_file(key) == key_hash,
            "WR01_NATIVE_INDEPENDENT_KEY_REQUIRED")
    proof = packet["review"]
    subject = {"contract": "vn30-native-compound-review-v1", "reviewer": reviewer,
               "analyst": owner, "identity": freeze["identity"], "rubric": packet["rubric"],
               "assessmentHash": digest_json(packet["assessment"])}
    require(proof["payload"] == subject and proof["sha256"] == digest_json(subject),
            "WR01_NATIVE_COMPOUND_REVIEW_BINDING")
    verify_signature(key, subject, proof["signature"])


NONCANONICAL_ROUTES = {"A_ANALYST_RISK", "A_PROFILE"}


def exact_alternates(receipts, matrix, registry):
    """Bind only the band and point selected by a qualified native research route."""
    method_by_family = {"FH": "WP2_1.2", "GQ": "WP3_1.0", "IC": "WP4_1.0"}
    result = {}
    for rubric, receipt in receipts.items():
        if receipt["status"] != "NATIVE_NUMERIC":
            continue
        native = receipt["output"]
        route = native.get("route")
        if route not in NONCANONICAL_ROUTES:
            continue
        qualification = native["qualification"]
        points, band = native["points"], native["band"]
        method = method_by_family[rubric.split("-")[0]]
        require(method in matrix[rubric]["sources"], "WR01_NATIVE_ALTERNATE_METHOD_UNAPPROVED")
        methods = [item for item in registry["methods"]
                   if item["id"] == method and item["status"] == "APPROVED_RESEARCH"]
        require(len(methods) == 1 and len(methods[0]["approvalAndSources"]) == 1
                and qualification["selectedPoints"] == points and qualification["selectedBand"] == band
                and type(points) is int and 0 <= points <= qualification["maximumEligiblePoints"],
                "WR01_NATIVE_ALTERNATE_BAND_BINDING_REQUIRED")
        source = methods[0]["approvalAndSources"][0]
        pinned(ROOT, source)
        result[rubric] = {route: {"method": method, "source": source, "provisionalAllowed": False,
                                 "bands": [{"label": band, "min": points, "max": points}]}}
    return result



def execute(freeze, owner, inputs, *, recheck, lease, reviewer=None, reviewer_key=None, reviewer_key_hash=None,
            proposal_only=False, prospective_lifecycle=None, dated_workpaper=None):
    """Return native receipts or explicit dependencies, with no synthesized economic judgments."""
    policy = json.loads(pinned(ROOT, SG01_CONTRACT))
    catalog_pin = policy["wr01"]["researchCatalog"]
    catalog = json.loads(pinned(ROOT, catalog_pin))["rubrics"]
    runner = Path(__file__).with_suffix(".mjs")
    require(set(inputs) <= set(freeze["dependencies"]), "WR01_NATIVE_RUBRIC_SCOPE")
    receipts = {}
    for rubric, source in sorted(inputs.items()):
        if isinstance(source, dict):
            # The standing subject binds the attributable Analyst input separately from source availability.
            require(set(source) == {"path", "sha256"}, "WR01_NATIVE_INPUT_PIN_FIELDS")
            source_pin = source
        else:
            require(source in freeze["dependencies"][rubric], "WR01_NATIVE_INPUT_NOT_FROZEN")
            source_pin = freeze["sources"][source]["pin"]
        packet = json.loads(pinned(ROOT, source_pin))
        if dated_workpaper is not None:
            require(proposal_only and len(inputs) == 1 and source_pin == dated_workpaper,
                    "FR_WORKPAPER_SCOPE")
            require(packet["contract"] == "vn30-fr-dated-analyst-workpaper-v1" and
                    packet["identity"]["ticker"] == freeze["identity"]["ticker"] and
                    packet["identity"]["sector"] == freeze["identity"]["sector"] and
                    packet["author"] == owner, "FR_WORKPAPER_IDENTITY")
            assessment = packet["checkpoints"][freeze["identity"]["cutoff"]][rubric]["assessment"]
            packet = {"contract": "vn30-wr01-native-input-v1", "identity": freeze["identity"],
                      "author": owner, "rubric": rubric, "assessment": assessment}
        family = rubric.split("-")[0]
        compound = family in GROUPS
        fields = {"contract", "identity", "author", "rubric", "assessment"}
        require(set(packet) == (fields | {"review"} if compound and not proposal_only else fields)
                and packet["contract"] == "vn30-wr01-native-input-v1" and packet["identity"] == freeze["identity"]
                and packet["author"] == owner and packet["rubric"] == rubric, "WR01_NATIVE_INPUT_SCOPE")
        if compound and not proposal_only:
            verify_compound(packet, freeze, owner, reviewer, reviewer_key, reviewer_key_hash)
        if rubric not in MODULES:
            receipts[rubric] = {"status": "BLOCKED", "reason": "NATIVE_INPUT_ADAPTER_UNREGISTERED"}
            continue
        module, entry = MODULES[rubric]
        assessment = packet["assessment"]
        if rubric.startswith(("GQ-", "IC-")) or rubric == "FH-BS":
            require(assessment["id"] == rubric, "WR01_NATIVE_ASSESSMENT_RUBRIC")
        if rubric in {"FH-LIQ", "FH-STRESS"}:
            require(assessment["full"]["id"] == rubric, "WR01_NATIVE_ASSESSMENT_RUBRIC")
        field = f"src/domain/current-scoring/{module}.ts"
        lifecycle = catalog[rubric]["lifecycleModules"]
        if proposal_only and prospective_lifecycle:
            lifecycle = [prospective_lifecycle.get(pin["path"], pin) for pin in lifecycle]
        all_pins = catalog[rubric]["sourceModules"] + lifecycle
        if family == "VAL":
            initial = assessment["packet"]["initial"]
            amendment = initial.get("feasibilityAmendment")
            if amendment is not None or (prospective_lifecycle and
                                         freeze["identity"]["cutoff"] >= WP5_FEASIBILITY_EFFECTIVE):
                require(amendment == WP5_FEASIBILITY_AMENDMENT, "WP5_FEASIBILITY_AMENDMENT_UNBOUND")
                registered = wp5_feasibility_pins()
                all_pins = [registered.pop(pin["path"], pin) for pin in all_pins] + list(registered.values())
        require(any(pin["path"] == field for pin in all_pins), "WR01_NATIVE_SELECTOR_NOT_REGISTERED")
        for pin in all_pins:
            pinned(ROOT, pin)
        if proposal_only and compound:
            field = field.replace(".ts", "-campaign.ts")
        refs = [ref for ref in freeze["dependencies"][rubric] if ref != source]
        payload = {"modulePath": field, "entry": entry, "assessment": assessment,
                   "sector": freeze["identity"]["sector"], "refs": refs, "rubric": rubric,
                   "identity": freeze["identity"],
                   "locators": {ref: freeze["sources"][ref]["locator"] for ref in refs
                                if "locator" in freeze["sources"][ref]}}
        if proposal_only and compound:
            payload["proposalOnly"] = True
        recheck()
        try:
            invocation = run_leased(["node", str(runner)], input=json.dumps(payload), text=True,
                                        capture_output=True, timeout=45, check=True, cwd=ROOT,
                                        lease=lease)
            result = json.loads(invocation.stdout)
        except (subprocess.SubprocessError, ValueError, OSError):
            receipts[rubric] = {"status": "BLOCKED", "reason": "NATIVE_EXECUTION_ERROR",
                                "inputHash": digest_json(payload)}
            continue
        recheck()
        require(result["rubricId"] == rubric, "WR01_NATIVE_OUTPUT_RUBRIC")
        points = result["points"]
        if proposal_only:
            result["status"] = "PROPOSED_ONLY"
        receipts[rubric] = {
            "status": "NATIVE_NUMERIC" if points is not None else "NATIVE_UNQUALIFIED",
            "source": source_pin, "catalog": catalog_pin, "modulePins": all_pins,
            "entry": entry, "runnerHash": sha256_file(runner), "inputHash": digest_json(payload),
            "outputHash": digest_json(result), "output": result,
        }
    return receipts


def draft_rows(receipts, alternates=None):
    """Return row fields determined by the selector. The Analyst must supply the judgment."""
    alternates = alternates or {}
    return {rubric: {"current": {"route": selected_route(rubric, receipt["output"], alternates),
                                 "points": receipt["output"]["points"],
                                 "judgment": {"band": receipt["output"]["band"]}}}
            for rubric, receipt in receipts.items()
            if receipt["status"] == "NATIVE_NUMERIC"
            and selected_route(rubric, receipt["output"], alternates) is not None}


def selected_route(rubric, native, alternates):
    route = native.get("route")
    if route == "REJ":
        return route
    if route in NONCANONICAL_ROUTES or "exactHistoricalReplay" in native or "historicalCarry" in native:
        return route if route in alternates.get(rubric, {}) else None
    return "CANONICAL"


def verify_proposal(rows, receipts, alternates=None):
    for rubric, receipt in receipts.items():
        require(receipt["status"] == "NATIVE_NUMERIC", "WR01_NATIVE_UNQUALIFIED_NOT_ECONOMIC_NR")
        native = receipt["output"]
        route = selected_route(rubric, native, alternates or {})
        require(route is not None, "WR01_NATIVE_ALTERNATE_BAND_BINDING_REQUIRED")
        proposal = rows[rubric]
        carry = native.get("historicalCarry")
        if carry is not None:
            require(proposal["current"]["points"] is None
                    and proposal.get("historical", {}).get("cutoff") == carry["cutoff"],
                    "WR01_NATIVE_HISTORICAL_CLASSIFICATION")
            row = proposal["historical"]["assessment"]
        else:
            require("historical" not in proposal, "WR01_NATIVE_HISTORICAL_CLASSIFICATION")
            row = proposal["current"]
        require(row["route"] == route and row["points"] == native["points"]
                and row["judgment"]["band"] == native["band"], "WR01_NATIVE_ANALYST_RESULT_MISMATCH")


def assemble_analyst(dispatch, freeze, submission):
    """Combine exact native numeric results with attributable Analyst judgments."""
    from tools.scoring.vn30_research_worker import METHOD, NR_CODES, qualified, text, validate_calculations

    identity = dispatch["identity"]
    receipts = dispatch["nativeResults"]
    scope = set(dispatch["rubricIds"])
    require(set(submission) == {"contract", "dispatchHash", "identity", "author", "judgments"}
            and submission["contract"] == "vn30-wr01-native-judgments-v1"
            and submission["dispatchHash"] == digest_json(dispatch)
            and submission["identity"] == identity == freeze["identity"]
            and submission["author"] == dispatch["analyst"], "WR01_NATIVE_JUDGMENT_IDENTITY")
    require(set(submission["judgments"]) == set(receipts) == scope, "WR01_NATIVE_JUDGMENT_COVERAGE")
    drafts = draft_rows(receipts, dispatch["alternateRoutes"])
    require(set(drafts) == scope, "WR01_NATIVE_JUDGMENT_RESULT_UNQUALIFIED")
    rows = {}
    for rubric in dispatch["rubricIds"]:
        receipt = receipts[rubric]
        attributed = submission["judgments"][rubric]
        carry = receipt["output"].get("historicalCarry")
        fields = {"inputHash", "outputHash", "judgment"} | ({"current"} if carry is not None else set())
        require(set(attributed) == fields
                and attributed["inputHash"] == receipt["inputHash"]
                and attributed["outputHash"] == receipt["outputHash"] == digest_json(receipt["output"]),
                "WR01_NATIVE_JUDGMENT_RESULT_BINDING")
        judgment = attributed["judgment"]
        fields = {"judgment", "limitations", "facts", "calculations", "estimates", "support",
                  "counterevidence", "confidence"}
        require(fields <= set(judgment) <= fields | {"maximum"}, "WR01_NATIVE_JUDGMENT_FIELDS")
        refs = set(freeze["dependencies"][rubric])
        refs -= {ref for ref in refs if freeze["sources"][ref]["pin"] == receipt["source"]}
        if carry is not None:
            require(carry["cutoff"] < identity["cutoff"]
                    and dispatch["alternateRoutes"][rubric][receipt["output"]["route"]]["provisionalAllowed"] is True,
                    "WR01_NATIVE_HISTORICAL_ROUTE")
            refs = {ref for ref in refs if freeze["sources"][ref]["availableBy"] <= carry["cutoff"]}
        require(text(judgment["judgment"]) and text(judgment["limitations"])
                and all(isinstance(judgment[name], list) and all(qualified(entry, refs) for entry in judgment[name])
                        for name in ("facts", "calculations", "estimates", "support", "counterevidence"))
                and all(judgment[name] for name in ("facts", "calculations", "support", "counterevidence")),
                "WR01_NATIVE_JUDGMENT_EVIDENCE")
        confidence = judgment["confidence"]
        require(isinstance(confidence, list) and len(confidence) == 5
                and all(type(value) is int and 0 <= value <= 2 for value in confidence),
                "ASSESSMENT_CONFIDENCE_REQUIRED")
        validate_calculations(judgment["calculations"])
        current = drafts[rubric]["current"]
        maximum = next(row["maximum"] for row in dispatch["routes"] if row["rubric"] == rubric)
        if current["points"] == maximum:
            require(qualified(judgment.get("maximum", {"statement": None, "refs": []}), refs),
                    "MAXIMUM_BAND_PREREQUISITE")
        assessment = {**current, "judgment": {**judgment, **current["judgment"],
                                               "rubric": rubric, "methodology": METHOD}}
        if carry is None:
            rows[rubric] = {"current": assessment}
        else:
            current_gap = attributed["current"]
            require(set(current_gap) == {"route", "points", "nrCode", "judgment"}
                    and current_gap["points"] is None and current_gap["nrCode"] in NR_CODES
                    and current_gap["judgment"]["band"] is None,
                    "WR01_NATIVE_CURRENT_GAP_REQUIRED")
            rows[rubric] = {"current": current_gap,
                            "historical": {"cutoff": carry["cutoff"], "assessment": assessment}}
    verify_proposal(rows, receipts, dispatch["alternateRoutes"])
    return {"contract": "vn30-wr01-analyst-v1", "dispatchHash": submission["dispatchHash"],
            "identity": identity, "author": submission["author"], "rows": rows}


FR_APPROVED_RESEARCH_REGISTRY = {
    "path": "docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.5.json",
    "sha256": "d975de3badd1360584aa6bbe6304d435c775a1277ed27d21d800f00ddd276d49",
}
WP5_FEASIBILITY_AMENDMENT = "b1eb70563e9000db0ae8b9719257df90cd98a438b785de368e497e7e8fecb7bd"
WP5_FEASIBILITY_EFFECTIVE = "2026-12-14"
WP5_FEASIBILITY_REGISTRY = {
    "path": "docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.6.json",
    "sha256": "3569d89335f646d4e145b0b04eed52ee50bd7d60e0d5d073846fd9e1f457ff49",
}
EFFECTIVE_SCORE_MODULE = "src/domain/current-scoring/research-effective-score.ts"


def wp5_feasibility_pins():
    registry = json.loads(pinned(ROOT, WP5_FEASIBILITY_REGISTRY))
    method = next(row for row in registry["methods"] if row["id"] == "WP5_2.2")
    require(method["status"] == "APPROVED_RESEARCH" and
            method["effectiveDate"] == WP5_FEASIBILITY_EFFECTIVE and
            any(pin["sha256"] == WP5_FEASIBILITY_AMENDMENT for pin in method["approvalAndSources"]),
            "WP5_FEASIBILITY_REGISTRATION_UNBOUND")
    for pin in method["approvalAndSources"]:
        pinned(ROOT, pin)
    return {pin["path"]: pin for pin in method["prospectiveResearchImplementation"]}


def financial_lifecycle_pins():
    # Use the already registered successor of the shared coverage module.
    # Native scoring source pins and the exact archived SG-01 catalog stay fixed.
    registry = json.loads(pinned(ROOT, FR_APPROVED_RESEARCH_REGISTRY))
    method = next(row for row in registry["methods"] if row["id"] == "WP5_2.1")
    pin = next(pin for pin in method["prospectiveResearchImplementation"] if pin["path"] == EFFECTIVE_SCORE_MODULE)
    pinned(ROOT, pin)
    return {EFFECTIVE_SCORE_MODULE: pin}


class FinancialNativeAdapter:
    """Existing WR01 selectors and signed review, scoped to one FR evidence bundle."""

    def __init__(self, context, bundle_pin):
        self.context = context
        self.pin = bundle_pin
        self.bundle = json.loads(pinned(ROOT, bundle_pin))
        request = context["request"]
        require(self.bundle["contract"] == "vn30-fr-native-inputs-v1" and
                all(self.bundle["identity"].get(key) == request[key] for key in ("ticker", "sector", "securityId")) and
                self.bundle["identity"]["cutoff"] == request["referenceDate"], "FR_NATIVE_BUNDLE_IDENTITY")
        self.lease = None
        self.verified_rows = {}
        self.history_errors = []
        self.predecessors = self.discover_predecessors()
        self.workpaper_pin = self.bundle.get("datedWorkpaper")
        self.workpaper = json.loads(pinned(ROOT, self.workpaper_pin)) if self.workpaper_pin else None

    def discover_predecessors(self):
        """Use the existing authorized acceptance register before Analyst-provided bindings."""
        from tools.scoring.vn30_research_worker import WR01

        registry = read(WR01 / "RESEARCH_EXECUTION_AUTHORIZATIONS.json")
        rows = {}
        for pin in registry.get("financialPredecessorAcceptances", []):
            acceptance = json.loads(pinned(ROOT, pin))
            if acceptance.get("identity") != {
                key: self.bundle["identity"][key] for key in ("ticker", "sector", "securityId")
            }:
                continue
            rubric = acceptance["rubric"]
            require(rubric in MODULES, "FR_REGISTERED_PREDECESSOR_RUBRIC")
            rows.setdefault(rubric, []).append({
                "acceptance": pin, "proposal": acceptance["proposal"], "review": acceptance["review"],
                "signedProposals": acceptance["signedProposals"],
            })
        return rows

    def recheck(self):
        pinned(ROOT, self.pin)

    def validate_resume(self, rubric, entry, result):
        """Recheck evidence and independently signed results without running the selector."""
        self.recheck()
        at = entry['date']
        binding = self.bundle['inputs'].get(at, {}).get(rubric)
        if not binding and self.workpaper_pin:
            pinned(ROOT, self.workpaper_pin)
            binding = self.workpaper['checkpoints'].get(at, {}).get(rubric)
        if binding:
            if 'input' in binding:
                pinned(ROOT, binding['input'])
            for source in binding.get('sources', {}).values():
                pinned(ROOT, source['pin'])
        if result and result.get('points') is not None:
            require(binding and 'acceptance' in binding, 'FR_RESUME_ACCEPTANCE_REQUIRED')
            accepted = self.verify_predecessor(rubric, binding['acceptance'])
            require(result == accepted, 'FR_RESUME_ACCEPTANCE_CHANGED')
            self.verified_rows[accepted['id']] = accepted

    def assess(self, rubric, entry, assessment_id, previous, history):
        from tools.scoring.vn30_research_worker import campaign_evidence

        at = entry["date"]
        binding = self.bundle["inputs"].get(at, {}).get(rubric)
        workpaper_pin = None
        if binding is None and self.workpaper:
            row = self.workpaper["checkpoints"].get(at, {}).get(rubric)
            if row is not None:
                if not row.get("assessment"):
                    return {"status": "OPEN", "points": None, "reason": row["reason"],
                            "workpaper": self.workpaper_pin}
                binding = {"input": self.workpaper_pin, "sources": row["sources"]}
                workpaper_pin = self.workpaper_pin
        if binding is None:
            return {"status": "OPEN", "points": None, "reason": "FR_DATED_NATIVE_INPUT_UNBOUND"}
        request = {**self.context["request"], "referenceDate": at}
        identity = {**self.bundle["identity"], "cutoff": at}
        grant = {"identity": identity}
        try:
            require(self.lease is not None, "FR_SERIAL_LEASE_REQUIRED")
            evidence = campaign_evidence(grant, {"request": request}, rubric, binding["sources"])
            receipt = execute(evidence, self.bundle["analyst"], {rubric: binding["input"]},
                              recheck=self.recheck, lease=self.lease, proposal_only=True,
                              prospective_lifecycle=financial_lifecycle_pins(), dated_workpaper=workpaper_pin)[rubric]
        except (KeyError, TypeError, ValueError, OSError) as error:
            return {"status": "OPEN", "points": None, "reason": str(error)}
        native = receipt.get("output", {})
        if native.get("points") is not None and binding.get("acceptance"):
            try:
                accepted = self.verify_predecessor(rubric, binding["acceptance"])
                proposal = json.loads(pinned(ROOT, accepted["evidence"]))
                require(accepted["cutoff"] == at and proposal["receipt"]["inputHash"] == receipt["inputHash"]
                        and accepted["points"] == native["points"]
                        and proposal["receipt"]["output"]["band"] == native["band"], "FR_NATIVE_ACCEPTANCE_RESULT_DRIFT")
                self.verified_rows[accepted["id"]] = accepted
                return accepted
            except (KeyError, TypeError, ValueError, OSError) as error:
                self.history_errors.append({"rubric": rubric, "reason": str(error)})
        return {"status": "OPEN", "points": None, "proposedPoints": native.get("points"),
                "proposedBand": native.get("band"), "native": receipt,
                "reason": ("FR_INDEPENDENT_ACCEPTANCE_REQUIRED" if native.get("points") is not None else
                           receipt.get("reason", "FR_NATIVE_ECONOMIC_QUALIFICATION_REQUIRED"))}

    def verify_predecessor(self, rubric, evidence):
        from tools.scoring import vn30_campaign_review as campaign
        from tools.scoring import vn30_research_worker as worker

        proposal = json.loads(pinned(ROOT, evidence["proposal"]))
        grant_pin = proposal["authorization"]
        registry = worker.read(worker.WR01 / "RESEARCH_EXECUTION_AUTHORIZATIONS.json")
        require(grant_pin in registry["grants"], "FR_PREDECESSOR_GRANT_UNREGISTERED")
        require(evidence["acceptance"] in registry.get("financialPredecessorAcceptances", []),
                "FR_DATED_PREDECESSOR_ACCEPTANCE_UNREGISTERED")
        grant = json.loads(pinned(ROOT, grant_pin))
        require(grant["status"] == "OWNER_AUTHORIZED" and grant["contract"] == worker.CAMPAIGN and
                proposal["identity"] == grant["identity"] and proposal["rubric"] == rubric and
                proposal["receipt"]["status"] == "NATIVE_PROPOSED_NUMERIC" and
                digest_json(proposal["receipt"]["output"]) == proposal["receipt"]["outputHash"],
                "FR_PREDECESSOR_PROPOSAL_BINDING")
        ident = grant["identity"]
        require(ident["ticker"] == self.bundle["identity"]["ticker"] and
                ident["sector"] == self.bundle["identity"]["sector"], "FR_PREDECESSOR_IDENTITY")
        key = registry.get("reviewerKeys", {}).get(grant_pin["sha256"])
        require(key is not None, "FR_PREDECESSOR_REVIEWER_KEY_UNREGISTERED")
        envelope = json.loads(pinned(ROOT, evidence["review"]))
        # Verification needs every proposal signed by the independent envelope.
        proposals = {digest_json(p): p for p in (json.loads(pinned(ROOT, pin)) for pin in evidence["signedProposals"])}
        body = campaign.verify_review(envelope, key, grant_pin, grant, proposals)
        require(body["rows"][rubric]["disposition"] == campaign.ACCEPTED and
                body["rows"][rubric]["proposalHash"] == digest_json(proposal), "FR_PREDECESSOR_REVIEW_NOT_ACCEPTED")
        # The exact accepted history binding and receipt date are supplied by
        # the authorized host; a proposal or current retrieval cannot date it.
        acceptance = json.loads(pinned(ROOT, evidence["acceptance"]))
        require(acceptance["status"] == "ACCEPTED_RESEARCH_ONLY" and acceptance["proposal"] == evidence["proposal"] and
                acceptance["review"] == evidence["review"], "FR_PREDECESSOR_ACCEPTANCE_BINDING")
        return {"id": digest_json(proposal), "ticker": ident["ticker"], "sector": ident["sector"],
                "rubric": rubric, "cutoff": ident["cutoff"], "methodology": ident["methodology"],
                "points": proposal["receipt"]["output"]["points"], "status": "CONFIRMED_CURRENT",
                "acceptedOn": acceptance["acceptedOn"], "expiresOn": acceptance["expiresOn"],
                "evidence": evidence["proposal"], "review": evidence["review"], "binding": evidence}

    def prior(self, rubric, at):
        rows = []
        candidates = (self.predecessors.get(rubric, []) +
                      self.bundle.get("acceptedPredecessors", {}).get(rubric, []))
        for candidate in {digest_json(row): row for row in candidates}.values():
            try:
                row = self.verify_predecessor(rubric, candidate)
                if row["acceptedOn"] <= at:
                    self.verified_rows[row["id"]] = row
                    rows.append(row)
            except (KeyError, TypeError, ValueError, OSError) as error:
                self.history_errors.append({"rubric": rubric, "reason": str(error)})
        return rows

    def verified(self, candidate, rubric, at):
        return self.verified_rows.get(candidate.get("id")) == candidate

    def applicable(self, candidate, rubric, entry):
        from tools.scoring import vn30_campaign_review as campaign
        from tools.scoring import vn30_research_worker as worker

        at = entry["date"]
        if at == candidate["cutoff"]:
            return "APPLICABLE"
        proof = self.bundle.get("historicalReviews", {}).get(at, {}).get(rubric)
        if proof is None:
            return "REVIEW_REQUIRED"
        try:
            # Only the registered independent reviewer may confirm carry.
            body = json.loads(pinned(ROOT, proof["envelope"]))["payload"]
            current = json.loads(pinned(ROOT, proof["currentProposal"]))
            auth = current["authorization"]
            registry = worker.read(worker.WR01 / "RESEARCH_EXECUTION_AUTHORIZATIONS.json")
            require(auth in registry["grants"], "FR_HISTORICAL_GRANT_UNREGISTERED")
            grant = json.loads(pinned(ROOT, auth))
            key = registry.get("reviewerKeys", {}).get(auth["sha256"])
            require(key is not None and grant["identity"]["cutoff"] == at and current["rubric"] == rubric and
                    grant["identity"]["ticker"] == candidate["ticker"] and grant["identity"]["sector"] == candidate["sector"],
                    "FR_HISTORICAL_REVIEW_SCOPE")
            proposals = {digest_json(p): p for p in (json.loads(pinned(ROOT, pin)) for pin in proof["signedProposals"])}
            envelope = json.loads(pinned(ROOT, proof["envelope"]))
            campaign.verify_review(envelope, key, auth, grant, proposals)
            row = body["rows"][rubric]
            require(row["proposalHash"] == digest_json(current), "FR_HISTORICAL_CURRENT_PROPOSAL_BINDING")
            if row["disposition"] in campaign.CHALLENGES:
                return "REVIEW_REQUIRED"
            require(row["disposition"] == campaign.RETAIN_HISTORY and
                    row["historical"]["priorProposal"] == candidate["evidence"] and
                    row["historical"]["priorReview"] == candidate["review"], "FR_HISTORICAL_PREDECESSOR_BINDING")
            return "APPLICABLE"
        except (KeyError, TypeError, ValueError, OSError):
            return "REVIEW_REQUIRED"
