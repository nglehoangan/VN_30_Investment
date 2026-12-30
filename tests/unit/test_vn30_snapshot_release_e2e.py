"""Exercise the real snapshot publication transaction and Next.js API on a SQLite backup."""
from contextlib import closing
from copy import deepcopy
import json
import os
from pathlib import Path
import shutil
import socket
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from unittest import TestCase, skipUnless
from urllib.error import HTTPError, URLError
from urllib.request import urlopen
from uuid import uuid4

from tools.maintenance.common import digest_json, sha256_file
from tools.scoring import vn30_personal_owner_user as owner
from tools.scoring import vn30_snapshot_release as release
from tools.scoring import vn30_user_snapshot_successor as successor

ROOT = release.ROOT
CASE = ROOT / ("outputs/vn30-rollout/acceptance/mbb-2026-11-30/"
               "WP5_HISTORICAL_NORMALIZED_CANDIDATE")


def pin(path, root):
    return {"path": str(path.relative_to(root)), "sha256": sha256_file(path)}


def inventory(db):
    return db.execute("SELECT id, body_hash FROM analytical_artifact ORDER BY id").fetchall()


@skipUnless(sys.platform == "darwin" and os.getenv("VN30_RUN_SNAPSHOT_HTTP_TEST") == "1",
            "Opt in to launch the real Next.js API on macOS")
class SnapshotReleaseE2E(TestCase):
    def test_user_approval_through_http(self):
        with TemporaryDirectory(dir="/private/tmp") as tmp:
            home = Path(tmp)
            project = home / "project"
            project.mkdir()
            for directory in ("app", "src", "tools", "skills", "prisma"):
                shutil.copytree(ROOT / directory, project / directory)
            for filename in ("package.json", "next.config.ts", "tsconfig.json", "proxy.ts", "pnpm-lock.yaml"):
                shutil.copy2(ROOT / filename, project / filename)
            # Cloud-backed macOS checkouts may hydrate thousands of files during startup.
            deps = Path(os.getenv("VN30_SNAPSHOT_HTTP_DEPS_ROOT", ROOT)).resolve()
            for manifest in ("package.json", "pnpm-lock.yaml"):
                self.assertEqual(sha256_file(deps / manifest), sha256_file(project / manifest))
            (project / "node_modules").symlink_to(deps / "node_modules", target_is_directory=True)
            (project / "data").mkdir()
            (project / "data/vn30.sqlite").symlink_to(release.PRODUCTION)
            inputs = project / "fixture-inputs"
            inputs.mkdir()
            store = home / "credential"
            store.mkdir(mode=0o700)
            db = home / "fixture.sqlite"
            with closing(release.company.open_db(release.PRODUCTION)) as live, closing(sqlite3.connect(db)) as copy:
                live.backup(copy)
                before = inventory(copy)
            replay_candidate = os.getenv("VN30_SNAPSHOT_REPLAY_CANDIDATE")
            if replay_candidate:
                candidate = json.loads(Path(replay_candidate).read_text())
            else:
                source = json.loads((CASE / "MBB_CURRENT_SNAPSHOT_RESUME.json").read_text())
                candidate = source["currentSnapshotCandidate"]
            self.assertEqual(digest_json(candidate), "6328a9d939d15b30f47c999ba40de3a9e5ac574261185b5318b00e239e67c500")
            candidate["destination"] = str(db)
            candidate_path = inputs / "candidate.json"
            candidate_path.write_bytes(owner.canonical(candidate))
            fixture_key = home / "fixture.pem"
            subprocess.run(["/usr/bin/openssl", "ecparam", "-name", "prime256v1", "-genkey",
                            "-noout", "-out", str(fixture_key)], check=True)
            der = subprocess.check_output(["/usr/bin/openssl", "ec", "-in", str(fixture_key), "-pubout",
                                           "-outform", "DER"], stderr=subprocess.DEVNULL)
            public = der[-65:]
            owner.save(store / "public-key", public)
            review_path = inputs / "review.json"
            shutil.copy2(CASE / "MBB_FINAL_CIO_REVIEW_23.json", review_path)
            pins = [pin(project / name, project) for name in (
                "tools/scoring/vn30_snapshot_release.py", "tools/scoring/vn30_user_snapshot_successor.py",
                "tools/scoring/vn30_personal_owner_user.py", "tools/scoring/vn30_owner_presence.swift",
                "tools/scoring/vn30_current_snapshot.py", "tools/scoring/vn30_company_assessment_release.py",
                "app/server/company-assessment.ts", "app/api/company-assessment/[ticker]/route.ts",
                "src/ui/company-assessment.tsx")]
            registration = {
                "contract": release.RELEASE, "environment": "ISOLATED_FIXTURE",
                "identity": candidate["identity"], "destination": str(db),
                "candidate": pin(candidate_path, project), "candidateSha256": digest_json(candidate),
                "review": pin(review_path, project),
                "publishedContract": release.company.PUBLICATION,
                "approvalStore": str(store), "credentialPublicKeySha256": owner.digest(public),
                "releaseExecutable": pins[0], "successorExecutable": pins[1], "executablePins": pins,
            }
            subject = {
                "contract": owner.SUBJECT, "ownerUid": os.getuid(), "repository": str(project),
                "machine": owner.machine(), "expiresAt": "2099-12-31T23:59:59+07:00",
                "historicalPitEligible": False, "investmentActionability": False, "executablePins": pins,
                "operations": sorted(successor.REQUIRED_OPERATIONS | release.OPERATIONS),
                "scope": {
                    "profile": successor.PROFILE, "identity": candidate["identity"],
                    "candidateSha256": digest_json(candidate), "reviewSha256": candidate["reviewSha256"],
                    "destination": str(db), "reviewAttestation": "OWNER_ATTESTED_CIO_REVIEW",
                    "credentialPublicKeySha256": owner.digest(public),
                    "releaseRegistrationSha256": digest_json(registration),
                },
            }
            subject_path = inputs / "subject.json"
            subject_path.write_bytes(owner.canonical(subject))
            approval_id = uuid4().hex
            approval = {"contract": owner.CONTRACT, "approvalId": approval_id,
                        "publicKeySha256": owner.digest(public), "subject": subject,
                        "subjectSha256": sha256_file(subject_path), "approvedAt": owner.now().isoformat()}
            signature = subprocess.check_output(
                ["/usr/bin/openssl", "dgst", "-sha256", "-sign", str(fixture_key)],
                input=owner.canonical(approval)).hex()
            owner.save(store / f"{approval_id}.json",
                       owner.canonical({"payload": approval, "signature": signature}))
            entry = {"registration": registration, "approvalId": approval_id,
                     "approvalSubject": pin(subject_path, project)}
            registry = home / "registry.json"
            registry.write_bytes(owner.canonical({"contract": release.RELEASE, "entries": [entry]}))
            def execute(registration_entry, database, *, write=False):
                code = """
import json, sqlite3, sys
from tools.scoring import vn30_snapshot_release as release
entry, path, write = json.load(sys.stdin)
try:
    print(json.dumps({"result": release.execute(entry, path, write=write)}))
except (ValueError, sqlite3.IntegrityError) as error:
    print(json.dumps({"error": str(error), "type": type(error).__name__}))
"""
                result = subprocess.run(["python3", "-B", "-c", code], cwd=project, text=True,
                                        input=json.dumps([registration_entry, str(database), write]),
                                        capture_output=True, timeout=30)
                self.assertEqual(result.returncode, 0, result.stderr)
                body = json.loads(result.stdout)
                if "error" in body:
                    error_type = sqlite3.IntegrityError if body["type"] == "IntegrityError" else ValueError
                    raise error_type(body["error"])
                return body["result"]

            with self.assertRaisesRegex(ValueError, "SNAPSHOT_RELEASE_DESTINATION"):
                execute(entry, release.PRODUCTION, write=True)
            altered = deepcopy(entry)
            altered["registration"]["candidateSha256"] = "0" * 64
            with self.assertRaisesRegex(ValueError, "SNAPSHOT_SUCCESSOR_REGISTRATION"):
                execute(altered, db, write=True)
            original_candidate = candidate_path.read_bytes()
            candidate_path.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "WP5_HOST_PIN_MISMATCH"):
                execute(entry, db, write=True)
            candidate_path.write_bytes(original_candidate)
            # Simulate a publication failure after the score insert. The transaction must roll back.
            with closing(sqlite3.connect(db)) as copy, copy:
                copy.execute("CREATE TRIGGER fixture_fault BEFORE INSERT ON analytical_artifact "
                             "BEGIN SELECT RAISE(ABORT,'fixture publication fault'); END")
            with self.assertRaisesRegex(sqlite3.IntegrityError, "fixture publication fault"):
                execute(entry, db, write=True)
            with closing(sqlite3.connect(db)) as copy, copy:
                self.assertEqual(inventory(copy), before)
                pending_id = f"mbb-snapshot-{candidate['identity']['cutoff']}-{approval_id}"
                self.assertIsNone(copy.execute("SELECT id FROM current_score_artifact WHERE id=?", (pending_id,)).fetchone())
                copy.execute("DROP TRIGGER fixture_fault")
            published = execute(entry, db, write=True)
            self.assertEqual(execute(entry, db, write=True), published)
            self.assertEqual(execute(entry, db), published)
            with closing(sqlite3.connect(db)) as copy:
                after = inventory(copy)
            self.assertEqual([row for row in after if row[0] != published["card"]["id"]], before)
            self.assertEqual(len(after), len(before) + 1)
            with socket.socket() as sock:
                sock.bind(("127.0.0.1", 0))
                port = sock.getsockname()[1]
            env = dict(os.environ, DATABASE_URL=f"file:{db}",
                       VN30_SNAPSHOT_RELEASE_REGISTRY=str(registry),
                       VN30_SNAPSHOT_RELEASE_REGISTRY_SHA256=sha256_file(registry),
                       NEXT_TELEMETRY_DISABLED="1")
            with (home / "next.log").open("w+") as log:
                server = subprocess.Popen([str(project / "node_modules/.bin/next"), "dev", "--webpack",
                                           "--hostname", "127.0.0.1", "--port", str(port)],
                                          cwd=project, env=env, stdout=log, stderr=subprocess.STDOUT,
                                          start_new_session=True)
                try:
                    url = f"http://127.0.0.1:{port}/api/company-assessment/MBB"
                    deadline = time.monotonic() + 75
                    while True:
                        try:
                            with urlopen(url, timeout=25) as response:
                                observed = json.load(response)
                            break
                        except HTTPError as error:
                            log.seek(0)
                            self.fail(f"HTTP {error.code}: {log.read()[-6000:]}")
                        except (URLError, TimeoutError, ConnectionError):
                            if server.poll() is not None or time.monotonic() > deadline:
                                log.seek(0)
                                self.fail(log.read()[-6000:])
                            time.sleep(0.25)
                    self.assertEqual(observed, published)
                    self.assertEqual(release.verify_website(f"http://127.0.0.1:{port}", "MBB", published),
                                     "VERIFIED")
                    with urlopen(f"http://127.0.0.1:{port}/company-assessment/MBB", timeout=25) as page:
                        html = page.read().decode()
                    for text in ("41/100", "Current snapshot", "ACCEPT_WITH_LIMITATIONS", "CA-DIST",
                                 "RG-UNC", "VAL-MOS"):
                        self.assertIn(text, html)
                    card = observed["card"]
                    self.assertEqual(card["identity"]["ticker"], "MBB")
                    self.assertEqual(card["identity"]["cutoff"], "2026-11-30")
                    self.assertEqual(card["companyAssessmentScore"], 41)
                    self.assertEqual(card["coverage"]["effective"]["weight"], 100)
                    self.assertEqual(len(card["rubrics"]), 23)
                    self.assertEqual(sorted(row["id"] for row in card["rubrics"]
                                            if row["effectivePoints"] == 0), ["CA-DIST", "RG-UNC", "VAL-MOS"])
                    self.assertEqual(card["reviewDisposition"], "ACCEPT_WITH_LIMITATIONS")
                    self.assertEqual(observed["publication"]["authorityHash"], approval["subjectSha256"])
                    self.assertEqual(card["historicalPIT"], "BLOCKED")
                    self.assertEqual(card["investmentActionability"], "BLOCKED")
                finally:
                    import signal

                    if server.poll() is None:
                        os.killpg(server.pid, signal.SIGTERM)
                        server.wait(timeout=10)
