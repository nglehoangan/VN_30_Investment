import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'skills/vn30-rollout-orchestrator/scripts'))
import capital_inputs as ca

VERSION='vn30-20260803-lifecycle-20261130'


class CapitalAcquisition(unittest.TestCase):
    def test_exclusive_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'new'
            ca.pdf.install(p,b'original')
            with self.assertRaises(FileExistsError):
                ca.pdf.install(p,b'other')
            self.assertEqual(p.read_bytes(),b'original')

    def test_conflict_no_replacement(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            name='data/manual-download/VCB/file.pdf'
            ca.pdf.install(root/name,b'%PDF-A')
            expected=ca.pdf.sha(b'%PDF-B')
            row,=ca.pdf.reconcile(root,'VCB',[],[dict(pdfPaths=[name],sourceHash=expected)],[],None,True)
            self.assertEqual(row['verified'],[])
            self.assertIn('conflict',row['attempts'][0])
            self.assertEqual((root/name).read_bytes(),b'%PDF-A')

    def test_cross_scope(self):
        with self.assertRaises(ValueError):
            ca.pdf.reconcile(ROOT,'VCB',[],[dict(pdfPaths=['../escape.pdf'],sourceHash='a'*64)],[],None)

    def test_ticker(self):
        with self.assertRaises(ValueError):
            ca.prepare(dict(ticker='ALL',referenceDate='2026-11-30',purpose='RETROSPECTIVE_RESEARCH',
                            skill=ca.SKILL),ca.Universe(VERSION))

    def test_incomplete_treasury(self):
        self.assertIsNone(ca.transport.treasury_page(b'[]','VCB',1,20)[1])
        for body in (b'',b'[]',b'[{"StockCode":"VCB","TotalRecord":25}]'):
            with self.assertRaises(ValueError):
                ca.transport.treasury_page(body,'VCB',2,20)

    def test_unknown_is_not_zero(self):
        display=ca.module('../scripts','lib/manual_display.py')
        self.assertEqual(display.normalize_number('0'),('0','ZERO'))
        self.assertIsNone(display.normalize_number('-')[0])

    def test_retained_universe(self):
        u=ca.Universe(VERSION)
        for ticker in ['VCB','ACB','TCB','MBB']:
            with self.subTest(ticker=ticker):
                ctx=ca.prepare(dict(ticker=ticker,referenceDate='2026-11-30',skill=ca.SKILL,
                                    purpose='RETROSPECTIVE_RESEARCH'),u)
                self.assertFalse(any(ctx['permissions'].values()))
                path=ROOT/f'data/manual-extracted-api/{ticker}.json'
                if not path.exists():
                    self.skipTest('local retained evidence absent')
                data=ca.require_input_identity(ctx,json.loads(path.read_bytes()))
                rows=ca.cells(data,'2026-11-30')
                self.assertTrue(rows)
                self.assertTrue(all(r['period']<'2026' for r in rows))
                self.assertFalse(ca.snapshots(ROOT,ticker,'2026-11-30')['outstandingVerified'])

    def test_goal_capital_evidence(self):
        from tools.scoring.vn30_goal_sources import capital_evidence
        u=ca.Universe(VERSION)
        symbol='VCB'
        identity=dict(u.eligible(symbol,'2026-11-30'),cutoff='2026-11-30',universe=u.pin)
        with tempfile.TemporaryDirectory() as tmp:
            store=Path(tmp).resolve()
            result=capital_evidence(identity,u,store,None)
            self.assertFalse(result['admitted'])
            self.assertEqual(result['sha256'],ca.pdf.sha(Path(result['path']).read_bytes()))
            self.assertTrue(any(x['capability']=='formal promotion' and
                                x['status']=='AUTHORIZATION_BLOCKED' for x in result['receipts']))
            with self.assertRaisesRegex(ValueError,'CAPITAL_EVIDENCE_SCOPE'):
                capital_evidence(dict(identity,securityId='other'),u,store,None)

    def test_goal_dispatch_retained_only(self):
        from types import SimpleNamespace
        from tools.scoring.vn30_goal import run_goal
        u=ca.Universe(VERSION)
        cutoff='2026-11-30'
        with tempfile.TemporaryDirectory() as tmp:
            args=SimpleNamespace(store=tmp, target_stage='acquire', acquisition_start=None)
            result=run_goal(args=args,universe=u,member=u.eligible('ACB',cutoff),
                            symbol='ACB',cutoff=cutoff,handoff=None)
            stage=result['operations']['capital_inputs']
            self.assertEqual(stage['status'],'COMPLETED')
            self.assertFalse(stage['admitted'])
            self.assertTrue(any(r['capability']=='TCBS-5.11' for r in stage['receipts']))
            for row in result['operations']['corporate_actions']['attempts'].values():
                self.assertEqual(row['capabilityStatus'],'NOT_INVOKED_INELIGIBLE')
