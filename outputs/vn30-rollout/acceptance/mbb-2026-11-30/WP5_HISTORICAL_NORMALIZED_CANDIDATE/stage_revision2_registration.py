"""Stage hash-bound registration subjects without writing to a registry."""
from datetime import date
from hashlib import sha256
import json
from math import isclose, isfinite
from pathlib import Path

from historical_parameter_policy import Anchor, select_history

here = Path(__file__).resolve().parent
def sha(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def pin(path):
    path = Path(path).resolve()
    return {"path":str(path.relative_to(Path.cwd())), "sha256":sha(path)}

def write(name, payload):
    path = here / name
    path.write_text(json.dumps(payload,indent=2,allow_nan=False)+"\n")
    return pin(path)

def serialize_historical_pb(scope, receipt):
    """Recompute the median from the frozen, already qualified evidence rows."""
    assert scope["ticker"] == receipt["ticker"] and scope["cutoff"] == receipt["cutoff"]
    rows = []
    for raw in receipt["history"]:
        row = {name:raw[name] for name in Anchor.__dataclass_fields__}
        row.update(available=date.fromisoformat(row["available"]), observed=date.fromisoformat(row["observed"]))
        rows.append(Anchor(**row))
    selected = select_history(rows,date.fromisoformat(scope["cutoff"]),"pb")
    if selected["selected"] is None or selected != receipt["selection"]["pb"]:
        raise ValueError("HNV_HISTORICAL_PB_SELECTION_UNVERIFIED")
    params = receipt["parameters"]
    values = [params["currentBVPS"], selected["selected"], receipt["primary"]["relativePrice"]]
    if not all(isfinite(value) and value > 0 for value in values) or not isclose(values[0]*values[1], values[2], rel_tol=1e-12):
        raise ValueError("HNV_HISTORICAL_PB_ARITHMETIC_MISMATCH")
    return {"contract":"hnv-bank-historical-pb-candidate-v1","scope":scope,
            "valuationMethod":"HISTORICAL_RELATIVE_PB","calculation":"COMMON_BVPS_TIMES_SELECTED_HISTORICAL_PB",
            "method":"A","maximumPoints":6,"multiple":values[1],"commonBVPS":values[0],"valueVnd":values[2],
            "anchors":[{key:row[key] for key in ("period","observed","report","evidence")}
                       for row in receipt["history"] if row["period"] in selected["eligiblePeriods"]],
            "qualification":"REFERENCE_ONLY_PENDING_ECONOMIC_CROSS_CHECK_AND_BINDING"}

receipt = json.loads((here/"REV2_QUALIFICATION_RECEIPT.json").read_bytes())
scope = {"ticker":"MBB","exchange":"HOSE","securityId":"ff699c86-8eaf-4178-af14-0b38fd5b1255",
         "cutoff":"2026-11-30","sector":"BANK","purpose":"RETROSPECTIVE_CANDIDATE_RESEARCH"}
serialized = serialize_historical_pb(scope,receipt)
for override, expected in [({"relativePrice":1},"HNV_HISTORICAL_PB_ARITHMETIC_MISMATCH")]:
    try:
        serialize_historical_pb(scope,receipt | {"primary":receipt["primary"] | override})
    except ValueError as exc:
        assert str(exc) == expected
    else:
        raise AssertionError(expected)
try:
    serialize_historical_pb(scope,receipt | {"history":receipt["history"][:2]})
except ValueError as exc:
    assert str(exc) == "HNV_HISTORICAL_PB_SELECTION_UNVERIFIED"
else:
    raise AssertionError("undercovered historical anchor set")
selected_ref = write("REV2_HISTORICAL_PB_SERIALIZED.json",serialized | {"evidence":pin(here/"REV2_QUALIFICATION_RECEIPT.json")})
manifest = {
    "contract":"wp5-hnv-rev2-prospective-registration-subject-v1",
    "amendment":pin(here/"OWNER_AMENDMENT_CANDIDATE.md"),
    "calibrationReceipt":pin(here/"REV2_QUALIFICATION_RECEIPT.json"),
    "methodologyGrant":{
        "scope":"BANK prospective research only", "status":"POLICY_DESIGN_ACCEPTED_BY_CIO_OWNER_EXACT_DECISION_PENDING",
        "selector":{"rubric":"VAL-PRIMARY","method":"HISTORICAL_RELATIVE_PB","route":"A",
                    "precedence":"after qualified existing BANK valuation methods; first eligible numeric including zero wins",
                    "implementation":pin(here/"historical_parameter_policy.py"),
                    "status":"STAGED_NOT_NATIVE_REGISTERED"},
        "serializer":{"schema":"hnv-bank-historical-pb-candidate-v1","source":pin(__file__),"sample":selected_ref,
                      "nativeEvaluator":pin("tools/scoring/vn30_wr01_native.mjs"),
                      "requiredGate":"Bind frozen evidence, aligned market and share scope plus qualified economic cross-check into an approved BANK model slot.",
                      "status":"SERIALIZER_TESTED_NATIVE_SLOT_AND_SIGNED_RELEASE_PIN_PENDING"},
        "mapping":{"source":pin(here/"qualify_revision2.py"),"canonicalBands":pin("src/domain/scoring/methodology.ts"),
                   "ceiling":{"VAL-PRIMARY":6,"VAL-RET":6,"VAL-MOS":3},
                   "status":"CONDITIONAL_EMPIRICAL_CALIBRATION",
                   "requiredGate":"Approve exact mapping after labelled qualified BANK HNV cases cover intermediate and favorable bands; exact-decimal MOS boundary required."}},
    "liveAuthorityGrant":{
        "status":"WITHHELD_INCOMPLETE_NOT_ELIGIBLE_FOR_APPROVAL",
        "issuer":{"profile":"FR_COMPANY_ASSESSMENT","receiptContract":"vn30-fr-native-execution-v1",
                  "verification":pin("tools/scoring/annual_reassessment.py"),
                  "validatedDesign":pin(here/"WS2_CONTINUOUS_RECEIPT.json"),
                  "requiredGate":"Pin actual trusted operator identity and issuer registration, reviewed disclosure index, native bundle, accepted 23-row trace and exact scope."},
        "dispatcher":{"prepare":pin("tools/scoring/vn30_company_assessment_prepare.py"),
                      "release":pin("tools/scoring/vn30_company_assessment_release.py"),
                      "requiredGate":"Pin prospective generalized qualifier and dispatch release, independently signed research and formal payloads, and approved exact database target."},
        "publication":"SEPARATE_EXACT_PUBLICATION_APPROVAL_REQUIRED"}
}
pin_out = write("REV2_REGISTRATION_MANIFEST.json",manifest)
print("Candidate serializer and two fail-closed controls passed.",pin_out["sha256"])
