"""Exact SG-01 preflight registration. Never selects a scoring method or issues a grant."""
import json
import os
from copy import deepcopy
from hashlib import sha256

from tools.maintenance.common import digest_json, sha256_file
from tools.scoring.delegated_approval import require, verify_signature
from tools.scoring.vn30_delegation_operator import OperatorStore

SCOPE = ("VCB", "2026-11-30", "BANK", "32002fe9-b6cd-4760-91ba-8b7a59d4758e",
         "vn30-20260803-lifecycle-20261130")
BASE = "outputs/vn30-rollout/acceptance/vcb-2026-11-30/"
RECORD = "sg01-VCB-2026-11-30"
# Retained VCB WR01 reviewer fingerprint. A new signature on the release is mandatory.
REVIEWER = "65abc1f37ca5e73026f44ddfb4df25b6bbc151f5d691e9515444db9b072c0af4"


def applies(identity):
    return (identity["ticker"], identity["cutoff"], identity["sector"], identity["securityId"],
            identity["universe"]["version"]) == SCOPE


def candidate(identity):
    from control import ROOT, pinned, read, Universe
    from runtime import SG01_CONTRACT
    from tools.scoring import vn30_wr01_native as native

    require(applies(identity) and identity["universe"] == Universe(SCOPE[-1]).pin
            and identity["exchange"] == "HOSE", "SG01_RELEASE_SCOPE")
    policy = json.loads(pinned(ROOT, SG01_CONTRACT))
    catalog = policy["wr01"]["researchCatalog"]
    rows = json.loads(pinned(ROOT, catalog))["rubrics"]
    pinned(ROOT, policy["wr01"]["registry"])
    # Verify implementation identity only. Do not select the post-cutoff amendment.
    source = native.wp5_feasibility_pins()
    lifecycle = native.financial_lifecycle_pins()
    require(source[native.EFFECTIVE_SCORE_MODULE] == lifecycle[native.EFFECTIVE_SCORE_MODULE],
            "SG01_CONFLICTING_SUCCESSOR")
    for item in source.values():
        pinned(ROOT, item)
    review = read(ROOT / BASE / "VCB_REQUALIFICATION_REVIEW_PAYLOAD.json")
    approved = read(ROOT / BASE / "VCB_OWNER_EXECUTABLE_REQUALIFICATION_APPROVAL.json")
    fields = ("ticker", "cutoff", "sector", "securityId", "universeVersion")
    require(all(tuple(record[k] for k in fields) == SCOPE for record in (approved["subject"], review))
            and review["reviewerDisposition"] == "APPROVE_REQUALIFICATION_REVIEW"
            and approved["activationAuthorized"] is False, "SG01_REPLAY_SCOPE")
    replay = review["deterministicReplay"]
    require((replay["vcbClosurePassed"], replay["vcbRequalificationReplayPassed"],
             replay["vcbClosureFailed"], replay["vcbRequalificationReplayFailed"]) == (12, 5, 0, 0)
            and review["workingModuleHashes"] == [p["sha256"] for p in approved["modules"]]
            and len(set(review["workingModuleHashes"])) == 4, "SG01_REPLAY_MISMATCH")
    replacements = []
    require(len(approved["modules"]) == 4 and len({p["path"] for p in approved["modules"]}) == 4,
            "SG01_RELEASE_DUPLICATE")
    for win in approved["modules"]:
        path = win["path"]
        role = "lifecycleModules" if path in lifecycle else "sourceModules"
        current = (lifecycle if role == "lifecycleModules" else source)[path]
        raw = pinned(ROOT, current)
        windows = raw if b"\r" in raw else raw.replace(b"\n", b"\r\n")
        require(sha256(windows).hexdigest() == win["sha256"], "SG01_WINDOWS_REPLAY_MISMATCH")
        refs = {key: pin for key, row in rows.items() for pin in row[role] if pin["path"] == path}
        require(refs and len({p["sha256"] for p in refs.values()}) == 1, "SG01_PREDECESSOR_SCOPE")
        replacements.append(dict(role=role, rubrics=sorted(refs), historical=next(iter(refs.values())),
                                 windowsReplay=win, registeredImplementation=current))
    # Never let a pending registration conceal additional drift in the same catalog.
    for key, row in rows.items():
        for role in ("sourceModules", "lifecycleModules"):
            for pin in row[role]:
                if not any(r["role"] == role and key in r["rubrics"] and r["historical"] == pin
                           for r in replacements):
                    pinned(ROOT, pin)
    def text_pin(path):
        raw = (ROOT / path).read_bytes()
        canonical = raw.replace(b"\r\n", b"\n")
        require(raw in (canonical, canonical.replace(b"\n", b"\r\n")) and b"\r" not in canonical,
                "SG01_RELEASE_MIXED_TEXT")
        pin = dict(path=path, sha256=sha256(canonical).hexdigest())
        pinned(ROOT, pin)
        return pin

    files = [BASE + "VCB_REQUALIFICATION_REVIEW_PAYLOAD.json",
             BASE + "VCB_OWNER_EXECUTABLE_REQUALIFICATION_APPROVAL.json",
             "tests/unit/vcb-ticker-closure.test.ts", "tests/unit/vcb-requalification-replay.test.ts",
             "tools/scoring/vn30_sg01_release.py", "tools/scoring/vn30_goal.py",
             "tools/scoring/vn30_issuer_preparation.py", "tools/scoring/vn30_wr01_native.py"]
    return dict(contract="vn30-sg01-executable-preflight-release-v1",
                operation="REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS", purpose="RETROSPECTIVE_RESEARCH",
                identity={k: identity[k] for k in ("ticker","securityId","exchange","sector","cutoff","universe")},
                sg01=SG01_CONTRACT, catalog=catalog, workerRegistry=policy["wr01"]["registry"],
                registries=[native.FR_APPROVED_RESEARCH_REGISTRY, native.WP5_FEASIBILITY_REGISTRY],
                replacements=replacements, reviewerPublicKeySha256=REVIEWER,
                evidence=[text_pin(p) for p in files], textContract="GIT_TEXT_BLOB",
                replay=replay, signatureFormat="RSA-SHA256 over canonical JSON",
                operatorRecord=RECORD + ".release.json",
                executionAuthorized=False, methodologyActivation=False, historicalReplayChanged=False,
                formalAdmission=False, publicationAuthorized=False, investmentActionability=False)


def registered(subject):
    """Read only the operator-installed record. Missing record means no activation."""
    directory = os.environ.get("VN30_OPERATOR_STORE")
    if not directory:
        return False
    store = OperatorStore(directory)
    path = store.path(RECORD, "release")
    if not path.exists() or store.path(RECORD, "revoked").exists():
        return False
    record = json.loads(path.read_bytes())
    require(set(record) == {"payload", "ownerSignature", "reviewerSignature"}
            and digest_json(record["payload"]) == digest_json(subject), "SG01_RELEASE_SUBJECT_CHANGED")
    reviewer = store.directory / "reviewer-public.pem"
    require(not reviewer.is_symlink() and sha256_file(reviewer) == subject["reviewerPublicKeySha256"]
            and sha256_file(store.key) != sha256_file(reviewer), "SG01_REVIEWER_KEY_MISMATCH")
    verify_signature(reviewer, subject, record["reviewerSignature"])
    verify_signature(store.key, subject, record["ownerSignature"])
    return True


def resolve(identity, catalog):
    """Only a signed exact successor changes the prospective preflight view."""
    from control import ROOT, pinned
    subject = candidate(identity)
    expected = json.loads(pinned(ROOT, subject["catalog"]))["rubrics"]
    require(catalog == expected, "SG01_RELEASE_CATALOG_CHANGED")
    if not registered(subject):
        return catalog, {"status": "PENDING_DUAL_SIGNATURE", "subject": subject}
    rows = deepcopy(catalog)
    for item in subject["replacements"]:
        for key in item["rubrics"]:
            pins = rows[key][item["role"]]
            require(pins.count(item["historical"]) == 1, "SG01_RELEASE_PREDECESSOR_CHANGED")
            pins[pins.index(item["historical"])] = item["registeredImplementation"]
    return rows, {"status": "REGISTERED_PREFLIGHT_ONLY", "subjectHash": digest_json(subject)}
