import json
import unittest
from concurrent.futures import ThreadPoolExecutor
from model import Simulation, Denied, encode, digest, GATES, DAY


class Qualification(unittest.TestCase):
    def fresh(self):
        s = Simulation()
        self.addCleanup(s.close)
        return s

    def test_order_service_denials_and_idempotent_readback(self):
        s = self.fresh()
        for i, gate in enumerate(GATES):
            raw = s.simulate_confirmation()
            s.reserve(raw)
            s.gates[gate] = False
            with self.assertRaisesRegex(Denied, 'SERVICE_GATE'):
                s.finish(raw)
            s.gates[gate] = True
            self.assertEqual(s.finish(raw), 'TEST_MARKER_ONLY')
            self.assertEqual(s.finish(raw), 'REUSED_READBACK_ONLY')
            with self.assertRaises(Denied):
                s.reserve(raw)
            self.assertEqual(s.db.execute('SELECT count(*) FROM effects').fetchone()[0], i+1)
        with self.assertRaises(Denied):
            s.simulate_confirmation()

    def test_exact_schema_even_with_simulated_confirmation(self):
        s = self.fresh()
        original = s.simulate_confirmation()
        obj = json.loads(original)
        for raw in [original+b' ', b'{"ticker":"VCB",'+original[1:], encode(dict(obj, extra=1)),
                    encode({k:v for k,v in obj.items() if k!='freeze'}),
                    *[encode(dict(obj, **{k:'OTHER'})) for k in obj if k not in ('issued','expires')]]:
            s.confirmed[digest(raw)] = raw
            with self.assertRaises(Denied):
                s.reserve(raw)
        self.assertEqual(s.rows(), [])

    def test_unconfirmed(self):
        s = self.fresh()
        raw = s.simulate_confirmation()
        s.confirmed.clear()
        with self.assertRaisesRegex(Denied, 'EXACT_BYTES'):
            s.reserve(raw)

    def test_runtime_and_host_drift(self):
        s = self.fresh()
        raw = s.simulate_confirmation()
        s.reserve(raw)
        for group in (s.identity, s.runtime, s.health):
            for key in group:
                old = group[key]
                group[key] = False
                with self.assertRaises(Denied):
                    s.finish(raw)
                group[key] = old

    def test_stale_and_invalid_reviews(self):
        for key,value in [('reviewer','AI_A'),('unresolved',True),('independent_recompute',False),
                          ('provenance','HUMAN_SIGNED')]:
            s = self.fresh()
            raw = s.simulate_confirmation()
            s.review[key] = value
            with self.assertRaisesRegex(Denied, 'BINDING'):
                s.reserve(raw)
            with self.assertRaisesRegex(Denied, 'REVIEW'):
                s.reserve(s.simulate_confirmation())

    def test_revocation_after_reservation(self):
        s = self.fresh()
        raw = s.simulate_confirmation()
        s.reserve(raw)
        for token in (s.activation,s.identity['credential'],json.loads(raw)['decision'],json.loads(raw)['child']):
            s.revoked = {token}
            with self.assertRaisesRegex(Denied, 'REVOKED'):
                s.finish(raw)

    def test_clocks(self):
        for wall,mono in [(900,900),(0,0),(2,3),(30*DAY,30*DAY)]:
            s = self.fresh()
            s.wall = s.mono = 1
            raw = s.simulate_confirmation()
            s.reserve(raw)
            s.wall, s.mono = (901,901) if wall==900 else (wall,mono)
            with self.assertRaises(Denied):
                s.finish(raw)

    def test_single_reservation(self):
        s = self.fresh()
        raw = s.simulate_confirmation()
        def attempt(_):
            try:
                s.reserve(raw)
                return True
            except Denied:
                return False
        with ThreadPoolExecutor(4) as pool:
            self.assertEqual(sum(pool.map(attempt, range(8))), 1)

    def test_restore_and_partial_readback(self):
        for query in ['DELETE FROM effects','DELETE FROM journal',
                      "UPDATE effects SET marker='conflict'"]:
            s = self.fresh()
            raw = s.simulate_confirmation()
            s.reserve(raw)
            s.finish(raw)
            with s.db:
                s.db.execute(query)
            with self.assertRaisesRegex(Denied, 'DIVERGENCE'):
                s.finish(raw)

    def test_interruption(self):
        for point in ('before','after'):
            s = self.fresh()
            raw = s.simulate_confirmation()
            s.reserve(raw)
            with self.assertRaises(InterruptedError):
                s.finish(raw, crash=point)
            if point=='before':
                self.assertEqual(s.finish(raw),'TEST_MARKER_ONLY')
            else:
                with self.assertRaisesRegex(Denied, 'DIVERGENCE'):
                    s.finish(raw)
            self.assertEqual(s.db.execute('SELECT count(*) FROM effects').fetchone()[0],1)
