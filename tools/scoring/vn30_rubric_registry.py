"""Resolve the rubric execution index from the existing canonical sources."""
from hashlib import sha256
import json
from pathlib import Path
import re
from tools.maintenance.common import verify_canonical_text

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0"
INDEX = DIRECTORY / "VN30_RUBRIC_EXECUTION_INDEX.json"
METHODS = DIRECTORY / "VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.3.json"
MATRIX = DIRECTORY / "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json"
WORKER = DIRECTORY.parent / "wr01-v1.0/RESEARCH_WORKER_REGISTRY.json"
CANONICAL = ROOT / "src/domain/scoring/methodology.ts"
SECTORS = ROOT / "src/domain/scoring/methodology/sectors.ts"


def read(path):
    return json.loads(path.read_text())


def check(test, reason):
    if not test:
        raise ValueError(reason)


def source_path(reference):
    path = (ROOT / reference).resolve()
    check(path.is_relative_to(ROOT) and path.is_file(), f"EXECUTION_REFERENCE_MISSING: {reference}")
    return path


def verify_pin(pin):
    path = source_path(pin["path"])
    raw = path.read_bytes()
    try:
        verify_canonical_text(raw, path, pin["sha256"], canonical_contract='GIT_TEXT_BLOB')
    except ValueError:
        check(False, f"METHODOLOGY_PIN_MISMATCH: {pin['path']}")


def load():
    canonical = json.loads(re.search(r"RUBRICS = deepFreeze\((\[.*\])\);",
                                     CANONICAL.read_text(), re.S)[1])
    sectors = json.loads(re.search(r"SECTORS = (\[[^\]]+\]) as const", SECTORS.read_text())[1])
    indexed = read(INDEX)
    matrix_rows = read(MATRIX)["rubrics"]
    matrix = {row["rubric"]: row for row in matrix_rows}
    check(len(set(sectors)) == len(sectors), "DUPLICATE_SECTOR")
    weights = {row["id"]: row["max"] for row in canonical}
    check(len(canonical) == len(weights) == len(matrix) == len(matrix_rows) == 23 and sum(weights.values()) == 100
          and weights == {key: row["maximum"] for key, row in matrix.items()}, "CANONICAL_RUBRIC_WEIGHT_MISMATCH")
    registry = read(METHODS)
    verify_pin(registry["predecessorRegistry"])
    methods = registry["methods"]
    method_positions = {method["id"]: position for position, method in enumerate(methods)}
    method_ids = {method["id"]: method for method in methods}
    check(len(method_ids) == len(methods), "DUPLICATE_METHODOLOGY")
    for position, method in enumerate(methods):
        check(type(method["precedence"]) is int and method["precedence"] > 0, "INVALID_VERSION_PRECEDENCE")
        predecessor = method.get("predecessor")
        if predecessor in method_ids:
            check(method_positions[predecessor] < position
                  and method_ids[predecessor]["precedence"] <= method["precedence"],
                  "INVALID_VERSION_PRECEDENCE")
        for pin in method["approvalAndSources"] + method.get("executables", []):
            verify_pin(pin)
        if "ownerAcceptance" in method:
            verify_pin(method["ownerAcceptance"])
        check(set(method["rubrics"]) <= set(weights), f"INVALID_METHODOLOGY_RUBRIC: {method['id']}")
    check(indexed["contract"] == "vn30-rubric-execution-index-v1", "INVALID_EXECUTION_INDEX")
    rows = []
    seen = set()
    research_sectors = set(read(WORKER)["workers"][0]["sectors"])
    check(research_sectors <= set(sectors), "UNKNOWN_WORKER_SECTOR")
    for route in indexed["entries"]:
        check(set(route) == {"rubrics", "implementation", "tests", "skill"}
              and route["rubrics"] and route["implementation"] and route["tests"], "UNSUPPORTED_EXECUTION_ROUTE")
        for ref in (*route["implementation"], *route["tests"], route["skill"]):
            source_path(ref)
        for key in route["rubrics"]:
            check(key in weights and key not in seen, f"DUPLICATE_OR_UNKNOWN_RUBRIC: {key}")
            seen.add(key)
            applicable = [method for method in methods if key in method["rubrics"]]
            check(set(matrix[key]["sources"]) <= {method["id"] for method in applicable},
                  f"UNSUPPORTED_METHODOLOGY_REFERENCE: {key}")
            rubric = next(row for row in canonical if row["id"] == key)
            check(matrix[key]["canonicalBands"] == rubric["bands"], f"CANONICAL_BAND_DRIFT: {key}")
            rows.append({**matrix[key], "canonical": rubric,
                         "methodologies": applicable, "implementation": route["implementation"],
                         "tests": route["tests"], "skill": route["skill"],
                         "workerSectorCoverage": {
                             sector: "IMPLEMENTED_NOT_FULLY_VALIDATED" if sector in research_sectors
                             else "DOCUMENTED_NOT_IMPLEMENTED" for sector in sectors}})
    check(seen == set(weights), "RUBRIC_COVERAGE_INCOMPLETE")
    return {"contract": indexed["contract"], "scope": "RESEARCH_WORKER_COVERAGE_ONLY",
            "rubrics": rows, "sectors": sectors, "maximum": sum(weights.values())}


if __name__ == "__main__":
    print(json.dumps(load(), ensure_ascii=False, indent=2))
