"""User-facing stages for the existing Personal Owner lifecycle."""
from hashlib import sha256
import json
from zipfile import ZipFile

from tools.maintenance.common import digest_json
from tools.scoring import wp5_bank_host as host
from tools.scoring.delegated_approval import require
from tools.scoring.vn30_rubric_registry import MATRIX

STAGES = ("DATA_AND_RESEARCH", "SCORING", "CIO_REVIEW", "OWNER_APPROVAL",
          "AUTOMATIC_PUBLICATION_AND_CLOSURE")


def read_pin(item):
    _, data = host.pin(host.ROOT, item)
    return json.loads(data)


def proposal_checkpoint(activation, identity):
    """Recover the sealed proposal checkpoint using the already approved package."""
    packages = [read_pin(item) for item in activation["subject"]["scope"]["sourceApprovals"]]
    packages = [item for item in packages
                if item.get("contract") == "vn30-shared-production-owner-action-package-v1"]
    if not packages:
        return None
    require(len(packages) == 1, "PERSONAL_OWNER_AMBIGUOUS_PROPOSAL_PACKAGE")
    bundle = read_pin(packages[0]["reviewSigningPayload"])
    if any(bundle["identity"].get(key) != identity[key] for key in host.SCOPE_KEYS):
        return None
    archive, _ = host.pin(host.ROOT, bundle["legacyEvidenceArchive"])
    historical = {}
    recent = {}
    with ZipFile(archive) as records:
        hashes = json.loads(records.read("MANIFEST_SHA256.json"))
        for name, expected in hashes.items():
            require(sha256(records.read(name)).hexdigest() == expected, "PERSONAL_OWNER_ARCHIVE_HASH")
        for rubric, row in bundle["rows"].items():
            if row["kind"] == "RETAINED_CAMPAIGN_V2":
                proposal = json.loads(records.read(row["sourceArchiveMember"]))
                receipt = proposal["receipt"]
                require(proposal["rubric"] == rubric and proposal["identity"]["ticker"] == identity["ticker"]
                        and proposal["identity"]["cutoff"] == identity["cutoff"]
                        and digest_json(proposal) == row["proposalHash"]
                        and receipt["status"] == "NATIVE_PROPOSED_NUMERIC"
                        and digest_json(receipt["output"]) == receipt["outputHash"] == row["nativeOutputHash"]
                        and receipt["output"]["points"] == row["points"], "PERSONAL_OWNER_PROPOSAL_LINEAGE")
                for item in proposal["retained"].values():
                    require(item["file"] == "evidence-" + item["sha256"]
                            and sha256(records.read("campaign-v2/native/" + item["file"])).hexdigest() == item["sha256"],
                            "PERSONAL_OWNER_EVIDENCE_LINEAGE")
                historical[rubric] = row["proposalHash"]
            else:
                require(row["kind"] == "WP5_V30_ISOLATED_NATIVE", "PERSONAL_OWNER_PROPOSAL_KIND")
                execution = read_pin(row["execution"])
                require(all(execution["identity"].get(key) == identity[key]
                            for key in ("ticker", "securityId", "sector")), "PERSONAL_OWNER_PROPOSAL_IDENTITY")
                result = execution["checkpoints"][identity["cutoff"]]["rows"][rubric]
                native = result["native"]
                output_hash = sha256(json.dumps(native,sort_keys=True,separators=(",",":")).encode()).hexdigest()
                require(result["outputHash"] == output_hash == row["nativeOutputHash"]
                        and digest_json(result["input"]) == row["inputHash"]
                        and native["rubricId"] == rubric and native["points"] == row["points"]
                        and native["status"] == "PROPOSED_ONLY", "PERSONAL_OWNER_PROPOSAL_LINEAGE")
                recent[rubric] = output_hash
    matrix = {row["rubric"]:row for row in json.loads(MATRIX.read_bytes())["rubrics"]}
    require(set(bundle["rows"]) == set(matrix),"PERSONAL_OWNER_PROPOSAL_COVERAGE")
    cats = {}
    for rubric, row in bundle["rows"].items():
        require(type(row["points"]) is int and 0 <= row["points"] <= row["weight"]
                and row["weight"] == matrix[rubric]["maximum"], "PERSONAL_OWNER_PROPOSAL_WEIGHT")
        category = cats.setdefault(rubric.split("-",1)[0], {"points":0,"weight":0})
        category["points"] += row["points"]
        category["weight"] += row["weight"]
    wp5 = read_pin(bundle["substantiveCIOReview"])
    require(wp5["ticker"] == identity["ticker"] and wp5["cutoff"] == identity["cutoff"]
            and wp5["proposalHashes"] == recent and wp5["disposition"] == "ACCEPT_WITH_LIMITATIONS",
            "PERSONAL_OWNER_SUBSTANTIVE_WP5_REVIEW")
    return {"proposalCount":len(bundle["rows"]), "proposedPoints":sum(row["points"] for row in cats.values()),
            "ratedWeight":sum(row["weight"] for row in cats.values()),"categories":cats,
            "numericZeros":[key for key,row in bundle["rows"].items() if row["points"] == 0],
            "verifiedSubstantiveReview":sorted(recent),"reviewSourceStillRequired":sorted(historical),
            "exactProposalSubject":packages[0]["reviewSigningPayload"]}


def stages(proposal):
    return [
        {"stage": STAGES[0], "status":"REUSED_FROZEN" if proposal else "PENDING"},
        {"stage": STAGES[1], "status":"REUSED_VERIFIED_PROPOSALS" if proposal else "PENDING"},
        {"stage": STAGES[2], "status":"AWAITING_COMPLETE_SUBSTANTIVE_REVIEW"},
        {"stage": STAGES[3], "status":"WAITING_FOR_COMPLETE_REVIEWED_CANDIDATE"},
        {"stage": STAGES[4], "status":"WAITING_FOR_EXACT_FINAL_APPROVAL"},
    ]


def consolidation(activation, proposal, sources):
    """Reconcile source review dispositions with the verified proposal checkpoint."""
    bundle = read_pin(proposal["exactProposalSubject"])
    wp5 = read_pin(sources["wp5"])
    require(sources["wp5"] == bundle["substantiveCIOReview"], "PERSONAL_OWNER_WP5_REVIEW_PIN")
    _, legacy_bytes = host.pin(host.ROOT, sources["campaignV2"])
    legacy = legacy_bytes.decode()
    require("dated 2026-12-15" in legacy and
            "Decision: ACCEPT_WITH_LIMITATIONS for the 20 retained Campaign V2 proposals" in legacy and
            all(str(bundle["identity"][key]) in legacy for key in ("ticker", "cutoff", "securityId")),
            "PERSONAL_OWNER_CAMPAIGN_REVIEW_SCOPE")
    legacy_rows = {}
    for line in legacy.splitlines():
        fields = line.strip("|").split("|", 3) if line.startswith("| ") else []
        if len(fields) != 4:
            continue
        rubric, score, proposal_hash, rationale = (field.strip() for field in fields)
        if rubric not in bundle["rows"]:
            continue
        require(rubric not in legacy_rows and rationale, "PERSONAL_OWNER_CAMPAIGN_REVIEW_ROW")
        legacy_rows[rubric] = (score, proposal_hash, rationale)
    rows = {}
    for rubric, item in bundle["rows"].items():
        result = {"points": item["points"], "weight": item["weight"],
                  "disposition": "ACCEPT_WITH_LIMITATIONS"}
        if item["kind"] == "RETAINED_CAMPAIGN_V2":
            score, proposal_hash, rationale = legacy_rows[rubric]
            require(score == f"{item['points']}/{item['weight']}" and proposal_hash == item["proposalHash"],
                    "PERSONAL_OWNER_CAMPAIGN_REVIEW_LINEAGE")
            result.update(proposalSha256=proposal_hash, source="campaignV2", rationale=rationale)
        else:
            require(wp5["nativeProposalPoints"][rubric] == item["points"] and
                    wp5["proposalHashes"][rubric] == item["nativeOutputHash"],
                    "PERSONAL_OWNER_WP5_REVIEW_LINEAGE")
            result.update(proposalSha256=item["nativeOutputHash"], source="wp5")
        rows[rubric] = result
    require(set(legacy_rows) == {r for r, v in rows.items() if v["source"] == "campaignV2"}
            and len(rows) == proposal["proposalCount"] == 23, "PERSONAL_OWNER_REVIEW_COVERAGE")
    return {
        "contract": "vn30-substantive-review-consolidation-v1",
        "identity": bundle["identity"], "sources": sources, "rows": rows,
        "disposition": "ACCEPT_WITH_LIMITATIONS", "coverage": len(rows),
        "proposedPoints": proposal["proposedPoints"], "ratedWeight": proposal["ratedWeight"],
        "originalReviewDates": {"campaignV2": "2026-12-15", "wp5": wp5.get("reviewDate")},
        "historicalOpen": wp5["historicalOpen"], "juneConsolidatedCARCET1": wp5["juneConsolidatedCARCET1"],
        "campaignV2Limitations": legacy.split("## Consolidated result and boundaries", 1)[1].strip(),
        "wp5SourceRecord": wp5,
        "ownerConsolidationDecision": "APPROVED_IN_CHAT",
        "governedAcceptance": "PENDING",
        "activationSubjectSha256": activation["subjectSha256"],
    }


def verify_consolidation(activation, proposal, path):
    raw = path.read_bytes()
    document = json.loads(raw)
    expected = consolidation(activation, proposal, document["sources"])
    require({key: value for key, value in document.items()
             if key not in {"consolidatedAt", "supersededTransfer"}} == expected,
            "PERSONAL_OWNER_CONSOLIDATED_REVIEW_SCHEMA")
    from datetime import datetime

    require(datetime.fromisoformat(document["consolidatedAt"]).tzinfo is not None,
            "PERSONAL_OWNER_CONSOLIDATED_REVIEW_TIMESTAMP")
    _, previous = host.pin(host.ROOT, document["supersededTransfer"]["artifact"])
    require(sha256(previous).hexdigest() != sha256(raw).hexdigest(),
            "PERSONAL_OWNER_CONSOLIDATED_REVIEW_SUPERSESSION")
    return {"sha256": sha256(raw).hexdigest(), "coverage": expected["coverage"],
            "proposedPoints": expected["proposedPoints"], "disposition": expected["disposition"],
            "governedAcceptance": expected["governedAcceptance"]}
