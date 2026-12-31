"""Isolated research contract and immutable receipt checks."""
import unittest
from pathlib import Path
from tools.scoring import vn30_lifecycle as life
import rubric_workpapers as work


class ProposalContract(unittest.TestCase):
    def test_registry_and_sector_coverage(self):
        rows=work.bindings()
        self.assertEqual(len(rows),23)
        self.assertEqual(sum(r['maximum'] for r in rows.values()),100)
        for r in rows.values():
            self.assertEqual(len(r['workerSectorCoverage']),11)
            if r['grouped']:
                self.assertIn(r['proposalEntry'],(work.ROOT/r['proposalSelector']['path']).read_text())

    def test_report_cannot_supply_market_receipt(self):
        for k in ('VAL-PRIMARY','VAL-MOS','VAL-RET','RG-UNC'):
            with self.assertRaisesRegex(ValueError,'NATIVE_S4_BINDING_REQUIRED'):
                work.prepare({}, {}, k, {}, [1])

    def test_reject_unrelated_page_or_wrong_issuer(self):
        identity=dict(ticker='BID')
        paper=dict(identity=identity,rubric='GQ-HIST',contract='vn30-wr01-native-input-v1',
                   author='Codex',assessment=dict(refs=['source#page=3']))
        for subject,pages in [(identity,[1]), (dict(ticker='TCB'),[3])]:
            with self.assertRaises(ValueError):
                work.prepare(subject,dict(sha256='source',source='example.pdf'),'GQ-HIST',paper,pages)

    def test_all_saved_annual_outputs(self):
        seen=set()
        for symbol in ('MCH','MSN','BID','SAB','VJC','GAS','HDB','BSR','VRE'):
            i,_,_=life.scope(symbol,'2026-11-30','vn30-20260803-lifecycle-20261130')
            folder=life.home(i)
            for path in (folder/'SCORING').glob('*.json'):
                pkt=work.checked(path)
                body=pkt['payload']
                if 'receipts' not in body:
                    continue
                validation=work.checked(folder/'INPUT_VALIDATION'/(pkt['parent']+'.json'))['payload']
                self.assertEqual(23,len(validation['rows']))
                self.assertIsNone(body['cutoffEffectiveScore'])
                self.assertFalse(body['publicationAuthorized'])
                for k,r in body['receipts'].items():
                    self.assertEqual('PROPOSED_ONLY',r['output']['status'])
                    self.assertEqual(r['outputHash'],work.native.digest_json(r['output']))
                    self.assertEqual(k,r['output']['rubricId'])
                    self.assertEqual(r['source'],validation['rows'][k]['input'])
                    seen.add(k)
        self.assertTrue({'IC-POS','IC-CYCLE','GQ-HIST','FH-LIQ','FH-STRESS','FH-BS'}<=seen)

class CandidateReplay(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import types
        cls.release = work.OUT/'release'
        cls.index = work.read(cls.release/'resume.json')
        cls.candidate = types.ModuleType('isolated_candidate')
        path = cls.release/'vn30_lifecycle.py.candidate'
        exec(compile(path.read_bytes(),str(path),'exec'),cls.candidate.__dict__)

    def test_source_guard(self):
        row = self.index['SAB']
        i = row['identity']
        with self.assertRaisesRegex(ValueError,'CHANGED_SOURCE_REVALIDATION_REQUIRED'):
            self.candidate.annual_resume(i,life.home(i),'0'*64)

    def test_retained_proposals_cannot_release(self):
        self.assertEqual(len(self.index),24)
        numeric=0
        for t,row in self.index.items():
            i=row['identity']
            result=self.candidate.annual_resume(i,life.home(i),row['source'])
            self.assertEqual(i['ticker'],t)
            self.assertFalse(result['closed'] or result['formal'] or
                             result['publicationAuthorized'] or result['researchDisplayEligible'])
            self.assertIsNone(result['cutoffEffectiveScore'])
            numeric+=len(result.get('annualProposals',{}))
        self.assertEqual(numeric,45)

    def test_vcb_history(self):
        import json
        subject=next((life.BASE/'acceptance/resume-20261229/VCB').glob('OWNER-*.json'))
        doc=json.loads(subject.read_bytes())
        self.assertEqual((doc['effectiveResearchScore'],doc['coverage']),(42,100))
        self.assertEqual(self.candidate.HISTORY,life.HISTORY)
