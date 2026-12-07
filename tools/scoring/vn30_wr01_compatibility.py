"""Exact retained replay and dated applicability compatibility for WR01."""
from calendar import monthrange
from datetime import date, timedelta

from tools.maintenance.common import digest_json
from tools.scoring.vn30_research_readiness import ROOT, document, require
from control import day, pinned


def inclusive_expiry(valid_through):
    """Translate the last usable calendar day to the first excluded day."""
    return (date.fromisoformat(day(valid_through)) + timedelta(days=1)).isoformat()


def applicability_expiry(review):
    """Read signed applicability semantics without inferring a horizon from triggers."""
    explicit = review.get("expiresOn")
    inclusive = review.get("legacyValidThrough")
    require(explicit is not None or inclusive is not None, "PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED")
    if inclusive is None:
        return day(explicit)
    converted = inclusive_expiry(inclusive)
    require(explicit is None or day(explicit) == converted, "PROVISIONAL_EXPIRY_SEMANTICS_CONFLICT")
    return converted


def propose_evidence_expiry(evidence, *, existing_review=None, default_months=None,
                            material_review_dates=()):
    """Calculate a candidate deadline from qualified inputs before signing a review.

    Dates are calendar dates. The caller qualifies source provenance, equivalence,
    materiality and any authorized nonperiodic cap before supplying those inputs.
    """
    deadlines = []
    unresolved = []
    decisive = [source for source in evidence if source["role"] == "DECISIVE"]
    require(decisive, "WR01_EXPIRY_DECISIVE_EVIDENCE_REQUIRED")
    require(default_months is None or type(default_months) is int and default_months > 0,
            "WR01_EXPIRY_INVALID_DEFAULT")
    for source in decisive:
        published = source.get("publicationDate")
        if published is not None:
            published = day(published)
        if source["periodic"]:
            expected = source.get("expectedNextPublication")
            if expected is None:
                unresolved.append(source["ref"])
                continue
            deadline = day(expected)
            require(deadline > day(source["periodEnd"]) and (published is None or deadline > published),
                    "WR01_EXPIRY_NEXT_PUBLICATION_OUT_OF_ORDER")
        else:
            if published is None or default_months is None:
                unresolved.append(source["ref"])
                continue
            start = date.fromisoformat(published)
            year, month = divmod(start.year * 12 + start.month - 1 + default_months, 12)
            month += 1
            deadline = date(year, month, min(start.day, monthrange(year, month)[1])).isoformat()
        deadlines.append(deadline)

    if existing_review is not None:
        deadlines.append(applicability_expiry(existing_review))
    deadlines.extend(day(value) for value in material_review_dates)
    upper_bound = min(deadlines, default=None)
    return {"proposedExpiresOn": None if unresolved else upper_bound,
            "knownUpperBound": upper_bound, "unresolvedDecisiveRefs": unresolved}


EXPIRY_SOURCE_PRECEDENCE = ("ISSUER_SCHEDULE", "STATUTORY_DEADLINE",
                            "HISTORICAL_PATTERN", "EQUIVALENT_UPDATE_CYCLE")


def annual_disclosure_boundary(period_end, report, *, audit_signed_on=None, audited_published_on=None):
    """Article 10 inclusive boundary for an issuer qualified under that rule."""
    period = date.fromisoformat(day(period_end))
    if report == "AUDITED_ANNUAL_STATEMENTS":
        limit, anchor, offset = 90, audit_signed_on, 10
    elif report == "ANNUAL_REPORT":
        limit, anchor, offset = 110, audited_published_on, 20
    else:
        raise ValueError("WR01_EXPIRY_UNKNOWN_ANNUAL_REPORT_TYPE")
    boundary = period + timedelta(days=limit)
    if anchor is not None:
        actual = date.fromisoformat(day(anchor))
        require(actual > period, "WR01_EXPIRY_DISCLOSURE_ANCHOR_OUT_OF_ORDER")
        boundary = min(boundary, actual + timedelta(days=offset))
    return boundary.isoformat()


def retained_numeric_receipt(rubric, candidate):
    """Recover an unchanged evaluator receipt from an exact retained artifact."""
    artifact = document(candidate["receipt"])
    if candidate["state"] == "EXACT_NUMERIC_RECEIPT":
        receipt = (artifact["nativeResults"] if "nativeResults" in artifact else artifact["results"])[rubric]
        output = receipt["output"]
        require(receipt["status"] == "NATIVE_NUMERIC"
                and receipt["inputHash"] == candidate["inputHash"]
                and receipt["outputHash"] == candidate["outputHash"] == digest_json(output)
                and output["rubricId"] == rubric
                and all(output[field] == candidate[field] for field in ("points", "band")),
                "WR01_RETAINED_NATIVE_RECEIPT_MISMATCH")
        if "source" in receipt:
            pinned(ROOT, receipt["source"])
            return receipt
        binding = artifact["binding"]
        require(set(binding) == {"inputs", "method", "runner"} and binding["inputs"]
                and artifact["resultsHash"] == digest_json(artifact["results"]),
                "WR01_RETAINED_NATIVE_PROVENANCE_REQUIRED")
        for pin in [*binding["inputs"], binding["method"], binding["runner"]]:
            pinned(ROOT, pin)
        return receipt | {"source": binding["inputs"][0], "retainedBinding": binding}
    if candidate["state"] == "EXACT_RETAINED_NUMERIC_CANDIDATE":
        row, = [item for item in artifact["rows"] if item["id"] == rubric]
        current = row["current"]
        route = current["routeQualification"]["route"]
        selected = current["rej"] if current.get("rej") else current["routes"][route]["model"]
        require(candidate["outputHash"] == digest_json(current)
                and type(candidate["points"]) is int and current["points"] == selected["points"] == candidate["points"]
                and selected["band"] == candidate["band"] and candidate["route"] == ("REJ" if current.get("rej") else route),
                "WR01_RETAINED_COMPOUND_RECEIPT_MISMATCH")
        output = {"rubricId": rubric, "route": candidate["route"], "points": candidate["points"],
                  "band": candidate["band"], "retainedEvaluatorOutput": current}
        return {"status": "NATIVE_NUMERIC", "source": candidate["receipt"],
                "inputHash": digest_json({"retainedResult": candidate["receipt"], "rubric": rubric}),
                "outputHash": digest_json(output), "output": output,
                "provenance": "RETAINED_COMPOUND_EVALUATOR_OUTPUT"}
    raise ValueError("WR01_RETAINED_RESULT_REQUIRES_EXACT_ROUTE_OR_CARRY")


def policy_evidence_expiry(evidence, *, existing_review=None, approved_default_months=None,
                           material_review_dates=()):
    """Prepare an attributable policy calculation for independent applicability review."""
    normalized, bases = [], {}
    for source in evidence:
        entry = dict(source)
        entry.pop("expectedNextPublication", None)
        if source["role"] == "DECISIVE" and source["periodic"]:
            require(source["ref"] not in bases, "WR01_EXPIRY_DUPLICATE_SOURCE")
            candidates = source.get("nextPublicationBases", {})
            require(set(candidates) <= set(EXPIRY_SOURCE_PRECEDENCE), "WR01_EXPIRY_UNKNOWN_SOURCE_BASIS")
            for candidate in candidates.values():
                require(all(isinstance(candidate.get(key), str) and candidate[key].strip()
                            for key in ("authority", "calculation", "limitations", "confidence")),
                        "WR01_EXPIRY_UNATTRIBUTED_SOURCE_BASIS")
                day(candidate["date"])
            selected = next((kind for kind in EXPIRY_SOURCE_PRECEDENCE if kind in candidates), None)
            bases[source["ref"]] = {"selected": selected, "candidates": candidates}
            if selected:
                deadline = candidates[selected]["date"]
                if selected == "STATUTORY_DEADLINE":
                    deadline = inclusive_expiry(deadline)
                statutory = candidates.get("STATUTORY_DEADLINE")
                if statutory:
                    deadline = min(deadline, inclusive_expiry(statutory["date"]))
                entry["expectedNextPublication"] = deadline
        normalized.append(entry)
    return {**propose_evidence_expiry(normalized, existing_review=existing_review,
                                     default_months=approved_default_months,
                                     material_review_dates=material_review_dates),
            "policy": "VN30_EVIDENCE_BASED_EXPIRY_V1.0", "bases": bases,
            "expirySemantics": "EXCLUSIVE", "independentReviewRequired": True}


def verify_evidence_applicability(envelope, reviewer_key, proposal, *, analyst, reviewer):
    """Ingest an independently signed decision for the exact fixture proposal."""
    from tools.scoring.delegated_approval import verify_signature
    from tools.scoring.vn30_research_worker import applicability

    body = envelope["payload"]
    require(analyst != reviewer and body["contract"] == "vn30-wr01-evidence-applicability-v1"
            and body["environment"] == "ISOLATED_FIXTURE"
            and body["analyst"] == analyst and body["reviewer"] == reviewer
            and body["proposalHash"] == digest_json(proposal) and digest_json(body) == envelope["sha256"],
            "WR01_EVIDENCE_APPLICABILITY_SIGNATURE_SCOPE")
    verify_signature(reviewer_key, body, envelope["signature"])
    review = body["applicability"]
    source_refs = {source["ref"] for source in proposal["evidence"] if source["role"] == "DECISIVE"}
    applicability(review, proposal["identity"]["cutoff"], source_refs, True)
    maximum = proposal["calculation"]["proposedExpiresOn"]
    require(maximum is not None and applicability_expiry(review) <= maximum
            and review["nextReviewTrigger"] == proposal["nextReviewTrigger"],
            "WR01_EVIDENCE_APPLICABILITY_EXCEEDS_POLICY_BOUNDARY")
    return review


def check_method_date(method, cutoff):
    effective = method.get("effectiveDate")
    require(effective is not None and day(effective) <= day(cutoff),
            "WR01_PROSPECTIVE_METHOD_NOT_EFFECTIVE_AT_CUTOFF")


def historical_replay_binding(*, identity, rubric, approval_pin, replay_pin):
    """Verify a byte-identical accepted result; no prospective method authority is derived."""
    from runtime import RETAINED_BINDINGS, RETAINED_BINDINGS_SHA256

    registry = document({"path": RETAINED_BINDINGS, "sha256": RETAINED_BINDINGS_SHA256})
    context = registry["contexts"].get(identity["ticker"], {})
    require(context.get("purpose") == "EXACT_REPLAY" and context.get("cutoff") == identity["cutoff"]
            and context.get("sector") == identity["sector"] and context.get("retainedAuthority") == approval_pin,
            "WR01_HISTORICAL_REPLAY_NOT_REGISTERED")
    baseline = document(approval_pin)
    approved_identity = baseline["identity"]
    expected = {"ticker": identity["ticker"], "sector": identity["sector"], "economicCutoff": day(identity["cutoff"])}
    approval = baseline["ownerAcceptance"]
    require(baseline["status"] == "APPROVED_RESEARCH_BASELINE"
            and approved_identity == expected and approval["scope"] == "ISOLATED_RESEARCH_ONLY"
            and baseline["governance"]["publicationAuthorized"] is False,
            "WR01_HISTORICAL_REPLAY_APPROVAL_SCOPE")
    pinned(ROOT, approval["source"])
    result_pin = baseline["approvedResult"]
    require(result_pin == context["retainedComparison"], "WR01_HISTORICAL_REPLAY_RESULT_NOT_REGISTERED")
    accepted = document(result_pin)
    replay = document(replay_pin)
    require(replay["executable"] == baseline["replay"]
            and replay["result"]["status"] == "EXACT_RETAINED_NATIVE_REPLAY"
            and rubric in replay["result"]["rubrics"]
            and replay["resultHash"] == digest_json(replay["result"])
            and replay["result"]["output"] == accepted["totals"],
            "WR01_HISTORICAL_REPLAY_OUTPUT_SCOPE")
    pinned(ROOT, replay["executable"])
    rows = [row for row in accepted["ledger"] if row["id"] == rubric]
    require(len(rows) == 1 and rows[0]["score"] == baseline["rubrics"][rubric]["score"],
            "WR01_HISTORICAL_REPLAY_ROW_SCOPE")
    row = rows[0]["score"]
    require(row["researchOnly"] is True and row["publicationAuthorized"] is False
            and row["validity"] == "CONFIRMED_CURRENT" and type(row["points"]) is int,
            "WR01_HISTORICAL_REPLAY_ROW_SCOPE")
    registry = document(baseline["methodologyRegistry"])
    methods = [entry for entry in registry["methods"] if entry["id"] == row["method"]]
    require(len(methods) == 1, "WR01_HISTORICAL_REPLAY_METHOD_SCOPE")
    method = methods[0]
    require(method in baseline["approvedMethodologies"] and method["status"] == "APPROVED_RESEARCH"
            and method["scope"] == "ISOLATED_RESEARCH_ONLY" and rubric in method["rubrics"]
            and method["ownerAcceptance"] == approval["source"],
            "WR01_HISTORICAL_REPLAY_METHOD_SCOPE")
    for pin in method["approvalAndSources"] + method["executables"]:
        pinned(ROOT, pin)
    return {"contract": "vn30-wr01-exact-historical-replay-v1", "identity": expected, "rubric": rubric,
            "route": row["route"], "points": row["points"], "resultHash": digest_json(row),
            "approval": approval_pin, "ownerDirection": approval["source"], "result": result_pin,
            "replay": replay_pin, "registry": baseline["methodologyRegistry"], "method": method["id"],
            "prospectiveEffectiveDate": method["effectiveDate"], "prospectiveAuthorityGranted": False,
            "formalAuthorityGranted": False}


def replay_alternate(binding, rubric_contract):
    """Bind the exact approved band without treating the fallback as canonical execution."""
    import re

    direction = pinned(ROOT, binding["ownerDirection"]).decode()
    bands = [item for item in rubric_contract["canonicalBands"]
             if item["min"] <= binding["points"] <= item["max"]
             and re.search(r"(?im)^- Band: " + re.escape(item["label"].replace("_", " ")) + r"\.$", direction)]
    require(len(bands) == 1, "WR01_HISTORICAL_REPLAY_EXACT_BAND_NOT_APPROVED")
    band = bands[0]["label"]
    points = binding["points"]
    return {"method": binding["method"], "source": binding["ownerDirection"],
            "provisionalAllowed": False, "bands": [{"label": band, "min": points, "max": points}],
            "exactHistoricalReplay": binding}


def verify_fixture_applicability(envelope, reviewer_key, proposal):
    """Verify a separate fixture applicability attestation over an exact retained row."""
    from tools.scoring.delegated_approval import verify_signature
    from tools.scoring.vn30_research_worker import applicability

    body = envelope["payload"]
    require(body["contract"] == "vn30-wr01-fixture-applicability-v1"
            and body["environment"] == "ISOLATED_FIXTURE" and body["reviewer"] != body["analyst"]
            and body["binding"] == proposal and digest_json(body) == envelope["sha256"],
            "WR01_FIXTURE_APPLICABILITY_SIGNATURE_SCOPE")
    verify_signature(reviewer_key, body, envelope["signature"])
    ledger = document(proposal["result"])["ledger"]
    rows = [row for row in ledger if row["id"] == proposal["rubric"]]
    require(len(rows) == 1 and rows[0]["score"]["validity"] == "PROVISIONAL",
            "WR01_FIXTURE_APPLICABILITY_RETAINED_ROW")
    row = rows[0]["score"]
    inherited = row["inheritance"]
    review = body["applicability"]
    proof_ref = proposal["result"]["path"] + "#ledger/" + proposal["rubric"] + "/score/inheritance"
    require(proposal["rowHash"] == digest_json(row) and proposal["cutoff"] == row["reviewCutoff"]
            and review["legacyValidThrough"] == inherited["validUntil"]
            and review["basis"] == {"statement": inherited["rationale"], "refs": [proof_ref]}
            and (inherited.get("applicable") is True or
                 inherited.get("reviewed") is True and inherited.get("unaffected") is True)
            and not any(e.get("impact") in {"INVALIDATING", "INVALIDATED", "MATERIAL_INVALIDATING"}
                        for e in inherited.get("events", [])),
            "WR01_FIXTURE_APPLICABILITY_RETAINED_BINDING")
    applicability(review, proposal["cutoff"], {proof_ref}, True)
    return review


def legacy_capital_route(envelope, reviewer_key, binding, rubric_contract, method, selected_band):
    """Derive an exact alternate from a verified retained result and signed fixture applicability."""
    review = verify_fixture_applicability(envelope, reviewer_key, binding)
    ledger = document(binding["result"])["ledger"]
    retained = next(item["score"] for item in ledger if item["id"] == binding["rubric"])
    points = retained["points"]
    require(type(points) is int and 0 <= points <= rubric_contract["maximum"]
            and method["id"] == binding["method"] and method["id"] in rubric_contract["sources"]
            and method["status"] == "APPROVED_RESEARCH"
            and isinstance(selected_band, str) and selected_band.strip(), "WR01_LEGACY_CAPITAL_ROUTE_SCOPE")
    if binding["route"] == "REJ":
        require(selected_band == retained["band"], "WR01_LEGACY_CAPITAL_BAND_CHANGED")
    else:
        require(any(b["min"] <= points <= b["max"] and b["label"] == selected_band
                    for b in rubric_contract["canonicalBands"]), "WR01_LEGACY_CAPITAL_BAND_CHANGED")
    require(method["approvalAndSources"], "WR01_LEGACY_CAPITAL_METHOD_SOURCE")
    source = method["approvalAndSources"][0]
    pinned(ROOT, source)
    return {"route": binding["route"], "method": method["id"], "source": source, "provisionalAllowed": True,
            "bands": [{"label": selected_band, "min": points, "max": points}],
            "applicability": review, "expiresOn": applicability_expiry(review)}
