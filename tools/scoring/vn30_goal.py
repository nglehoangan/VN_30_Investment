"""Historical release verification helpers. No dispatcher."""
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

def blocked(kind, code, **details):
    return {"status": "BLOCKED", "class": kind.value, "code": code, **details}


def complete(**details):
    return {"status": "COMPLETED", **details}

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
