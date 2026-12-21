from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from tools.scoring.h3 import consumption as local, q2_witness as q


class Durable(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.d = self.root / "local"
        self.d.mkdir()
        (self.d / "lock").touch()
        self.a = self.d / "anchor.sqlite"
        (self.root / "separate").mkdir()
        self.w = self.root / "separate" / "remote.sqlite"
        with closing(sqlite3.connect(self.a)) as db:
            db.execute(local.SCHEMA)
        with closing(sqlite3.connect(self.w)) as db:
            db.executescript(q.SCHEMA + "INSERT INTO scope VALUES('test','v1');")
        self.pin = q.sha256(b"[]").hexdigest()
        self.empty = self.a.read_bytes(), self.w.read_bytes()

    def put(self, n=1, previous=local.GENESIS, step="H3_Q2_QUALIFICATION", dispatch=False):
        nonce = str(n)*64
        record = dict(ticker="VCB", executionId=str(n), step=step,
                      payload=dict(stream="test", generation="v1", nonce=nonce, dispatch=dispatch, challenge="a"*64, revocations=self.pin))
        return q.qualify(self.d, self.w, "test", "v1", record, nonce, previous, revocation_pin=self.pin, challenge="a"*64)

    def test_concurrent_duplicate(self):
        with ThreadPoolExecutor(6) as pool:
            rows = list(pool.map(lambda _: self.put(), range(12)))
        self.assertEqual(sum(r["status"] == "ISOLATED_CONSUMED" for r in rows), 1)
        self.assertFalse(any(r["dispatch"] for r in rows))

    def test_revoked_replay(self):
        self.put()
        with closing(sqlite3.connect(self.w, isolation_level=None)) as db:
            db.execute("INSERT INTO revoked VALUES(?)", ("1"*64,))
        with self.assertRaisesRegex(ValueError, "REVOKED"):
            self.put()

    def test_old_local(self):
        self.put(2, self.put()["digest"])
        self.a.write_bytes(self.empty[0])
        with self.assertRaisesRegex(ValueError, "ROLLBACK"):
            self.put()

    def test_old_remote(self):
        first = self.put()
        self.w.write_bytes(self.empty[1])
        with self.assertRaisesRegex(ValueError, "ROLLBACK"):
            self.put(2, first["digest"])

    def test_joint_restore_is_not_protected(self):
        self.put()
        self.a.write_bytes(self.empty[0])
        self.w.write_bytes(self.empty[1])
        replay = self.put()
        self.assertEqual(replay["status"], "ISOLATED_CONSUMED")
        self.assertFalse(replay["operational"] or replay["dispatch"])

    def test_crash_and_restart(self):
        original = q.IsolatedWitness.compare_exchange
        def interrupt(*args):
            self.assertTrue(original(*args))
            raise InterruptedError
        with patch.object(q.IsolatedWitness, "compare_exchange", interrupt):
            with self.assertRaises(InterruptedError):
                self.put()
        self.assertEqual(self.put()["status"], "RECEIPT_ONLY")

    def test_corrupt_and_stale(self):
        self.put()
        with self.assertRaisesRegex(ValueError, "STALE"):
            self.put(2)
        with closing(sqlite3.connect(self.a, isolation_level=None)) as db:
            db.execute("UPDATE receipts SET body='{}',digest='invalid',previous='invalid'")
        with self.assertRaisesRegex(ValueError, "CORRUPT"):
            self.put()

    def test_no_production(self):
        with self.assertRaisesRegex(ValueError, "SCOPE"):
            self.put(step="PUBLISH")
        self.w.unlink()
        with self.assertRaisesRegex(ValueError, "BOUNDARY"):
            self.put()

    def test_rollback_of_revocation_only(self):
        self.pin = q.sha256(b'["revoked"]').hexdigest()
        with self.assertRaisesRegex(ValueError, "REVOCATION_SNAPSHOT"):
            self.put()

    def test_metadata_corruption(self):
        self.put(2, self.put()["digest"])
        with closing(sqlite3.connect(self.w, isolation_level=None)) as db:
            db.execute("UPDATE advances SET execution='wrong' WHERE position=1")
        with self.assertRaisesRegex(ValueError, "WITNESS_SEQUENCE"):
            self.put()

    def test_nested_and_numeric(self):
        with self.assertRaisesRegex(ValueError, "SCOPE"):
            self.put(dispatch=0)
        nested = self.d/"nested"
        nested.mkdir()
        self.w = self.w.rename(nested/"remote.sqlite")
        with self.assertRaisesRegex(ValueError, "BOUNDARY"):
            self.put()

    def test_swift_challenge_consumption(self):
        import base64
        from hashlib import sha256
        import json
        def frame(fields):
            return b"".join(str(len(v.encode())).encode() + b":" + v.encode() for v in fields)
        root = Path(__file__).resolve().parents[2]
        docs = root/"docs/maintenance/uto-v1/h3"
        runtime = json.loads((docs/"RUNTIME.json").read_bytes())
        _, pin, challenge, encoded = (docs/"q2/ISOLATED_VECTOR.txt").read_text().split()
        revocations = ["context/a", "revoked:7"]
        self.assertEqual(pin, sha256(json.dumps(revocations,separators=(",",":")).encode()).hexdigest())
        nonce = runtime["host"]["machine"]
        inner = frame(["H3-QUALIFICATION-ONLY-v1","owner",nonce,"501","codex",
                       runtime["observedExecutor"]["cdhash"],"PERSONAL_OPERATOR_DISCOVERY",
                       sha256(b"qualification").hexdigest(),sha256(b"isolated").hexdigest(),
                       nonce,local.GENESIS,nonce,"30","60"])
        prefix = frame(["VN30-H3-Q2-QUALIFICATION-ONLY",sha256(inner).hexdigest(),pin,"100",
                        "PROSPECTIVE_RESEARCH_QUALIFICATION","VCB","2026-11-30","test"])
        raw = base64.b64decode(encoded,validate=True)
        self.assertTrue(raw.startswith(prefix))
        self.assertEqual(sha256(raw).hexdigest(),challenge)
        with closing(sqlite3.connect(self.w, isolation_level=None)) as db:
            db.executemany("INSERT INTO revoked VALUES(?)", [(v,) for v in revocations])
        record = dict(ticker="VCB", executionId="vector", step="H3_Q2_QUALIFICATION",
                      payload=dict(stream="test",generation="v1",nonce=nonce,dispatch=False,
                                   challenge=challenge,revocations=pin))
        def submit():
            return q.qualify(self.d,self.w,"test","v1",record,nonce,local.GENESIS,
                             revocation_pin=pin,challenge=challenge)
        self.assertEqual(submit()["status"],"ISOLATED_CONSUMED")
        self.assertEqual(submit()["status"],"RECEIPT_ONLY")
