"""Materialize and verify the retained ACB dataset in one disposable campaign database."""
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import subprocess

from tools.scoring.vn30_research_readiness import ROOT, document, require
from control import Rollout, Universe, pinned
from tools.maintenance.common import atomic_json, digest_json, sha256_file

STORE = ROOT / "outputs/vn30-rollout/acceptance/full-integration-acb-v1"
DIR = ROOT / "docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30"


def source_pin(path):
    return {"path": str(path.relative_to(ROOT)), "sha256": sha256_file(path)}


def seed_isolated_database(target, plan, registered, dataset_id):
    """Copy only the approved prerequisite rows and their enforcement dependencies."""
    source = (ROOT / "data/vn30.sqlite").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(source, uri=True)) as live:
        live.row_factory = sqlite3.Row
        def select(table, column, identifiers):
            result = []
            for ident in sorted(set(identifiers)):
                result.extend(live.execute(f"SELECT * FROM {table} WHERE {column}=?", (ident,)))
            return result
        predecessor = plan["predecessor"]
        facts = select("current_financial_fact", "id", [ref["id"] for ref in plan["reuseFactsByExactIdAndHash"]])
        market = registered["market"]
        link = select("market_boundary_ingest_link", "identity_key", [market["identityKey"]])
        require(len(link) == 1 and len(facts) == len(plan["reuseFactsByExactIdAndHash"]),
                "ACB_FIXTURE_PREREQUISITE_MISSING")
        tables = {
            "current_financial_admission": select("current_financial_admission", "id",
                                                  [predecessor["admissionId"], *(row["admission_id"] for row in facts)]),
            "current_financial_raw": select("current_financial_raw", "hash", [row["raw_hash"] for row in facts]),
            "current_financial_fact": facts,
            "current_financial_dataset": select("current_financial_dataset", "id", [predecessor["datasetId"]]),
            "market_boundary_record": select("market_boundary_record", "id", [market["id"], link[0]["capability_id"]]),
            "market_boundary_ingest_raw": select("market_boundary_ingest_raw", "raw_hash", [market["rawHash"]]),
            "market_boundary_ingest_link": link,
            "market_boundary_ingest_revocation": select("market_boundary_ingest_revocation", "identity_key",
                                                         [market["identityKey"]]),
            "source_admission_event": select("source_admission_event", "target_id",
                [dataset_id, predecessor["datasetId"], registered["payloadHash"],
                 source_pin(DIR / "ACB_BANK_REGISTERED_OWNER_DECISION.json")["sha256"],
                 *(row["id"] for row in facts)]),
        }
        with closing(sqlite3.connect(target)) as fixture, fixture:
            fixture.execute("PRAGMA foreign_keys=ON")
            for table, rows in tables.items():
                schema = live.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
                fixture.execute(schema[0])
                if rows:
                    slots = ",".join("?" for _ in rows[0])
                    fixture.executemany(f"INSERT INTO {table} VALUES ({slots})", (tuple(row) for row in rows))
            require(not fixture.execute("PRAGMA foreign_key_check").fetchall(), "ACB_FIXTURE_FOREIGN_KEYS")


def prepare():
    registration = source_pin(DIR / "ACB_BANK_REGISTERED_OWNER_DECISION.json")
    registered = document(registration)
    plan = document(registered["plan"])
    receipt = document(source_pin(DIR / "ACB_LIVE_BANK_ADMISSION_RECEIPT.json"))
    require(plan["identity"] == receipt["manifest"]["identity"] and
            plan["purpose"] == receipt["manifest"]["purpose"] == "COMPANY_ASSESSMENT_ONLY",
            "ACB_FIXTURE_PURPOSE_SCOPE")
    STORE.mkdir(parents=True, exist_ok=True)
    require(STORE.resolve() == STORE, "ACB_FIXTURE_STORE_ALIAS")
    universe = Universe(plan["identity"]["universe"]["version"])
    rollout = Rollout(STORE, universe)
    require(universe.pin == plan["identity"]["universe"] and
            universe.eligible("ACB", plan["identity"]["cutoff"])["securityId"] == plan["identity"]["securityId"],
            "ACB_FIXTURE_SECURITY_SCOPE")
    with rollout.lock():
        target = STORE / "admission.sqlite"
        checkpoint = STORE / "DATASET_ADMISSION_REPLAY.json"
        require(target.resolve() == target and not checkpoint.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
        if target.exists():
            require(target.stat().st_nlink == 1, "ACB_FIXTURE_DATABASE_HARDLINK")
        if checkpoint.exists():
            saved = json.loads(checkpoint.read_text())
            require(saved["registration"] == registration and saved["databaseHash"] == sha256_file(target),
                    "ACB_FIXTURE_CHECKPOINT_DRIFT")
            return saved
        if not target.exists():
            from tempfile import TemporaryDirectory
            with TemporaryDirectory(dir=STORE) as scratch:
                seed = Path(scratch) / "seed.sqlite"
                seed_isolated_database(seed, plan, registered, receipt["id"])
                seed.rename(target)
        runtime = Path(__file__).with_name("vn30_acb_fixture_admission.mjs")
        run = subprocess.run(["node", "--experimental-sqlite", str(runtime), str(target),
                              registration["path"], registration["sha256"], receipt["id"]],
                             cwd=ROOT, timeout=60, capture_output=True, text=True)
        require(run.returncode == 0, "ACB_FIXTURE_EXISTING_CONSUMER_FAILED: " + run.stderr)
        admitted = json.loads(run.stdout)
        require(admitted == {key: receipt[key] for key in ("id", "datasetHash", "manifest")} and
                digest_json(admitted["manifest"]) == admitted["datasetHash"],
                "ACB_FIXTURE_ADMISSION_DIVERGED")
        out = {"contract": "vn30-fixture-dataset-admission-replay-v1", "campaign": STORE.name,
               "environment": "ISOLATED_FIXTURE", "state": "VERIFIED_DATASET_AND_CONSUMER",
               "registration": registration, "databaseHash": sha256_file(target), "dataset": admitted,
               "researchExecution": None, "formalAuthority": False}
        atomic_json(checkpoint, out, immutable=True)
        return out


def verify_pins(value):
    if isinstance(value, dict):
        if {"path", "sha256"} <= value.keys():
            pinned(ROOT, value)
        else:
            for item in value.values():
                verify_pins(item)
    elif isinstance(value, list):
        for item in value:
            verify_pins(item)


def replay_retained(pin, name):
    """Keep the two unconditional report writers inside a narrow temporary overlay."""
    from shutil import copytree
    from tempfile import TemporaryDirectory

    path = Path(pin["path"])
    command = ["node", "--experimental-permission", "--allow-fs-read=*"]
    if name not in {"WP2", "WP3"}:
        result = subprocess.run([*command, str(ROOT / path)], cwd=ROOT, timeout=90,
                                capture_output=True, text=True)
        return result, None
    with TemporaryDirectory(dir=STORE) as scratch:
        overlay = Path(scratch)
        for name in ("src", "node_modules", "data"):
            (overlay / name).symlink_to(ROOT / name, target_is_directory=True)
        (overlay / "docs/fundamental-data-engine").mkdir(parents=True)
        excluded = path.parts[2]
        for entry in (ROOT / "docs").iterdir():
            if entry.name != "fundamental-data-engine":
                (overlay / "docs" / entry.name).symlink_to(entry, target_is_directory=entry.is_dir())
        for entry in (ROOT / "docs/fundamental-data-engine").iterdir():
            if entry.name != excluded:
                (overlay / "docs/fundamental-data-engine" / entry.name).symlink_to(entry, target_is_directory=entry.is_dir())
        copytree(ROOT / path.parent, overlay / path.parent)
        result = subprocess.run([*command, "--allow-fs-write=" + str(overlay / path.parent), str(ROOT / path)],
                                cwd=overlay, timeout=90, capture_output=True, text=True)
        report = path.with_name(path.name.replace("REPLAY.mjs", "RESULT.json"))
        if result.returncode == 0:
            require((overlay / report).read_bytes() == (ROOT / report).read_bytes(), "ACB_REPLAY_REPORT_DIVERGED")
        return result, source_pin(ROOT / report)



def freeze_and_replay(admission):
    from tools.scoring.vn30_wr01_native import MODULES
    base = ROOT / "docs/fundamental-data-engine"

    def family(name):
        return base / name / "2026-11-30"

    final = family("acb-public-information-resolution")
    approval = source_pin(final / "ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json")
    accepted = document(approval)
    evidence_file = family("acb-final-23-rubric-research") / "ACB_FINAL_EVIDENCE_MANIFEST.json"
    sources = document(source_pin(evidence_file))
    for label in ("sources", "methods", "executables", "canonical", "windowFreezes",
                  "inheritedClosureFreezes", "ownerApprovedBaselines", "approvedPredecessors"):
        verify_pins(sources[label])
    for label in ("approvedResult", "acceptedPredecessorCampaigns", "evidence", "ownerAcceptance"):
        verify_pins(accepted[label])
    moat = family("acb-bq-moat")
    fh = family("acb-wp2-financial-health")
    gq = family("acb-wp3-growth-quality")
    compound = family("acb-wp5-wp6-wp7")
    staged = [
        ("WP2", document(source_pin(fh / "ACB_WP2_FINANCIAL_HEALTH_APPROVED_RESEARCH_BASELINE_v1.0.json"))["replay"],
         ["FH-BS", "FH-LIQ", "FH-STRESS"]),
        ("WP3", document(source_pin(gq / "ACB_WP3_GROWTH_QUALITY_APPROVED_RESEARCH_BASELINE_v1.0.json"))["replay"],
         ["GQ-HIST", "GQ-FWD", "GQ-INC"]),
        ("WP5_WP6_WP7", source_pin(compound / "ACB_RESEARCH_REPLAY.mjs"),
         sorted(rubric for rubric in MODULES if rubric.startswith(("VAL-", "RG-", "CA-")))),
        ("TARGETED_COMPOUND", source_pin(compound / "targeted-v1.1/replay.mjs"), ["RG-RISK", "CA-DIST"]),
        ("WP1_WP4", source_pin(evidence_file.parent / "replay.mjs"),
         ["BQ-EQ", "BQ-CASH", "BQ-RES", "IC-IND", "IC-POS", "IC-CYCLE"]),
        ("TARGETED_EVIDENCE", source_pin(family("acb-three-rubric-evidence") / "replay.mjs"),
         ["IC-POS", "RG-RISK", "CA-DIST"]),
        ("PUBLIC_INFORMATION", accepted["replay"], ["RG-RISK", "CA-DIST"]),
    ]
    moat_input = source_pin(moat / "ACB_BQ_MOAT_INPUT.json")
    moat_record = document(moat_input)
    moat_evidence = document(moat_record["evidenceRegister"])["evidence"]
    verify_pins(moat_evidence)
    identity = admission["dataset"]["manifest"]["identity"]
    universe = Universe(identity["universe"]["version"])
    rollout = Rollout(STORE, universe)
    group_inputs = [source_pin(compound / f"ACB_{name}_INPUT.json")
                    for name in ("WP5_VALUATION", "WP6_RISK_GOVERNANCE", "WP7_CAPITAL_ALLOCATION")]
    for group in group_inputs:
        verify_pins(document(group))
    package = {
        "contract": "vn30-acb-integration-fixture-sources-v1", "campaign": STORE.name,
        "identity": identity, "datasetReplay": source_pin(STORE / "DATASET_ADMISSION_REPLAY.json"),
        "researchReference": approval, "publishedArtifactReusedAsResult": False,
        "inputPins": [moat_input, moat_record["evidenceRegister"], source_pin(evidence_file),
                      source_pin(fh / "ACB_WP2_FINANCIAL_HEALTH_INPUT.json"),
                      source_pin(gq / "ACB_WP3_GROWTH_QUALITY_INPUT.json"), *group_inputs],
        "stages": [{"name": name, "executable": pin, "rubrics": rubrics} for name, pin, rubrics in staged],
        "wr01FixtureJudgments": "UNBOUND",
    }
    with rollout.lock():
        frozen = STORE / "FROZEN_SOURCE_PACKAGE.json"
        require(not frozen.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
        atomic_json(frozen, package, immutable=True)
        stages = {}
        for name, pin, rubrics in staged:
            pinned(ROOT, pin)
            path = STORE / (name + "_NATIVE_REPLAY.json")
            require(not path.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
            identity_hash = digest_json({"package": package, "stage": name})
            if path.exists():
                saved = json.loads(path.read_text())
                require(saved["identityHash"] == identity_hash
                        and saved["resultHash"] == digest_json(saved["result"]), "ACB_NATIVE_REPLAY_DRIFT")
                stages[name] = saved["result"]
                continue
            process, report = replay_retained(pin, name)
            if process.returncode:
                stages[name] = {"status": "BLOCKED", "rubrics": rubrics,
                                "reason": process.stderr[-2500:]}
                continue
            result = {"status": "EXACT_RETAINED_NATIVE_REPLAY", "rubrics": rubrics,
                      "output": report if report else json.loads(process.stdout)}
            atomic_json(path, {"identityHash": identity_hash, "executable": pin,
                               "resultHash": digest_json(result), "result": result}, immutable=True)
            stages[name] = result
        moat_approval = document(source_pin(moat / "ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json"))
        require(moat_approval["input"] == moat_input, "ACB_MOAT_APPROVED_INPUT")
        expected = document(moat_approval["approvedResult"])
        verify_pins(expected["executable"])
        moat_path = STORE / "BQ_MOAT_NATIVE_REPLAY.json"
        require(not moat_path.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
        runner = source_pin(Path(__file__).with_name("vn30_acb_moat_fixture.mjs"))
        inputs = {"input": moat_input, "evidence": moat_record["evidenceRegister"],
                  "expected": moat_approval["approvedResult"], "runner": runner}
        if moat_path.exists():
            saved = json.loads(moat_path.read_text())
            require(saved["inputs"] == inputs and saved["resultHash"] == digest_json(saved["result"]),
                    "ACB_MOAT_REPLAY_DRIFT")
        else:
            process = subprocess.run(["node", "--experimental-permission", "--allow-fs-read=*",
                                      str(ROOT / runner["path"])], cwd=ROOT, capture_output=True, text=True,
                                     timeout=30, input=json.dumps({"input": moat_record["input"],
                                                                  "evidence": moat_evidence,
                                                                  "expected": expected["result"]}))
            require(process.returncode == 0, "ACB_MOAT_NATIVE_REPLAY_FAILED: " + process.stderr)
            result = {"status": "EXACT_RETAINED_NATIVE_REPLAY", "rubrics": ["BQ-MOAT"],
                      "output": json.loads(process.stdout)}
            saved = {"inputs": inputs, "resultHash": digest_json(result), "result": result}
            atomic_json(moat_path, saved, immutable=True)
        stages["BQ_MOAT"] = saved["result"]
        executed = {rubric for item in stages.values() if item["status"] == "EXACT_RETAINED_NATIVE_REPLAY"
                    for rubric in item["rubrics"]}
        result = {"campaign": STORE.name, "package": source_pin(frozen), "stages": stages,
                  "researchExecution": None}
        if executed == set(MODULES):
            ledger = document(accepted["approvedResult"])["ledger"]
            historical = [row["id"] for row in ledger if row["score"]["validity"] == "PROVISIONAL"]
            require({row["id"] for row in ledger} == executed, "ACB_FIXTURE_REPLAY_RUBRIC_SCOPE")
            stage_files = [source_pin(STORE / (name + "_NATIVE_REPLAY.json")) for name in stages]
            status = {
                "contract": "vn30-coherent-fixture-replay-checkpoint-v1", "campaign": STORE.name,
                "state": "RETAINED_NATIVE_AND_DATASET_REPLAY_VERIFIED",
                "sourcePackage": result["package"], "nativeReceipts": stage_files,
                "datasetReplay": package["datasetReplay"], "invokedRubrics": sorted(executed),
                "retainedProvisionalRubrics": historical,
                "counts": {"invoked": len(executed), "newWr01AnalystRows": 0, "newWr01ReviewerRows": 0,
                           "newResearchScorecards": 0, "newResearchAcceptances": 0,
                           "isolatedDatasetReplays": 1, "sameLineageAdmissions": 0,
                           "sameLineageFormalCards": 0, "sameLineagePublications": 0,
                           "sameLineageClosureReceipts": 0},
                "resumeAt": "WR01_FIXTURE_DISPATCH_BINDING",
                "dependencies": [
                    "Exact fixture Analyst and Reviewer scope for the unified dispatch",
                    "WR01-compatible proof of historical applicability for the retained provisional rows",
                    "Exact binding for the retained Public Information and reasoned fallback outputs",
                    "Accepted new WR01 predecessor for the isolated Company Assessment consumer",
                ],
            }
            path = STORE / "INTEGRATION_REPLAY_CHECKPOINT.json"
            require(not path.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
            atomic_json(path, status, immutable=True)
            result["checkpoint"] = source_pin(path)
        return result




def _references(value):
    refs = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key in {"refs", "required", "supporting"} and isinstance(item, list):
                refs.update(v for v in item if isinstance(v, str))
            else:
                refs.update(_references(item))
    elif isinstance(value, list):
        for item in value:
            refs.update(_references(item))
    return refs


def dispatch_fixture():
    """Enroll test-only actors and dispatch the existing ACB campaign without touching production."""
    from datetime import datetime, timedelta, timezone
    from tempfile import TemporaryDirectory

    from tools.scoring import vn30_research_worker as worker
    from tools.scoring.vn30_delegation_operator import OperatorStore
    from tools.scoring.vn30_standing_research import CONTRACT, CRITERIA, StandingExecution
    from tools.scoring.vn30_research_readiness import DIRECTORY

    admitted = prepare()["dataset"]
    upstream = admitted["manifest"]["identity"]
    universe = Universe(upstream["universe"]["version"])
    rollout = Rollout(STORE, universe)
    identity = {k: upstream[k] for k in ("ticker", "sector", "cutoff", "universe")}
    identity.update(mode=worker.MODES[0], methodology=worker.METHOD)
    operator_path = STORE / "standing-operator"
    subject_path = operator_path / "wr01-ACB-2026-11-30.subject.json"
    fixture_analyst, fixture_reviewer = "ACB Fixture Analyst", "ACB Fixture Reviewer"
    executor = "acb-isolated-fixture"
    if not subject_path.is_file():
        require(not operator_path.exists(), "ACB_FIXTURE_OPERATOR_ENROLLMENT_RECONCILIATION_REQUIRED")
        docs = ROOT / "docs/fundamental-data-engine"
        wp14 = docs / "acb-final-23-rubric-research/2026-11-30"
        moat = docs / "acb-bq-moat/2026-11-30/ACB_BQ_MOAT_INPUT.json"
        fh = docs / "acb-wp2-financial-health/2026-11-30/ACB_WP2_FINANCIAL_HEALTH_INPUT.json"
        gq = docs / "acb-wp3-growth-quality/2026-11-30/ACB_WP3_GROWTH_QUALITY_INPUT.json"
        retained = json.loads((wp14 / "ACB_FINAL_EVIDENCE_MANIFEST.json").read_text())
        sources = {}
        dependencies = {}
        inputs = {}
        author_dir = STORE / "wr01-fixture-inputs"
        author_dir.mkdir(exist_ok=True)
        matrix = {row["rubric"]: row for row in json.loads(
            (DIRECTORY / "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json").read_text())["rubrics"]}

        def register(name, evidence, namespace, default_pin=None):
            refs = {}
            for key, row in evidence.items():
                if not row["periodEnd"] <= row["publicBy"] <= identity["cutoff"]:
                    continue
                pin = {k: row[k] for k in ("path", "sha256")} if "path" in row else default_pin
                if pin is None:
                    continue
                pinned(ROOT, pin)
                # Bridge aliases are distinct across source families. Native evaluators still receive
                # their original reference IDs through the per-input binding.
                source_id = namespace + ":" + key
                sources[source_id] = {"ticker": "ACB", "cutoff": identity["cutoff"],
                    "periodEnd": row["periodEnd"], "availableBy": row["publicBy"],
                    "scope": row.get("scope", "Retained issuer or sector evidence; source-specific scope"),
                    "unit": row.get("unit", "Source-native units"), "qualification": name,
                    "locator": row.get("locator") or "Whole retained document; no cell locator asserted", "pin": pin}
                refs[key] = source_id
            return refs

        wp14_refs = register("Approved retained ACB WP1/WP4 source", retained["sources"], "wp14")
        wp14_refs.update(register("Retained external industry finding", retained["external"]["sources"], "wp14",
                                 source_pin(wp14 / "ACB_INDUSTRY_EXTERNAL_EVIDENCE.json")))
        moat_input, fh_input, gq_input = (json.loads(p.read_text()) for p in (moat, fh, gq))
        moat_refs = register("Approved retained ACB moat evidence",
                             document(moat_input["evidenceRegister"])["evidence"], "moat")
        fh_refs = register("Approved retained ACB WP2 source", document(fh_input["evidence"])["evidence"], "fh")
        gq_refs = register("Approved retained ACB WP3 source", document(gq_input["evidence"])["evidence"], "gq")

        def add(rubric, assessment, aliases):
            # Replace only reference tokens whose source inventory contains the alias.
            def bind(value):
                if isinstance(value, dict):
                    return {key: ([aliases.get(ref, ref) if isinstance(ref, str) else ref for ref in node]
                                  if key in {"refs", "required", "supporting"} and isinstance(node, list)
                                  else bind(node)) for key, node in value.items()}
                if isinstance(value, list):
                    return [bind(node) for node in value]
                return value

            # Source IDs are local to each evaluator. Preserve its original alias semantics by
            # keeping unambiguous names for this initial dispatch; ambiguous versions stay pending.
            dependencies[rubric] = sorted(aliases[ref] for ref in _references(assessment) if ref in aliases)
            if dependencies[rubric] and rubric.startswith(("BQ-", "FH-", "GQ-")):
                path = author_dir / (rubric + ".json")
                atomic_json(path, {"contract": "vn30-wr01-native-input-v1", "identity": identity,
                                   "author": fixture_analyst, "rubric": rubric,
                                   "assessment": bind(assessment)}, immutable=True)
                inputs[rubric] = source_pin(path)

        for rubric in ("BQ-EQ", "BQ-CASH", "BQ-RES", "IC-IND", "IC-POS", "IC-CYCLE"):
            packet = json.loads((wp14 / f"ACB_{rubric}_PROPOSAL.json").read_text())
            add(rubric, packet["current"], wp14_refs)
        add("BQ-MOAT", moat_input["input"]["reassessment"]["assessment"], moat_refs)
        for rubric, case in {**fh_input["cases"], **gq_input["cases"]}.items():
            add(rubric, case["reassessment"]["assessment"], fh_refs if rubric.startswith("FH-") else gq_refs)
        # Compound proof must carry actual page-level source references. Preserve its pinned
        # underlying freeze separately while dispatch opens the exact rubric scope.
        compound = docs / "acb-wp5-wp6-wp7/2026-11-30"
        window = json.loads((compound / "ACB_SHARED_FREEZE_CURRENT.json").read_text())
        compound_refs = register("Retained ACB compound source", window["sources"], "compound")
        for rubric in matrix:
            if not dependencies.get(rubric):
                require(rubric.startswith(("VAL-", "RG-", "CA-")), "ACB_FIXTURE_RUBRIC_EVIDENCE_REQUIRED")
                dependencies[rubric] = sorted(compound_refs.values())
        require(set(dependencies) == set(matrix) and all(dependencies.values()), "ACB_FIXTURE_FREEZE_SCOPE")
        freeze = {"contract": "vn30-wr01-freeze-v1", "identity": identity, "evidencePolicy": "RETAINED_ONLY",
                  "sectorNormalization": "BANK issuer research; retained scope and units per source.",
                  "utilization": "Isolated integration fixture; compound input bindings require separate checks.",
                  "sources": sources, "dependencies": dependencies}
        freeze_path = author_dir / "FREEZE.json"
        atomic_json(freeze_path, freeze, immutable=True)
        subject = {"contract": "vn30-standing-wr01-subject-v1", "freeze": source_pin(freeze_path),
                   "analyst": fixture_analyst, "reviewer": fixture_reviewer, "nativeInputs": inputs}
        with TemporaryDirectory(prefix="acb-fixture-test-keys-") as folder:
            scratch = Path(folder)
            operator_path.mkdir(mode=0o700)
            for role in ("owner", "reviewer"):
                subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048",
                                "-out", str(scratch / (role + ".pem"))], check=True, capture_output=True)
                subprocess.run(["openssl", "pkey", "-in", str(scratch / (role + ".pem")), "-pubout",
                                "-out", str(operator_path / (role + "-public.pem"))], check=True, capture_output=True)
            operator = OperatorStore(operator_path)
            now = datetime.now(timezone.utc)
            signed_worker = StandingExecution.worker_identity(worker.resolve_worker(identity["mode"], "BANK"))
            operator.issue({"contract": CONTRACT, "id": "acb-fixture-wr01", "executor": executor,
                "ownerAuthorizationReference": "Thread approval for isolated ACB full integration fixture",
                "scope": {**{key: identity[key] for key in ("ticker", "cutoff", "sector", "universe")},
                          "purpose": "RETROSPECTIVE_RESEARCH", "environment": "ISOLATED_RESEARCH"},
                "allowedOperations": ["RESEARCH_EVALUATE_ISOLATED"], "forbiddenOperations": [],
                "methodologyVersions": [worker.METHOD], "acceptanceCriteriaVersion": CRITERIA,
                "validFrom": (now - timedelta(minutes=1)).isoformat(), "expiresAt": (now + timedelta(days=1)).isoformat(),
                "revoked": False, "maximumRetries": 0,
                "materialChangePolicy": "EXACT_SUBJECT_REVALIDATION_REQUIRED", "research": {
                    "securityId": upstream["securityId"], "through": identity["cutoff"],
                    "worker": digest_json(signed_worker), "methodologyPinsHash": digest_json(worker.methodology_pins()),
                    "sourcePolicies": [digest_json(worker.POLICY)], "analyst": fixture_analyst,
                    "reviewer": fixture_reviewer, "reviewerKeyHash": sha256_file(operator_path / "reviewer-public.pem")}},
                scratch / "owner.pem")
            atomic_json(subject_path, subject, immutable=True)
    command = ["python3", "-B", "-m", "tools.scoring.vn30_lifecycle", "--mode", "resume",
               "--ticker", "ACB", "--cutoff", "2026-11-30", "--target-stage", "effective_scores",
               "--universe-version", universe.pin["version"], "--store", str(STORE),
               "--standing-subject", str(subject_path), "--isolated-operator-store", str(operator_path),
               "--isolated-executor", executor, "--delegation", "auto"]
    import os
    env = dict(os.environ)
    for key in ("VN30_OPERATOR_STORE", "VN30_DELEGATION_EXECUTOR"):
        env.pop(key, None)
    attempt = subprocess.run(command, cwd=ROOT, env=env, timeout=160, capture_output=True, text=True)
    result = json.loads(attempt.stdout)
    atomic_json(STORE / "WR01_DISPATCH_ATTEMPT.json",
                {"command": command, "status": attempt.returncode, "result": result})
    print(json.dumps({"returncode": attempt.returncode, "status": result.get("status"),
                      "reason": result.get("reason"), "execution": result.get("research", {}).get("executionId")}))
    return attempt.returncode


def execute_industry_successor_candidates(dispatch, freeze):
    """Execute the three eligible industry inputs against exact retained source pins."""
    from tempfile import TemporaryFile
    from tools.scoring.vn30_wr01_native import execute

    root = ROOT / "docs/fundamental-data-engine"
    wp14 = root / "acb-final-23-rubric-research/2026-11-30"
    targeted = root / "acb-three-rubric-evidence/2026-11-30"
    source_store = STORE / "wr01-fixture-inputs"
    index = json.loads((wp14 / "ACB_FINAL_EVIDENCE_MANIFEST.json").read_text())
    admitted_refs = {}
    for key, row in index["sources"].items():
        admitted_refs[key] = row
    for key, row in index["external"]["sources"].items():
        admitted_refs[key] = {**row, **source_pin(wp14 / "ACB_INDUSTRY_EXTERNAL_EVIDENCE.json")}
    competitive = json.loads((targeted / "IC-POS_PROPOSAL_AND_REVIEW.json").read_text())["packet"]
    evidence_dates = competitive["evidence"]
    documents = json.loads((targeted / "ACB_THREE_RUBRIC_DOCUMENT_ACQUISITION_REGISTER.json").read_text())
    for source in documents["documents"]:
        ref = source["id"]
        if ref in evidence_dates:
            admitted_refs[ref] = {**source, **evidence_dates[ref], "locator": "Retained exact comparison document"}
    inputs = {}
    candidate = {**freeze, "dependencies": {}, "sources": {}}
    for rubric in ("IC-IND", "IC-POS", "IC-CYCLE"):
        if rubric == "IC-POS":
            assessment = competitive["reassessment"]["assessment"]
        else:
            assessment = json.loads((wp14 / f"ACB_{rubric}_PROPOSAL.json").read_text())["current"]
        eligible = []
        for ref in sorted(_references(assessment)):
            entry = admitted_refs.get(ref)
            if not entry or not entry["periodEnd"] <= entry["publicBy"] <= dispatch["identity"]["cutoff"]:
                continue
            pin = {key: entry[key] for key in ("path", "sha256")}
            pinned(ROOT, pin)
            candidate["sources"][ref] = {"pin": pin, "locator": entry["locator"],
                "periodEnd": entry["periodEnd"], "availableBy": entry["publicBy"]}
            eligible.append(ref)
        candidate["dependencies"][rubric] = eligible
        path = source_store / f"{rubric}-SUCCESSOR-CANDIDATE.json"
        atomic_json(path, {"contract": "vn30-wr01-native-input-v1", "identity": dispatch["identity"],
                          "rubric": rubric, "author": dispatch["analyst"], "assessment": assessment}, immutable=True)
        inputs[rubric] = source_pin(path)
    receipt = STORE / "IC_SUCCESSOR_NATIVE_CANDIDATES.json"
    binding = digest_json({"inputs": inputs, "evidence": candidate})
    if receipt.exists():
        saved = json.loads(receipt.read_text())
        require(saved["binding"] == binding and saved["resultsHash"] == digest_json(saved["results"]),
                "ACB_IC_SUCCESSOR_CANDIDATE_CHANGED")
        return saved["results"]
    with TemporaryFile() as token:
        result = execute(candidate, dispatch["analyst"], inputs, recheck=lambda: None, lease=token.fileno())
    atomic_json(receipt, {"binding": binding, "resultsHash": digest_json(result), "results": result,
                          "formalAuthority": False}, immutable=True)
    return result


def execute_valuation_successor_candidates(dispatch):
    """Run the exact ordinary WP5 retained fallback inputs for the current cutoff."""
    root = ROOT / "docs/fundamental-data-engine/acb-wp5-wp6-wp7/2026-11-30"
    proposal_pin = source_pin(root / "ACB_WP5_VALUATION_ORDINARY_PROPOSAL_CURRENT.json")
    review_pin = source_pin(root / "ACB_WP5_VALUATION_ORDINARY_REVIEW_CURRENT.json")
    freeze_pin = source_pin(root / "ACB_SHARED_FREEZE_CURRENT.json")
    proposal, review, freeze = (document(pin) for pin in (proposal_pin, review_pin, freeze_pin))
    identity = dispatch["identity"]
    require(freeze["economicCutoff"] == identity["cutoff"] == proposal["cutoff"]
            and proposal["ticker"] == identity["ticker"] == freeze["ticker"],
            "ACB_VALUATION_SUCCESSOR_SCOPE")
    refs = []
    for ref, source in freeze["sources"].items():
        if source["periodEnd"] <= source["publicBy"] <= identity["cutoff"]:
            pinned(ROOT, source)
            refs.append(ref)
    baseline = {**{key: identity[key] for key in ("ticker", "sector", "cutoff")}, "exchange": "HOSE",
                "market": proposal["market"], "assumptions": [], "routes": {"A": {}, "B": {}},
                "modelFresh": True, "financialChange": False, "corporateAction": False,
                "confidence": proposal["confidence"]}
    packet = {"initial": proposal, "initialReview": review, "finalReview": review, "freeze": proposal["freeze"]}
    runtime = Path(__file__).with_name("vn30_wr01_native.mjs")
    path = STORE / "VAL_SUCCESSOR_NATIVE_CANDIDATES.json"
    binding = {"inputs": [proposal_pin, review_pin, freeze_pin], "runner": source_pin(runtime),
               "method": source_pin(ROOT / "src/domain/current-scoring/valuation-research-v20.ts")}
    if path.exists():
        saved = json.loads(path.read_text())
        require(saved["binding"] == binding and saved["resultsHash"] == digest_json(saved["results"]),
                "ACB_VAL_SUCCESSOR_CANDIDATE_CHANGED")
        return saved["results"]
    results = {}
    for rubric in ("VAL-PRIMARY", "VAL-RET", "VAL-MOS"):
        inputs = {"modulePath": binding["method"]["path"], "entry": "evaluateAnalystValuation",
                  "assessment": {"baseline": baseline, "packet": packet, "marketRef": "close"},
                  "sector": identity["sector"], "identity": identity, "refs": refs, "rubric": rubric, "locators": {}}
        command = ["node", "--experimental-permission", "--allow-fs-read=*", str(runtime)]
        run = subprocess.run(command, cwd=ROOT, input=json.dumps(inputs), text=True,
                             capture_output=True, timeout=45, check=False)
        if run.returncode:
            results[rubric] = {"status": "BLOCKED", "inputHash": digest_json(inputs),
                               "command": command, "error": run.stderr[-2300:]}
            continue
        value = json.loads(run.stdout)
        results[rubric] = {"status": "NATIVE_NUMERIC" if value["points"] is not None else "NATIVE_UNQUALIFIED",
                           "inputHash": digest_json(inputs), "outputHash": digest_json(value), "output": value}
    atomic_json(path, {"binding": binding, "resultsHash": digest_json(results), "results": results,
                       "formalAuthority": False}, immutable=True)
    return results


def advance_fixture():
    """Reconcile the issued dispatch before attempting the all-native Analyst stage."""
    from tools.scoring.vn30_wr01_native import draft_rows

    attempt = json.loads((STORE / "WR01_DISPATCH_ATTEMPT.json").read_text())
    result = attempt["result"]["research"]
    execution = result["executionId"]
    from re import fullmatch

    require(fullmatch(r"exec-[a-f0-9]{24}", execution), "ACB_FIXTURE_EXECUTION_ID")
    home = STORE / "executions" / "ACB" / execution
    path = home / "DISPATCH.json"
    require(path.resolve() == path, "ACB_FIXTURE_DISPATCH_PATH")
    dispatch = json.loads(path.read_text())
    require(dispatch == result["dispatch"] and digest_json(dispatch) == result["dispatchHash"],
            "ACB_FIXTURE_PERSISTED_DISPATCH_CHANGED")
    native = dispatch.get("nativeResults", {})
    scope = set(dispatch["rubricIds"])
    drafts = draft_rows(native, dispatch["alternateRoutes"])
    missing = sorted(scope - set(native))
    unresolved = {key: receipt["output"].get("gaps", []) for key, receipt in native.items()
                  if receipt["status"] == "NATIVE_UNQUALIFIED"}
    result = {"execution": execution, "dispatchHash": digest_json(dispatch),
              "scopeCount": len(scope), "numericDraftCount": len(drafts),
              "missingNativeReceipts": missing, "unqualifiedNative": unresolved}
    if missing or set(drafts) != scope:
        candidates = {**execute_industry_successor_candidates(dispatch, document(dispatch["freeze"])),
                      **execute_valuation_successor_candidates(dispatch)}
        result["successorCandidates"] = {rubric: {"status": value["status"],
            "points": value.get("output", {}).get("points"), **({"error": value["error"]} if "error" in value else {})}
            for rubric, value in candidates.items()}
        from tools.scoring.vn30_wr01_native import assemble_analyst
        # Check the real worker assembly contract with the observed receipt coverage.
        # This call cannot persist Analyst or Reviewer submissions.
        envelope = {"contract": "vn30-wr01-native-judgments-v1", "identity": dispatch["identity"],
                    "dispatchHash": result["dispatchHash"], "author": dispatch["analyst"],
                    "judgments": {key: {"inputHash": native[key]["inputHash"],
                                        "outputHash": native[key]["outputHash"]} for key in drafts}}
        try:
            assemble_analyst(dispatch, document(dispatch["freeze"]), envelope)
        except ValueError as error:
            result["error"] = str(error)
            result["function"] = "tools/scoring/vn30_wr01_native.py::assemble_analyst"
        else:
            raise ValueError("ACB_FIXTURE_INCOMPLETE_INPUT_UNEXPECTEDLY_ACCEPTED")
        atomic_json(STORE / "WR01_ANALYST_STAGE_BLOCKED_WITH_IC_VAL.json", result, immutable=True)
        print(json.dumps(result, indent=2))
        return 1
    raise ValueError("ACB_FIXTURE_ATTRIBUTABLE_ANALYST_JUDGMENTS_REQUIRED")


def bind_successor_candidates():
    """Bind the remaining archived native results without rewriting the issued dispatch."""
    from datetime import date, timedelta
    from tools.scoring.vn30_research_readiness import DIRECTORY
    from tools.scoring.vn30_research_worker import applicability

    attempt = json.loads((STORE / "WR01_DISPATCH_ATTEMPT.json").read_text())
    executed = attempt["result"]["research"]
    dispatch = executed["dispatch"]
    require(executed["executionId"] == "exec-6a11b257da3546142806208a"
            and digest_json(dispatch) == executed["dispatchHash"], "ACB_SUCCESSOR_PREDECESSOR_SCOPE")
    dispatch_path = STORE / "executions" / "ACB" / executed["executionId"] / "DISPATCH.json"
    require(json.loads(dispatch_path.read_text()) == dispatch, "ACB_FIXTURE_PERSISTED_DISPATCH_CHANGED")
    result_index = json.loads((STORE / "INTEGRATION_REPLAY_CHECKPOINT.json").read_text())
    for pin in result_index["nativeReceipts"]:
        stored = document(pin)
        require(digest_json(stored["result"]) == stored["resultHash"], "ACB_SUCCESSOR_REPLAY_RESULT_HASH")
    assembled = {}
    for key, item in dispatch["nativeResults"].items():
        if item["status"] == "NATIVE_NUMERIC":
            require(digest_json(item["output"]) == item["outputHash"], "ACB_SUCCESSOR_NATIVE_OUTPUT_HASH")
            assembled[key] = {"state": "EXACT_NUMERIC_RECEIPT", "receipt": source_pin(dispatch_path),
                              "inputHash": item["inputHash"], "outputHash": item["outputHash"],
                              "points": item["output"]["points"], "band": item["output"]["band"]}
    for family in ("IC", "VAL"):
        path = STORE / (family + "_SUCCESSOR_NATIVE_CANDIDATES.json")
        rows = json.loads(path.read_text())
        require(digest_json(rows["results"]) == rows["resultsHash"], "ACB_SUCCESSOR_REPLAY_RESULT_HASH")
        for key, item in rows["results"].items():
            require(item["status"] == "NATIVE_NUMERIC" and digest_json(item["output"]) == item["outputHash"],
                    "ACB_SUCCESSOR_NATIVE_OUTPUT_HASH")
            assembled[key] = {"state": "EXACT_NUMERIC_RECEIPT", "receipt": source_pin(path),
                              "inputHash": item["inputHash"], "outputHash": item["outputHash"],
                              "points": item["output"]["points"], "band": item["output"]["band"]}

    docs = ROOT / "docs/fundamental-data-engine"
    pub = docs / "acb-public-information-resolution/2026-11-30"
    approved = document(source_pin(pub / "ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json"))
    score_pin = approved["approvedResult"]
    ledger = {row["id"]: row for row in document(score_pin)["ledger"]}
    compound = docs / "acb-wp5-wp6-wp7/2026-11-30"
    result_keys = {"RG": "ACB_WP6_RISK_GOVERNANCE_RESULT.json", "CA": "ACB_WP7_CAPITAL_ALLOCATION_RESULT.json"}
    verified_pins = {pin["path"]: pin for pin in approved["acceptedPredecessorCampaigns"]}
    for family, filename in result_keys.items():
        result_path = str((compound / filename).relative_to(ROOT))
        pin = verified_pins[result_path]
        for row in document(pin)["rows"]:
            rubric = row["id"]
            if rubric in {"RG-RISK", "CA-REINV", "CA-DIST"}:
                continue
            current = row["current"]
            route = current["routeQualification"]["route"]
            model = current["routes"].get(route, {}).get("model") if route else None
            native = current["rej"] if current.get("rej") else model
            require(native and current["points"] is not None
                    and native["points"] == current["points"] == ledger[rubric]["directCurrentPoints"],
                    "ACB_SUCCESSOR_DIRECT_RESULT_DIVERGED")
            assembled[rubric] = {"state": "EXACT_RETAINED_NUMERIC_CANDIDATE",
                                  "receipt": pin, "outputHash": digest_json(current),
                                  "points": current["points"], "band": native["band"],
                                  "route": "REJ" if current.get("rej") else route}

    public = ledger["RG-RISK"]["score"]
    registry = json.loads((DIRECTORY / "VN30_RESEARCH_METHODOLOGY_REGISTRY.json").read_text())
    selected_method = public["method"]
    active_methods = {record["id"] for record in registry["methods"]
                      if record["status"] in {"APPROVED_RESEARCH", "APPROVED_CANONICAL"}}
    assembled["RG-RISK"] = {"state": "EXACT_RETAINED_FALLBACK_CANDIDATE",
                           "receipt": score_pin, "points": public["points"],
                           "outputHash": digest_json(public), "method": selected_method,
                           "registeredForCurrentWR01": selected_method in active_methods,
                           "blocker": "WR01_ACTIVE_METHOD_REGISTRY_PUBLIC_INFORMATION_BINDING_REQUIRED"}

    gq_replay = json.loads((STORE / "WP3_NATIVE_REPLAY.json").read_text())
    require(digest_json(gq_replay["result"]) == gq_replay["resultHash"], "ACB_SUCCESSOR_REPLAY_RESULT_HASH")
    gq_historical = document(gq_replay["result"]["output"])["cases"]["GQ-INC"]["historicalDirect"]
    moat = document(source_pin(docs / "acb-bq-moat/2026-11-30/ACB_BQ_MOAT_APPROVED_RESEARCH_BASELINE_v1.0.json"))
    moat_historical = moat["latestValidAssessment"]
    for rubric, historical in {"BQ-MOAT": moat_historical, "GQ-INC": gq_historical}.items():
        retained = ledger[rubric]["score"]
        require(historical["points"] == retained["points"] and retained["validity"] == "PROVISIONAL",
                "ACB_SUCCESSOR_HISTORICAL_RESULT_DIVERGED")
        assembled[rubric] = {"state": "HISTORICAL_NATIVE_RESULT_VERIFIED", "receipt": score_pin,
                             "points": historical["points"], "band": historical["band"],
                             "blocker": "WR01_DATED_REVIEW_AND_EXPIRY_NOT_BOUND"}

    # The existing capital selector's last usable day is inclusive. WR01 tests the
    # first unusable day, so preserve the same interval when transporting the receipt.
    for rubric in ("CA-REINV", "CA-DIST"):
        retained = ledger[rubric]["score"]
        inherited = retained["inheritance"]
        until = inherited["validUntil"]
        cutoff = dispatch["identity"]["cutoff"]
        require(inherited and until >= cutoff and retained["validity"] == "PROVISIONAL",
                "ACB_SUCCESSOR_CAPITAL_CARRY_INELIGIBLE")
        expiry = (date.fromisoformat(until) + timedelta(days=1)).isoformat()
        basis = {"statement": inherited["rationale"], "refs": [rubric]}
        trigger = "End of the exact retained applicability interval"
        probe = {"reviewedAt": cutoff, "applicable": True, "materialInvalidation": False,
                 "basis": basis, "expiresOn": expiry, "nextReviewTrigger": trigger}
        # Use a placeholder reference only to test the deadline predicate. Never publish it as a review.
        applicability(probe, cutoff, {rubric}, True)
        try:
            applicability({**probe, "reviewedAt": expiry}, expiry, {rubric}, True)
        except ValueError as error:
            require(str(error) == "PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED", "ACB_CAPITAL_CARRY_EXPIRY_PROBE")
        else:
            raise ValueError("ACB_CAPITAL_EXPIRED_CARRY_ACCEPTED")
        assembled[rubric] = {"state": "RETAINED_CAPITAL_CARRY_INTERVAL_VERIFIED",
                             "receipt": score_pin, "points": retained["points"],
                             "retainedValidThrough": until, "wr01ExclusiveExpiry": expiry,
                             "blocker": "NATIVE_HISTORICAL_ROW_AND_SIGNED_WR01_REVIEW_NOT_BOUND"}

    require(set(assembled) == set(dispatch["rubricIds"]), "ACB_SUCCESSOR_CANDIDATE_INVENTORY")
    out = {"contract": "vn30-acb-wr01-successor-candidates-v1", "predecessor": executed["executionId"],
           "predecessorDispatchHash": executed["dispatchHash"], "candidateCount": len(assembled),
           "candidates": assembled, "state": "CANDIDATES_VERIFIED_SUCCESSOR_DISPATCH_INELIGIBLE"}
    path = STORE / "WR01_SUCCESSOR_NATIVE_BINDINGS.json"
    require(not path.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
    with Rollout(STORE, Universe(dispatch["identity"]["universe"]["version"])).lock():
        atomic_json(path, out, immutable=True)
    print(json.dumps({"candidateCount": len(assembled), "state": out["state"], "receipt": str(path),
                      "pending": {k: v["blocker"] for k, v in assembled.items() if "blocker" in v}},
                     indent=2))
    return 1


def check_successor_routing():
    """Check the outstanding routes against the actual WR01 validators."""
    from tools.scoring.vn30_research_readiness import DIRECTORY
    from tools.scoring.vn30_research_worker import CHECKS, METHOD, applicability, validate_judgment

    binding_path = STORE / "WR01_SUCCESSOR_NATIVE_BINDINGS.json"
    binding = json.loads(binding_path.read_text())
    predecessor = binding["predecessor"]
    dispatch_path = STORE / "executions" / "ACB" / predecessor / "DISPATCH.json"
    dispatch = json.loads(dispatch_path.read_text())
    require(digest_json(dispatch) == binding["predecessorDispatchHash"], "ACB_FIXTURE_PERSISTED_DISPATCH_CHANGED")
    freeze = document(dispatch["freeze"])
    docs = ROOT / "docs/fundamental-data-engine"
    methods = docs / "vn30-research-consolidation/fa01-fa05-v1.0"
    baseline = document(source_pin(docs / "acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json"))
    pin = baseline["methodologyRegistry"]
    historical_registry = document(pin)
    row = binding["candidates"]["RG-RISK"]
    method, = [entry for entry in historical_registry["methods"] if entry["id"] == row["method"]]
    require(method["status"] == "APPROVED_RESEARCH" and method["scope"] == "ISOLATED_RESEARCH_ONLY"
            and "RG-RISK" in method["rubrics"], "ACB_PA_HISTORICAL_METHOD_SCOPE")
    for method_pin in method["approvalAndSources"] + method["executables"] + [method["ownerAcceptance"]]:
        pinned(ROOT, method_pin)
    matrix = {r["rubric"]: r for r in json.loads(
        (methods / "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json").read_text())["rubrics"]}
    active = json.loads((DIRECTORY / "VN30_RESEARCH_METHODOLOGY_REGISTRY.json").read_text())
    require(not any(item["id"] == method["id"] for item in active["methods"]) and
            method["id"] not in matrix["RG-RISK"]["sources"], "ACB_PA_WR01_SCOPE_CHANGED")
    refs = set(freeze["dependencies"]["RG-RISK"])
    excerpt = {"refs": [sorted(refs)[0]], "statement": "Fixture validation of the existing WR01 route gate."}
    band = next(b["label"] for b in matrix["RG-RISK"]["canonicalBands"]
                if b["min"] <= row["points"] <= b["max"])
    # Probe route admission only. The placeholder canonical label is not mapped
    # onto the retained fallback assessment or submitted as a judgment.
    probe = {"route": method["id"], "points": row["points"], "judgment": {
        "rubric": "RG-RISK", "methodology": METHOD, "band": band, "judgment": excerpt["statement"],
        "limitations": "Structural route-validation probe only.", "confidence": [1] * 5,
        **{key: [excerpt] for key in ("facts", "calculations", "estimates", "support", "counterevidence")}}}
    review = {"proposalHash": digest_json(probe), "checks": {name: excerpt for name in CHECKS},
              "disposition": "ACCEPTED_WITH_LIMITATIONS", "blockers": []}
    failures = {}
    try:
        validate_judgment("RG-RISK", probe, review, refs, matrix["RG-RISK"], dispatch["alternateRoutes"].get("RG-RISK", {}), [])
    except ValueError as error:
        require(str(error) == "UNBOUND_ALTERNATE_RUBRIC_ROUTE", "ACB_PA_UNEXPECTED_ROUTE_ERROR")
        failures["RG-RISK"] = {"function": "vn30_research_worker.validate_judgment", "error": str(error),
                               "retainedRegistry": pin, "prospectiveEffectiveDate": method["effectiveDate"],
                               "cutoff": dispatch["identity"]["cutoff"]}
    else:
        raise ValueError("ACB_PA_UNBOUND_ROUTE_UNEXPECTEDLY_ACCEPTED")
    for rubric in ("BQ-MOAT", "GQ-INC"):
        # These two exact retained carry decisions have triggers but no WR01 expiry.
        # Deliberately do not infer a replacement expiry or affirmative current band.
        rrefs = set(freeze["dependencies"][rubric])
        carry_review = {"reviewedAt": dispatch["identity"]["cutoff"], "applicable": True,
                  "materialInvalidation": False, "basis": {"refs": [sorted(rrefs)[0]],
                  "statement": "Fixture validation of the existing WR01 expiry gate."}}
        try:
            applicability(carry_review, dispatch["identity"]["cutoff"], rrefs, True)
        except ValueError as error:
            require(str(error) == "PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED", "ACB_CARRY_UNEXPECTED_APPLICABILITY_ERROR")
            failures[rubric] = {"function": "vn30_research_worker.applicability",
                                "error": str(error),
                                "retainedResult": binding["candidates"][rubric]["receipt"]}
        else:
            raise ValueError("ACB_CARRY_UNDATED_REVIEW_UNEXPECTEDLY_ACCEPTED")
    from tools.scoring.vn30_wr01_compatibility import historical_replay_binding, replay_alternate
    historical = historical_replay_binding(identity=dispatch["identity"], rubric="RG-RISK",
        approval_pin=source_pin(ROOT / "docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json"), replay_pin=source_pin(
            STORE / "PUBLIC_INFORMATION_NATIVE_REPLAY.json"))
    alternate = replay_alternate(historical, matrix["RG-RISK"])
    retained_probe = {**probe, "route": historical["route"],
                      "judgment": {**probe["judgment"], "band": alternate["bands"][0]["label"]}}
    retained_review = {**review, "proposalHash": digest_json(retained_probe)}
    validate_judgment("RG-RISK", retained_probe, retained_review, refs, matrix["RG-RISK"],
                      {historical["route"]: alternate}, [])
    result = {"predecessor": predecessor, "successorIssued": False,
              "originalDispatchFailures": failures, "exactRetainedAlternateValidation": "PASS"}
    output = STORE / "WR01_SUCCESSOR_ROUTING_CHECK_V3.json"
    require(not output.is_symlink(), "ACB_FIXTURE_OUTPUT_ALIAS")
    atomic_json(output, result, immutable=True)
    print(json.dumps(result, indent=2))
    return 1


def complete_legacy_compatibility():
    """Retain exact replay transport and sign bounded isolated applicability probes."""
    from tempfile import TemporaryDirectory
    from tools.scoring import vn30_research_readiness as research
    from tools.scoring.delegated_approval import verify_signature
    from tools.scoring.vn30_delegation_operator import envelope
    from tools.scoring.vn30_wr01_compatibility import (
        applicability_expiry, check_method_date, historical_replay_binding,
        replay_alternate, verify_fixture_applicability, legacy_capital_route,
    )

    prior = document(source_pin(STORE / "WR01_SUCCESSOR_NATIVE_BINDINGS.json"))
    freeze = document(source_pin(STORE / "FROZEN_SOURCE_PACKAGE.json"))
    identity = freeze["identity"]
    rubric = "RG-RISK"
    accepted = ROOT / ("docs/fundamental-data-engine/acb-public-information-resolution/2026-11-30/"
                       "ACB_FINAL_RESEARCH_APPROVED_BASELINE_v1.0.json")
    binding = historical_replay_binding(identity=identity, rubric=rubric, approval_pin=source_pin(accepted),
                                        replay_pin=source_pin(STORE / "PUBLIC_INFORMATION_NATIVE_REPLAY.json"))
    matrix = {row["rubric"]: row for row in json.loads((research.DIRECTORY /
              "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json").read_text())["rubrics"]}
    replay = replay_alternate(binding, matrix[rubric])
    require(document(source_pin(STORE / "WR01_RG_RISK_EXACT_ALTERNATE.json")) == replay,
            "ACB_EXACT_REPLAY_BINDING_CHANGED")
    try:
        check_method_date({"effectiveDate": binding["prospectiveEffectiveDate"]}, identity["cutoff"])
    except ValueError as error:
        prospective = str(error)
    else:
        raise ValueError("ACB_PROSPECTIVE_FALLBACK_CUTOFF_NOT_BLOCKED")
    target = STORE / "WR01_LEGACY_COMPATIBILITY.json"
    if target.is_file():
        saved = json.loads(target.read_text())
    else:
        with TemporaryDirectory(prefix="acb-compat-fixture-key-") as scratch:
            private = Path(scratch) / "reviewer.pem"
            public = STORE / "wr01-compatibility-reviewer-public.pem"
            subprocess.run(["openssl", "genpkey", "-algorithm", "RSA", "-pkeyopt", "rsa_keygen_bits:2048",
                            "-out", str(private)], check=True, capture_output=True)
            temporary_public = Path(scratch) / "reviewer-public.pem"
            subprocess.run(["openssl", "pkey", "-in", str(private), "-pubout", "-out", str(temporary_public)],
                           check=True, capture_output=True)
            with public.open("xb") as handle:
                handle.write(temporary_public.read_bytes())
            saved = {"state": "EXACT_REPLAY_AND_SIGNED_FIXTURE_CARRIES_VERIFIED",
                     "predecessorDispatchHash": prior["predecessorDispatchHash"], "replayAlternate": replay,
                     "prospectiveCheck": prospective, "reviewerKey": source_pin(public), "capital": {}}
            for key in ("CA-REINV", "CA-DIST"):
                pin = prior["candidates"][key]["receipt"]
                row = next(item["score"] for item in document(pin)["ledger"] if item["id"] == key)
                carry = row["inheritance"]
                proof_ref = pin["path"] + "#ledger/" + key + "/score/inheritance"
                proposal = {"result": pin, "rubric": key, "rowHash": digest_json(row), "cutoff": identity["cutoff"],
                            "route": "REJ" if key == "CA-REINV" else "LEGACY_METHOD_A",
                            "method": "reasoned-economic-judgment-v1.0" if key == "CA-REINV" else "WP7_1.0"}
                review = {"reviewedAt": identity["cutoff"], "applicable": True, "materialInvalidation": False,
                          "legacyValidThrough": carry["validUntil"],
                          "nextReviewTrigger": "End of the retained applicability interval",
                          "basis": {"statement": carry["rationale"], "refs": [proof_ref]}}
                signed = envelope({"contract": "vn30-wr01-fixture-applicability-v1", "environment": "ISOLATED_FIXTURE",
                                   "analyst": "ACB Fixture Analyst", "reviewer": "ACB Fixture Compatibility Reviewer",
                                   "binding": proposal, "applicability": review}, private)
                verify_fixture_applicability(signed, public, proposal)
                saved["capital"][key] = {"binding": proposal, "signedFixtureReview": signed,
                                         "exclusiveExpiry": applicability_expiry(review)}
            atomic_json(target, saved, immutable=True)
    public = ROOT / saved["reviewerKey"]["path"]
    pinned(ROOT, saved["reviewerKey"])
    require(saved["replayAlternate"] == replay and saved["predecessorDispatchHash"] == prior["predecessorDispatchHash"],
            "ACB_EXACT_REPLAY_BINDING_CHANGED")
    registry = json.loads((research.DIRECTORY / "VN30_RESEARCH_METHODOLOGY_REGISTRY.json").read_text())
    routes = {}
    for key, entry in saved["capital"].items():
        b = entry["binding"]
        retained = next(row for row in document(b["result"])["ledger"] if row["id"] == key)
        band = (retained["score"]["band"] if b["route"] == "REJ" else
                retained["assessment"]["historical"]["existing"]["routes"]["A"]["model"]["band"])
        method, = [row for row in registry["methods"] if row["id"] == b["method"]]
        routes[key] = legacy_capital_route(entry["signedFixtureReview"], public, b, matrix[key], method, band)
    route_path = STORE / "WR01_CAPITAL_EXACT_HISTORICAL_ALTERNATES.json"
    atomic_json(route_path, {"fixtureCompatibility": source_pin(target), "routes": routes}, immutable=True)
    print(json.dumps({"state": saved["state"], "receipt": str(target), "boundCapitalRoutes": list(routes),
                      "capitalExpiry": {key: entry["exclusiveExpiry"] for key, entry in saved["capital"].items()},
                      "newDispatchIssued": False}, indent=2))
    return 0


def prepare_evidence_expiry_reviews():
    """Bind policy-derived expiry proposals to the two retained successor rows."""
    from tools.scoring.vn30_wr01_compatibility import annual_disclosure_boundary, policy_evidence_expiry

    prior = document(source_pin(STORE / "WR01_SUCCESSOR_NATIVE_BINDINGS.json"))
    checkpoint = document(source_pin(STORE / "WR01_EVIDENCE_EXPIRY_CHECKPOINT.json"))
    dispatch_path = STORE / "executions/ACB" / prior["predecessor"] / "DISPATCH.json"
    dispatch = document(source_pin(dispatch_path))
    require(sha256_file(dispatch_path) == checkpoint["dispatchSha256"]
            and digest_json(dispatch) == prior["predecessorDispatchHash"], "ACB_EXPIRY_PREDECESSOR_CHANGED")
    authority = "https://congbaocdn.chinhphu.vn/180507251028987904/2026/5/29/469540-1779783184_v1_1780016936_signed.pdf"
    thresholds = {
        "BQ-MOAT": ("ANNUAL_REPORT", "110 calendar days from FY2026 year-end",
                    "Bring forward for the 20-day deadline after actual audited statement disclosure, "
                    "equivalent channel evidence, or material change in adoption or deposit uptake."),
        "GQ-INC": ("AUDITED_ANNUAL_STATEMENTS", "90 calendar days from FY2026 year-end",
                   "Bring forward for the 10-day deadline after audit signature, equivalent earnings and "
                   "equity evidence, or material earnings, provisioning or capital attribution change."),
    }
    proposals = {}
    for rubric, (report, calculation, trigger) in thresholds.items():
        retained = checkpoint["rubrics"][rubric]
        candidate = prior["candidates"][rubric]
        require(retained["retainedResult"] == candidate["receipt"], "ACB_EXPIRY_RETAINED_RESULT_CHANGED")
        row, = [entry["score"] for entry in document(candidate["receipt"])["ledger"] if entry["id"] == rubric]
        require(row["points"] == candidate["points"] and row["validity"] == "PROVISIONAL",
                "ACB_EXPIRY_RETAINED_ROW_CHANGED")
        document(retained["register"])
        boundary = annual_disclosure_boundary("2026-12-31", report)
        basis = {"date": boundary, "authority": authority, "calculation": calculation,
                 "confidence": "Verified Article 10 outer boundary",
                 "limitations": "Subject to earlier statutory, issuer, or material evidence triggers. "
                                "Actual FY2026 publication dates are unverified."}
        evidence = [entry | {"nextPublicationBases": {"STATUTORY_DEADLINE": basis}}
                    for entry in retained["evidence"]]
        expiry = policy_evidence_expiry(evidence)
        proposals[rubric] = {"rubric": rubric, "result": candidate["receipt"], "rowHash": digest_json(row),
                             "band": candidate["band"], "points": candidate["points"], "report": report,
                             "identity": dispatch["identity"], "evidenceRegister": retained["register"],
                             "evidence": evidence, "calculation": expiry, "usableThrough": boundary,
                             "expiresOn": expiry["proposedExpiresOn"], "nextReviewTrigger": trigger}
    target = STORE / "WR01_EVIDENCE_EXPIRY_PROPOSALS.json"
    atomic_json(target, {"predecessorDispatchHash": prior["predecessorDispatchHash"],
                        "reviewerKey": source_pin(STORE / "standing-operator/reviewer-public.pem"),
                        "proposals": proposals}, immutable=True)
    print(json.dumps({rubric: proposal["expiresOn"] for rubric, proposal in proposals.items()}))
    return 0


def sign_successor_applicability():
    """Enroll a fresh fixture trust root and review the exact retained proposals."""
    from datetime import datetime, timedelta, timezone
    from tools.scoring.vn30_delegation_operator import OperatorStore, envelope, fixture_key
    from tools.scoring.vn30_wr01_compatibility import verify_evidence_applicability

    proposal_path = STORE / "WR01_EVIDENCE_EXPIRY_PROPOSALS.json"
    proposal_pin = source_pin(proposal_path)
    prepared = document(proposal_pin)
    original = OperatorStore(STORE / "standing-operator").load("acb-fixture-wr01")
    require(original["payload"]["research"]["reviewerKeyHash"] == prepared["reviewerKey"]["sha256"],
            "ACB_FIXTURE_PREDECESSOR_REVIEWER_CHANGED")
    operator_dir = STORE / "successor-operator-r1"
    credentials = ROOT / "outputs/vn30-rollout/.fixture-credentials" / STORE.name / operator_dir.name
    identifier = "acb-fixture-wr01-successor-r1"
    target = STORE / "WR01_SIGNED_EVIDENCE_APPLICABILITY.json"
    previous = original["payload"]
    operator_dir.mkdir(mode=0o700, exist_ok=True)
    public = operator_dir / "reviewer-public.pem"
    if not target.exists():
        owner = fixture_key(credentials, "owner", operator_dir / "owner-public.pem", enroll=True)
        private = fixture_key(credentials, "reviewer", public, enroll=True)
    operator = OperatorStore(operator_dir)
    if not operator.path(identifier, "delegation").exists():
        require(not target.exists(), "ACB_FIXTURE_SUCCESSOR_GRANT_MISSING")
        now = datetime.now(timezone.utc)
        operator.issue(previous | {
            "id": identifier,
            "ownerAuthorizationReference": "Owner Approval — Isolated Fixture Reviewer Key Rotation",
            "validFrom": (now - timedelta(minutes=1)).isoformat(),
            "expiresAt": (now + timedelta(days=7)).isoformat(),
            "research": previous["research"] | {"reviewerKeyHash": sha256_file(public)},
        }, owner)
    grant = operator.inspect(identifier)
    analyst, reviewer = (previous["research"][role] for role in ("analyst", "reviewer"))
    exact_scope = {
        "contract": "vn30-isolated-fixture-expiry-review-authority-v1",
        "environment": "ISOLATED_FIXTURE",
        "predecessorGrantHash": original["sha256"],
        "predecessorDispatchHash": prepared["predecessorDispatchHash"],
        "successorGrantHash": grant["sha256"],
        "proposals": proposal_pin,
        "reviewerKey": source_pin(public),
    }
    receipt_path = operator.path(identifier, "applicability-authority")
    if not receipt_path.exists():
        require(not target.exists(), "ACB_FIXTURE_EXACT_AUTHORITY_MISSING")
        atomic_json(receipt_path, envelope(exact_scope, owner), immutable=True)
    require(operator.verify(document(source_pin(receipt_path))) == exact_scope
            and grant["payload"]["research"]["reviewerKeyHash"] == sha256_file(public),
            "ACB_FIXTURE_SUCCESSOR_SCOPE_CHANGED")
    if target.exists():
        receipt = document(source_pin(target))
        require(receipt["authority"] == source_pin(receipt_path), "ACB_FIXTURE_REVIEW_AUTHORITY_CHANGED")
        signed = receipt["decisions"]
    else:
        require(grant["status"] == "ACTIVE", "ACB_FIXTURE_SUCCESSOR_AUTHORITY_INACTIVE")
        signed = {}
        for rubric, proposal in prepared["proposals"].items():
            row, = [item["score"] for item in document(proposal["result"])["ledger"] if item["id"] == rubric]
            require(digest_json(row) == proposal["rowHash"] and row["validity"] == "PROVISIONAL"
                    and row["points"] == proposal["points"]
                    and proposal["expiresOn"] == proposal["calculation"]["proposedExpiresOn"],
                    "ACB_FIXTURE_APPLICABILITY_ADJUDICATION_SCOPE")
            review = {"reviewedAt": proposal["identity"]["cutoff"], "applicable": True,
                      "materialInvalidation": False, "expiresOn": proposal["expiresOn"],
                      "nextReviewTrigger": proposal["nextReviewTrigger"],
                      "basis": {"statement": "Fixture review of the retained provisional result and Article 10 boundary.",
                                "refs": [source["ref"] for source in proposal["evidence"]]}}
            signed[rubric] = envelope({"contract": "vn30-wr01-evidence-applicability-v1",
                                       "environment": "ISOLATED_FIXTURE", "analyst": analyst, "reviewer": reviewer,
                                       "proposalHash": digest_json(proposal), "applicability": review}, private)
    verified = {rubric: verify_evidence_applicability(signed[rubric], public, proposal,
                                                    analyst=analyst, reviewer=reviewer)
                for rubric, proposal in prepared["proposals"].items()}
    atomic_json(target, {"authority": source_pin(receipt_path), "decisions": signed}, immutable=True)
    print(json.dumps({rubric: review["expiresOn"] for rubric, review in verified.items()}))
    return 0


def check_successor_transport():
    """Exercise the production WR01 subject gate without issuing a partial fixture dispatch."""
    from types import SimpleNamespace
    from tools.scoring.vn30_delegation_operator import OperatorStore, envelope, fixture_key
    from tools.scoring.vn30_research_worker import MODES, resolve_worker
    from tools.scoring.vn30_standing_research import StandingExecution

    original = document(source_pin(STORE / "standing-operator/wr01-ACB-2026-11-30.subject.json"))
    native = source_pin(STORE / "WR01_SUCCESSOR_NATIVE_BINDINGS.json")
    signed = source_pin(STORE / "WR01_SIGNED_EVIDENCE_APPLICABILITY.json")
    require(len(document(native)["candidates"]) == 23, "ACB_SUCCESSOR_CANDIDATE_INVENTORY")
    operator = OperatorStore(STORE / "successor-operator-r1")
    adapter = StandingExecution(operator, "acb-isolated-fixture", original | {
        "retainedNativeCandidates": native, "signedEvidenceApplicability": signed,
    })
    identity = document(original["freeze"])["identity"]
    verified = adapter.verify_retained_bindings(STORE, identity)
    universe = Universe(identity["universe"]["version"])
    member = universe.eligible(identity["ticker"], identity["cutoff"])
    worker = adapter.worker_identity(resolve_worker(MODES[0], identity["sector"]))
    credentials = ROOT / "outputs/vn30-rollout/.fixture-credentials" / STORE.name / operator.directory.name
    owner = fixture_key(credentials, "owner", operator.key)
    successor = operator.reconcile_fixture_worker("acb-fixture-wr01-successor-r1", digest_json(worker), owner)
    authority = verified["authority"] | {"successorGrantHash": successor["sha256"]}
    receipt_path = operator.path(successor["id"], "applicability-authority")
    if not receipt_path.exists():
        atomic_json(receipt_path, envelope(authority, owner), immutable=True)
    require(operator.verify(document(source_pin(receipt_path))) == authority,
            "ACB_FIXTURE_WORKER_RECONCILIATION_CHANGED")
    target = STORE / (successor["id"] + "-signed-applicability.json")
    atomic_json(target, document(signed) | {"authority": source_pin(receipt_path)}, immutable=True)
    adapter.subject["signedEvidenceApplicability"] = source_pin(target)
    adapter.authorize(SimpleNamespace(mode=MODES[0], store=STORE),
                      {"request": {"ticker": identity["ticker"], "referenceDate": identity["cutoff"],
                                   "sector": identity["sector"], "securityId": member["securityId"]}},
                      worker, universe)
    adapter.recheck()
    from tools.scoring.vn30_wr01_compatibility import (
        historical_replay_binding, replay_alternate, retained_numeric_receipt,
    )
    from tools.scoring.vn30_wr01_native import exact_alternates, selected_route
    from tools.scoring.vn30_research_readiness import DIRECTORY

    matrix = {row["rubric"]: row for row in json.loads(
        (DIRECTORY / "VN30_23_RUBRIC_ASSESSMENT_MATRIX.json").read_bytes())["rubrics"]}
    registry = json.loads((DIRECTORY / "VN30_RESEARCH_METHODOLOGY_REGISTRY.json").read_bytes())
    replay_routes = {}
    receipts, issues = {}, {}
    for rubric, candidate in verified["index"]["candidates"].items():
        try:
            if candidate["state"] == "EXACT_RETAINED_FALLBACK_CANDIDATE":
                saved = document(source_pin(STORE / "WR01_RG_RISK_EXACT_REPLAY_BINDING.json"))
                proof = historical_replay_binding(identity=identity, rubric=rubric,
                                                  approval_pin=saved["approval"], replay_pin=saved["replay"])
                require(proof["result"] == candidate["receipt"] and proof["resultHash"] == candidate["outputHash"],
                        "WR01_RETAINED_FALLBACK_CANDIDATE_CHANGED")
                alternate = replay_alternate(proof, matrix[rubric])
                replay_routes[rubric] = {proof["route"]: alternate}
                output = {"rubricId": rubric, "route": proof["route"], "points": proof["points"],
                          "band": alternate["bands"][0]["label"], "exactHistoricalReplay": proof}
                receipts[rubric] = {"status": "NATIVE_NUMERIC", "source": proof["result"],
                                    "inputHash": digest_json(proof), "outputHash": digest_json(output),
                                    "output": output}
            else:
                receipts[rubric] = retained_numeric_receipt(rubric, candidate)
        except ValueError as error:
            issues[rubric] = str(error)
    alternates = exact_alternates(receipts, matrix, registry) | replay_routes
    for rubric, receipt in receipts.items():
        result = receipt["output"]
        route = selected_route(rubric, result, alternates)
        if route == "REJ" and matrix[rubric]["rejApplicability"] == "APPROVED_RUBRIC_ROUTE":
            continue
        bands = matrix[rubric]["canonicalBands"] if route == "CANONICAL" else alternates.get(rubric, {}).get(route, {}).get("bands", [])
        if not any(b["label"] == result["band"] and b["min"] <= result["points"] <= b["max"] for b in bands):
            issues[rubric] = "WR01_NATIVE_EXACT_BAND_OR_ROUTE_BINDING_REQUIRED"
    report = {"authority": adapter.selected, "candidateCount": 23, "recoveredReceipts": receipts,
              "preflightIssues": issues, "dispatchIssued": False}
    atomic_json(STORE / (successor["id"] + "-retained-receipt-preflight.json"), report, immutable=True)
    print(json.dumps({key: value for key, value in report.items() if key != "recoveredReceipts"}
                     | {"recoveredReceiptCount": len(receipts)}))
    require(not issues, "WR01_RETAINED_RECEIPTS_PREFLIGHT_FAILED")
    return 0


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--dispatch"]:
        raise SystemExit(dispatch_fixture())
    if sys.argv[1:] == ["--advance"]:
        raise SystemExit(advance_fixture())
    if sys.argv[1:] == ["--bind-successor"]:
        raise SystemExit(bind_successor_candidates())
    if sys.argv[1:] == ["--check-successor-routing"]:
        raise SystemExit(check_successor_routing())
    if sys.argv[1:] == ["--complete-legacy-compatibility"]:
        raise SystemExit(complete_legacy_compatibility())
    if sys.argv[1:] == ["--prepare-evidence-expiry-reviews"]:
        raise SystemExit(prepare_evidence_expiry_reviews())
    if sys.argv[1:] == ["--sign-successor-applicability"]:
        raise SystemExit(sign_successor_applicability())
    if sys.argv[1:] == ["--check-successor-transport"]:
        raise SystemExit(check_successor_transport())
    require(not sys.argv[1:], "ACB_FIXTURE_UNKNOWN_ARGUMENT")
    print(json.dumps(freeze_and_replay(prepare()), indent=2))
