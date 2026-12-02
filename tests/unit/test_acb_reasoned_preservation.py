"""Read-only compatibility checks for the approved FPT publication."""
import hashlib
import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FPT = ROOT / 'docs/fundamental-data-engine/fpt-consolidated-blocker-resolution/v1.0/lifecycle-closure'
BASELINE = FPT / 'FPT_APPROVED_BASELINE_v1.0.json'


class ACBReasonedPreservation(unittest.TestCase):
    def test_fpt_frozen_artifacts_and_lifecycle(self):
        baseline = json.loads(BASELINE.read_bytes())
        self.assertEqual((baseline['scoringLifecycle'], baseline['cutoff']), ('CLOSED', '2026-11-13'))
        self.assertEqual(len(baseline['frozenArtifacts']), 25)
        for artifact in baseline['frozenArtifacts']:
            with self.subTest(path=artifact['path']):
                raw = (ROOT / artifact['path']).read_bytes()
                self.assertEqual(hashlib.sha256(raw).hexdigest(), artifact['sha256'])

    def test_fpt_published_score_and_two_rubrics_remain_exact(self):
        baseline = json.loads(BASELINE.read_bytes())
        with closing(sqlite3.connect((ROOT / 'data/vn30.sqlite').as_uri() + '?mode=ro', uri=True)) as db:
            key = (baseline['publicationId'],)
            raw, score_hash = db.execute('SELECT body, body_hash FROM current_score_artifact WHERE id=?', key).fetchone()
            pub_hash, = db.execute('SELECT body_hash FROM analytical_artifact WHERE id=?', key).fetchone()
            self.assertEqual(db.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
        self.assertEqual(score_hash, baseline['scorecardHash'])
        self.assertEqual(pub_hash, baseline['publicationHash'])
        score = json.loads(raw)
        self.assertEqual((score['identity']['cutoff'], score['companyAssessmentScore']), ('2026-11-13', 47))
        rubrics = {row['id']: (row['effectivePoints'], row['max']) for row in score['rubrics']}
        self.assertEqual(rubrics['RG-RISK'], (1, 4))
        self.assertEqual(rubrics['CA-DIST'], (1, 1))
