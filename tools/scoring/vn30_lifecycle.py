"""Single scoring entry. VCB only, with signed research display and no formal admission."""
import argparse
import json
from hashlib import sha256
from pathlib import Path

from tools.scoring.vn30_current_snapshot_v2 import prepare as effective
from tools.scoring import vn30_rubric_registry
from agent_registry import scoring_roles
from control import ROOT, Rollout, Universe, prepare, atomic

from contextlib import closing
from http.client import HTTPConnection
import os
from tools.scoring.vn30_snapshot_release import PRODUCTION, PRODUCTION_KEY, owner, company

HOME = ROOT / 'outputs/vn30-rollout/acceptance/resume-20261229/VCB'
POLICY = json.loads((ROOT / 'config/vn30-workflow.json').read_bytes())
STEPS = POLICY['steps']
IDENTITY = dict(ticker='VCB', cutoff='2026-11-30', universe='vn30-20260803-lifecycle-20261130',
                securityId='32002fe9-b6cd-4760-91ba-8b7a59d4758e', sector='BANK')
REVIEW = '61963a5962f2fd99d6c6bf68d1495927b1d5c24de93367e776945e85655c0540'
BANK = '82ff3719283fc523b07424319924da6c05edf029da65231faac0fa4d264226b0'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path, expected):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected, str(path))
    return json.loads(raw)


def collect():
    review = pinned(HOME / 'five-review.json', REVIEW)
    inputs = {k: pinned(HOME / k, v) for k, v in review['reviewInputs'].items()}
    fr = inputs['FR-reconciliation.json']
    trace = pinned(ROOT / fr['source'], fr['sha256'])['trace']
    bundle = pinned(ROOT / fr['bundle']['path'], fr['bundle']['sha256'])
    require(not bundle['observations'] and not fr['admitted'], 'FR_CHANGED')
    bank = pinned(HOME / 'BANK-REPLAY-20261230.json', BANK)
    require(bank['isolated'] and bank['readbackMatched'] and not bank['operationalAuthority'], 'BANK_SCOPE')
    return pinned(HOME / 'effective-preview.json', review['previewSha256']), bank, fr, trace, review


def validate(card, bank, fr, trace):
    m = bank['manifest']
    require(card['identity'] == IDENTITY and m['ticker'] == 'VCB' and
            m['securityId'] == IDENTITY['securityId'] and m['economicCutoff'] == IDENTITY['cutoff']
            and m['purpose'] == 'CURRENT_FORMAL_VALUATION', 'IDENTITY')
    price, shares = m['price'], m['shares']
    require(all(x['securityId'] == IDENTITY['securityId'] and x['ticker'] == 'VCB'
                for x in (price, shares)) and price['date'] == shares['asOf'] == IDENTITY['cutoff']
            and price['field'] == 'GiaDongCua' and price['unit'] == 'VND_PER_SHARE'
            and shares['unit'] == 'SHARES' and price['receipt']
            and int(shares['value']) > 0 and int(price['value']) > 0, 'S4_BINDINGS')
    facts = {x['id'] for x in m['facts']}
    available = [c['requirement'] for c in m['coverage'] if c['status'] == 'AVAILABLE'
                 and c['factIds'] and set(c['factIds']) <= facts]
    require(len(available) == 10 and all(r['scope'] and r['unit'] and r['vintage']
            and r['start'] <= r['end'] <= IDENTITY['cutoff'] for r in available), 'BANK_INPUTS')
    rules = {r['rubric']: r for r in vn30_rubric_registry.load()['rubrics']}
    rows = {r['id']: r for r in card['rubrics']}
    require(rows.keys() == rules.keys() and len(rows) == 23 and len(fr['rows']) == 76, 'INCOMPLETE')
    lineage = {k: [] for k in rows}
    seen = set()
    for ref in fr['rows']:
        pointer = ref['pointer']
        node = {'trace': trace}
        for key in pointer.strip('/').split('/'):
            node = node[int(key)] if isinstance(node, list) else node[key]
        key = ref['rubric']
        require(pointer not in seen and node['rubric'] == key and trace['checkpoints'][int(pointer.split('/')[3])]['date'] == ref['date'], 'FR_REFERENCE')
        seen.add(pointer)
        lineage[key].append(dict(date=ref['date'], pointer=pointer, status=ref['status'],
                                 researchReference=ref['nonAdmissibleResearchReference'], retainedReuse=ref['reuse'], nativeExecution=False, source=fr['sha256']))
    return {k: dict(eligible=bool(r['max'] == rules[k]['maximum'] and r['methodology'] and (r.get('effectiveLineage') or r['historicalOrigin'] or (isinstance(r['evidence'], dict) and r['evidence'].get('basis'))) and r['evidence']),
                    requirements={field: rules[k][field] for field in
                                  ('sectorDispatch','mandatoryFacts','boundedFallback','provisionalApplicability')},
                    basis=r['basis'], limitations=r['limitations'], observations=lineage[k])
            for k, r in rows.items()}


def review_card(card, review):
    require(review['reviewer'] == 'Codex /root/vcb_ai_review, separate AI context'
            and review['researchOnlyRepresentationEligible'] and len(review['rows']) == 23, 'REVIEW_SCOPE')
    for r in card['rubrics']:
        finding = review['rows'][r['id']]
        require(finding['source'] in card['evidence'], 'UNPINNED_REVIEW_SOURCE')
        require((finding['points'], finding['weight']) == (r['effectivePoints'], r['max']), r['id'])


DISPLAY_REVIEW = '00d89fb8630bc57a97e3ee8967476cfd9c0f35691870143f81e78c5c3ed5f6c4'
PROFILE = 'vn30-research-display-v1'
ROUTE = '/company-assessment/VCB/research'
DDL = ('CREATE TABLE vn30_research_display_v1 (id TEXT PRIMARY KEY NOT NULL, '
       'payload BLOB NOT NULL, approval TEXT NOT NULL, subject TEXT NOT NULL) WITHOUT ROWID')


def digest(value):
    return sha256(owner.canonical(value)).hexdigest()


def display_review(review):
    result = pinned(HOME / 'research-display-review.json', DISPLAY_REVIEW)
    require(result['researchDisplayEligible'] is True and result['reviewSha256'] == REVIEW
            and result['previewSha256'] == review['previewSha256']
            and result['reconciliationSha256'] == review['reviewInputs']['FR-reconciliation.json']
            and result['reviewer'] != review['reviewer'], 'RESEARCH_DISPLAY_REVIEW')
    return result


def display_document(card, review, bank, observations):
    decision = display_review(review)
    require(card['companyAssessmentScore'] is None and card['confirmedCurrentScore'] is None
            and card['formalAdmissionGranted'] is card['publicationAuthorized'] is False
            and card['investmentActionability'] == 'BLOCKED', 'RESEARCH_ONLY')
    doc = dict(contract=PROFILE, formal=False, downstreamAllowed=False,
               ranking=False, trading=False, allocation=False, historicalPitEligible=False,
               effectiveSnapshot=card, researchReceipt=card['researchReceipt'],
               displayReview=DISPLAY_REVIEW, analyticalReview=REVIEW, preview=review['previewSha256'],
               limitations=decision['findings'] + review['limitations'] + [
                   'Retrospective research. BANK rehearsal knowledge date ' + bank['manifest']['knownAt']
                   + '. No historical as-known representation.'],
               nativeFinancialExecution=False, observationReferences=observations,
               sourceReconciliation=decision['reconciliationSha256'])
    return dict(doc, publicationId=digest(doc))


def release_pins():
    files = ['config/vn30-workflow.json', 'src/ui/company-assessment.tsx',
             'app/server/company-assessment.ts', 'app/api/company-assessment/VCB/research/route.ts',
             'app/company-assessment/VCB/research/page.tsx', 'src/infrastructure/config/database.ts',
             'tools/maintenance/common.py']
    files += ['tools/scoring/' + name for name in (
        'vn30_lifecycle.py','vn30_current_snapshot_v2.py','vn30_current_snapshot.py',
        'vn30_research_worker.py','vn30_personal_owner_user.py','vn30_personal_owner.py',
        'vn30_owner_presence.swift','vn30_snapshot_release.py','vn30_company_assessment_release.py',
        'vn30_rubric_registry.py','wp5_bank_host.py')]
    files += ['skills/vn30-rollout-orchestrator/scripts/' + k + '.py'
              for k in ('control','agent_registry')]
    return [dict(path=p, sha256=sha256((ROOT / p).read_bytes()).hexdigest()) for p in files]


def subject_for(doc):
    require(PRODUCTION.resolve() == PRODUCTION and PRODUCTION.is_file()
            and PRODUCTION.stat().st_nlink == 1, 'DATABASE_SCOPE')
    owner.public_key(owner.STORE, PRODUCTION_KEY)
    subject = dict(contract=owner.SUBJECT, profile=PROFILE, repository=str(ROOT),
                   ownerUid=os.getuid(), machine=owner.machine(), executablePins=release_pins(),
                   credentialPublicKeySha256=PRODUCTION_KEY, operations=POLICY['ownerOperations'],
                   expiresAt='2026-12-31T23:59:59+07:00', identity=IDENTITY,
                   destination=str(PRODUCTION), activation='THIS_RESEARCH_DISPLAY_ONLY',
                   scope='Create isolated research table if absent, append this exact display once, serve and verify local API and website. No standing grant.',
                   schema=DDL, origin='http://127.0.0.1:3000', routes=['/api'+ROUTE, ROUTE],
                   historicalPitEligible=False, investmentActionability=False, downstreamAllowed=False,
                   effectiveResearchScore=42, coverage=100, provisionalDirect=21, provisionalInherited=2,
                   limitations=doc['limitations'], researchReceipt=doc['researchReceipt'],
                   previewSha256=doc['preview'], displaySha256=digest(doc), displayReview=DISPLAY_REVIEW,
                   publicationId=doc['publicationId'], bankReplay=BANK, review=REVIEW)
    raw = owner.canonical(subject)
    key = sha256(raw).hexdigest()
    owner.subject_bytes(raw, key, owner.now())
    return HOME / ('OWNER-'+key+'.json'), raw, key


def verify_owner(doc, approval):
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


def read_display():
    with closing(company.open_db(PRODUCTION)) as db:
        if not schema(db):
            return None
        doc = run(None)
        row = db.execute('SELECT payload, approval, subject FROM vn30_research_display_v1 WHERE id=?',
                         (doc['publicationId'],)).fetchone()
        if row is None:
            return None
        try:
            require(row[0] == owner.canonical(doc) and row[2] == verify_owner(doc, row[1]), 'DISPLAY_UNVERIFIED')
        except (OSError, ValueError):
            return None
        return doc


def website(doc):
    for path in ('/api'+ROUTE, ROUTE):
        with closing(HTTPConnection('127.0.0.1', 3000, timeout=45)) as connection:
            connection.request('GET', path)
            response = connection.getresponse()
            raw = response.read(2000000)
            require(response.status == 200, 'WEBSITE_HTTP')
            if path.startswith('/api'):
                require(json.loads(raw) == doc, 'WEBSITE_JSON')
            else:
                require(all(k in raw.decode() for k in (doc['publicationId'], 'Published research',
                        'Research only', '42', 'MATERIAL_REVIEW_PENDING', 'No confirmed score',
                        'S4 share-count', '76 FR')), 'WEBSITE_RENDER')


def acceptance(doc, approval, authenticate=None):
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
        for file, body in [(HOME / ('DISPLAY-'+digest(doc)+'.json'), owner.canonical(doc)), (path,raw)]:
            if not file.exists():
                with file.open('xb') as stream:
                    stream.write(body)
            require(file.read_bytes() == body, 'SUBJECT_CONFLICT')
        return dict(subject=str(path.relative_to(ROOT)), sha256=key, closed=False,
                    publicationAuthorized=False, blockers=['EXACT_PERSONAL_OWNER_SIGNATURE'])
    verify_owner(doc, approval)
    with closing(company.open_db(PRODUCTION, write=True)) as db:
        persist(db, doc, approval)
    require(read_display() == doc, 'DATABASE_READBACK')
    website(doc)
    verify_owner(doc, approval)
    return dict(closed=True, publicationAuthorized=True, researchOnly=True, formal=False,
                approval=approval, subjectSha256=key, publicationId=doc['publicationId'], blockers=[])


def run(store, approval=None, *, prepare_subject=False, authenticate=None):
    require(set(POLICY['ownerOperations']) == {'ACTIVATE_PERSONAL_OWNER_USER','ACCEPT_CURRENT_SNAPSHOT',
            'MATERIALIZE_COMPANY_ASSESSMENT','PUBLISH_COMPANY_ASSESSMENT','VERIFY_PUBLICATION_READBACK'}
            and POLICY['contract'] == 'vn30-single-owner-v1', 'OWNER_SCOPE')
    require(POLICY['activation'] == 'EXACT_SIGNED_RESEARCH_DISPLAY_ONLY', 'UNQUALIFIED_RELEASE')
    card, bank, fr, trace, review = collect()
    validation = validate(card, bank, fr, trace)
    # Reproject the original audited calculations. Never rescore a retained zero or
    # promote an OPEN financial observation on the strength of a later score.
    require(effective() == card, 'ACCEPTANCE_DRIFT')
    review_card(card, review)
    require(all(row['eligible'] for row in validation.values()), 'REVIEW_INPUT_DRIFT')
    for key, row in validation.items():
        row['assessmentSource'] = review['rows'][key]['source']
        row['sourceHash'] = card['evidence'][row['assessmentSource']]
    observations = {k: row.pop('observations') for k,row in validation.items()}
    doc = display_document(card, review, bank, observations)
    if store is None:
        return doc
    records = [dict(bank=BANK, evidence=card['evidence'], inputs=review['reviewInputs']),
               dict(dataset=bank['datasetHash'], knownAt=bank['manifest']['knownAt'],
                    price=bank['manifest']['price'], shares=bank['manifest']['shares'],
                    shareCarryQualified=False, rubrics=validation),
               dict(card, observationReferences=observations, nativeExecution=False),
               dict(review=REVIEW, reviewer=review['reviewer'], limitations=doc['limitations'],
                    displayReview=DISPLAY_REVIEW, applicability={r['id']:r['applicability'] for r in card['rubrics']}),
               None]
    parent = digest(release_pins())
    reused = 0
    for step, role, body in zip(STEPS, scoring_roles(POLICY), records, strict=True):
        if step == 'OWNER_ACCEPTANCE':
            body = acceptance(doc, approval, authenticate) if prepare_subject else dict(
                closed=False, publicationAuthorized=False, blockers=['EXACT_PERSONAL_OWNER_SIGNATURE'])
            records[-1] = body
        packet = dict(step=step, role=role, parent=parent, identity=IDENTITY, payload=body)
        parent = sha256(json.dumps(packet, sort_keys=True).encode()).hexdigest()
        path = store / step / (parent + '.json')
        if path.exists():
            require(json.loads(path.read_bytes()) == packet, 'CHECKPOINT_DRIFT')
            reused += 1
        else:
            path.parent.mkdir(exist_ok=True, parents=True)
            atomic(path, packet)
    return dict(steps=STEPS, reused=reused, checkpoint=parent, research=card['researchEffectiveScore'],
                missingEvidence=[k for k,v in validation.items() if not v['eligible']], **records[-1])


def main(argv=None):
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ('ticker', 'cutoff', 'universe-version'):
        parser.add_argument('--' + name, required=True, action='append')
    signing = parser.add_mutually_exclusive_group()
    signing.add_argument('--approval-id', action='append')
    signing.add_argument('--authenticate', action='append')
    a = parser.parse_args(argv)
    if len(a.approval_id or a.authenticate or []) > 1:
        parser.error('one exact approval only')
    if [a.ticker, a.cutoff, a.universe_version] != [[IDENTITY[k]] for k in ('ticker','cutoff','universe')]:
        parser.error('single pinned VCB migration only')
    universe = Universe(a.universe_version[0])
    prepare(dict(ticker='VCB', skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH',
                 sector='BANK', referenceDate=a.cutoff[0]), universe)
    with Rollout(ROOT / 'outputs/vn30-rollout', universe).lock():
        print(json.dumps(run(HOME / POLICY['contract'], (a.approval_id or [None])[0], prepare_subject=True, authenticate=(a.authenticate or [None])[0])))


if __name__ == '__main__':
    main()
