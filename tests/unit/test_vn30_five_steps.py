import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.scoring import vn30_lifecycle as flow


class Migration(unittest.TestCase):
    def test_checkpoint_and_history(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = flow.run(root)
            self.assertFalse(a['closed'] or a['publicationAuthorized'] or a['missingEvidence'])
            self.assertEqual((a['research'], a['reused']), (42, 0))
            self.assertEqual(flow.run(root), dict(a, reused=5))
            self.assertEqual(len(list(root.glob('*/*.json'))), 5)
            path = next((root / 'SCORING').glob('*.json'))
            data = json.loads(path.read_bytes())['payload']
            self.assertIsNone(data['confirmedCurrentScore'])
            self.assertEqual(len(data['rubrics']), 23)
            self.assertEqual(sum(r['effectivePoints'] for r in data['rubrics']), 42)
            self.assertTrue(any(r['effectivePoints'] == 0 for r in data['rubrics']))
            self.assertEqual({r['id'] for r in data['rubrics'] if r['historicalOrigin']}, {'CA-DIL','CA-PSV'})
            path.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'CHECKPOINT_DRIFT'):
                flow.run(root)
            self.assertEqual(path.read_text(), '{}')

    def test_separation(self):
        c, b, fr, trace, r = flow.collect()
        with self.assertRaises(ValueError):
            flow.review_card(c, dict(r, reviewer='AI_ANALYST'))
        c['rubrics'][0]['effectivePoints'] += 1
        with self.assertRaises(ValueError):
            flow.review_card(c, r)
        rows = flow.validate(c, b, fr, trace)
        refs = [x for v in rows.values() for x in v['observations']]
        self.assertEqual((len(refs), sum(x['nativeExecution'] for x in refs)), (76, 0))
        fr['rows'][1]['pointer'] = fr['rows'][0]['pointer']
        with self.assertRaises(ValueError):
            flow.validate(c,b,fr,trace)

    def test_scope(self):
        args = ['--ticker','VCB','--cutoff','2026-11-30','--universe-version',flow.IDENTITY['universe']]
        for extra in (['--mode','goal'], ['--ticker','VCB'], ['--publish']):
            with self.assertRaises(SystemExit):
                flow.main(args + extra)


class Publication(unittest.TestCase):
    def test_display_scope(self):
        doc = flow.run(None)
        self.assertNotIn('card', doc)
        self.assertFalse(any(doc[k] for k in ('formal','downstreamAllowed','ranking','trading',
                                              'allocation','historicalPitEligible','nativeFinancialExecution')))
        self.assertEqual(doc['effectiveSnapshot']['coverage']['provisionalCurrent']['count'], 21)
        self.assertEqual(doc['effectiveSnapshot']['coverage']['provisional']['count'], 2)
        self.assertEqual(sum(map(len, doc['observationReferences'].values())), 76)
        self.assertIn('S4 share-count', str(doc['limitations']))

    def test_transaction(self):
        import sqlite3
        from unittest.mock import patch
        from contextlib import closing
        doc = flow.run(None)
        with closing(sqlite3.connect(':memory:')) as db:
            with patch.object(flow, 'verify_owner', side_effect=['scope', ValueError('revoked')]):
                with self.assertRaisesRegex(ValueError, 'revoked'):
                    flow.persist(db, doc, 'test')
            self.assertFalse(flow.schema(db))
            with patch.object(flow, 'verify_owner', return_value='scope'):
                flow.persist(db, doc, 'test')
                flow.persist(db, doc, 'test')
                with self.assertRaisesRegex(ValueError, 'HISTORY_CONFLICT'):
                    flow.persist(db, dict(doc,formal=True), 'test')
                self.assertEqual(db.execute('select payload from vn30_research_display_v1').fetchall(),
                                 [(flow.owner.canonical(doc),)])
            with patch.object(flow, 'verify_owner', side_effect=ValueError('expired')):
                with self.assertRaisesRegex(ValueError,'expired'):
                    flow.persist(db, doc, 'test')

    def test_no_signing_when_subject_changes(self):
        from unittest.mock import patch
        doc = flow.run(None)
        with patch.object(flow, 'subject_for', return_value=(Path('unused'), b'raw','expected')), \
             patch.object(flow.owner, 'issue') as sign, patch.object(flow.company, 'open_db') as db:
            with self.assertRaisesRegex(ValueError, 'OWNER_REQUEST_DRIFT'):
                flow.acceptance(doc, None, 'other')
            sign.assert_not_called()
            db.assert_not_called()
