"""VN30 Unified Trusted Operator v1. Read-only resolution, native lifecycle dispatch."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

from tools.maintenance.common import canonical_json, digest_json, require_ticker, sha256_file
from tools.scoring import vn30_lifecycle, vn30_goal, vn30_research_worker as worker
from tools.scoring import vn30_standing_research as standing, vn30_sg01_release as sg01
from tools.scoring import vn30_shared_production as shared
from tools.scoring.annual_reassessment import inspect_financial_execution
from tools.scoring.delegated_approval import instant, require, openssl_executable
from tools.scoring.vn30_delegation_operator import OperatorStore, IDENTIFIER
from tools.scoring.vn30_delegation_discovery import discover
from control import ROOT, prepare, read, pinned
from membership_lifecycle import resolve_universe

CONTRACT = 'vn30-unified-trusted-operator-v1'
PROVIDERS = {'darwin': 'codex', 'win32': 'github-copilot'}
# Routes are capability descriptions, never permission bits.
ROUTES = {
    'research': 'vn30_research_readiness',
    'evidence_preparation': 'vn30_issuer_preparation',
    'company_assessment': 'vn30_company_assessment_release',
    'wr01': 'vn30_standing_research',
    'incremental_scoring': 'annual_reassessment',
    'formal_scoring': 'vn30_score',
    'publication': 'vn30_snapshot_release',
    **{k: 'tools/phase-f3/runtime_entrypoint.py' for k in (
        'ranking','decision','portfolio_review','dca_review','post_trade_reconciliation')},
}
DELEGABLE = {'research': {'ISOLATED_RESEARCH_ACCEPT'},
             'company_assessment': {'ISOLATED_COMPANY_MATERIALIZE'},
             'publication': {'ISOLATED_COMPANY_PUBLISH'}}


def host():
    require(sys.platform in PROVIDERS, 'UTO_UNSUPPORTED_HOST')
    if sys.platform == 'darwin':
        from tools.scoring.vn30_personal_owner import machine
        device, account = machine(), str(os.getuid())
    else:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Microsoft\Cryptography',
                            0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as k:
            device = sha256(winreg.QueryValueEx(k,'MachineGuid')[0].encode()).hexdigest()
        import csv
        command = Path(os.environ['SystemRoot']) / 'System32/whoami.exe'
        account = next(csv.reader(subprocess.check_output(
            [str(command), '/user', '/fo', 'csv', '/nh'], text=True).splitlines()))[-1]
        require(account.startswith('S-1-'), 'UTO_WINDOWS_SID')
    return dict(platform=sys.platform, machine=device, accountHash=sha256(account.encode()).hexdigest())


def rsa_id(key):
    # DER equality also catches identical public keys encoded with different line endings.
    data = subprocess.check_output([openssl_executable(), 'rsa','-pubin','-in',str(key),
                                    '-pubout','-outform','DER'], stderr=subprocess.PIPE)
    return sha256(data).hexdigest()


def profile(provider, executor, store, reviewer, start, end, workflows):
    """Construct public enrollment metadata for the existing signed host registry."""
    h = host()
    require(not any(x in executor.lower() for x in ('fixture','synthetic')), 'UTO_FIXTURE_EXECUTOR')
    require(provider == PROVIDERS[h['platform']] and IDENTIFIER.fullmatch(executor)
            and IDENTIFIER.fullmatch(reviewer) and reviewer != executor, 'UTO_PROVIDER_OR_ROLE')
    require(instant(start) < instant(end) and workflows and set(workflows) <= ROUTES.keys()
            and len(workflows) == len(set(workflows)), 'UTO_WINDOW_OR_WORKFLOWS')
    folder = Path(store)
    require(folder.is_absolute() and folder.resolve() == folder and not folder.is_relative_to(ROOT),
            'UTO_EXTERNAL_STORE_REQUIRED')
    op = OperatorStore(folder)
    key = folder / 'reviewer-public.pem'
    require(key.is_file() and not key.is_symlink() and rsa_id(key) != rsa_id(op.key),
            'UTO_DISTINCT_KEYS_REQUIRED')
    return dict(contract=CONTRACT, id=executor, active=True, host=h, provider=provider,
                store=str(folder), ownerKeySha256=sha256_file(op.key), reviewer=reviewer,
                reviewerKeySha256=sha256_file(key), validFrom=start, expiresAt=end,
                workflows=sorted(workflows), authority='DISCOVERY_ONLY')


def enroll(provider):
    """The independently provisioned launcher supplies pins, never a job payload."""
    required = ['VN30_OWNER_PUBLIC_KEY','VN30_OWNER_PUBLIC_KEY_SHA256',
                'VN30_SHARED_TRUST_REGISTRY','VN30_SHARED_TRUST_SHA256','VN30_UTO_EXECUTOR',
                'VN30_UTO_PROVIDER']
    require(all(os.getenv(k) for k in required), 'UTO_HOST_TRUST_NOT_PROVISIONED')
    env = os.environ
    require(provider == env['VN30_UTO_PROVIDER'], 'UTO_PROVIDER_MISMATCH')
    for name in ('VN30_OWNER_PUBLIC_KEY','VN30_SHARED_TRUST_REGISTRY'):
        path = Path(env[name])
        require(path.is_absolute() and path.resolve() == path and not path.is_relative_to(ROOT),
                'UTO_TRUST_PATH')
    registry = shared.trust_registry(env[required[2]],env[required[3]],env[required[0]],env[required[1]])
    executor = env['VN30_UTO_EXECUTOR']
    rows = registry.get('operatorEnrollments', [])
    row = shared.unique(rows,executor,'UTO_EXECUTOR_NOT_ENROLLED')
    require(sum(x['id']==executor for x in rows)==1 and row['host']==host()
            and row['provider']==provider, 'UTO_HOST_OR_PROVIDER_MISMATCH')
    require(not any(x.get('id')!=executor and x.get('active') is True and
                    (x.get('store')==row['store'] or x.get('host')==row['host'] and
                     x.get('provider')==provider) for x in rows), 'UTO_AMBIGUOUS_HOST')
    require(row == profile(provider,executor,row['store'],row['reviewer'],row['validFrom'],
                           row['expiresAt'],row['workflows']), 'UTO_ENROLLMENT_DRIFT')
    op = OperatorStore(row['store'])
    require(row['ownerKeySha256']==env[required[1]], 'UTO_OWNER_KEY_DRIFT')
    reviewer = shared.unique(registry['reviewers'],row['reviewer'],'UTO_REVIEWER_NOT_ENROLLED')
    require(reviewer['role']=='INDEPENDENT_CIO' and reviewer['publicKey']['sha256']==row['reviewerKeySha256'],
            'UTO_REVIEWER_UNTRUSTED')
    now = datetime.now(timezone.utc)
    require(instant(row['validFrom']) <= now < instant(row['expiresAt']), 'UTO_ENROLLMENT_EXPIRED')
    require(not op.path(executor,'revoked').exists(), 'UTO_ENROLLMENT_REVOKED')
    for key, value in [('VN30_OPERATOR_STORE',row['store']),('VN30_DELEGATION_EXECUTOR',executor)]:
        require(not env.get(key) or env[key]==value,'UTO_EXISTING_HOST_CONFLICT')
    return op, row, reviewer


def personal_receipt(path, approval_id, operation, fingerprint):
    """Verify the original P-256 record only. No RSA credentials are derived."""
    from tools.scoring import vn30_personal_owner_user as personal, vn30_snapshot_release
    require(fingerprint==vn30_snapshot_release.PRODUCTION_KEY and operation in personal.OPERATIONS,
            'UTO_PERSONAL_ANCHOR_MISMATCH')
    record = personal.load_approval(personal.STORE,approval_id,Path(path),operation,fingerprint)
    return {'operation':operation,'approvalId':approval_id,'subjectHash':record['subjectSha256'],
            'scope':'PERSONAL_OWNER_ORIGINAL_OPERATION_ONLY'}


def identity(ticker, cutoff, version):
    universe = resolve_universe(version, cutoff)
    member = universe.eligible(require_ticker(ticker), cutoff)
    sector = vn30_goal.qualified_sector(ticker,member)
    return universe, dict(ticker=ticker,cutoff=cutoff,sector=sector,universe=universe.pin,
                          securityId=member['securityId'],exchange=member['exchange'])


def intake(universe, ident, subject):
    """Replay native structural checks before consulting any standing grant."""
    require(isinstance(subject,dict) and set(subject)=={'contract','freeze','analyst','reviewer','financialReporting'}
            and subject['contract']=='vn30-standing-wr01-subject-v1'
            and subject['analyst']!=subject['reviewer'], 'UTO_INTAKE_SCOPE')
    ctx = prepare(dict(ticker=ident['ticker'], referenceDate=ident['cutoff'],sector=ident['sector'],
                       skill='equity-s1-s5-assessment',purpose='RETROSPECTIVE_RESEARCH'),universe)
    require(ctx['request']['securityId']==ident['securityId'] and ident['universe']==universe.pin,
            'UTO_SECURITY_MISMATCH')
    scope = {k:ident[k] for k in ('ticker','cutoff','sector','universe')}
    scope.update(mode=worker.MODES[0],methodology=worker.METHOD)
    matrix = {x['rubric']:x for x in read(worker.DIRECTORY/'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
    freeze = worker.load_freeze(dict(identity=scope,freeze=subject['freeze']),ctx,matrix)
    require(len(matrix)==23 and all(freeze['dependencies'].values()),'UTO_INCOMPLETE_FREEZE')
    inspect_financial_execution(scope,subject['financialReporting'])
    selected = worker.resolve_worker(scope['mode'],scope['sector'])
    scope.pop('mode')
    return dict(**scope, securityId=ident['securityId'],
                worker=digest_json(standing.StandingExecution.worker_identity(selected)),
                methodologyPinsHash=digest_json(worker.methodology_pins()),
                analyst=subject['analyst'],reviewer=subject['reviewer'],
                sourcePolicyHash=digest_json(worker.POLICY),freezeHash=subject['freeze']['sha256'],
                inputHash=digest_json(subject))


def resolve_wr01(op, row, universe, ident, subject):
    binding = intake(universe,ident,subject)
    direct = vn30_goal.exact_grant(ident)
    if direct['status']=='COMPLETED':
        ctx = prepare(dict(ticker=ident['ticker'],referenceDate=ident['cutoff'],sector=ident['sector'],
                           purpose='RETROSPECTIVE_RESEARCH',skill='equity-s1-s5-assessment'),universe)
        args = SimpleNamespace(mode=worker.MODES[0],authorization=direct['grant']['sha256'])
        _,grant = worker.authorization(args,ctx,worker.resolve_worker(args.mode,ident['sector']))
        require(all(grant.get(k)==subject[k] for k in ('freeze','analyst','reviewer','financialReporting')),
                'UTO_DIRECT_SUBJECT_CHANGED')
        return dict(route='DIRECT',grant=direct['grant'],binding=binding)
    require(direct['matchingGrants']==0,'UTO_AMBIGUOUS_DIRECT_AUTHORITY')
    name = 'wr01-{}-{}'.format(ident['ticker'],ident['cutoff'])
    enrolled = op.path(name,'subject')
    require(enrolled.is_file() and read(enrolled)==subject, 'UTO_STANDING_SUBJECT_NOT_INSTALLED')
    grant = standing.select_operation(op,universe=universe,executor=row['id'],binding=binding,
                                      operation='RESEARCH_EVALUATE_ISOLATED')
    require(grant['reviewerKeyHash']==row['reviewerKeySha256'], 'UTO_GRANT_REVIEWER_CHANGED')
    return dict(route='STANDING',grant=grant,binding=binding)


def resolve(provider, workflow, ident, universe, *, subject=None, delegation=None):
    """Resolver returns native verification references only. No writes or bearer authority."""
    op,row,reviewer = enroll(provider)
    require(workflow in row['workflows'] and ident['sector'] in reviewer['sectors'], 'UTO_WORKFLOW_SCOPE')
    _,expected = identity(ident['ticker'],ident['cutoff'],universe.pin['version'])
    require(expected==ident and ident['universe']==universe.pin,'UTO_ISSUER_SCOPE')
    result = dict(workflow=workflow,executor=row['id'],identity=ident,service=ROUTES[workflow],
                  status='NATIVE_AUTHORITY_REQUIRED',productionAuthorized=False)
    if workflow=='wr01':
        require(subject and subject.get('analyst','').casefold().replace(' ','-')==provider,
                'UTO_ANALYST_PROVIDER_MISMATCH')
        result['selection'] = resolve_wr01(op,row,universe,ident,subject)
        result['status']='NATIVE_WR01_SELECTED'
    elif delegation is not None:
        require(workflow in DELEGABLE and set(delegation)=={'scope','methodology','criteria','checkpoint'}
                and all(delegation['scope'][k]==ident[k] for k in ('ticker','cutoff','sector','universe')),
                'UTO_DELEGATION_SCOPE')
        decision = discover(op,universe=universe,security_id=ident['securityId'],executor=row['id'],
                            operations=DELEGABLE[workflow],**delegation)
        result.update(status=decision['status'],selection=decision)
    elif ROUTES[workflow].startswith('tools/phase-f3'):
        result['status']='NO_PRODUCTION_DISPATCH'
    else:
        result.update(native_references(ident,workflow))
    result['operationKey']=digest_json(dict(result=result, enrollment=digest_json(row)))
    return result


def native_references(ident, workflow):
    """Locate registered subjects without treating a registration as a successful gate."""
    from tools.scoring import vn30_company_assessment_release as company
    from tools.scoring import vn30_score, vn30_snapshot_release as snapshot
    if workflow == 'company_assessment':
        entry = company.registry_entry(ident['ticker'])
        if entry and (entry['cutoff'],entry['universeVersion']) == (ident['cutoff'],ident['universe']['version']):
            company.qualify(entry)
            return {'qualifiedCompanyRegistration':digest_json(entry)}
    if workflow == 'publication':
        entry = snapshot.configured_entry(ident['ticker'])
        if entry:
            scope = entry['registration']['identity']
            require(all(scope[k]==ident[k] for k in ('ticker','cutoff','universe')), 'UTO_PUBLICATION_SCOPE')
            return {'snapshotRegistration':digest_json(entry)}
    if workflow == 'formal_scoring':
        _,_,_,route = vn30_score.scope(SimpleNamespace(ticker=ident['ticker'],cutoff=ident['cutoff'],
                                                   universe_version=ident['universe']['version']))
        return {'routeCandidates':[digest_json(route)] if route else []}
    if workflow in ('research','incremental_scoring','evidence_preparation'):
        return {'methodology':worker.METHOD,'methodologyPinsHash':digest_json(worker.methodology_pins()),
                'exactExecutionRequired':True}
    return {}


def vcb_preflight(provider):
    from tools.scoring.vn30_uto_vcb import SUBJECT, APPROVED, OUT
    universe,ident = identity('VCB','2026-11-30',sg01.SCOPE[-1])
    require(sha256_file(SUBJECT)==APPROVED, 'UTO_APPROVED_BASELINE_CHANGED')
    decision = read(SUBJECT.with_name('VCB_SG01_OWNER_DECISION_20261130.json'))
    require(decision['decision']=='APPROVED_PREFLIGHT_ONLY' and decision['subject']['sha256']==APPROVED
            and decision['approvedBaseline']==read(SUBJECT), 'UTO_DECISION_CHANGED')
    current = sg01.candidate(ident)
    approved = decision['approvedBaseline']
    if current != approved:
        return dict(identity=ident, status='BLOCKED', productionAuthorized=False, approvedSubject=APPROVED,
                    repeatOwnerApprovalRequired=False, registration='UTO_APPROVED_BASELINE_CHANGED',
                    changedFields=sorted(k for k in current if current[k] != approved.get(k)),
                    changedPins=[pin for pin in current['evidence'] if pin not in approved['evidence']])
    subject = read(OUT/'wr01-VCB-2026-11-30.subject.json')
    binding = intake(universe,ident,subject)
    result = dict(identity=ident, approvedSubject=APPROVED,repeatOwnerApprovalRequired=False,
                  registration='SG01_RELEASE_REGISTRATION_REQUIRED',wr01=vn30_goal.exact_grant(ident),
                  intake=binding,status='BLOCKED',productionAuthorized=False)
    try:
        op,row,reviewer = enroll(provider)
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as exc:
        return dict(result,operator=str(exc))
    result.update(operator='VERIFIED',executor=row['id'])
    required = {'wr01','research','company_assessment','formal_scoring','publication'}
    require(required<=set(row['workflows']) and 'BANK' in reviewer['sectors'],
            'UTO_PILOT_SCOPE')
    require(row['reviewerKeySha256']==sg01.REVIEWER, 'UTO_PILOT_REVIEWER_CHANGED')
    # The verifier reads its store from the environment. Isolate it from other callers.
    verify = subprocess.run([sys.executable,'-B','-m','tools.scoring.vn30_uto','verify-release',
                             '--provider',provider],cwd=ROOT,capture_output=True,text=True,
                            env=dict(os.environ,VN30_OPERATOR_STORE=str(op.directory)))
    registration = json.loads(verify.stdout)
    require(verify.returncode==0,registration.get('reason','UTO_RELEASE_VERIFIER_REJECTED'))
    require(registration['subjectHash']==APPROVED,'UTO_RELEASE_DRIFT')
    if registration['status']=='REGISTERED_PREFLIGHT_ONLY':
        result['registration']=registration['status']
    try:
        selected = resolve(provider,'wr01',ident,universe,subject=subject)
    except (KeyError,OSError,ValueError) as exc:
        return dict(result,wr01Blocker=str(exc))
    result['wr01']=selected
    if result['registration']=='REGISTERED_PREFLIGHT_ONLY':
        from tools.scoring.annual_reassessment import require_financial_execution
        scope = {k:ident[k] for k in ('ticker','cutoff','sector','universe')}
        scope.update(mode=worker.MODES[0],methodology=worker.METHOD)
        try:
            require_financial_execution(scope, subject['financialReporting'])
        except (KeyError,OSError,TypeError,ValueError) as exc:
            return dict(result,frBlocker=str(exc))
        result['status']='READY_FOR_NATIVE_HANDOFF'
    return result


def resume(provider):
    report = vcb_preflight(provider)
    if report['status']!='READY_FOR_NATIVE_HANDOFF':
        return report
    op,row,_ = enroll(provider)
    require(row['id']==report['executor'] and vcb_preflight(provider)==report,'UTO_HANDOFF_CHANGED')
    # No fixture profiles or database overrides can reach the native production CLI.
    from tempfile import gettempdir
    require(not op.directory.is_relative_to(Path(gettempdir()).resolve()), 'UTO_TEMP_STORE_DENIED')
    require(not any(os.getenv(k) for k in ('VN30_SNAPSHOT_RELEASE_REGISTRY',
            'VN30_SNAPSHOT_RELEASE_REGISTRY_SHA256')), 'UTO_FIXTURE_OVERRIDE_FORBIDDEN')
    # Fixed arguments. The native lifecycle retains its lock, checkpoints and every write gate.
    env = dict(os.environ,VN30_OPERATOR_STORE=str(op.directory),VN30_DELEGATION_EXECUTOR=row['id'])
    cmd = [sys.executable,'-B','-m','tools.scoring.vn30_lifecycle','--ticker','VCB',
           '--cutoff','2026-11-30','--universe-version',sg01.SCOPE[-1],'--mode','goal',
           '--target-stage','close','--delegation','auto']
    run = subprocess.run(cmd,env=env,cwd=ROOT,capture_output=True,text=True)
    require(run.returncode in (0,1) and run.stdout,'UTO_LIFECYCLE_FAILURE')
    return json.loads(run.stdout)


def release_envelope(provider, owner_signature, reviewer_signature):
    """Verify two detached public signatures without issuing credentials or registering them."""
    from tools.scoring.vn30_uto_vcb import SUBJECT, APPROVED
    from tools.scoring.delegated_approval import verify_signature
    op,row,reviewer = enroll(provider)
    subject = read(SUBJECT)
    require('wr01' in row['workflows'] and 'BANK' in reviewer['sectors']
            and row['reviewerKeySha256']==sg01.REVIEWER and sha256_file(SUBJECT)==APPROVED
            and sg01.candidate(subject['identity'])==subject, 'UTO_EXACT_RELEASE_REQUIRED')
    require(not op.path(sg01.RECORD,'revoked').exists(), 'UTO_RELEASE_REVOKED')
    def verified(key,path):
        raw = Path(path).read_bytes()
        require(0 < len(raw) <= 1024, 'UTO_DETACHED_SIGNATURE_LENGTH')
        verify_signature(key,subject,raw.hex())
        return raw.hex()
    envelope = dict(payload=subject,ownerSignature=verified(op.key,owner_signature),
                    reviewerSignature=verified(op.directory/'reviewer-public.pem',reviewer_signature))
    existing = op.path(sg01.RECORD,'release')
    require(not existing.exists() or read(existing)==envelope, 'UTO_RELEASE_CONFLICT')
    return envelope


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command',choices=('profile','verify','resolve','pilot','resume','verify-release','assemble-release'))
    parser.add_argument('--provider',required=True,choices=tuple(PROVIDERS.values()))
    for field in ('executor','store','reviewer','start','end','ticker','cutoff','universe-version','subject','owner-signature','reviewer-signature'):
        parser.add_argument('--'+field,action='append')
    parser.add_argument('--workflow',action='append',choices=tuple(ROUTES))
    args = vars(parser.parse_args())
    cmd,provider = args.pop('command'),args.pop('provider')
    fields = {k:v for k,v in args.items() if v}
    require(all(len(v)==1 for k,v in fields.items() if k!='workflow'), 'UTO_SINGLE_ARGUMENT')
    if cmd=='assemble-release':
        require(set(fields)=={'owner_signature','reviewer_signature'}, 'UTO_SIGNATURE_ARGUMENTS')
        return release_envelope(provider,fields['owner_signature'][0],fields['reviewer_signature'][0])
    if cmd=='profile':
        require(set(fields)=={'executor','store','reviewer','start','end','workflow'},'UTO_PROFILE_ARGUMENTS')
        return profile(provider,*(fields[k][0] for k in ('executor','store','reviewer','start','end')),
                       fields['workflow'])
    if cmd=='resolve':
        require(set(fields)-{'subject'}=={'ticker','cutoff','universe_version','workflow'}
                and len(fields['workflow'])==1, 'UTO_REQUEST_FIELDS')
        universe,ident = identity(fields['ticker'][0],fields['cutoff'][0],fields['universe_version'][0])
        workflow=fields['workflow'][0]
        require(('subject' in fields)==(workflow=='wr01'),'UTO_REQUEST_SUBJECT')
        subject=read(fields['subject'][0]) if 'subject' in fields else None
        return resolve(provider,workflow,ident,universe,subject=subject)
    require(not fields,'UTO_UNEXPECTED_ARGUMENT')
    if cmd=='verify-release':
        from tools.scoring.vn30_uto_vcb import SUBJECT, APPROVED
        op,row,reviewer=enroll(provider)
        require(os.environ.get('VN30_OPERATOR_STORE')==str(op.directory)
                and sha256_file(SUBJECT)==APPROVED and 'BANK' in reviewer['sectors']
                and 'wr01' in row['workflows'], 'UTO_RELEASE_STORE_MISMATCH')
        baseline=read(SUBJECT)
        require(sg01.candidate(baseline['identity'])==baseline, 'UTO_RELEASE_CHANGED')
        catalog=json.loads(pinned(ROOT,baseline['catalog']))['rubrics']
        _,release=sg01.resolve(baseline['identity'],catalog)
        return dict(status=release['status'],subjectHash=APPROVED)
    if cmd=='verify':
        _,row,_=enroll(provider)
        return dict(status='ENROLLMENT_VERIFIED',executor=row['id'],profileHash=digest_json(row))
    return (resume if cmd=='resume' else vcb_preflight)(provider)


if __name__=='__main__':
    try:
        answer = main()
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as error:
        answer = dict(status='BLOCKED',reason=str(error))
    sys.stdout.buffer.write((canonical_json(answer)+'\n').encode('utf-8'))
    sys.exit(int(answer.get('status','').startswith('BLOCKED')))
