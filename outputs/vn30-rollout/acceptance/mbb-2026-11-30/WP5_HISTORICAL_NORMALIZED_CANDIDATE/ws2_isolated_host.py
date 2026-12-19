"""Isolated prospective FR-to-Company qualification candidate.

The production host and production registry are never patched. The explicitly
isolated fixture host injects only its private registry and calls the existing
receipt verification, acceptance and Release storage/publication operations.
"""
from pathlib import Path
from hashlib import sha256
from contextlib import contextmanager
from unittest.mock import patch
import json,sys
ROOT=Path(__file__).resolve().parents[5]
sys.path[:0]=[str(ROOT),str(ROOT/"tools/scoring"),str(ROOT/"skills/vn30-rollout-orchestrator/scripts")]
from tools.scoring import vn30_company_assessment_release as release
from tools.scoring import vn30_research_worker as worker
from tools.scoring.annual_reassessment import require_financial_execution
from tools.scoring.vn30_company_assessment_prepare import prepare_financial_profile
from tools.scoring.vn30_research_readiness import validate_coverage
from tools.scoring.delegated_approval import verify_signature
from tools.scoring.vn30_wr01_native import FinancialNativeAdapter
from control import canonical,digest,pinned

PROFILE="ISOLATED_FR_COMPANY_ASSESSMENT_FIXTURE"
METHODOLOGY="wp5-hnv-fr-isolated-test-v1"
PURPOSE=release.ca.PURPOSE

def file_digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()

def reviewed_card(entry, check_formal=True):
    if entry["profile"]!=PROFILE or entry["identity"]["ticker"]!="TST":
        raise ValueError("FR_COMPANY_ISOLATED_FIXTURE_SCOPE")
    database=Path(entry["database"]).resolve()
    if database==ROOT/"data/vn30.sqlite" or not database.is_relative_to(Path(entry["scratch"]).resolve()):
        raise ValueError("COMPANY_DATABASE_SCOPE")
    authority=entry["identity"]
    prepared=prepare_financial_profile(authority,entry)
    trace=require_financial_execution(entry["financialResearchIdentity"],entry["financialReporting"])
    rows=[]
    matrix={r["rubric"]:r for r in worker.read(worker.DIRECTORY/"VN30_23_RUBRIC_ASSESSMENT_MATRIX.json")["rubrics"]}
    if len(prepared["candidate"]["rubrics"])!=23 or prepared["ratedWeight"]!=100:
        raise ValueError("COMPANY_MANDATORY_COVERAGE")
    for row in prepared["candidate"]["rubrics"]:
        o=row["effectiveLineage"]["original"]
        checked=json.loads(pinned(ROOT,o["evidence"]))
        c=matrix[row["id"]]
        if row["weight"]!=c["maximum"] or checked["receipt"]["output"]["points"]!=row["effectivePoints"]:
            raise ValueError("FR_COMPANY_ACCEPTED_LINEAGE_BINDING")
        rows.append(dict(id=row["id"],max=row["weight"],category=c["category"],effectivePoints=row["effectivePoints"],
                         directCurrentPoints=row["effectivePoints"],historicalOrigin=None,status="CONFIRMED_CURRENT",
                         methodology=o["methodology"],confidence="CONTROLLED_FIXTURE",limitations="Fixture only",
                         pendingEvidence=[],applicability=None,lineage=o["binding"],band=checked["receipt"]["output"]["band"]))
    total=sum(row["effectivePoints"] for row in rows)
    aggregate={"count":23,"weight":100,"points":total}
    empty={"count":0,"weight":0,"points":0}
    coverage=dict(effective=aggregate,confirmedCurrent=aggregate,provisional=empty,genuineNR=empty,completedAssessments=23)
    validate_coverage(rows,coverage,total)
    category=[]
    for name in dict.fromkeys(x["category"] for x in rows):
        subset=[x for x in rows if x["category"]==name]
        category.append({"id":name,"max":sum(x["max"] for x in subset),"points":sum(x["effectivePoints"] for x in subset)})
    engine=file_digest(__file__)
    payload={"profile":PROFILE,"purpose":PURPOSE,"identity":authority,"candidateHash":prepared["candidateHash"],
             "financialReporting":entry["financialReporting"],"target":str(database),"engine":engine}
    payload_hash=digest(payload)
    if not check_formal:
        return payload
    review_pin=entry["formalReview"]
    envelope=json.loads(pinned(ROOT,review_pin))
    review=envelope["payload"]
    if envelope["sha256"]!=digest(review) or review!={"scope":PROFILE,"candidateHash":prepared["candidateHash"],"financialReporting":entry["financialReporting"],
               "researchReview":entry["researchReview"],"approvedBy":"Isolated Fixture Formal Reviewer"}:
        raise ValueError("COMPANY_TRUSTED_REVIEW_BINDING_REQUIRED")
    public=entry["formalReviewerKey"]
    pinned(ROOT,public)
    verify_signature(ROOT/public["path"],review,envelope["signature"])
    # The exact immutable owner-source narrative is a disposable fixture and
    # authorizes only this trace, review and target, separately from publication.
    statement=f"Approve isolated FR Company materialization {payload_hash} and review {digest(review)}"
    approval=release.verify_owner(entry["executableAuthority"],"company-assessment-executable-owner-v1",statement)
    if approval.get("payloadHash")!=payload_hash:
        raise ValueError("COMPANY_EXECUTABLE_PAYLOAD_BINDING")
    method={"methodology_id":METHODOLOGY,"family":"SCORING","semantic_version":"1.0.0",
            "approval_reference":entry["executableAuthority"]["path"],"effective_date":approval["recordedAt"][:10],
            "configuration_reference":payload_hash,"implementation_identity":PROFILE,
            "governing_document_reference":entry["receiptPolicy"]["path"],"recorded_at":approval["recordedAt"],
            "governance_status":"APPROVED","intended_use":"TEST"}
    risk={k:"FIXTURE_NOT_ACTIONABLE" for k in ("stage0","externalStage0","hardVeto","financialSurvivability",
            "formalResidualRisk","analystResidualRisk","m1Review","unresolved")}
    return dict(contract="formal-company-assessment-v1",id=f"tst-fr-company-{payload_hash[:20]}",identity=authority,
                rubricRowsBound=True,rubrics=rows,coverage=coverage,categories=category,companyAssessmentScore=total,
                methodologyId=METHODOLOGY,methodologyVersion="1.0.0",methodology=method,methodologyHash=digest(method),
                codeHash=engine,configurationHash=payload_hash,executablePayloadHash=payload_hash,
                riskAssessment=risk,datasetHash=digest(trace["nativeBundle"]),reviewHash=digest(review),
                rankingEligibility="INELIGIBLE",investmentActionability="BLOCKED",scoringValidity="VALID",
                reviewMode=PROFILE,calculatedAt=approval["recordedAt"],formalReview=review_pin,
                formalAuthority=entry["executableAuthority"],reviewPolicy=entry["receiptPolicy"])

@contextmanager
def fixture_registry(registry_pin):
    registry=json.loads(pinned(ROOT,registry_pin))
    original=worker.read
    def read(path):
        return registry if path.name=="RESEARCH_EXECUTION_AUTHORIZATIONS.json" else original(path)
    with patch.object(worker,"read",side_effect=read):
        yield

@contextmanager
def storage_qualification(entry):
    with fixture_registry(entry["fixtureRegistry"]), patch.object(release,"qualify",reviewed_card):
        yield

def fixture_read(config_path,ticker,database):
    entry=json.loads(Path(config_path).read_bytes())
    if ticker!="TST" or entry["profile"]!=PROFILE:
        raise ValueError("FR_COMPANY_ISOLATED_FIXTURE_SCOPE")
    with storage_qualification(entry):
        return release.published(entry,database)
