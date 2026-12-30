import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.scoring import vn30_lifecycle as flow



from unittest.mock import patch
VERSION='vn30-20260803-lifecycle-20261130'
DATE='2026-11-30'


def saved():
    with flow.closing(flow.company.open_db(flow.PRODUCTION)) as db:
        return json.loads(db.execute('select payload from vn30_research_display_v1 where id=?',
            (next(x['id'] for x in flow.HISTORY.values() if x['kind']=='research'),)).fetchone()[0])


class Migration(unittest.TestCase):
    def test_checkpoint_and_history(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            ident,_,_=flow.scope('BID',DATE,VERSION)
            self.assertEqual(ident['sector'],'BANK')
            self.assertEqual(flow.home(ident).relative_to(flow.BASE).parts,('issuers','BID',DATE,VERSION))
            self.assertEqual(flow.route('BID'),'/company-assessment/BID')
            key=flow.record(root,flow.STEPS[0],'initial',ident)
            self.assertEqual(flow.record(root,flow.STEPS[0],'initial',ident),key)
            path=root/flow.STEPS[0]/(key+'.json')
            path.write_text('{}')
            with self.assertRaisesRegex(ValueError,'CHECKPOINT_DRIFT'):
                flow.record(root,flow.STEPS[0],'initial',ident)

    def test_fixture_no_dispatch(self):
        with TemporaryDirectory() as tmp, patch.object(flow,'BASE',Path(tmp).resolve()), patch.object(flow,'read_display',return_value=None), patch.object(flow,'run_financial_research') as worker, patch.object(flow,'RELEASE_DIR',Path(tmp)):
            self.assertEqual(flow.run('BID',DATE,VERSION)['blockers'],['SHARED_RELEASE_NOT_ACTIVATED'])
            worker.assert_not_called()

    def test_fixture_acquisition_boundary(self):
        with TemporaryDirectory() as tmp, patch.object(flow,'BASE',Path(tmp).resolve()), \
                patch.object(flow,'publication',return_value=None), patch.object(flow,'read_display',return_value=None), \
                patch.object(flow,'require_release'), patch.object(flow,'retained',return_value={}), \
                patch.object(flow,'run_financial_research') as worker:
            root=Path(tmp).resolve()
            (root/'approval-id').touch()
            with patch.object(flow,'RELEASE_DIR',root),patch.object(flow,'ROOT',root):
                result=flow.run('BID',DATE,VERSION)
            self.assertEqual(result['step'],'INPUT_VALIDATION')
            self.assertEqual(result['blockers'],['FR_NATIVE_BUNDLE_REQUIRED'])
            worker.assert_not_called()

    def test_separation(self):
        doc=saved()
        card=doc['effectiveSnapshot']
        self.assertEqual(sum(r['effectivePoints'] for r in card['rubrics']),42)
        self.assertTrue(any(r['effectivePoints']==0 for r in card['rubrics']))
        self.assertEqual({r['id'] for r in card['rubrics'] if r['historicalOrigin']},{'CA-DIL','CA-PSV'})
        self.assertEqual(len(flow.scoring_roles(flow.POLICY)),5)
        self.assertNotEqual(*flow.POLICY['roles'][2:4])
        self.assertFalse(flow.envelope('research',doc)['eligibility']['formal'])

    def test_archive_expiry_and_revocation(self):
        doc=saved()
        key,link=next((k,x) for k,x in flow.HISTORY.items() if x['kind']=='research')
        closure=json.loads((flow.ROOT/link['closure']['path']).read_bytes())['payload']
        sub=json.loads((flow.ROOT/link['subject']).read_bytes())
        proof=dict(contract=flow.owner.CONTRACT,approvalId=closure['approval'],subjectSha256=key,
                   publicKeySha256=flow.PRODUCTION_KEY,subject=sub,approvedAt='2026-12-30T08:30:00Z')
        with patch.object(flow.owner,'verify_record',return_value=proof), patch.object(flow.owner,'now',return_value=flow.owner.instant('2027-02-01T00:00:00Z')), patch.object(flow,'require_release') as policy:
            flow.archive_authority(doc,closure['approval'],key,link)
            policy.assert_called_once()
            with patch('os.path.lexists',return_value=True),self.assertRaisesRegex(ValueError,'REVOKED'):
                flow.archive_authority(doc,closure['approval'],key,link)
            with self.assertRaisesRegex(ValueError,'INVALID_DISPLAY'):
                flow.archive_authority(dict(doc,formal=True),closure['approval'],key,link)

    def test_scope(self):
        args = ['--ticker','VCB','--cutoff','2026-11-30','--universe-version',VERSION]
        for extra in (['--mode','goal'], ['--ticker','VCB'], ['--publish']):
            with self.assertRaises(SystemExit):
                flow.main(args + extra)


class Publication(unittest.TestCase):
    def test_display_scope(self):
        doc = saved()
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
        doc = saved()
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
        doc = saved()
        with patch.object(flow,'require_release'), patch.object(flow, 'subject_for', return_value=(Path('unused'), b'raw','expected')), \
             patch.object(flow.owner, 'issue') as sign, patch.object(flow.company, 'open_db') as db:
            with self.assertRaisesRegex(ValueError, 'OWNER_REQUEST_DRIFT'):
                flow.acceptance(doc, None, 'other')
            sign.assert_not_called()
            db.assert_not_called()
