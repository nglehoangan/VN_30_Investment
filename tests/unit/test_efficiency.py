import json
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from tools.maintenance import retained_context as c
from tools.maintenance.efficiency_telemetry import delta, scan


class Maintenance(unittest.TestCase):
    def test_cumulative(self):
        peak=Counter()
        self.assertEqual(sum(delta(peak,dict(input_tokens=n))['input_tokens'] for n in [100,100,50,130]),130)

    def test_redaction_counts(self):
        meta={'payload':{'cwd':str(Path.cwd()),'id':'a'}}
        call={'type':'response_item','payload':{'type':'custom_tool_call','name':'exec','call_id':'1','input':'cat skills/example/SKILL.md'}}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'stream'
            p.write_text('\n'.join(map(json.dumps,[meta,call,call])))
            r=scan([p,p])
            self.assertEqual(r['counts']['toolCalls'],1)
            self.assertEqual(r['counts']['skillReadReferences'],1)
            self.assertNotIn('cat skills',json.dumps(r))

    def test_invalid_scope(self):
        for t in ('ALL','VCB,MBB','*',' VCB'):
            with self.assertRaises(ValueError):
                c.sources(t,'2026-11-30','BANK',c.VERSION)
        with self.assertRaises(ValueError):
            c.sources('VCB','2026-11-29','BANK',c.VERSION)

    def test_receipt(self):
        ctx,files,pins=c.sources('VCB','2026-11-30','BANK',c.VERSION)
        def build():return c.packet(ctx,files,pins,'review','analyst')
        first=build()
        self.assertEqual(first['result']['receipt']['assessedPoints'],42)
        self.assertEqual(first['result']['historical']['CA-DIL']['updateStatus'],'MATERIAL_REVIEW_PENDING')
        self.assertIsNone(first['result']['historical']['CA-PSV']['currentReassessmentPoints'])
        self.assertFalse(any(first['permissions'].values()))
        with tempfile.TemporaryDirectory() as tmp:
            def put():return c.emit(build(),ctx['executionId'],Path(tmp))
            self.assertEqual(put(),first)
            reuse=put()
            self.assertFalse(reuse['authorityReused'])
            (Path(tmp)/ctx['executionId']/reuse['reusedProjection']).write_text('{}')
            with self.assertRaises(ValueError):put()
        with self.assertRaises(ValueError):c.project(files,'FAKE')
        for role in ('analyst','reviewer'):
            for stage,limit in c.BUDGETS.items():
                packet=c.packet(ctx,files,pins,stage,role)
                self.assertLessEqual(len(c.canonical_json(packet).encode())+1,limit)
                if role=='reviewer' or stage=='annual':
                    self.assertNotIn('assessedPoints',str(packet))

    def test_blocker(self):
        x={'results':[{'ticker':k,'blockers':{'x':'missing'}} for k in ('BID','MCH')]}
        r=c.shared_blockers(x)
        self.assertEqual(len(r['groups']),1)
        x['results'][0]['blockers'].clear()
        changed=c.shared_blockers(x)
        self.assertNotEqual(changed['source'],r['source'])
        self.assertEqual(changed['groups'][0]['tickers'],['MCH'])

    def test_material_change_in_isolated_document(self):
        ctx,files,pins=c.sources('HPG','2026-11-30','MATERIALS',c.VERSION)
        before=c.packet(ctx,files,pins,'review','analyst')
        name=next(iter(files))
        change=json.loads(files[name])
        change['limitations']+=' [isolated revision]'
        altered=c.canonical_json(change).encode()
        new=c.packet(ctx,{name:altered},{**pins,name:c.hashlib.sha256(altered).hexdigest()},'review','analyst')
        self.assertNotEqual(before['key'],new['key'])
        self.assertNotEqual(before['result']['limitations'],new['result']['limitations'])
        self.assertEqual(before['result']['rows'],new['result']['rows'])
        self.assertEqual(before['permissions'],new['permissions'])

    def test_annual_first(self):
        ctx,files,pins=c.sources('VCB','2026-11-30','BANK',c.VERSION)
        doc=c.packet(ctx,files,pins,'incremental','analyst')
        self.assertEqual([len(s['rubrics']) for s in doc['result']['steps']],[23,15,15,4])
        self.assertEqual(doc['result']['steps'][0]['kind'],'BASELINE')
        self.assertEqual(doc['result']['steps'][-1]['kind'],'FINAL')
