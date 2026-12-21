import sqlite3
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from tools.scoring.h3.consumption import GENESIS, SCHEMA, consume


class Witness:
    value = GENESIS
    interrupt = False
    def head(self):
        return self.value

    def compare_exchange(self, old, new):
        if self.value != old:
            return False
        self.value = new
        if self.interrupt:
            raise InterruptedError
        return True


class Consumption(unittest.TestCase):
    def setUp(self):
        self.witness = Witness()
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "lock").touch()
        self.anchor = self.root / "anchor.sqlite"
        db = sqlite3.connect(self.anchor)
        db.execute(SCHEMA)
        db.close()

    def put(self, n=1, parent=GENESIS, nonce=None):
        return consume(self.root, dict(executionId=str(n), ticker="VCB", step="qualification",
                                      payload={"isolated": True}), parent, nonce or str(n)*64, witness=self.witness)

    def test_concurrent_restart(self):
        with ThreadPoolExecutor(8) as pool:
            results = list(pool.map(lambda _: self.put(), range(16)))
        self.assertEqual(sum(x[0] == "ISOLATED_CONSUMED" for x in results), 1)
        self.assertEqual(self.put()[0], "RECEIPT_ONLY")

    def test_stale_restored_rollout_and_duplicate(self):
        _, first = self.put()
        with self.assertRaises(sqlite3.IntegrityError):
            self.put(2, first, "1"*64)
        with self.assertRaises(sqlite3.IntegrityError):
            self.put(1, first, "2"*64)
        self.put(2, first)
        for n in (1, 3):
            with self.assertRaisesRegex(ValueError, "STALE"):
                self.put(n)

    def test_interrupted_transaction_and_corruption(self):
        db = sqlite3.connect(self.anchor)
        db.execute("INSERT INTO receipts VALUES(1,'x','y','z','bad','{}')")
        db.close()
        self.put()
        db = sqlite3.connect(self.anchor)
        db.execute("UPDATE receipts SET digest='bad'")
        db.commit()
        db.close()
        with self.assertRaisesRegex(ValueError, "CORRUPT"):
            self.put()

    def test_missing_anchor(self):
        self.anchor.unlink()
        with self.assertRaises(sqlite3.OperationalError):
            self.put()

    def test_restored_database(self):
        old = self.anchor.read_bytes()
        _, parent = self.put()
        self.put(2, parent)
        self.anchor.write_bytes(old)
        with self.assertRaisesRegex(ValueError, "ROLLBACK"):
            self.put()

    def test_remote_commit_local_interruption(self):
        self.witness.interrupt = True
        with self.assertRaises(InterruptedError):
            self.put()
        with self.assertRaisesRegex(ValueError, "ROLLBACK"):
            self.put(2)
        self.assertEqual(self.put()[0], "RECEIPT_ONLY")
        self.assertEqual(self.put()[0], "RECEIPT_ONLY")
