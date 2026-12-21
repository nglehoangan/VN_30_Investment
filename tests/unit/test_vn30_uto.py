"""Isolated DTOs and ephemeral keys. No real operator or production worker is used."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

from tools.scoring import vn30_uto as u
from tools.scoring.vn30_delegation_operator import fixture_key, envelope
from tools.scoring.vn30_uto_vcb import OUT, APPROVED, SUBJECT

START, END = '2020-01-01T00:00:00Z','2090-01-01T00:00:00Z'


class OperatorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.base = Path(cls.scratch.name).resolve()
        cls.private = {role: fixture_key(cls.base/'keys',role,cls.base/(role+'-public.pem'),enroll=True)
                       for role in ('owner','reviewer')}

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store = Path(tmp.name).resolve()
        self.registry = self.store/'registry.json'
        for role in self.private:
            shutil.copy(self.base/(role+'-public.pem'),self.store)
        self.device = dict(platform='darwin',machine='a'*64,accountHash='b'*64)
        self.env = patch.dict(os.environ,{},clear=False)
        self.env.start()
        self.addCleanup(self.env.stop)
        for k in list(os.environ):
            if k.startswith('VN30_'):
                del os.environ[k]
        mocked = patch.object(u,'host',return_value=self.device)
        mocked.start()
        self.addCleanup(mocked.stop)
        self.row = u.profile('codex','mac-executor',self.store,'reviewer',START,END,list(u.ROUTES))
        self.universe,self.ident = u.identity('VCB','2026-11-30',u.sg01.SCOPE[-1])
        self.subject = u.read(OUT/'wr01-VCB-2026-11-30.subject.json')
        self.install()

    def install(self):
        payload = dict(contract=u.shared.TRUST_CONTRACT,active=True,operatorEnrollments=[self.row],
                       reviewers=[dict(id='reviewer',role='INDEPENDENT_CIO',active=True,sectors=['BANK'],
                                  publicKey={'sha256':self.row['reviewerKeySha256']})])
        signed = envelope(payload,self.private['owner'])
        signed.pop('sha256')
        self.registry.write_text(json.dumps(signed))
        os.environ.update(VN30_OWNER_PUBLIC_KEY=str(self.store/'owner-public.pem'),
                          VN30_OWNER_PUBLIC_KEY_SHA256=self.row['ownerKeySha256'],
                          VN30_SHARED_TRUST_REGISTRY=str(self.registry),
                          VN30_SHARED_TRUST_SHA256=u.sha256_file(self.registry),
                          VN30_UTO_EXECUTOR=self.row['id'],VN30_UTO_PROVIDER=self.row['provider'])

    def standing_grant(self):
        b = u.intake(self.universe,self.ident,self.subject)
        policy = {k:b[k] for k in ('securityId','worker','methodologyPinsHash','analyst','reviewer')}
        policy.update(through=b['cutoff'],sourcePolicies=[b['sourcePolicyHash']],
                      reviewerKeyHash=self.row['reviewerKeySha256'])
        grant=dict(contract=u.standing.CONTRACT,id='isolated-test',executor=self.row['id'],
                   ownerAuthorizationReference='TEST_ONLY',acceptanceCriteriaVersion=u.standing.CRITERIA,
                   scope=dict(ticker='VCB',cutoff=b['cutoff'],sector='BANK',universe=self.universe.pin,
                              purpose='RETROSPECTIVE_RESEARCH',environment='ISOLATED_RESEARCH'),
                   allowedOperations=['RESEARCH_EVALUATE_ISOLATED'],forbiddenOperations=['PUBLICATION'],
                   methodologyVersions=[b['methodology']],revoked=False,maximumRetries=0,
                   materialChangePolicy='EXACT_SUBJECT_REVALIDATION_REQUIRED',validFrom=START,
                   expiresAt=END,research=policy)
        op = u.OperatorStore(self.store)
        op.path('wr01-VCB-2026-11-30','subject').write_text(json.dumps(self.subject))
        op.issue(grant,self.private['owner'])
        return op

    def test_signed_enrollment_and_reuse(self):
        self.assertEqual(u.enroll('codex')[1],self.row)
        op = self.standing_grant()
        def query():
            return u.resolve('codex','wr01',self.ident,self.universe,subject=self.subject)
        one = query()
        self.assertEqual(one['status'],'NATIVE_WR01_SELECTED')
        self.assertEqual(one,query())
        self.assertFalse(one['productionAuthorized'])
        op.revoke('isolated-test', self.private['owner'],'test')
        with self.assertRaisesRegex(ValueError,'AUTHORITY_UNAVAILABLE'):
            query()

    def test_wrong_provider_host_and_executor(self):
        with self.assertRaises(ValueError):
            u.enroll('github-copilot')
        with patch.object(u,'host',return_value=dict(self.device,machine='f'*64)):
            with self.assertRaises(ValueError):
                u.enroll('codex')
        os.environ['VN30_DELEGATION_EXECUTOR']='not-enrolled'
        with self.assertRaises(ValueError):
            u.enroll('codex')

    def test_signed_windows_profile_contract_only(self):
        with patch.object(u,'host',return_value=dict(self.device,platform='win32')):
            self.row = u.profile('github-copilot','win-executor',self.store,'reviewer',START,END,['research'])
            self.install()
            self.assertEqual(u.enroll('github-copilot')[1]['id'],'win-executor')
            with self.assertRaises(ValueError):
                u.resolve('github-copilot','publication',self.ident,self.universe)

    def test_expired_and_revoked(self):
        self.row['expiresAt']='2021-01-01T00:00:00Z'
        self.install()
        with self.assertRaisesRegex(ValueError,'EXPIRED'):
            u.enroll('codex')
        self.row['expiresAt']=END
        self.install()
        (self.store/'mac-executor.revoked.json').touch()
        with self.assertRaisesRegex(ValueError,'REVOKED'):
            u.enroll('codex')

    def test_untrusted_signature(self):
        record = u.read(self.registry)
        record['signature']=envelope(record['payload'],self.private['reviewer'])['signature']
        self.registry.write_text(json.dumps(record))
        os.environ['VN30_SHARED_TRUST_SHA256']=u.sha256_file(self.registry)
        with self.assertRaisesRegex(ValueError,'INVALID_OWNER_PROVENANCE'):
            u.enroll('codex')

    def test_distinct_reviewer(self):
        shutil.copy(self.store/'owner-public.pem', self.store/'reviewer-public.pem')
        with self.assertRaisesRegex(ValueError,'DISTINCT_KEYS'):
            u.enroll('codex')

    def test_issuer_cutoff_and_freeze_substitution(self):
        for k,v in [('ticker','ACB'),('cutoff','2026-11-29'),('securityId','another')]:
            with self.assertRaises(ValueError):
                u.resolve('codex','wr01',dict(self.ident,**{k:v}),self.universe,subject=self.subject)
        bad = dict(self.subject,freeze=dict(self.subject['freeze'],sha256='0'*64))
        with self.assertRaises(ValueError):
            u.intake(self.universe,self.ident,bad)

    def test_no_implicit_production(self):
        with patch.object(u.vn30_lifecycle,'main') as dispatch:
            for name in ['ranking','decision','portfolio_review','dca_review','post_trade_reconciliation']:
                self.assertEqual(u.resolve('codex',name,self.ident,self.universe)['status'],'NO_PRODUCTION_DISPATCH')
            with self.assertRaises(ValueError):
                u.resolve('codex','formal_scoring',self.ident,self.universe,delegation={})
            dispatch.assert_not_called()

    def test_native_release_signature_and_resume_boundary(self):
        self.standing_grant()
        with patch.object(u.sg01,'REVIEWER',self.row['reviewerKeySha256']):
            subject = u.sg01.candidate(self.ident)
            signed = dict(payload=subject,**{r+'Signature':envelope(subject,key)['signature']
                                           for r,key in self.private.items()})
            path = self.store / subject['operatorRecord']
            path.write_text(json.dumps(signed))
            with patch.dict(os.environ,VN30_OPERATOR_STORE=str(self.store)):
                self.assertTrue(u.sg01.registered(subject))
                signed['reviewerSignature']=signed['ownerSignature']
                path.write_text(json.dumps(signed))
                with self.assertRaises(ValueError):
                    u.sg01.registered(subject)
        self.assertNotIn('VN30_OPERATOR_STORE',os.environ)

    def test_unchanged_decision_no_dispatch(self):
        self.assertEqual(u.sha256_file(SUBJECT),APPROVED)
        os.environ.pop('VN30_UTO_EXECUTOR')
        with patch.object(u.subprocess,'run',side_effect=AssertionError('unexpected dispatch')):
            a = u.resume('codex')
            self.assertFalse(a['repeatOwnerApprovalRequired'])
            self.assertEqual(a['status'],'BLOCKED')
            self.assertEqual(a['approvedSubject'],APPROVED)

    def test_routine_discovery_is_not_formal_authority(self):
        for workflow in ['research','evidence_preparation','incremental_scoring',
                         'company_assessment','formal_scoring','publication']:
            result = u.resolve('codex',workflow,self.ident,self.universe)
            self.assertEqual(result['status'],'NATIVE_AUTHORITY_REQUIRED')
            self.assertFalse(result['productionAuthorized'])

    def test_interrupted_handoff_rechecks_before_dispatch(self):
        status = dict(status='READY_FOR_NATIVE_HANDOFF', executor=self.row['id'])
        with (patch.object(u,'vcb_preflight',side_effect=[status,dict(status,status='BLOCKED')]),
              patch.object(u,'enroll',return_value=(u.OperatorStore(self.store),self.row,{})),
              patch.object(u.subprocess,'run') as run):
            with self.assertRaisesRegex(ValueError,'HANDOFF_CHANGED'):
                u.resume('codex')
            run.assert_not_called()

    def test_fixture_store_cannot_enter_production(self):
        status = dict(status='READY_FOR_NATIVE_HANDOFF', executor=self.row['id'])
        with (patch.object(u,'vcb_preflight',return_value=status),
              patch.object(u,'enroll',return_value=(u.OperatorStore(self.store),self.row,{})),
              patch.object(u.subprocess,'run') as run):
            with self.assertRaisesRegex(ValueError,'TEMP_STORE_DENIED'):
                u.resume('codex')
            run.assert_not_called()

    def test_personal_approval_does_not_convert_to_rsa(self):
        with self.assertRaisesRegex(ValueError,'PERSONAL_ANCHOR'):
            u.personal_receipt('unknown','unknown','REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS',
                               self.row['ownerKeySha256'])

    def test_multiple_tickers_denied(self):
        for ticker in ('ALL','*','VCB,ACB',['VCB']):
            with self.assertRaises((ValueError,TypeError)):
                u.identity(ticker,'2026-11-30',u.sg01.SCOPE[-1])

    def test_grant_does_not_follow_changed_subject(self):
        self.standing_grant()
        other = dict(self.subject,reviewer='different person')
        with self.assertRaisesRegex(ValueError,'SUBJECT_NOT_INSTALLED'):
            u.resolve('codex','wr01',self.ident,self.universe,subject=other)
        with self.assertRaisesRegex(ValueError,'PROVIDER'):
            u.resolve('codex','wr01',self.ident,self.universe,subject=dict(self.subject,analyst='GitHub Copilot'))

    def test_repeated_pilot_checks_do_not_change_registered_files(self):
        from tools.scoring import vn30_snapshot_release as snapshots
        paths = [SUBJECT, OUT/'VCB_WR01_FREEZE_V2.json',u.ROOT/'tools/scoring/vn30-score-routes.json']
        paths += [p for p in (snapshots.PRODUCTION,snapshots.production_entry_path('MBB')) if p.exists()]
        before = [u.sha256_file(p) for p in paths]
        os.environ.pop('VN30_UTO_PROVIDER')
        self.assertEqual(u.vcb_preflight('codex'),u.vcb_preflight('codex'))
        self.assertEqual(before,[u.sha256_file(p) for p in paths])

    def test_assemble_detached_without_installing(self):
        from tools.scoring import vn30_uto_vcb as pilot
        subject = self.store / 'isolated.json'
        with patch.object(u.sg01,'REVIEWER',self.row['reviewerKeySha256']):
            payload = u.sg01.candidate(self.ident)
            subject.write_bytes(u.canonical_json(payload).encode())
            proof = {}
            for role,key in self.private.items():
                proof[role] = self.store / (role+'.sig')
                proof[role].write_bytes(bytes.fromhex(envelope(payload,key)['signature']))
            with (patch.object(pilot,'SUBJECT',subject),patch.object(pilot,'APPROVED',u.sha256_file(subject))):
                one = u.release_envelope('codex',proof['owner'],proof['reviewer'])
                self.assertEqual(one['payload'],payload)
                self.assertFalse((self.store/payload['operatorRecord']).exists())
                with self.assertRaises(ValueError):
                    u.release_envelope('codex',proof['owner'],proof['owner'])

    def test_no_registration_when_approval_bytes_change(self):
        from tools.scoring import vn30_uto_vcb as pilot
        wrong = self.store / 'wrong.json'
        wrong.write_bytes(SUBJECT.read_bytes()+b' ')
        with patch.object(pilot,'SUBJECT',wrong):
            with self.assertRaisesRegex(ValueError,'BASELINE_CHANGED'):
                u.vcb_preflight('codex')
