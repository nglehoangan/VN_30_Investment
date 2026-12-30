"""Single issuer, five steps, immutable publications."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from tools.scoring.vn30_company_assessment import ROOT
from tools.maintenance.retained_context import field_projection
from tools.scoring import vn30_rubric_registry
from agent_registry import scoring_roles
from control import Rollout, Universe, prepare, atomic

from contextlib import closing
from http.client import HTTPConnection
import os
from tools.scoring.vn30_snapshot_release import PRODUCTION, PRODUCTION_KEY, owner, company


import re
import subprocess
from tools.scoring.vn30_goal import qualified_sector
from tools.scoring.vn30_goal_sources import retained
from tools.scoring.vn30_research_worker import aggregate
from tools.scoring import vn30_snapshot_release as snapshot
from control import ticker, pinned
from runtime import run_financial_research

BASE = ROOT / 'outputs/vn30-rollout'
HISTORY = json.loads((ROOT / 'config/vn30-publication-history.json').read_bytes())
POLICY = json.loads((ROOT / 'config/vn30-workflow.json').read_bytes())
STEPS = POLICY['steps']
PROFILE = 'vn30-research-display-v2'
def require(ok, reason):
    if not ok:
        raise ValueError(reason)


DDL = ('CREATE TABLE vn30_research_display_v1 (id TEXT PRIMARY KEY NOT NULL, '
       'payload BLOB NOT NULL, approval TEXT NOT NULL, subject TEXT NOT NULL) WITHOUT ROWID')


def digest(value):
    return sha256(owner.canonical(value)).hexdigest()



def scope(symbol, cutoff, version):
    require(ticker(symbol)==symbol,'CANONICAL_TICKER')
    universe = Universe(version)
    member = universe.eligible(symbol, cutoff)
    sector = qualified_sector(symbol, member)
    raw = dict(ticker=symbol, sector=sector, referenceDate=cutoff,
               skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH')
    prepare(raw, universe)
    return dict(ticker=symbol, cutoff=cutoff, sector=sector, securityId=member['securityId'],
                universe=version), raw, universe


def home(identity):
    path = BASE / 'issuers' / identity['ticker'] / identity['cutoff'] / identity['universe']
    require(path.resolve() == path and path.is_relative_to(BASE), 'ISSUER_DIRECTORY')
    return path


def route(symbol):
    return '/company-assessment/' + ticker(symbol)


def archive_authority(doc, approval, key, archive):
    # Read signed bytes as data only. Never import or dispatch a historical executable.
    require(re.fullmatch('[a-f0-9]{32}',approval) and not os.path.lexists(
        owner.STORE / (approval+'.revoked.json')), 'REVOKED_OR_INVALID')
    payload = owner.verify_record(owner.STORE, owner.STORE / (approval+'.json'), PRODUCTION_KEY)
    sub = payload['subject']
    raw = owner.canonical(sub)
    require(payload['contract'] == owner.CONTRACT and payload['approvalId'] == approval
            and payload['publicKeySha256'] == PRODUCTION_KEY and payload['subjectSha256'] == key
            and sha256(raw).hexdigest() == key and sub['contract'] == owner.SUBJECT
            and sub['identity'] == doc['effectiveSnapshot']['identity']
            and sub['destination'] == str(PRODUCTION) and sub['displaySha256'] == digest(doc)
            and sub['publicationId'] == doc['publicationId'] and sub['profile'] == doc['contract']
            and sub['downstreamAllowed'] is False and sub['investmentActionability'] is False
            and set(sub['operations']) == set(POLICY['ownerOperations'])
            and owner.instant(payload['approvedAt']) <= owner.now()
            and owner.instant(payload['approvedAt']) < owner.instant(sub['expiresAt']), 'INVALID_DISPLAY_RECEIPT')
    if archive:
        require((ROOT/archive['subject']).read_bytes() == raw and archive['id'] == doc['publicationId'], 'ARCHIVE')
        closure = json.loads(pinned(ROOT, archive['closure']))['payload']
        require(closure['approval'] == approval and closure['closed'] and closure['subjectSha256'] == key
                and closure['publicationId'] == archive['id'] and closure['researchOnly'], 'CLOSURE')
        for item in sub['executablePins']:
            blob = subprocess.check_output(['git','show',archive['revision']+':'+item['path']],cwd=ROOT)
            require(sha256(blob).hexdigest() == item['sha256'], 'ARCHIVED_EXECUTABLE')
    else:
        folder = home(sub['identity'])
        require((folder/('OWNER-'+key+'.json')).read_bytes() == raw, 'SIGNED_SUBJECT')
        for item in sub['executablePins']:
            require(sha256((folder/'release'/item['sha256']).read_bytes()).hexdigest() == item['sha256'],
                    'EXECUTABLE_HISTORY')
    if owner.now() >= owner.instant(sub['expiresAt']):
        if not archive:
            closure=home(identity := sub['identity'])/'OWNER_ACCEPTANCE'/(approval+'.receipt')
            require(closure.read_bytes()==owner.canonical(dict(identity=identity,publicationId=doc['publicationId'],
                    approval=approval,subjectSha256=key)), 'HISTORICAL_CLOSURE_REQUIRED')
        require_release()


def read_display(symbol, cutoff=None):
    with closing(company.open_db(PRODUCTION)) as db:
        if not schema(db):
            return None
        rows = db.execute("""SELECT id,payload,approval,subject FROM vn30_research_display_v1
            WHERE json_extract(CAST(payload AS TEXT),'$.effectiveSnapshot.identity.ticker')=?
            AND (? IS NULL OR json_extract(CAST(payload AS TEXT),'$.effectiveSnapshot.identity.cutoff')=?)
            ORDER BY json_extract(CAST(payload AS TEXT),'$.effectiveSnapshot.identity.cutoff') DESC LIMIT 2""",
            (ticker(symbol),cutoff,cutoff)).fetchall()
        if not rows:
            return None
        ident, raw, approval, key = rows[0]
        doc = json.loads(raw)
        card = doc['effectiveSnapshot']
        identity = card['identity']
        require(identity['ticker'] == symbol and identity == scope(symbol,identity['cutoff'],identity['universe'])[0]
                and raw == owner.canonical(doc) and doc['publicationId'] == ident
                and digest({k:v for k,v in doc.items() if k!='publicationId'}) == ident
                and doc['formal'] is doc['downstreamAllowed'] is card['formalAdmissionGranted'] is False
                and card['companyAssessmentScore'] is None and card['investmentActionability']=='BLOCKED',
                'RESEARCH_SCOPE')
        require(len(rows)==1 or json.loads(rows[1][1])['effectiveSnapshot']['identity']['cutoff'] != identity['cutoff'],
                'AMBIGUOUS_RESEARCH_VERSION')
        company.not_revoked(db, ident,key,approval)
        archive_authority(doc,approval,key,HISTORY.get(key))
        return doc


def publication(symbol, kind=None, cutoff=None):
    require(kind in (None,'research','company'), 'PUBLICATION_KIND')
    ticker(symbol)
    if kind != 'company':
        doc = read_display(symbol, cutoff)
        if doc:
            return envelope('research',doc)
        if kind == 'research':
            return None
    with closing(company.open_db(PRODUCTION)) as db, db:
        db.execute('BEGIN')
        rows=db.execute("""SELECT a.id,a.body,a.body_hash,c.body FROM analytical_artifact a
            JOIN current_score_artifact c ON c.id=a.id WHERE a.kind='SCORECARD'
            AND json_extract(a.body,'$.contract')=? AND json_extract(a.body,'$.ticker')=?
            AND (? IS NULL OR json_extract(c.body,'$.identity.cutoff')=?)
            ORDER BY a.as_of DESC,a.calculated_at DESC,a.id LIMIT 1""",
            (company.PUBLICATION,symbol,cutoff,cutoff)).fetchone()
        if not rows:
            return None
        ident, body, key, raw = rows
        card, pub = json.loads(raw), json.loads(body)
        if key not in HISTORY:
            entry = snapshot.configured_entry(symbol)
            result = snapshot.execute(entry,PRODUCTION) if entry else company.published(
                company.registry_entry(symbol),PRODUCTION)
            require(result and result['publicationHash']==key,'UNREGISTERED_PUBLICATION')
        else:
            require(HISTORY[key] == dict(kind='company',id=ident,ticker=symbol),'HISTORY_SCOPE')
        require(company.digest(pub)==key and pub['scorecardHash']==company.digest(card)
                and pub['scorecardId']==card['id']==ident and card['identity']['ticker']==symbol
                and card['contract']=='formal-company-assessment-v1' and pub['rankingEligible'] is False
                and card['investmentActionability']==pub['investmentActionability']=='BLOCKED'
                and card['rankingEligibility']=='INELIGIBLE', 'COMPANY_SCOPE')
        company.check_scoring_revocation(db,card)
        company.not_revoked(db,pub['authorityHash'])
        require(company.score_row(db,card)==pub['scorecardHash'] and
                company.catalog_rows(db,card)[0]==company.catalog_tuple(card,pub),'COMPANY_LINEAGE')
        return envelope('partial' if card.get('status')=='OFFICIAL_LIMITED' else 'formal',
                        dict(card=card,publication=pub,publicationHash=key))


def envelope(kind,data):
    card = data['effectiveSnapshot' if kind=='research' else 'card']
    return dict(contract='vn30-publication-v1',kind=kind,identity=card['identity'],
                eligibility=dict(formal=kind=='formal',downstreamAllowed=False,investmentActionability=False,
                                 ranking=False,trading=False,allocation=False),data=data)


def release_pins():
    files = ['config/vn30-workflow.json', 'src/ui/company-assessment.tsx',
             'app/server/company-assessment.ts', 'app/api/company-assessment/[ticker]/route.ts',
             'app/company-assessment/[ticker]/page.tsx', 'src/infrastructure/config/database.ts',
             'tools/maintenance/common.py','tools/maintenance/retained_context.py','config/vn30-publication-history.json','next.config.ts','src/ui/partial-company-assessment.tsx']
    files += ['tools/scoring/' + name for name in (
        'vn30_lifecycle.py','vn30_goal.py','vn30_goal_sources.py','vn30_wr01_native.py','vn30_wr01_native.mjs','annual_reassessment.py',
        'vn30_research_worker.py','vn30_personal_owner_user.py','vn30_personal_owner.py',
        'vn30_owner_presence.swift','vn30_snapshot_release.py','vn30_company_assessment_release.py',
        'vn30_rubric_registry.py','wp5_bank_host.py')]
    files += ['skills/vn30-rollout-orchestrator/scripts/' + k + '.py'
              for k in ('control','agent_registry','runtime')]
    return [dict(path=p, sha256=sha256((ROOT / p).read_bytes()).hexdigest()) for p in files]


def subject_for(doc):
    card=doc['effectiveSnapshot']
    identity=card['identity']
    url=route(identity['ticker'])
    cov=card['coverage']
    require(PRODUCTION.resolve() == PRODUCTION and PRODUCTION.is_file()
            and PRODUCTION.stat().st_nlink == 1, 'DATABASE_SCOPE')
    owner.public_key(owner.STORE, PRODUCTION_KEY)
    subject = dict(contract=owner.SUBJECT, profile=PROFILE, repository=str(ROOT),
                   ownerUid=os.getuid(), machine=owner.machine(), executablePins=release_pins(),
                   credentialPublicKeySha256=PRODUCTION_KEY, operations=POLICY['ownerOperations'],
                   expiresAt=doc['authorizeUntil'], identity=identity,
                   destination=str(PRODUCTION), activation='THIS_RESEARCH_DISPLAY_ONLY',
                   scope='Create isolated research table if absent, append this exact display once, serve and verify local API and website. No standing grant.',
                   schema=DDL, origin='http://127.0.0.1:3000', routes=['/api'+url, url],
                   historicalPitEligible=False, investmentActionability=False, downstreamAllowed=False,
                   effectiveResearchScore=card['researchEffectiveScore'], coverage=cov['effective']['weight'],
                   provisionalDirect=cov['provisionalCurrent']['count'], provisionalInherited=cov['provisional']['count'],
                   limitations=doc['limitations'], researchReceipt=doc['researchReceipt'],
                   previewSha256=doc['preview'], displaySha256=digest(doc), displayReview=doc['displayReview'],
                   publicationId=doc['publicationId'], review=doc['analyticalReview'])
    raw = owner.canonical(subject)
    key = sha256(raw).hexdigest()
    owner.subject_bytes(raw, key, owner.now())
    return home(identity) / ('OWNER-'+key+'.json'), raw, key


def verify_owner(doc, approval):
    require_release()
    path, raw, key = subject_for(doc)
    require(path.read_bytes() == raw, 'EXACT_SUBJECT_CHANGED')
    record = owner.load_approval(owner.STORE, approval, path, 'PUBLISH_COMPANY_ASSESSMENT', PRODUCTION_KEY)
    require(record['subjectSha256'] == key and owner.canonical(record['subject']) == raw, 'WRONG_APPROVAL')
    return key


def schema(db):
    row = db.execute("SELECT sql FROM sqlite_master WHERE name='vn30_research_display_v1'").fetchone()
    if not row:
        return False
    require(row == (DDL,) and not db.execute(
        "SELECT 1 FROM sqlite_master WHERE type='trigger' AND tbl_name='vn30_research_display_v1'").fetchone(),
        'DISPLAY_SCHEMA_CHANGED')
    return True


def persist(db, doc, approval):
    key = verify_owner(doc, approval)
    row = (doc['publicationId'], owner.canonical(doc), approval, key)
    with db:
        db.execute('BEGIN IMMEDIATE')
        if not schema(db):
            db.execute(DDL)
        db.execute('INSERT INTO vn30_research_display_v1 VALUES(?,?,?,?) ON CONFLICT(id) DO NOTHING', row)
        require(db.execute('SELECT * FROM vn30_research_display_v1 WHERE id=?', row[:1]).fetchone() == row,
                'DISPLAY_HISTORY_CONFLICT')
        require(db.execute('PRAGMA quick_check').fetchone() == ('ok',), 'DISPLAY_INTEGRITY')
        require(verify_owner(doc, approval) == key, 'SIGNATURE_CHANGED')


def website(doc):
    url = route(doc['effectiveSnapshot']['identity']['ticker'])
    for path in ('/api'+url,url):
        with closing(HTTPConnection('127.0.0.1', 3000, timeout=45)) as connection:
            connection.request('GET', path)
            response = connection.getresponse()
            raw = response.read(2000000)
            require(response.status == 200, 'WEBSITE_HTTP')
            if path.startswith('/api'):
                require(json.loads(raw) == envelope('research',doc), 'WEBSITE_JSON')
            else:
                require(all(k in raw.decode() for k in (doc['publicationId'], 'Published research',
                        'Research only', str(doc['effectiveSnapshot']['assessedPoints'] if doc['effectiveSnapshot'].get('researchEffectiveScore') is None else doc['effectiveSnapshot']['researchEffectiveScore']))), 'WEBSITE_RENDER')


def acceptance(doc, approval, authenticate=None):
    require_release()
    path, raw, key = subject_for(doc)
    if authenticate:
        require(authenticate == key and path.read_bytes() == raw, 'OWNER_REQUEST_DRIFT')
        with closing(company.open_db(PRODUCTION)) as db:
            existing = schema(db) and db.execute(
                'SELECT approval FROM vn30_research_display_v1 WHERE id=?', (doc['publicationId'],)).fetchone()
        approval = existing[0] if existing else owner.issue(owner.STORE, path, key, PRODUCTION_KEY)
        print(json.dumps(dict(approvalId=approval)), flush=True)
    if not approval:
        with closing(company.open_db(PRODUCTION)) as db:
            schema(db)
        archive=path.parent/'release'
        archive.mkdir(exist_ok=True)
        for item in release_pins():
            target=archive/item['sha256']
            if not target.exists():
                with target.open('xb') as fp:
                    fp.write((ROOT/item['path']).read_bytes())
            require(sha256(target.read_bytes()).hexdigest()==item['sha256'],'ARCHIVE_CONFLICT')
        for file, body in [(path.parent / ('DISPLAY-'+digest(doc)+'.json'), owner.canonical(doc)), (path,raw)]:
            if not file.exists():
                with file.open('xb') as stream:
                    stream.write(body)
            require(file.read_bytes() == body, 'SUBJECT_CONFLICT')
        return dict(subject=str(path.relative_to(ROOT)), sha256=key, closed=False,
                    publicationAuthorized=False, blockers=['EXACT_PERSONAL_OWNER_SIGNATURE'])
    verify_owner(doc, approval)
    with closing(company.open_db(PRODUCTION, write=True)) as db:
        persist(db, doc, approval)
    require(read_display(doc['effectiveSnapshot']['identity']['ticker']) == doc, 'DATABASE_READBACK')
    website(doc)
    verify_owner(doc, approval)
    identity=doc['effectiveSnapshot']['identity']
    receipt=home(identity)/'OWNER_ACCEPTANCE'/(approval+'.receipt')
    receipt.parent.mkdir(parents=True,exist_ok=True)
    proof=owner.canonical(dict(identity=identity,publicationId=doc['publicationId'],approval=approval,subjectSha256=key))
    if not receipt.exists():
        with receipt.open('xb') as fp:
            fp.write(proof)
    require(receipt.read_bytes()==proof,'CLOSURE_DRIFT')
    return dict(closed=True, publicationAuthorized=True, researchOnly=True, formal=False,
                approval=approval, subjectSha256=key, publicationId=doc['publicationId'], blockers=[])


RELEASE_DIR = ROOT / 'docs/maintenance/five-step/shared'
RELEASE_FILE = RELEASE_DIR/'activation.json'


def release_subject():
    return dict(contract=owner.SUBJECT, repository=str(ROOT), machine=owner.machine(),ownerUid=os.getuid(),
                executablePins=release_pins(),operations=['ACTIVATE_PERSONAL_OWNER_USER'],
                credentialPublicKeySha256=PRODUCTION_KEY,expiresAt=POLICY['activationDeadline'],
                profile=PROFILE,steps=STEPS,historicalPitEligible=False,investmentActionability=False,
                scope='Activate shared five-step software only. No issuer execution grant, database write or publication permission.',
                history='Verify immutable publication, original authority at signing, closure, executable archive and revocation on every read. Execution expiry does not revoke previously published history. No renewal for display.',
                qualification=sha256((RELEASE_DIR/'qualification.json').read_bytes()).hexdigest())


def require_release(approval=None):
    approval=approval or (RELEASE_DIR/'approval-id').read_text().strip()
    require(re.fullmatch('[0-9a-f]{32}',approval) and not os.path.lexists(owner.STORE/(approval+'.revoked.json')),
            'RELEASE_REVOKED')
    payload=owner.verify_record(owner.STORE,owner.STORE/(approval+'.json'),PRODUCTION_KEY)
    raw=owner.canonical(release_subject())
    require(RELEASE_FILE.read_bytes()==raw and payload['subject']==release_subject()
            and payload['approvalId']==approval and payload['contract']==owner.CONTRACT
            and payload['publicKeySha256']==PRODUCTION_KEY and payload['subjectSha256']==sha256(raw).hexdigest()
            and owner.instant(payload['approvedAt'])<=owner.now(), 'RELEASE_CHANGED')
    owner.subject_bytes(raw,payload['subjectSha256'],owner.instant(payload['approvedAt']))


def activate(expected):
    raw=owner.canonical(release_subject())
    require(RELEASE_FILE.read_bytes()==raw and sha256(raw).hexdigest()==expected,'ACTIVATION_DRIFT')
    target=RELEASE_DIR/'approval-id'
    if not target.exists():
        approval=owner.issue(owner.STORE,RELEASE_FILE,expected,PRODUCTION_KEY)
        require_release(approval)
        with target.open('x') as stream:
            stream.write(approval+'\n')
    require_release()


def record(folder,step,parent,body):
    packet=dict(step=step,role=scoring_roles(POLICY)[STEPS.index(step)],parent=parent,payload=body)
    key=digest(packet)
    path=folder/step/(key+'.json')
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():
        require(json.loads(path.read_bytes())==packet,'CHECKPOINT_DRIFT')
    else:
        atomic(path,packet)
    return key


def project(identity,trace):
    rubric_map={x['rubric']:x for x in vn30_rubric_registry.load()['rubrics']}
    items=trace['effectiveScorecard']
    require(set(items)==set(rubric_map) and len(items)==23,'INCOMPLETE_RUBRICS')
    rows=[]
    for key,item in items.items():
        rule=rubric_map[key]
        points=item['finalPoints']
        origin=item['inherited']
        require(item['weight']==rule['maximum'] and (points is None or
                (type(points) is int and 0<=points<=item['weight'])),'SCORE_RANGE')
        current=item['directCurrent'] or {}
        status=('PROVISIONAL' if origin else 'PROVISIONAL_CURRENT') if points is not None else (
            'N/R' if current.get('status')=='N/R' and current.get('review') else 'OPEN')
        if origin:
            require(item['historicalApplicability'][-1]=={'id':origin['id'],'reason':'APPLICABLE'}
                    and origin['cutoff']<identity['cutoff']<=origin['expiresOn'], 'INELIGIBLE_INHERITANCE')
        rows.append(dict(id=key,max=item['weight'],category=rule['category'],effectivePoints=points,
                         status=status,directCurrentPoints=None if origin else points,
                         historicalOrigin=origin['cutoff'] if origin else None,
                         applicability=(dict(status='APPLICABLE',validUntil=origin['expiresOn']) if origin else None),confidence=(origin or current).get('confidence'),
                         methodology=(origin or current).get('methodology',rule['sectorDispatch']),
                         limitations=item['limitations'],effectiveLineage=item))
    coverage,score,categories=aggregate(rows,financial=True)
    return dict(identity=identity,rubrics=rows,coverage=coverage,categories=categories,
                contract='vn30-effective-research-v2',researchEffectiveScore=score,
                assessedPoints=coverage['effective']['points'],confirmedCurrentScore=None,
                formalAdmissionGranted=False,companyAssessmentScore=None,publicationAuthorized=False,
                historicalPitEligible=False,investmentActionability='BLOCKED',traceHash=digest(trace))


def reviewed_doc(identity,card,review,trace,inputs):
    require(review['identity']==identity and review['snapshot']==digest(card)
            and review['trace']==digest(trace) and review['inputs']==digest(inputs)
            and review['reviewer'] and review['reviewer']!=inputs['analyst']
            and review['researchDisplayEligible'] is True and review['limitations']
            and set(review['rows'])=={r['id'] for r in card['rubrics']},'REVIEW_SCOPE')
    for row in card['rubrics']:
        finding=review['rows'][row['id']]
        require(finding['hash']==digest(row) and finding['accepted'] is True and finding['finding'],
                'ROW_REVIEW:'+row['id'])
        if row['historicalOrigin']:
            require(finding['applicabilityReviewed'] is True,'HISTORICAL_REVIEW')
    require(all(x in review['limitations'] for x in inputs['limitations']), 'MISSING_DISCLOSURE')
    require(not trace['executionBlockers'] and not card['coverage']['open']['count'],'UNRESOLVED_INPUTS')
    doc=dict(contract=PROFILE,formal=False,downstreamAllowed=False,investmentActionability=False,
             ranking=False,trading=False,allocation=False,effectiveSnapshot=card,preview=digest(card),
             limitations=review['limitations'],analyticalReview=digest(review),displayReview=digest(review),
             researchReceipt=digest(trace),authorizeUntil=review['authorizeUntil'],inputs=digest(inputs))
    return dict(doc,publicationId=digest(doc))


def run(symbol,cutoff,version,approval=None,authenticate=None):
    identity,raw,universe=scope(symbol,cutoff,version)
    folder=home(identity)
    prior=read_display(symbol,cutoff)
    if prior and prior['contract']==PROFILE:
        with closing(company.open_db(PRODUCTION)) as db:
            previous=db.execute('SELECT approval FROM vn30_research_display_v1 WHERE id=?',
                                (prior['publicationId'],)).fetchone()[0]
        if not (folder/'OWNER_ACCEPTANCE'/(previous+'.receipt')).exists():
            require(approval in (None,previous),'APPROVAL_CONFLICT')
            with Rollout(BASE,universe).lock():
                return acceptance(prior,previous)
    if prior:
        require(prior['effectiveSnapshot']['identity']==identity,'ARCHIVE_IDENTITY')
        if publication(symbol)['data']==prior:
            website(prior)
        return dict(identity=identity,steps=STEPS,reused=True,publicationId=prior['publicationId'],
                    research=prior['effectiveSnapshot']['researchEffectiveScore'],formal=False,closed=True)
    if not (RELEASE_DIR/'approval-id').is_file():
        return dict(identity=identity,step=STEPS[0],closed=False,blockers=['SHARED_RELEASE_NOT_ACTIVATED'])
    require_release()
    published=publication(symbol)
    if published and published['identity']['cutoff']>=cutoff:
        return dict(identity=identity,closed=False,blockers=['PUBLISHED_SCOPE_CONFLICT'])
    manifest=folder/'inputs.json'
    source_identity=dict(identity,exchange=universe.eligible(symbol,cutoff)['exchange'])
    sources=retained(source_identity)
    source_key=record(folder,STEPS[0],digest(identity),sources)
    if not manifest.exists():
        return dict(step=STEPS[1],required=str(manifest.relative_to(ROOT)),closed=False,
                    sourceCheckpoint=source_key,blockers=['FR_NATIVE_BUNDLE_REQUIRED'])
    inputs=json.loads(manifest.read_bytes())
    require(inputs['identity']==identity and inputs['analyst'] and
            inputs['sourceCheckpoint']==source_key, 'INPUT_SCOPE')
    bundle=inputs['nativeBundle']
    binding=json.loads(pinned(ROOT,bundle))
    key=record(folder,STEPS[0],source_key,dict(inputs=inputs,
               context=field_projection(owner.canonical(binding),bundle['path'])))
    require(all(binding['identity'][k]==identity[k] for k in ('ticker','securityId','sector','cutoff')),
            'BUNDLE_SCOPE')
    index=json.loads(pinned(ROOT,binding['disclosureIndex']))
    require(isinstance(inputs['limitations'],list) and
            all(isinstance(x,str) and x.strip() for x in inputs['limitations']), 'LIMITATION_LIST')
    if inputs.get('s4Review'):
        market=json.loads(pinned(ROOT,inputs['s4Review']))
        require(market['identity']==identity and market['sourceCheckpoint']==source_key, 'S4_SCOPE')
    else:
        require(any('S4' in x for x in inputs['limitations']), 'S4_REVIEW_OR_LIMITATIONS_REQUIRED')
    from runtime import prepare_research
    plan=prepare_research(raw,universe,index)['financialReporting']['plan']
    key=record(folder,STEPS[1],key,dict(plan=plan,release=digest(release_pins())))
    result=run_financial_research(raw,universe,BASE,index,native_bundle=bundle)
    if not result or result['status']!='COMPLETED':
        return dict(step=STEPS[2],closed=False,blockers=(result or {}).get('blockers',['FR_EXECUTION_REQUIRED']))
    trace=result['evidence'][0]['report']
    card=project(identity,trace)
    key=record(folder,STEPS[2],key,dict(card=card,trace=trace))
    review_path=folder/('review-'+key+'.json')
    if not review_path.exists():
        return dict(step=STEPS[3],closed=False,review=str(review_path.relative_to(ROOT)),
                    coverage=card['coverage'],blockers=trace['executionBlockers'])
    review=json.loads(review_path.read_bytes())
    doc=reviewed_doc(identity,card,review,trace,inputs)
    key=record(folder,STEPS[3],key,review)
    with Rollout(BASE,universe).lock():
        require(inputs==json.loads(manifest.read_bytes()) and review==json.loads(review_path.read_bytes()),
                'INPUT_CHANGED')
        pinned(ROOT,bundle)
        pinned(ROOT,binding['disclosureIndex'])
        if inputs.get('s4Review'):
            pinned(ROOT,inputs['s4Review'])
        require(sources==retained(source_identity),'SOURCE_DRIFT')
        outcome=acceptance(doc,approval,authenticate)
        return dict(step=STEPS[4],checkpoint=record(folder,STEPS[4],key,outcome),**outcome)


def main(argv=None):
    parser=argparse.ArgumentParser(allow_abbrev=False)
    for name in ('ticker','cutoff','universe-version'):
        parser.add_argument('--'+name,required=True,action='append')
    signing=parser.add_mutually_exclusive_group()
    for name in ('approval-id','authenticate'):
        signing.add_argument('--'+name,action='append')
    a=parser.parse_args(argv)
    if any(len(v)!=1 for v in vars(a).values() if v is not None):
        parser.error('single ticker, cutoff, universe and approval required')
    print(json.dumps(run(a.ticker[0],a.cutoff[0],a.universe_version[0],
                         (a.approval_id or [None])[0],(a.authenticate or [None])[0])))


if __name__=='__main__':
    main()
