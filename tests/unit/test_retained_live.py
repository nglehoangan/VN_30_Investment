"""Read-only integration tests, no registered worker invoked."""
import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.maintenance import retained_context as c
import runtime


class Presentation(unittest.TestCase):
    def test_cli(self):
        for ticker,sector in [('VCB','BANK'),('MBB','BANK'),('HPG','MATERIALS')]:
            args=['context','--ticker',ticker,'--sector',sector,'--cutoff','2026-11-30','--universe-version',c.VERSION]
            with tempfile.TemporaryDirectory() as d:
                original=c.emit
                def capture(doc,execution_id,store):
                    return original(doc,execution_id,Path(d))
                with patch.object(c,'emit',side_effect=capture):
                    for repeat in [False,True]:
                        with contextlib.redirect_stdout(io.StringIO()) as buf:
                            self.assertEqual(runtime.main(args+['--stage','review']),0)
                        x=json.loads(buf.getvalue())
                        self.assertEqual('reusedProjection' in x,repeat)
                        if not repeat:
                            self.assertFalse(any(x['permissions'].values()))
                            self.assertEqual(len(x['result']['rows']),23)

    def test_input_change(self):
        ctx,f,p=c.sources('HPG','2026-11-30','MATERIALS',c.VERSION)
        a=c.packet(ctx,f,p,'annual','analyst')
        alt=dict(p);alt[next(iter(p))]='0'*64
        self.assertNotEqual(c.packet(ctx,f,alt,'annual','analyst')['key'],a['key'])
        self.assertNotIn('yearChanges',a['result'])

    def test_large(self):
        for body in [b'x'*200000, b'{"points":0,"rows":[1],"reason":"secret text"}', b'{"points":null}', b'\xff\xfe',b'{"rows":']:
            view=c.field_projection(body,'local')
            self.assertLess(len(json.dumps(view)),512)
            self.assertNotIn('secret text',str(view))
            if b':0' in body:self.assertEqual(view['points'],0)
            if b'null' in body:self.assertIsNone(view['points'])
            self.assertNotIn('points',c.field_projection(body,'local',reviewer=True))

    def test_wrong_file(self):
        ctx,_,_=c.sources('VCB','2026-11-30','BANK',c.VERSION)
        for path in ['../foreign.json','/tmp/key.json','example.pem']:
            with self.assertRaises(ValueError):c.summary(ctx,'analyst',Path(path))
        self.assertEqual(c.summary(ctx,'analyst',Path('VCB_FR_PLAN_RECEIPT.json'))['checkpointsCount'],4)

    def test_identity(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(runtime.main(['context','--ticker','VCB','--ticker','MBB','--sector','BANK',
                              '--cutoff','2026-11-30','--universe-version',c.VERSION]),1)
