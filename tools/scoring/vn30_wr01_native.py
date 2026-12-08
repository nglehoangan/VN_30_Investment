"""Invoke approved rubric selectors with source-bound, attributable Analyst inputs."""
import json
import subprocess
from pathlib import Path

from tools.maintenance.common import digest_json, sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from control import ROOT, pinned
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



def execute(freeze, owner, inputs, *, recheck, lease, reviewer=None, reviewer_key=None, reviewer_key_hash=None, proposal_only=False):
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
        all_pins = catalog[rubric]["sourceModules"] + catalog[rubric]["lifecycleModules"]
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
            invocation = subprocess.run(["node", str(runner)], input=json.dumps(payload), text=True,
                                        capture_output=True, timeout=45, check=True, cwd=ROOT,
                                        pass_fds=(lease,))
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
