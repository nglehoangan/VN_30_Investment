import json
from copy import deepcopy
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from control import Universe, Rollout, Worker, prepare, ticker, read, atomic, require_input_identity, digest

from runtime import prepare_research

VERSION = 'vn30-20260803-reviewed-20261115'
SKILL = 'equity-s1-s5-assessment'


def request(symbol='VNM', sector='INDUSTRIAL'):
    return dict(ticker=symbol, skill=SKILL, referenceDate='2026-10-30',
                purpose='RETROSPECTIVE_RESEARCH', sector=sector)


def response(job, status='COMPLETED'):
    return dict(ticker=job['request']['ticker'], executionId=job['executionId'], status=status,
                evidence=[{'subjectTicker': job['request']['ticker'], 'kind': 'SYNTHETIC_TEST_ONLY'}])


class RolloutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.universe = Universe(VERSION)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.rollout = Rollout(self.temp.name, self.universe)

    def tearDown(self): self.temp.cleanup()

    def test_bank_catalog_candidate_preserves_income_period_and_reserve_operands(self):
        from tools.scoring.vn30_issuer_preparation import bank_catalog_candidates

        cell = dict(unit='MILLION_VND', attribution='CONSOLIDATED', pdfPage=6,
                    caption='Reported statement caption', value='0')
        cells = {
            'income': {**cell, 'period': '2026-01-01/2026-09-30'},
            'general': {**cell, 'period': '2026-09-30'},
        }
        candidates = bank_catalog_candidates(cells, {
            'NET_INCOME': 'income', 'BANK_RESERVE_GENERAL': 'general',
        })
        self.assertEqual([(row['concept'], row['start'], row['native']) for row in candidates],
                         [('BANK_RESERVE_GENERAL', '2026-09-30', '0'),
                          ('NET_INCOME', '2026-01-01', '0')])
        with self.assertRaisesRegex(ValueError, 'BANK_MAPPING_CONCEPT_OUT_OF_SCOPE'):
            bank_catalog_candidates(cells, {'BANK_LOAN_LOSS_RESERVES': 'general'})
        cells['income']['attribution'] = 'PARENT_ATTRIBUTABLE_IN_CONSOLIDATED_REPORT'
        with self.assertRaisesRegex(ValueError, 'BANK_CATALOG_CANDIDATE_DIMENSIONS'):
            bank_catalog_candidates(cells, {'NET_INCOME': 'income'})

    def test_bank_readiness_reuses_checkpoint_and_keeps_authority_separate(self):
        from runtime import SG01_CONTRACT
        from control import pinned
        from tools.scoring.vn30_issuer_preparation import checkpoint_bank, prepare_bank

        universe = Universe('vn30-20260803-lifecycle-20261130')
        policy = json.loads(pinned(ROOT, SG01_CONTRACT))
        mbb = prepare({**request('MBB', 'BANK'), 'referenceDate': '2026-11-30'}, universe)
        acb = prepare({**request('ACB', 'BANK'), 'referenceDate': '2026-11-30'}, universe)
        with tempfile.TemporaryDirectory() as store:
            first = checkpoint_bank(mbb, policy, store, universe)
            path = Path(first['checkpoint'])
            modified = path.stat().st_mtime_ns
            self.assertEqual(first, checkpoint_bank(mbb, policy, store, universe))
            self.assertEqual(path.stat().st_mtime_ns, modified)
            packet = read(path)
            self.assertEqual(set(packet['rubrics']), set(policy['wr01']['rubrics']))
            self.assertEqual(packet['freezeReview']['qualifiedSources'], {})
            self.assertEqual(first['approvalSubjects'], [])
            self.assertEqual(first['workersInvoked'], 0)
            self.assertEqual(prepare_bank(acb, policy)['rubrics'], packet['rubrics'])
            wrong_sector = prepare({**request('FPT', 'BANK'), 'referenceDate': '2026-11-30'}, universe)
            with self.assertRaisesRegex(ValueError, 'BANK_SECTOR_REFERENCE_MISMATCH'):
                prepare_bank(wrong_sector, policy)
            path.write_text('{}')
            with self.assertRaisesRegex(ValueError, 'IMMUTABLE_EXECUTION_OUTPUT_CONFLICT'):
                checkpoint_bank(mbb, policy, store, universe)

    def test_sg01_prepares_all_mbb_rows_without_grant_or_ticker_override(self):
        universe = Universe('vn30-20260803-lifecycle-20261130')
        raw = {**request('MBB', 'BANK'), 'referenceDate': '2026-11-30',
               'parameters': {'validationMode': 'SG01_SCOPE_PLAN'}}
        plan = prepare_research(raw, universe)
        scope = plan['request']['sg01ScopePlan']
        self.assertEqual(plan, prepare_research(raw, universe))
        self.assertEqual(len(set(scope['rubrics'])), 23)
        self.assertEqual(scope['status'], 'BLOCKED')
        self.assertIsNone(scope['approvalSubject'])
        self.assertFalse(any(plan['permissions'].values()))
        self.assertFalse(scope['authorityGranted'])
        for edit in ({'ticker': 'ACB'}, {'referenceDate': '2026-11-27'},
                     {'purpose': 'CURRENT_FORMAL_VALUATION'},
                     {'parameters': {**raw['parameters'], 'methodology': 'WP6-v2'}}):
            with self.subTest(edit=edit), self.assertRaisesRegex(ValueError, 'SG01_EXACT_PLANNING_SCOPE_REQUIRED'):
                prepare_research({**raw, **edit}, universe)

    def test_all_execution_skill_contexts_require_one_ticker(self):
        for skill in ('equity-s1-s5-assessment', 'vn30-market-price-corporate-actions', 'fetch-cafef-price-history', 'fetch-vietstock-dividend-pdfs', 'read-pdf-json-first'):
            raw = {**request(), 'skill': skill}
            prepared = prepare(raw, self.universe)
            self.assertEqual(prepared['request']['ticker'], 'VNM')
            self.assertFalse(any(prepared['permissions'].values()))
            for value in (None, '', [], ['VNM'], ['VNM', 'FPT'], 'ALL', 'all', 'VN30', '*', 'V*', '?', '%', 'VNM,FPT', 'VNM FPT', 'VNM/FPT', '../VNM', 'ＶＮＭ'):
                with self.subTest(skill=skill, value=value), self.assertRaises(ValueError):
                    prepare({**raw, 'ticker': value}, self.universe)

    def test_missing_plural_or_hidden_batch_scope_rejected(self):
        for raw in ({k:v for k,v in request().items() if k!='ticker'}, {**request(), 'tickers':['FPT']}, {**request(), 'parameters':{'symbols':['VNM','FPT']}}):
            with self.assertRaises(ValueError): prepare(raw, self.universe)

    def test_version_dates_security_and_exchange_checked(self):
        self.assertEqual(prepare({**request(), 'ticker':'vnm'}, self.universe)['request']['ticker'], 'VNM')
        for raw in ({**request(), 'ticker':'ZZZ'}, {**request(), 'referenceDate':'2026-08-02'}, {**request(), 'referenceDate':'2026-11-18'}, {**request(), 'exchange':'HNX'}):
            with self.assertRaises(ValueError): prepare(raw, self.universe)
        with self.assertRaises(ValueError): Universe('invented-version')
        synthetic=deepcopy(self.universe);synthetic.intervals['VNM']['effectiveTo']='2026-10-30'
        self.assertEqual(synthetic.eligible('VNM','2026-10-29')['ticker'],'VNM')
        with self.assertRaisesRegex(ValueError,'EFFECTIVE_INTERVAL'):synthetic.eligible('VNM','2026-10-30')

    def test_universe_inventory_is_read_only_not_execution_readiness(self):
        report = self.universe.inventory('2026-10-30')
        self.assertEqual(len(report['rows']),30)
        self.assertTrue(all(r['status']=='REFERENCE_DATE_ELIGIBLE' for r in report['rows']))
        self.assertFalse(list(Path(self.temp.name).iterdir()))
        self.assertEqual(report['executionReadiness'],'NOT_INFERRED_FROM_MEMBERSHIP')
        self.assertTrue(all(r['status']=='UNVERIFIED' for r in self.universe.inventory('2026-11-18')['rows']))

    def test_sector_not_defaulted_or_transferred_from_vnm(self):
        for symbol, sector in [('ACB','BANK'),('FPT','TECHNOLOGY'),('VNM','INDUSTRIAL')]:
            self.assertEqual(prepare(request(symbol,sector),self.universe)['request']['sector'],sector)
        for sector in (None,'BANKING','UNKNOWN'):
            with self.assertRaises(ValueError):prepare(request('ACB',sector),self.universe)

    def test_rg_risk_prepare_binds_only_the_isolated_version(self):
        params = {'rubric': 'RG-RISK', 'validationMode': 'ISOLATED_CANDIDATE'}
        for symbol, sector, mapping in [('VNM', 'RETAIL', 'CONSUMER'), ('ACB', 'BANK', 'BANK'),
                                        ('FPT', 'TECHNOLOGY', 'TECHNOLOGY')]:
            raw = {**request(symbol, sector), 'parameters': params}
            result = prepare_research(raw, self.universe)
            self.assertEqual(result, prepare_research(raw, self.universe))
            selected = result['request']['researchMethodology']
            self.assertEqual(selected['sector'], mapping)
            self.assertEqual(selected['id'], 'wp6-risk-governance-research-v2.0.0')
            self.assertEqual(result['operationKey'], digest(result['request']))
            self.assertFalse(any(result['permissions'].values()))
            with self.assertRaisesRegex(ValueError, 'RG_RISK_METHODOLOGY_UNAVAILABLE'):
                prepare_research({**raw, 'parameters': {'rubric': 'RG-RISK'}}, self.universe)
            with self.assertRaisesRegex(ValueError, 'RG_RISK_VERSION_OR_SECTOR_UNAVAILABLE'):
                prepare_research({**raw, 'parameters': {**params, 'methodology': 'old'}}, self.universe)

    def test_other_ticker_authority_or_input_cannot_be_reused(self):
        for kind in ('SOURCE','ASSESSMENT','DEPLOYMENT','PUBLICATION'):
            raw={**request('FPT','TECHNOLOGY'),'bindings':[dict(kind=kind,subjectTicker='VNM',reference='VNM receipt',sha256='a'*64)]}
            with self.assertRaisesRegex(ValueError,'CROSS_TICKER'):prepare(raw,self.universe)
        context=prepare(request('FPT','TECHNOLOGY'),self.universe)
        with self.assertRaisesRegex(ValueError,'CROSS_TICKER_INPUT'):require_input_identity(context,{'ticker':'VNM'})
        with self.assertRaises(ValueError):require_input_identity(context,{'ticker':'FPT','cutoff':'2026-11-01'})

    def test_queue_invokes_only_one_ticker_per_call_in_order(self):
        queue=self.rollout.plan([request(),request('FPT','TECHNOLOGY'),request('ACB','BANK')]);calls=[]
        def work(job,checkpoint):
            self.assertIsInstance(job['request']['ticker'],str)
            calls.append(job['request']['ticker']);checkpoint('fixture-step',{'source':'SYNTHETIC_TEST_ONLY'})
            return response(job)
        worker=Worker(SKILL,work,'IDEMPOTENT')
        for expected in (['VNM'],['VNM','FPT'],['VNM','FPT','ACB']):
            self.rollout.run_next(queue,worker);self.assertEqual(calls,expected)
        self.assertIsNone(self.rollout.run_next(queue,worker))
        jobs=self.rollout.status(queue)['jobs'];self.assertEqual(len({j['executionId'] for j in jobs}),3)
        for job in self.rollout.jobs(queue):
            self.assertTrue((self.rollout.home(job)/'attempt-0001/checkpoint-0001.json').exists())

    def test_non_unit_concurrency_and_overlapping_dispatch_rejected(self):
        for value in (0,2,True,'1',None):
            with self.assertRaises(ValueError):Rollout(self.temp.name,self.universe,value)
        q=self.rollout.plan([request()]);called=[]
        with self.rollout.lock(),self.assertRaisesRegex(ValueError,'ROLLOUT_BUSY'):
            self.rollout.run_next(q,Worker(SKILL,lambda j,c:called.append(j)))
        self.assertEqual(called,[])

    def test_failure_does_not_modify_completed_ticker_and_remaining_queue_continues(self):
        q=self.rollout.plan([request(),request('FPT','TECHNOLOGY'),request('ACB','BANK')]);calls=[]
        def work(job,checkpoint):
            calls.append(job['request']['ticker'])
            if job['request']['ticker']=='FPT':raise RuntimeError('synthetic failure')
            return response(job)
        worker=Worker(SKILL,work,'IDEMPOTENT');first=self.rollout.run_next(q,worker)
        home=self.rollout.home(self.rollout.jobs(q)[0]);saved={str(p):p.read_bytes() for p in home.rglob('*') if p.is_file()}
        self.assertEqual(self.rollout.run_next(q,worker)['status'],'FAILED')
        self.assertEqual(self.rollout.run_next(q,worker)['ticker'],'ACB')
        self.assertEqual(saved,{str(p):p.read_bytes() for p in home.rglob('*') if p.is_file()})
        self.assertEqual(self.rollout.run_next(q,worker,retry_ticker='VNM'),first)
        self.assertEqual(calls,['VNM','FPT','ACB'])

    def test_explicit_safe_retry_uses_same_operation_key_and_preserves_attempts(self):
        q=self.rollout.plan([request()]);effects=set();keys=[]
        def work(job,checkpoint):
            keys.append(job['operationKey']);effects.add(job['operationKey'])
            if len(keys)==1:raise ValueError('SYNTHETIC_RETRY')
            return response(job)
        worker=Worker(SKILL,work,'IDEMPOTENT');self.rollout.run_next(q,worker)
        result=self.rollout.run_next(q,worker,retry_ticker='VNM')
        self.assertEqual(result['status'],'COMPLETED');self.assertEqual(len(effects),1);self.assertEqual(keys[0],keys[1])
        self.assertEqual(self.rollout.status(q)['jobs'][0]['attempt'],2)
        home=self.rollout.home(self.rollout.jobs(q)[0]);self.assertTrue((home/'attempt-0001/RESULT.json').exists())

    def test_interrupted_worker_checkpoint_resume_and_ambiguous_effect_gate(self):
        q=self.rollout.plan([request()])
        def interrupted(job,checkpoint):checkpoint('saved-before-interruption',{'fixture':True});raise KeyboardInterrupt()
        with self.assertRaises(KeyboardInterrupt):self.rollout.run_next(q,Worker(SKILL,interrupted))
        blocked=self.rollout.run_next(q,Worker(SKILL,lambda j,c:response(j)))
        self.assertEqual(blocked['status'],'BLOCKED');self.assertIn('RECONCILE_EXTERNAL_EFFECTS',blocked['blockers'][0])
        resumes=[]
        def resume(job,checkpoint):resumes.append(job['resume']);return response(job)
        self.assertEqual(self.rollout.run_next(q,Worker(SKILL,resume,'IDEMPOTENT'))['status'],'COMPLETED')
        self.assertEqual(resumes[0]['step'],'saved-before-interruption')

    def test_result_scope_permission_escalation_and_duplicate_job_rejected(self):
        for bad in ({'ticker':'FPT'}, {'assessmentApproved':True}, {'evidence':[{'subjectTicker':'FPT'}]}):
            with tempfile.TemporaryDirectory() as folder:
                r=Rollout(folder,self.universe);q=r.plan([request()])
                result=r.run_next(q,Worker(SKILL,lambda j,c:{**response(j),**bad},'IDEMPOTENT'))
                self.assertEqual(result['status'],'FAILED');self.assertFalse(any(result['permissions'].values()))
        with self.assertRaises(ValueError):self.rollout.plan([request(),request()])

    def test_corrupt_one_ticker_result_is_local_and_does_not_rerun_completed_other(self):
        q=self.rollout.plan([request(),request('FPT','TECHNOLOGY')]);calls=[]
        worker=Worker(SKILL,lambda j,c:(calls.append(j['request']['ticker']) or response(j)),'IDEMPOTENT')
        self.rollout.run_next(q,worker);self.rollout.run_next(q,worker)
        first=self.rollout.jobs(q)[0];state=read(self.rollout.home(first)/'STATE.json');(self.rollout.home(first)/state['resultFile']).write_text('{}')
        report=self.rollout.status(q);self.assertEqual(report['jobs'][0]['status'],'INTEGRITY_BLOCKED');self.assertEqual(report['jobs'][1]['status'],'COMPLETED')
        self.assertIsNone(self.rollout.run_next(q,worker));self.assertEqual(calls,['VNM','FPT'])

    def test_replanning_is_idempotent_and_new_date_changes_execution_identity(self):
        q=self.rollout.plan([request()]);self.assertEqual(q,self.rollout.plan([request()]))
        newer={**request(),'referenceDate':'2026-10-29'}
        self.assertNotEqual(prepare(request(),self.universe)['executionId'],prepare(newer,self.universe)['executionId'])
        with self.assertRaises(ValueError):self.rollout.plan([request(),{**request('FPT','TECHNOLOGY'),'skill':'read-pdf-json-first'}])

    def test_rehashed_cached_receipt_cannot_escalate_permissions_or_other_skill(self):
        q=self.rollout.plan([request()]);worker=Worker(SKILL,lambda j,c:response(j),'IDEMPOTENT')
        self.rollout.run_next(q,worker)
        with self.assertRaisesRegex(ValueError,'SKILL_MISMATCH'):
            self.rollout.run_next(q,Worker('read-pdf-json-first',lambda j,c:response(j),'IDEMPOTENT'),retry_ticker='VNM')
        job=self.rollout.jobs(q)[0];home=self.rollout.home(job);state=read(home/'STATE.json');result=read(home/state['resultFile'])
        result['permissions']['publicationAuthorized']=True;atomic(home/state['resultFile'],result);state['resultHash']=digest(result);atomic(home/'STATE.json',state)
        self.assertEqual(self.rollout.status(q)['jobs'][0]['status'],'INTEGRITY_BLOCKED')
        self.assertIsNone(self.rollout.run_next(q,worker,retry_ticker='VNM'))

    def test_changed_universe_source_cannot_be_admitted_by_a_matching_ticker(self):
        import shutil
        registry=ROOT/'skills/vn30-rollout-orchestrator/references/universe-registry.json'
        entry=json.loads(registry.read_text())['versions'][0]
        profile=json.loads((ROOT/entry['profile']['path']).read_text())
        paths=[registry.relative_to(ROOT),Path(entry['profile']['path']),Path(entry['sectorRegistry']['path']),Path(profile['membership']['path']),Path(profile['membership']['identitySource']['path'])]
        for path in paths:
            target=Path(self.temp.name)/path;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/path,target)
        (Path(self.temp.name)/entry['profile']['path']).write_text('{}')
        with self.assertRaisesRegex(ValueError,'HASH_MISMATCH'):Universe(VERSION,Path(self.temp.name))

    def test_failed_checkpoint_is_retained_for_explicit_retry(self):
        q=self.rollout.plan([request()]);resumes=[]
        def work(job,checkpoint):
            resumes.append(job['resume'])
            if len(resumes)==1:checkpoint('recoverable-step',{'fixture':True});raise ValueError('SYNTHETIC_FAILURE')
            return response(job)
        worker=Worker(SKILL,work,'IDEMPOTENT');self.rollout.run_next(q,worker)
        self.rollout.run_next(q,worker,retry_ticker='VNM');self.assertEqual(resumes[1]['step'],'recoverable-step')

    def test_cli_requires_one_ticker_and_has_no_live_execution_command(self):
        cli=ROOT/'skills/vn30-rollout-orchestrator/scripts/runtime.py'
        base=[sys.executable,'-B',str(cli),'prepare','--skill',SKILL,'--sector','INDUSTRIAL','--purpose','RETROSPECTIVE_RESEARCH','--reference-date','2026-10-30','--universe-version',VERSION]
        for args in ([],['--ticker','ALL'],['--ticker','VNM,FPT'],['--ticker','VNM','--ticker','FPT'],['--ticker','VNM','--ticker','VNM'],['--ticker','VNM','--run']):
            r=subprocess.run(base+args,capture_output=True,text=True);self.assertNotEqual(r.returncode,0)
        r=subprocess.run(base+['--ticker','VNM'],capture_output=True,text=True);self.assertEqual(r.returncode,0,r.stderr)
        self.assertEqual(json.loads(r.stdout)['request']['ticker'],'VNM')


if __name__=='__main__': unittest.main()


class FinancialReportingRolloutTests(unittest.TestCase):
    def test_prepare_rejects_future_report_and_uses_disclosure_as_baseline_date(self):
        req = request()
        index = self.index(req)
        index['cutoff'] = req['referenceDate'] = '2026-09-01'
        index['events'][0]['publishedOn'] = '2026-09-05'
        index['events'].append(self.event('earlier', 'ANNUAL', '2024-12-31', '2025-03-10'))
        prepared = prepare_research(req, Universe(VERSION), index)
        plan = prepared['financialReporting']['plan']
        self.assertEqual(plan['baseline']['id'], 'earlier')
        self.assertEqual(plan['checkpoints'][0]['date'], '2025-03-10')
        self.assertIn({'id': 'annual', 'reason': 'AFTER_CUTOFF'}, plan['excluded'])

    @staticmethod
    def event(id, kind, period, disclosure):
        return dict(id=id, kind=kind, audited=kind == "ANNUAL", periodEnd=period, publishedOn=disclosure, qualified=True,
                    dependencies=['earnings'], source='synthetic regression only')

    def index(self, req):
        return dict(ticker=req['ticker'], sector=req['sector'], cutoff=req['referenceDate'],
                    events=[self.event('annual', 'ANNUAL', '2025-12-31', '2026-03-10'),
                            self.event('q2', 'INTERIM', '2026-06-30', '2026-08-06'),
                            self.event('q1', 'QUARTERLY', '2026-03-31', '2026-04-28')])

    def test_real_queue_preserves_open_and_zero_successor_across_sectors(self):
        from runtime import run_financial_research

        for sector in Universe(VERSION).sectors:
            for disposition, expires in [('APPLICABLE', '2026-12-01'), ('CONTRADICTED', '2026-12-01'),
                                         ('MATERIAL_INVALIDATION', '2026-12-01'), ('APPLICABLE', '2026-08-01')]:
                with tempfile.TemporaryDirectory() as tmp:
                    req = request('MBB', sector)
                    invoked = []

                    def score(id, rubric, points, at, status='CONFIRMED_CURRENT', expiry=expires):
                        return dict(id=id, ticker='MBB', sector=sector, rubric=rubric, points=points,
                                    status=status, cutoff=at, acceptedOn=at, methodology='synthetic',
                                    expiresOn=expiry, evidence='synthetic evidence', review='independent test review')

                    def prior(rubric, at):
                        return [score('baseline', rubric, 3, at)] if rubric == 'BQ-EQ' and at == '2026-03-10' else []

                    def assess(rubric, event, assessment_id, previous, history):
                        at = event['date']
                        invoked.append((rubric, at))
                        if rubric == 'BQ-EQ' and at == '2026-04-28':
                            return score('successor', rubric, 0, at, 'PROVISIONAL')
                        if rubric == 'VAL-RET' and at == req['referenceDate']:
                            return score('unsigned', rubric, 2, at)
                        return dict(status='OPEN', points=None, reason='synthetic gap')

                    def applicable(candidate, rubric, event):
                        return disposition if event['date'] == '2026-08-06' else 'APPLICABLE'

                    args = dict(prior=prior, assess=assess, applicable=applicable,
                                verified=lambda row, rubric, cutoff: row['id'] != 'unsigned')
                    result = run_financial_research(req, Universe(VERSION), tmp, self.index(req), **args)
                    self.assertEqual(result['status'], 'COMPLETED', result)
                    report = result['evidence'][0]['report']
                    checkpoints = report['checkpoints']
                    self.assertEqual([row['date'] for row in checkpoints],
                                     ['2026-03-10', '2026-04-28', '2026-08-06', '2026-10-30'])
                    self.assertNotIn(('BQ-EQ', '2026-03-10'), invoked)
                    self.assertEqual(checkpoints[1]['predecessor'], checkpoints[0]['assessmentId'])
                    row = next(row for row in checkpoints[1]['rows'] if row['rubric'] == 'BQ-EQ')
                    self.assertEqual(row['effective']['basis'], 'PROVISIONAL')
                    self.assertEqual(row['effective']['original']['points'], 0)
                    final = {row['rubric']: row for row in report['rows']}
                    self.assertEqual(final['BQ-EQ']['disposition'], 'OPEN')
                    if disposition == 'APPLICABLE' and expires == '2026-12-01':
                        self.assertEqual(final['BQ-EQ']['effective']['basis'], 'INHERITED')
                        self.assertEqual(final['BQ-EQ']['effective']['original']['id'], 'successor')
                    else:
                        self.assertIsNone(final['BQ-EQ']['effective'])
                    self.assertIn(('VAL-RET', req['referenceDate']), invoked)
                    self.assertEqual(final['VAL-RET']['current']['proposedPoints'], 2)
                    self.assertIsNone(final['VAL-RET']['effective'])
                    self.assertNotIn(('IC-IND', '2026-04-28'), invoked)
                    self.assertIn(('IC-IND', '2026-03-10'), invoked)
                    count = len(invoked)
                    self.assertEqual(result, run_financial_research(req, Universe(VERSION), tmp, self.index(req), **args))
                    self.assertEqual(count, len(invoked))


class FinancialNativeIntegrationTests(unittest.TestCase):
    def test_real_selector_runs_from_fr_queue_and_unsigned_proposal_stays_open(self):
        import hashlib
        from runtime import run_financial_research

        raw = {**request('MBB', 'BANK'), 'referenceDate': '2026-11-30'}
        universe = Universe('vn30-20260803-lifecycle-20261130')
        identity = {'ticker': 'MBB', 'cutoff': '2026-11-30', 'sector': 'BANK',
                    'securityId': universe.eligible('MBB', '2026-11-30')['securityId']}
        at = '2026-10-30'
        index = {'ticker': 'MBB', 'sector': 'BANK', 'cutoff': identity['cutoff'], 'events': [
            FinancialReportingRolloutTests.event('annual', 'ANNUAL', '2025-12-31', '2026-03-10'),
            {'id': 'q3', 'kind': 'INTERIM', 'periodEnd': '2026-09-30', 'publishedOn': at,
             'qualified': True, 'source': 'MBB Q3 filing', 'dependencies': ['earnings', 'asset_quality']},
        ]}
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs') as docs, tempfile.TemporaryDirectory() as store:
            def pin(path):
                return {'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}

            def write(name, value):
                path = Path(docs) / name
                path.write_text(json.dumps(value))
                return pin(path)

            retained = ROOT / 'outputs/vn30-rollout/acceptance/mbb-2026-11-30/MBB_FH-BS_CAMPAIGN_NATIVE_INPUT_04.json'
            assessment = read(retained)['assessment']
            filing = ROOT / 'data/manual-download/MBB/MBB__BCTC__2026-Q3__CONSOLIDATED__bd5b2bad6c4c.pdf'
            capital = ROOT / 'data/manual-extracted-pdf/notes/MBB.json'
            def evidence(path, period, published, locator):
                return {'ticker': 'MBB', 'cutoff': at, 'periodEnd': period, 'availableBy': published,
                        'scope': 'CONSOLIDATED', 'unit': 'TEXT_AND_REPORTED_UNITS', 'locator': locator,
                        'sourcePolicy': 'QUALIFIED_PUBLIC_RESEARCH', 'qualificationBasis': 'Retained issuer filing.',
                        'qualification': 'QUALIFIED_PUBLIC_RESEARCH', 'pin': pin(path)}
            workpaper = write('workpaper.json', {
                'contract': 'vn30-fr-dated-analyst-workpaper-v1', 'identity': identity, 'author': 'Codex',
                'checkpoints': {at: {'FH-BS': {'assessment': assessment,
                    'sources': {'Q3': evidence(filing, '2026-09-30', at, 'physical pages 3–4, 31–34'),
                                'FYCAR': evidence(capital, '2025-12-31', '2026-05-26', '/documents/16/pages/4')}}}},
            })
            manifest = write('bundle.json', {'contract': 'vn30-fr-native-inputs-v1', 'identity': identity,
                'indexHash': digest(index), 'disclosureIndex': write('index.json', index),
                'analyst': 'Codex', 'inputs': {}, 'datedWorkpaper': workpaper})
            result = run_financial_research(raw, universe, store, native_bundle=manifest)
            self.assertEqual(result['status'], 'COMPLETED', result)
            trace = result['evidence'][0]['report']
            self.assertEqual(len(trace['checkpoints'][0]['rows']), 23)
            first = next(row for row in trace['checkpoints'][1]['rows'] if row['rubric'] == 'FH-BS')
            self.assertEqual(first['current']['native']['status'], 'NATIVE_NUMERIC')
            self.assertEqual(first['current']['proposedPoints'], 3)
            self.assertEqual(first['disposition'], 'OPEN')
            self.assertIsNone(first['effective'])
            self.assertEqual(sum(row['weight'] for row in trace['rows']), 100)
            from tools.scoring.vn30_campaign_review import financial_review_subject
            package = financial_review_subject(trace, read(Path(docs) / 'bundle.json'), at,
                                               analyst='Codex', reviewer='Independent Reviewer')
            self.assertEqual(package['proposalScope'], ['FH-BS'])
            self.assertEqual(package['status'], 'AWAITING_REGISTERED_INDEPENDENT_REVIEW')


    def test_prospective_wr01_requires_exact_fr_receipt(self):
        from tools.scoring.vn30_research_worker import financial_trace

        grant = {'identity': {'ticker': 'MBB', 'sector': 'BANK', 'cutoff': '2026-12-01'}}
        with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_RECEIPT_REQUIRED'):
            financial_trace({'sha256': '0' * 64}, grant)
        with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_RECEIPT_REQUIRED'):
            financial_trace({'sha256': '0' * 64}, {**grant, 'financialReporting': {'status': 'COMPLETE_TRACE'}})


class SequentialTransferTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        from tools.maintenance import campaign_retention
        self.transfer = campaign_retention
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name).resolve()
        self.store = self.root / 'source'
        self.universe = Universe(VERSION)
        self.queue = Rollout(self.store, self.universe)
        self.package = self.root / 'outbound'
        self.dest = self.root / 'relocated destination'
        platform = patch.object(self.transfer, '_host', return_value='macOS')
        self.host = platform.start()
        self.addCleanup(platform.stop)

    def test_consecutive_crashes_failed_write_restart_and_retry(self):
        from unittest.mock import patch
        queue = self.queue.plan([request()])
        job, = self.queue.jobs(queue)
        home = self.queue.home(job)

        def crash(context, save):
            if not context['resume']:
                save('VERIFIED', {'completed': 7})
            raise KeyboardInterrupt()

        for _ in range(3):
            with self.assertRaises(KeyboardInterrupt):
                Rollout(self.store, self.universe).run_next(queue, Worker(SKILL, crash, 'IDEMPOTENT'))
            self.assertEqual(self.queue.state(job)['checkpointFile'], 'attempt-0001/checkpoint-0001.json')

        def fail_write(path, value, immutable=False):
            if path.name.startswith('checkpoint-'):
                raise OSError('disk failure')
            atomic(path, value, immutable)

        def work(context, save):
            self.assertEqual(context['resume']['payload']['completed'], 7)
            save('NEXT', {'completed': 8})
            return response(context)
        worker = Worker(SKILL, work, 'IDEMPOTENT')
        with patch('control.atomic', side_effect=fail_write):
            self.assertEqual(self.queue.run_next(queue, worker)['status'], 'FAILED')
        self.assertEqual(read(home / 'STATE.json')['checkpointFile'], 'attempt-0001/checkpoint-0001.json')
        cli = ROOT / 'skills/vn30-rollout-orchestrator/scripts/runtime.py'
        probe = subprocess.check_output([sys.executable, '-B', str(cli), 'status', '--universe-version',
                                         VERSION, '--store', str(self.store), '--queue-id', queue])
        self.assertEqual(json.loads(probe)['stateHashes'][job['executionId']], digest(self.queue.state(job)))
        result = self.queue.run_next(queue, worker, retry_ticker='VNM')
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result, self.queue.run_next(queue, worker, retry_ticker='VNM'))

    def test_interrupted_fr_rechecks_history_and_requires_exact_reconciliation(self):
        from runtime import run_financial_research
        raw = request()
        index = FinancialReportingRolloutTests().index(raw)
        calls = []
        def assess(rubric, entry, *rest):
            key = (rubric, entry['date'])
            if len(calls) == 25 and not ready:
                raise KeyboardInterrupt()
            self.assertNotIn(key, calls)
            calls.append(key)
            return dict(status='OPEN', points=None, reason='fixture')
        def run(reconciled=None):
            return run_financial_research(raw, self.universe, self.store, index,
                assess=assess, prior=lambda *a: [], applicable=lambda *a: 'APPLICABLE',
                verified=lambda *a: False, reconciled_state=reconciled, adapter_revision='fixture-v1')
        ready = False
        with self.assertRaises(KeyboardInterrupt):
            run()
        state = read(next(self.store.rglob('STATE.json')))
        self.assertEqual(run()['status'], 'BLOCKED')
        self.assertEqual(run('0'*64)['status'], 'BLOCKED')
        ready = True
        result = run(digest(state))
        self.assertEqual(result['status'], 'COMPLETED', result.get('blockers'))
        self.assertEqual(len(result['evidence'][0]['report']['checkpoints']), 4)
        self.assertEqual(run(), result)

    def test_native_fr_transfer_and_reverse(self):
        from runtime import run_financial_research
        from unittest.mock import patch
        from tools.scoring.vn30_wr01_native import FinancialNativeAdapter
        import hashlib
        docs = tempfile.TemporaryDirectory(dir=ROOT / 'outputs/vn30-rollout/acceptance')
        self.addCleanup(docs.cleanup)
        def pin(name, obj):
            p = Path(docs.name) / name
            atomic(p, obj)
            return dict(path=p.relative_to(ROOT).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        raw = request()
        index = FinancialReportingRolloutTests().index(raw)
        identity = dict(ticker='VNM', cutoff=raw['referenceDate'], sector=raw['sector'],
                        securityId=prepare(raw, self.universe)['request']['securityId'])
        bundle = pin('inputs.json', dict(contract='vn30-fr-native-inputs-v1', identity=identity,
                     disclosureIndex=pin('index.json', index), indexHash=digest(index), inputs={}, analyst='test'))
        original = FinancialNativeAdapter.assess
        calls = []
        def interrupt(adapter, rubric, entry, *args):
            if len(calls) == 4:
                raise KeyboardInterrupt()
            calls.append((rubric, entry['date']))
            return original(adapter, rubric, entry, *args)
        with patch.object(FinancialNativeAdapter, 'assess', interrupt), self.assertRaises(KeyboardInterrupt):
            run_financial_research(raw, self.universe, self.store, native_bundle=bundle)
        queue = next(self.store.glob('queue-*')).name
        (self.store / 'private-key.pem').write_text('not exported')
        package = self.transfer.prepare_transfer(self.queue, queue, 'VNM', self.package)
        self.assertFalse(list(self.package.rglob('*.pem')))
        self.assertFalse(list(self.package.rglob('*.lock')))
        with self.assertRaisesRegex(ValueError, 'PARKED'):
            with self.queue.lock():
                pass
        key = package['manifestSha256']
        with self.assertRaisesRegex(ValueError, 'WRONG_DESTINATION'):
            self.transfer.verify_transfer(self.package, key, 'VNM')
        self.host.return_value = 'Windows'
        with self.assertRaisesRegex(ValueError, 'MANIFEST_DIGEST'):
            self.transfer.verify_transfer(self.package, '0'*64, 'VNM')
        item = next(self.package.rglob('PLAN.json'))
        before = item.read_bytes()
        item.write_bytes(before.replace(b'\n', b'\r\n'))
        with self.assertRaisesRegex(ValueError, 'TRANSFER_FILE_INTEGRITY'):
            self.transfer.verify_transfer(self.package, key, 'VNM')
        item.write_bytes(before)
        with patch.object(self.transfer, '_revision', return_value={'commit': 'other'}):
            with self.assertRaisesRegex(ValueError, 'REVISION_DRIFT'):
                self.transfer.verify_transfer(self.package, key, 'VNM')
        evidence_path = Path(docs.name) / 'index.json'
        elsewhere = self.root / 'original-index'
        shutil.move(str(evidence_path), elsewhere)
        with self.assertRaisesRegex(ValueError, 'INSTALL_EXACT'):
            self.transfer.verify_transfer(self.package, key, 'VNM', destination=self.dest)
        self.transfer.verify_transfer(self.package, key, 'VNM', destination=self.dest, install_missing=True)
        self.assertEqual(evidence_path.read_bytes(), elsewhere.read_bytes())
        with self.assertRaisesRegex(ValueError, 'QUEUE_OR_HOST'):
            with Rollout(self.dest, self.universe).lock():
                pass
        with self.assertRaisesRegex(ValueError, 'FRESH_DESTINATION'):
            self.transfer.verify_transfer(self.package, key, 'VNM', destination=self.dest)
        from runtime import main
        args = ['resume-financial','--store',str(self.dest),'--ticker','VNM','--universe-version',VERSION,
                '--manifest-sha256',key,'--reconciled-state',package['stateHash']]
        def rest(adapter, rubric, entry, *args):
            self.assertNotIn((rubric, entry['date']), calls)
            return original(adapter, rubric, entry, *args)
        with patch.object(FinancialNativeAdapter, 'assess', rest):
            self.assertEqual(main(args), 0)
        destination_queue = Rollout(self.dest, self.universe)
        job, = destination_queue.jobs(queue)
        self.assertEqual(job['executionId'], package['executionId'])
        self.assertEqual(destination_queue.state(job)['status'], 'COMPLETED')
        back = self.root / 'back'
        reverse = self.transfer.prepare_transfer(destination_queue, queue, 'VNM', back)
        self.host.return_value = 'macOS'
        with self.assertRaisesRegex(ValueError, 'PREVIOUS_PARKED'):
            self.transfer.verify_transfer(back, reverse['manifestSha256'], 'VNM')
        old_state = next(self.store.rglob('STATE.json'))
        prior_bytes = old_state.read_bytes()
        old_state.write_bytes(b'{}')
        with self.assertRaisesRegex(ValueError, 'PARKED_STORE_DIVERGED'):
            self.transfer.verify_transfer(back, reverse['manifestSha256'], 'VNM', self.store)
        old_state.write_bytes(prior_bytes)
        third = self.root / 'returned'
        self.transfer.verify_transfer(back, reverse['manifestSha256'], 'VNM', self.store, third)
        with patch.object(FinancialNativeAdapter, 'assess', side_effect=AssertionError()):
            result = run_financial_research(raw, self.universe, third, native_bundle=bundle)
        self.assertEqual(result['status'], 'COMPLETED')
        self.assertEqual(result['executionId'], job['executionId'])

    def test_child_lease_success_failure_and_timeout(self):
        from platform_lock import run_leased
        with self.queue.lock():
            def run(code, timeout=5):
                return run_leased([sys.executable, '-c', code], self.queue.lock_fd,
                                  input='test', text=True, capture_output=True, timeout=timeout, check=True)
            self.assertEqual(run('print(input())').stdout.strip(), 'test')
            with self.assertRaises(subprocess.CalledProcessError):
                run('raise SystemExit(2)')
            with self.assertRaises(subprocess.TimeoutExpired):
                run('import time;time.sleep(10)', .1)
            with self.assertRaisesRegex(ValueError, 'ROLLOUT_BUSY'):
                with Rollout(self.store, self.universe).lock():
                    pass

    def test_recursive_handoff_no_adapter_rerun_or_secret_export(self):
        from handoff import Handoff
        from tools.maintenance.common import sha256_file
        from unittest.mock import patch
        with tempfile.TemporaryDirectory(dir=ROOT / 'outputs/vn30-rollout/acceptance') as docs:
            evidence = Path(docs) / 'research.json'
            atomic(evidence, {'ticker':'VNM','kind':'fixture'})
            ref = dict(reference=evidence.relative_to(ROOT).as_posix(), sha256=sha256_file(evidence))
            calls = []
            def run(host, function, ids):
                def adapter(e):
                    calls.append(e['executionId'])
                    return dict(ticker='VNM', executionId=e['executionId'], body=ref)
                return host.run(function, 'VNM', '2026-10-30', 'INDUSTRIAL', ids, adapter)
            host = Handoff(self.store, VERSION)
            parent = run(host, 'intake', [])['outputArtifactId']
            with patch.object(host, 'verify_output', side_effect=ValueError('READBACK_FAILED')):
                active = run(host, 'data_readiness', [parent])
            queue = next(p.name for p in self.store.glob('queue-*')
                         if host.queue.jobs(p.name)[0]['executionId'] == active['executionId'])
            with self.assertRaisesRegex(ValueError, 'ROLLOUT_BUSY'), self.queue.lock():
                self.transfer.prepare_transfer(self.queue, queue, 'VNM', self.package)
            with self.assertRaisesRegex(ValueError, 'TRANSFER_TICKER'):
                self.transfer.prepare_transfer(self.queue, queue, 'FPT', self.package)
            old = evidence.read_bytes()
            evidence.write_bytes(b'{}')
            with self.assertRaisesRegex(ValueError, 'EVIDENCE_DIGEST'):
                self.transfer.prepare_transfer(self.queue, queue, 'VNM', self.package)
            evidence.write_bytes(old)
            result = self.transfer.prepare_transfer(self.queue, queue, 'VNM', self.package)
            self.host.return_value = 'Windows'
            self.transfer.verify_transfer(self.package, result['manifestSha256'], 'VNM', destination=self.dest)
            self.assertEqual(run(Handoff(self.dest, VERSION), 'data_readiness', [parent])['status'], 'COMPLETED')
            self.assertEqual(len(calls), 2)

    def test_no_private_or_machine_bound_input(self):
        for key in ('privateKey', 'password', 'ownerUid', 'database', 'machine'):
            with self.subTest(key=key):
                req = request() | {'parameters': {'contract':'handoff-v1', key:'restricted'}}
                queue = self.queue.plan([req])
                self.queue.run_next(queue, Worker(SKILL, lambda job, save: response(job)))
                with self.assertRaisesRegex(ValueError, 'HOST_BOUND_OR_SECRET'):
                    self.transfer.prepare_transfer(self.queue, queue, 'VNM', self.package)
                self.assertFalse(self.package.exists())

    def test_abrupt_parent_exit_releases_local_lock(self):
        import os
        script = """from control import Rollout,Universe
import sys,os
with Rollout(sys.argv[1],Universe(sys.argv[2])).lock():
    os._exit(17)
"""
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
        run = subprocess.run([sys.executable, '-B', '-c', script, str(self.store), VERSION], env=env, cwd=ROOT)
        self.assertEqual(run.returncode, 17)
        with self.queue.lock():
            self.assertTrue((self.store / '.rollout.lock').exists())

    @unittest.skipUnless(sys.platform == 'win32', 'Windows Job Object acceptance')
    def test_windows_child_cannot_continue_after_parent_death(self):
        import os
        import time
        marker = self.root / 'ready'
        late = self.root / 'unexpected'
        child = ("from pathlib import Path;import sys,time;"
                 "Path(sys.argv[1]).touch();time.sleep(2);Path(sys.argv[2]).touch()")
        parent = """from control import Rollout, Universe
from platform_lock import run_leased
import sys
rollout = Rollout(sys.argv[1], Universe(sys.argv[2]))
with rollout.lock():
    run_leased([sys.executable, '-c', *sys.argv[3:]], rollout.lock_fd,
               input='', text=True, capture_output=True, timeout=15)
"""
        env = dict(os.environ, PYTHONPATH=str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
        with subprocess.Popen([sys.executable, '-B', '-c', parent, str(self.store), VERSION,
                               child, str(marker), str(late)], env=env, cwd=ROOT) as supervisor:
            try:
                for _ in range(100):
                    if marker.exists() or supervisor.poll() is not None:
                        break
                    time.sleep(.05)
                self.assertTrue(marker.exists())
            finally:
                supervisor.kill()
                supervisor.wait()
        time.sleep(2.5)
        self.assertFalse(late.exists())
        with self.queue.lock():
            pass
