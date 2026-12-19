"""Rehearse the actual retained FPT packet with ephemeral, isolated test receipts."""
from contextlib import closing
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import sqlite3
import unittest
from unittest.mock import patch

from tools.scoring import vn30_company_assessment_release as release

ca = release.ca


class CompanyRelease(unittest.TestCase):
    def setUp(self):
        sources = TemporaryDirectory(dir=ca.ROOT, prefix='.company-test-')
        scratch = TemporaryDirectory()
        self.addCleanup(sources.cleanup)
        self.addCleanup(scratch.cleanup)
        self.sources = Path(sources.name)
        self.database = Path(scratch.name) / 'trial.sqlite'
        self.live = ca.ROOT / 'data/vn30.sqlite'
        self.before = sha256(self.live.read_bytes()).hexdigest()
        with closing(release.open_db(self.live)) as original, closing(sqlite3.connect(self.database)) as clone:
            original.backup(clone)
            # Rehearse a first release with fresh test receipts. The real release
            # has immutable methodology and authority rows with different pins.
            with clone:
                for table, key in (('analytical_artifact', 'methodology_id'),
                                   ('current_score_artifact', "json_extract(body,'$.methodologyId')"),
                                   ('methodology_record', 'methodology_id')):
                    trigger = clone.execute(
                        'SELECT name, sql FROM sqlite_master WHERE type=? AND tbl_name=? AND name LIKE ?',
                        ('trigger', table, '%no_delete')).fetchone()
                    clone.execute(f'DROP TRIGGER "{trigger[0]}"')
                    clone.execute(f'DELETE FROM {table} WHERE {key}=?', (ca.METHODOLOGY,))
                    clone.execute(trigger[1])
        self.packet = ca.candidate('FPT', '2026-11-13', release.UNIVERSE)
        review_path = release.DIRECTORY / 'FPT_COMPANY_ASSESSMENT_REVIEW.json'
        self.review = ca.read(review_path)
        bound = ca.read(release.DIRECTORY / 'FPT_COMPANY_ASSESSMENT_TRUST_BINDING_PROPOSAL.json')
        payload = release.approval_payload(self.packet, self.review, self.database)
        exact_hash = ca.digest(payload)
        self.entry = dict(ticker='FPT', cutoff='2026-11-13', universeVersion=release.UNIVERSE,
                          database=str(self.database), review=ca.source_pin(review_path),
                          authorityScope=self.packet['identity'], executablePayloadHash=exact_hash, reviewBinding=bound)
        self.entry['reviewPolicy'] = self.approval(
            'company-assessment-self-review-owner-v1', release.review_policy_statement(self.packet, self.review))
        self.entry['executableAuthority'] = self.approval(
            'company-assessment-executable-owner-v1',
            f'Approve exact company assessment scoring authority {exact_hash} for {ca.PURPOSE}',
            payloadHash=exact_hash)
        self.card = release.qualify(self.entry)
        subject = release.release_subject(self.card)
        self.entry['publicationAuthority'] = self.approval(
            'company-assessment-publication-owner-v1',
            f'Approve company assessment READ and PUBLISH {ca.digest(subject)} for {ca.PURPOSE}',
            subject=subject, permissions=['READ', 'PUBLISH'], database=str(self.database.resolve()))

    def pin(self, filename, content):
        path = self.sources / filename
        path.write_text(content, encoding='utf-8')
        return ca.source_pin(path)

    def approval(self, contract, statement, **fields):
        # This ephemeral owner-source narrative is never installed in the trusted registry.
        src = self.pin(contract + '.txt', 'ISOLATED TEST FIXTURE ONLY\n' + statement)
        at = release.now().isoformat(timespec='milliseconds').replace('+00:00', 'Z')
        return self.pin(contract + '.json', json.dumps(dict(contract=contract, ownerAuthority='PROJECT_OWNER',
                        recordedAt=at, statement=statement, ownerSource=src, **fields)))

    def test_actual_packet_storage_catalog_read_and_revocation(self):
        self.assertIsNone(release.published(None, self.live))
        # Use the exact ephemeral target for the positive path. The sealed live
        # entry is checked separately against its own executable subject.
        self.assertEqual(self.card['companyAssessmentScore'], 47)
        self.assertEqual(self.card['riskAssessment']['hardVeto'], 'PENDING')
        self.assertEqual(self.card['riskAssessment']['formalResidualRisk'], 'NOT_RATED')
        self.assertEqual(self.card['investmentActionability'], 'BLOCKED')
        self.assertEqual(self.card['rankingEligibility'], 'INELIGIBLE')
        self.assertNotIn('totalScore', self.card)
        with self.assertRaisesRegex(ValueError, 'COMPANY_DATABASE_SCOPE'):
            release.materialize(self.entry, self.live)
        with self.assertRaisesRegex(ValueError, 'COMPANY_MATERIALIZED_RESULT_REQUIRED'):
            release.publish(self.entry, self.database)
        first = release.materialize(self.entry, self.database)
        self.assertEqual(release.materialize(self.entry, self.database), first)
        self.assertIsNone(release.published(self.entry, self.database))
        pub = release.publish(self.entry, self.database)
        self.assertEqual(release.publish(self.entry, self.database), pub)
        observed = release.published(self.entry, self.database)
        self.assertEqual(observed['card'], self.card)
        self.assertEqual(observed['publicationHash'], pub['publicationHash'])
        with closing(release.open_db(self.database, True)) as db, db:
            stored = db.execute('SELECT body_hash FROM current_score_artifact WHERE id=?', (self.card['id'],)).fetchone()
            self.assertEqual(stored[0], first['scorecardHash'])
            protected = db.execute("SELECT body_hash FROM current_score_artifact WHERE id='fpt-limited-v8-2026-11-13'").fetchone()
            with closing(release.open_db(self.live)) as live:
                self.assertEqual(protected, live.execute(
                    "SELECT body_hash FROM current_score_artifact WHERE id='fpt-limited-v8-2026-11-13'").fetchone())
            db.execute('INSERT INTO source_admission_event VALUES (?,?,?,?,?,?)',
                       ('test-revoke', 'REVOCATION', self.entry['publicationAuthority']['sha256'],
                        self.card['calculatedAt'], '{}', ca.digest({})))
        with self.assertRaisesRegex(ValueError, 'COMPANY_AUTHORITY_REVOKED'):
            release.published(self.entry, self.database)
        self.assertEqual(sha256(self.live.read_bytes()).hexdigest(), self.before)

    def test_sealed_fpt_entry_fails_closed_when_executable_subject_differs(self):
        registered = release.registry_entry('FPT')
        payload = release.approval_payload(self.packet, self.review, self.live)
        current = ca.digest(payload)
        if current != registered['executablePayloadHash']:
            with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_OWNER_APPROVAL_REQUIRED'):
                release.published(registered, self.live)
        else:
            published = release.published(registered, self.live)
            self.assertEqual(published['card']['identity'], self.packet['identity'])
            self.assertEqual(published['card']['companyAssessmentScore'], 47)

    def test_exact_approval_and_trusted_review(self):
        for overrides, reason in [
            ({'reviewPolicy': None}, 'COMPANY_REVIEW_AND_EXECUTABLE_AUTHORITY_REQUIRED'),
            ({'executableAuthority': None}, 'COMPANY_REVIEW_AND_EXECUTABLE_AUTHORITY_REQUIRED'),
            ({'reviewBinding': {**self.entry['reviewBinding'], 'reviewHash': '0' * 64}},
             'COMPANY_TRUSTED_REVIEW_BINDING_REQUIRED'),
            ({'ticker': 'VNM'}, 'COMPANY_PILOT_SCOPE'),
            ({'cutoff': '2026-11-14'}, 'COMPANY_PILOT_SCOPE'),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                release.qualify({**self.entry, **overrides})
        with self.assertRaisesRegex(ValueError, 'COMPANY_UNAUTHORIZED_REVIEW_MODE_OR_CONTENT'):
            release.verify_review(self.packet, {**self.review, 'independentHumanReviewClaimed': True},
                                  self.entry['reviewBinding'])
        changed = deepcopy(self.review)
        changed['hashes']['assessments']['CA-DIL'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'COMPANY_UNAUTHORIZED_REVIEW_MODE_OR_CONTENT'):
            release.verify_review(self.packet, changed, self.entry['reviewBinding'])
        original = ca.source_pin
        with patch.object(ca, 'source_pin', side_effect=lambda p: {**original(p), 'sha256': '0' * 64}
                          if p.name == 'company-assessment.ts' else original(p)):
            with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_OWNER_APPROVAL_REQUIRED'):
                release.qualify(self.entry)
        with self.assertRaisesRegex(ValueError, 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED'):
            release.publish({**self.entry, 'publicationAuthority': None}, self.database)

    def test_atomic_materialization_and_active_selection_failure(self):
        with closing(release.open_db(self.database, True)) as db, db:
            db.execute("""CREATE TRIGGER test_fail_company BEFORE INSERT ON current_score_artifact
                          WHEN NEW.id LIKE 'fpt-company-%' BEGIN SELECT RAISE(ABORT,'test insert failure'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, 'test insert failure'):
            release.materialize(self.entry, self.database)
        with closing(release.open_db(self.database, True)) as db, db:
            self.assertIsNone(db.execute('SELECT 1 FROM methodology_record WHERE methodology_id=?',
                                         (self.card['methodologyId'],)).fetchone())
            db.execute('DROP TRIGGER test_fail_company')
        release.materialize(self.entry, self.database)
        release.publish(self.entry, self.database)
        with closing(release.open_db(self.database, True)) as db, db:
            stale = {**release.publication_envelope(self.card, self.entry['publicationAuthority']),
                     'calculatedAt': '2099-01-01T00:00:00.000Z'}
            db.execute('INSERT INTO analytical_artifact (id,body,body_hash,methodology_id,as_of,calculated_at,kind) '
                       "VALUES (?,?,?,?,?,?,'SCORECARD')", ('wrong-active', release.canonical(stale), ca.digest(stale),
                       self.card['methodologyId'], stale['asOf'], stale['calculatedAt']))
        with self.assertRaisesRegex(ValueError, 'COMPANY_ACTIVE_PUBLICATION_MISMATCH'):
            release.published(self.entry, self.database)

    def delegated_fixture(self):
        from datetime import timedelta
        import subprocess
        from control import Rollout, Universe
        from tools.scoring import delegated_company_release as delegated
        from tools.scoring.vn30_delegation_operator import OperatorStore

        directory = self.database.parent / "operator"
        directory.mkdir(mode=0o700)
        key = directory / "test-only-private.pem"
        subprocess.run(["/usr/bin/openssl", "genrsa", "-out", str(key), "2048"],
                       capture_output=True, check=True)
        subprocess.run(["/usr/bin/openssl", "rsa", "-in", str(key), "-pubout", "-out",
                        str(directory / "owner-public.pem")], capture_output=True, check=True)
        universe = Universe(release.UNIVERSE)
        rollout = Rollout(self.database.parent / "rollout", universe)
        now = release.now()
        operator = OperatorStore(directory)
        operator.issue({
            "contract": "vn30-owner-delegation-v1", "id": "release-fixture",
            "ownerAuthorizationReference": "TEST KEY ONLY", "executor": "fixture-codex",
            "scope": {**{key: self.card["identity"][key] for key in ("ticker", "cutoff", "sector")},
                      "universe": universe.pin, "purpose": ca.PURPOSE, "environment": "ISOLATED_FIXTURE"},
            "allowedOperations": [delegated.MATERIALIZE, delegated.PUBLISH], "forbiddenOperations": ["TRADING"],
            "methodologyVersions": [self.card["methodologyId"]], "acceptanceCriteriaVersion": delegated.CRITERIA,
            "validFrom": (now - timedelta(minutes=1)).isoformat(),
            "expiresAt": (now + timedelta(minutes=5)).isoformat(), "revoked": False, "maximumRetries": 2,
            "materialChangePolicy": "EXACT_SUBJECT_REVALIDATION_REQUIRED",
        }, key)
        return delegated, key, dict(rollout=rollout, operator=operator, delegation_id="release-fixture",
                    executor="fixture-codex", entry=self.entry, database=self.database)

    def test_signed_isolated_release_resumes_after_commit_and_is_idempotent(self):
        delegated, _, options = self.delegated_fixture()
        materialize = release.materialize

        def interrupt_after_commit(entry, path):
            materialize(entry, path)
            raise InterruptedError("after materialization commit")

        with patch.object(release, "materialize", side_effect=interrupt_after_commit):
            with self.assertRaises(InterruptedError):
                delegated.run_registered(**options)
        self.assertIsNone(release.published(self.entry, self.database))
        verified = delegated.run_registered(**options)
        self.assertEqual(verified["status"], "ISOLATED_RELEASE_VERIFIED")
        self.assertEqual(verified["operations"][delegated.MATERIALIZE]["attempt"], 1)
        self.assertEqual(verified["operations"][delegated.PUBLISH]["attempt"], 0)
        with patch.object(release, "materialize", side_effect=AssertionError("scoring write repeated")), \
                patch.object(release, "publish", side_effect=AssertionError("publication write repeated")):
            self.assertEqual(delegated.run_registered(**options), verified)
        with closing(release.open_db(self.database)) as db:
            self.assertEqual(sum(row[0] == self.card["id"] for row in release.catalog_rows(db, self.card)), 1)
        self.assertEqual(sha256(self.live.read_bytes()).hexdigest(), self.before)

    def test_signed_revocation_blocks_pending_publication(self):
        delegated, key, options = self.delegated_fixture()
        with patch.object(release, "publish", side_effect=InterruptedError("before publication")):
            with self.assertRaises(InterruptedError):
                delegated.run_registered(**options)
        options["operator"].revoke(options["delegation_id"], key, "fixture stop")
        with self.assertRaisesRegex(ValueError, "DELEGATION_REVOKED"):
            delegated.run_registered(**options)
        self.assertIsNone(release.published(self.entry, self.database))
        self.assertEqual(sha256(self.live.read_bytes()).hexdigest(), self.before)

    def test_signed_publication_rolls_back_and_resumes_without_rescoring(self):
        delegated, _, options = self.delegated_fixture()
        with closing(release.open_db(self.database, True)) as db, db:
            db.execute("""CREATE TRIGGER test_abort_publication BEFORE INSERT ON analytical_artifact
                          WHEN NEW.id LIKE 'fpt-company-%'
                          BEGIN SELECT RAISE(ABORT,'fixture publication rollback'); END""")
        with self.assertRaisesRegex(sqlite3.IntegrityError, "fixture publication rollback"):
            delegated.run_registered(**options)
        self.assertIsNone(release.published(self.entry, self.database))
        with closing(release.open_db(self.database, True)) as db, db:
            self.assertEqual(release.score_row(db, self.card), ca.digest(self.card))
            db.execute("DROP TRIGGER test_abort_publication")
        with patch.object(release, "materialize", side_effect=AssertionError("materialized again")):
            result = delegated.run_registered(**options)
        self.assertEqual(result["operations"][delegated.PUBLISH]["attempt"], 1)
        self.assertEqual(result["status"], "ISOLATED_RELEASE_VERIFIED")

    def test_existing_cli_dispatches_signed_isolated_release(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from tools.scoring import vn30_lifecycle

        _, _, options = self.delegated_fixture()
        entry = self.database.parent / "fixture-entry.json"
        entry.write_text(json.dumps(self.entry))
        output = StringIO()
        with redirect_stdout(output):
            status = vn30_lifecycle.main((
                "--ticker", "FPT", "--cutoff", "2026-11-13", "--mode", "resume",
                "--target-stage", "publish", "--delegation-id", options["delegation_id"],
                "--isolated-release-entry", str(entry), "--isolated-operator-store",
                str(options["operator"].directory), "--isolated-executor", options["executor"],
                "--database", str(self.database), "--store", str(options["rollout"].store),
            ))
        self.assertEqual(status, 0, output.getvalue())
        self.assertEqual(json.loads(output.getvalue())["status"], "ISOLATED_RELEASE_VERIFIED")
        self.assertEqual(sha256(self.live.read_bytes()).hexdigest(), self.before)

    def test_auto_cli_resumes_existing_explicit_checkpoint(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from tools.scoring import vn30_lifecycle

        delegated, _, options = self.delegated_fixture()
        with patch.object(release, "publish", side_effect=InterruptedError("before publication")):
            with self.assertRaises(InterruptedError):
                delegated.run_registered(**options)
        entry = self.database.parent / "fixture-entry.json"
        entry.write_text(json.dumps(self.entry))
        args = ("--ticker", "FPT", "--cutoff", "2026-11-13", "--mode", "resume",
                "--target-stage", "publish", "--delegation", "auto",
                "--isolated-release-entry", str(entry), "--database", str(self.database),
                "--store", str(options["rollout"].store))
        config = {"VN30_OPERATOR_STORE": str(options["operator"].directory),
                  "VN30_DELEGATION_EXECUTOR": options["executor"]}
        output = StringIO()
        with patch.dict("os.environ", config | {"VN30_DELEGATION_EXECUTOR": "wrong-host"}), redirect_stdout(output):
            self.assertEqual(vn30_lifecycle.main(args), 1, output.getvalue())
        blocked = json.loads(output.getvalue())["delegationResolution"]
        self.assertEqual(blocked["status"], "CHECKPOINT_AUTHORITY_UNAVAILABLE")
        self.assertNotIn("unsignedProposal", blocked)
        self.assertIsNone(release.published(self.entry, self.database))
        output = StringIO()
        with patch.dict("os.environ", config), redirect_stdout(output):
            self.assertEqual(vn30_lifecycle.main(args), 0, output.getvalue())
        result = json.loads(output.getvalue())
        self.assertEqual(result["status"], "ISOLATED_RELEASE_VERIFIED")
        self.assertEqual(result["delegationId"], options["delegation_id"])
        self.assertEqual(result["delegationResolution"]["reason"], "EXACT_CHECKPOINT")
        self.assertEqual(result["operations"][delegated.PUBLISH]["attempt"], 1)
        self.assertEqual(sha256(self.live.read_bytes()).hexdigest(), self.before)
