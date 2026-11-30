"""Verify the isolated FPT REJ runner and exact assessment receipt."""
import json
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / 'docs/fundamental-data-engine/fpt-capital-allocation/rej-v1.0'
COMMAND = ['python3', '-B', 'tools/scoring/vn30_fpt_rej.py', '--ticker', 'FPT', '--cutoff',
           '2026-11-13', '--universe-version', 'vn30-20260803-reviewed-20261115']


class RejWorkflow(unittest.TestCase):
    def test_handoff_and_replay(self):
        result = subprocess.check_output(COMMAND, cwd=ROOT)
        self.assertEqual(result, (DIR / 'FPT_REJ_WORKFLOW.json').read_bytes())
        receipt = json.loads(result)
        self.assertFalse(any(receipt['permissions'].values()))
        stages = {row['stage']: row['result'] for row in receipt['evidence']}
        self.assertEqual(stages['SCORING']['aggregation']['completeResearchScore'], 47)
        self.assertIsNone(stages['SCORING']['aggregation']['formalScore'])
        self.assertIsNone(stages['EFFECTIVE_SCORE']['CA-REINV']['currentReassessmentPoints'])
        self.assertEqual(stages['EFFECTIVE_SCORE']['CA-REINV']['validity'], 'PROVISIONAL')
        self.assertFalse(stages['ASSESSMENT_ADOPTION']['formalAssessmentAdoptionGranted'])

    def test_rejects_formal_and_repeated_ticker(self):
        for args in [['--publish'], ['--ticker', 'FPT']]:
            self.assertNotEqual(subprocess.run(COMMAND + args, cwd=ROOT, capture_output=True).returncode, 0)
