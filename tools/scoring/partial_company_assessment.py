"""Prospective partial Company Assessment profile. No live registration is installed."""
import argparse
from contextlib import closing
from hashlib import sha256
from html import unescape
from http.client import HTTPConnection
import re
import json
from pathlib import Path
import sqlite3
import sys
from types import SimpleNamespace

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(Path(__file__).resolve().parent)]

from tools.scoring import vn30_company_assessment as ca
from tools.scoring import vn30_company_assessment_release as release
from tools.scoring.tcb_live_company_prepare import prepare_tcb
from control import canonical, day, digest, pinned

DIRECTORY = ROOT / 'docs/fundamental-data-engine/tcb-partial-company-assessment/2026-11-30'
REGISTRY = DIRECTORY / 'TCB_PARTIAL_SERVER_REGISTRATION.json'
PROFILE = 'COMPANY_ASSESSMENT_BANK_PARTIAL_V1'
METHOD = 'current-company-assessment-tcb-partial-v1'
SCOPE = 'd411a355ccfca167dd8c151909de48a23742a736a1e68d2e238a5cfa682edf77'
PILOT = ('TCB', 'BANK', 'HOSE', '2a3c69b1-08aa-473c-bbd5-92d096a0d23a', '2026-11-30',
         'vn30-20260803-lifecycle-20261130')
CODE = (
    'tools/scoring/partial_company_assessment.py', 'tools/scoring/tcb_live_company_prepare.py',
    'tools/scoring/vn30_company_assessment.py', 'tools/scoring/vn30_company_assessment_prepare.py',
    'tools/scoring/vn30_company_assessment_release.py', 'tools/scoring/vn30_research_readiness.py',
    'tools/scoring/vn30_score.py', 'skills/vn30-rollout-orchestrator/scripts/membership_lifecycle.py', 'tools/maintenance/common.py',
    'skills/vn30-rollout-orchestrator/scripts/control.py',
    'app/server/partial-company-assessment.ts', 'app/api/company-assessment/TCB/route.ts',
    'app/company-assessment/TCB/page.tsx', 'src/ui/partial-company-assessment.tsx',
    'src/infrastructure/config/database.ts', 'prisma/proposals/current-scoring-artifact-v1.sql',
    'prisma/migrations/202609170001_scoring_artifacts/migration.sql',
)
require = ca.require


def qualify_rows(packet, accepted):
    rows = packet['rubrics']
    ca.validate_coverage(rows, packet['coverage'], packet['reconciledResearchPoints'])
    require(len(accepted) == len(rows) and packet['companyAssessmentScore'] is None and
            packet['assessedPoints'] == packet['coverage']['effective']['points'] and
            packet['assessedWeight'] == packet['coverage']['effective']['weight'] and
            packet['missingRubrics'] == [row['id'] for row in rows if row['effectivePoints'] is None]
            and bool(packet['missingRubrics']), 'COMPANY_PARTIAL_COVERAGE_REQUIRED')
    for original, row in zip(accepted, rows, strict=True):
        require(all(key in row and row[key] == value for key, value in original.items()) and
                row['effectivePoints'] == original['points'] and row['status'] == original['validity'] and
                row['acceptedResearchRow']['rowHash'] == digest(original), 'COMPANY_PARTIAL_RESEARCH_ROW_CHANGED')


def prepare(database=ROOT / 'data/vn30.sqlite'):
    scope = ca.source_pin(DIRECTORY / 'TCB_PARTIAL_COMPANY_ASSESSMENT_E2E_QUALIFICATION_SCOPE_v1.0.md')
    require(scope['sha256'] == SCOPE, 'COMPANY_PARTIAL_SCOPE_DRIFT')
    draft_pin = ca.source_pin(DIRECTORY / 'TCB_PARTIAL_CA01_DRAFT_CANDIDATE.json')
    draft = release.json_pin(draft_pin)
    require(digest(draft) == '1f258c5a3e12de77b73b215f5363ceee814bf19862161c3665b73e6d14568050',
            'COMPANY_PARTIAL_DRAFT_DRIFT')
    identity = draft['identity']
    require(tuple(identity[key] for key in ('ticker', 'sector', 'exchange', 'securityId', 'cutoff', 'universeVersion'))
            == PILOT and draft['purpose'] == ca.PURPOSE, 'COMPANY_PARTIAL_PILOT_SCOPE')
    live = prepare_tcb(SimpleNamespace(ticker=identity['ticker'], cutoff=identity['cutoff'],
                                       universe_version=identity['universeVersion']))
    require(live['dataset'] == draft['admittedDataset'] and live['bindingHash'] == draft['datasetPrepareBindingHash'],
            'COMPANY_PARTIAL_DATASET_BINDING')
    checkpoint = release.json_pin(draft['predecessorAcceptance'])
    require(checkpoint['candidate'] == draft['predecessor']
            and checkpoint['status'] == 'OWNER_ACCEPTED_RETROSPECTIVE_RESEARCH', 'COMPANY_PARTIAL_PREDECESSOR')
    require(release.json_pin(draft['researchClosure'])['status'] == 'CIO_ACCEPTED_FINAL_GENUINE_NR',
            'COMPANY_PARTIAL_RESEARCH_CLOSURE')
    prior = release.json_pin(draft['preservedWR01'])
    for key in ('result', 'executionAuthorization'):
        pinned(ROOT, prior[key])
    qualify_rows(draft, release.json_pin(draft['predecessor'])['candidate']['rubrics'])
    require(draft['missingRubrics'] == ['RG-RISK'], 'COMPANY_PARTIAL_PILOT_NR_SCOPE')
    packet = {**draft, 'contract': 'company-assessment-candidate-v1', 'methodologyId': METHOD,
              'methodologyVersion': '1.0.0', 'profile': PROFILE, 'status': 'CA01_REVIEW_REQUIRED',
              'draftSource': draft_pin, 'qualificationScope': scope}
    proposal = {'profile': PROFILE, 'identity': identity, 'purpose': ca.PURPOSE, 'candidateHash': digest(packet),
                'scope': scope, 'database': str(Path(database).resolve()),
                'code': [ca.source_pin(ROOT / path) for path in CODE]}
    return packet, proposal


def verify_independent_review(packet, review, reviewer):
    require(reviewer['contract'] == 'company-assessment-independent-reviewer-v1' and
            reviewer['role'] == 'INDEPENDENT_FORMAL_REVIEWER' and reviewer['scope'] == packet['identity'] and
            bool(reviewer['reference'].strip()) and reviewer['reference'] == review['reviewerReference'] and
            bool(review['analystReference'].strip()) and review['analystReference'] != reviewer['reference'],
            'COMPANY_PARTIAL_INDEPENDENT_REVIEW_REQUIRED')
    require(review['contract'] == 'company-assessment-formal-review-v1' and
            review['reviewMode'] == 'INDEPENDENT_FORMAL' and review['identity'] == packet['identity'] and
            review['candidateHash'] == digest(packet) and review['methodologyId'] == packet['methodologyId'] and
            review['datasetHash'] == packet['admittedDataset']['hash'], 'COMPANY_EXACT_FORMAL_REVIEW_BINDING')
    reviewed = release.timestamp(review['recordedAt'])
    require(release.timestamp(reviewer['recordedAt']) <= reviewed <= release.now(), 'COMPANY_REVIEW_TIME')
    rows = {row['id']: row for row in packet['rubrics']}
    require(review['rubrics'].keys() == rows.keys(), 'COMPANY_FORMAL_REVIEW_COVERAGE')
    for key, row in rows.items():
        signed = review['rubrics'][key]
        allowed = {'ACCEPTED_GENUINE_NR'} if row['status'] == 'N/R' else ca.DISPOSITIONS
        require(signed['assessmentHash'] == digest(row) and signed['disposition'] in allowed and
                set(signed['verifiedChecks']) == ca.REVIEW_CHECKS and bool(signed['rationale'].strip()) and
                bool(signed['counterevidence'].strip()) and bool(signed['qualifiedEvidence']),
                'COMPANY_RUBRIC_REVIEW_NOT_ACCEPTED')
        for evidence in signed['qualifiedEvidence']:
            pinned(ROOT, evidence)
        if row['status'] == 'PROVISIONAL':
            lifecycle = signed['lifecycle']
            require(lifecycle['historicalOrigin'][:4] == row['historicalOrigin'][2:] and
                    bool(lifecycle['reassessmentTriggers']) and bool(lifecycle['applicability'].get('validUntil')),
                    'COMPANY_PARTIAL_PROVISIONAL_DISCLOSURE')
            day(lifecycle['historicalOrigin'])
            day(lifecycle['applicability']['validUntil'])
            require(lifecycle['applicability'].get('applicable') is True and
                    all(isinstance(x, str) and x.strip() for x in lifecycle['reassessmentTriggers']),
                    'COMPANY_PARTIAL_PROVISIONAL_DISCLOSURE')
            ca.check_lifecycle({**row, **{k: lifecycle[k] for k in
                               ('historicalOrigin', 'applicability', 'reassessmentTriggers')}}, packet['identity']['cutoff'])
    return reviewed


def scoring_payload(packet, proposal, review, entry):
    return {'profile': PROFILE, 'identity': packet['identity'], 'purpose': ca.PURPOSE,
            'candidateHash': digest(packet), 'datasetHash': packet['admittedDataset']['hash'],
            'reviewHash': digest(review), 'proposalHash': digest(proposal),
            'registration': entry['registration'], 'reviewer': entry['reviewer'],
            'reviewAcceptance': entry['reviewAcceptance'], 'database': entry['database']}


def reviewed_subject(entry, path):
    release.check_target(entry, path)
    packet, proposal = prepare(path)
    proposal_hash = digest(proposal)
    registration = release.verify_owner(entry['registration'], 'company-assessment-partial-registration-v1',
        f'Accept and register exact TCB partial Company Assessment executable profile {proposal_hash} for {ca.PURPOSE}')
    require(registration['proposalHash'] == proposal_hash and registration['database'] == entry['database'],
            'COMPANY_PARTIAL_REGISTRATION_BINDING')
    reviewer = release.json_pin(entry['reviewer'])
    review = release.json_pin(entry['review'])
    reviewed = verify_independent_review(packet, review, reviewer)
    acceptance = release.verify_owner(entry['reviewAcceptance'], 'company-assessment-independent-review-owner-v1',
        f'Accept exact TCB partial Company Assessment independent review {digest(review)} for {ca.PURPOSE}',
        max(reviewed, release.timestamp(registration['recordedAt'])))
    require(acceptance['reviewer'] == entry['reviewer'] and acceptance['review'] == entry['review'],
            'COMPANY_PARTIAL_REVIEW_AUTHORITY_BINDING')
    payload = scoring_payload(packet, proposal, review, entry)
    payload_hash = digest(payload)
    return packet, proposal, review, acceptance, payload_hash


def qualify(entry, path):
    packet, proposal, review, acceptance, payload_hash = reviewed_subject(entry, path)
    require(entry.get('scoringAuthority'), 'COMPANY_EXACT_CA02_OWNER_APPROVAL_REQUIRED')
    authority = release.verify_owner(entry['scoringAuthority'], 'company-assessment-executable-owner-v1',
        f'Approve exact company assessment scoring authority {payload_hash} for {ca.PURPOSE}',
        release.timestamp(acceptance['recordedAt']))
    require(authority['payloadHash'] == payload_hash, 'COMPANY_EXECUTABLE_PAYLOAD_BINDING')
    recorded = authority['recordedAt']
    method = {'methodology_id': packet['methodologyId'], 'family': 'SCORING',
              'semantic_version': packet['methodologyVersion'], 'approval_reference': entry['scoringAuthority']['path'],
              'effective_date': recorded[:10], 'configuration_reference': digest(proposal),
              'implementation_identity': PROFILE, 'governing_document_reference': proposal['scope']['path'],
              'recorded_at': recorded, 'governance_status': 'APPROVED', 'intended_use': 'PRODUCTION'}
    return {**packet, 'id': f"{packet['identity']['ticker'].lower()}-company-{packet['identity']['cutoff']}-{payload_hash[:16]}",
            'contract': 'formal-company-assessment-v1', 'status': 'OFFICIAL_LIMITED',
            'scoringValidity': 'VALID_PARTIAL_COVERAGE', 'reviewMode': 'INDEPENDENT_FORMAL',
            'formalReview': entry['review'], 'reviewPolicy': entry['reviewAcceptance'],
            'formalAuthority': entry['scoringAuthority'], 'profileRegistration': entry['registration'],
            'reviewerAuthority': entry['reviewer'], 'calculatedAt': recorded, 'datasetHash': packet['admittedDataset']['hash'],
            'reviewHash': digest(review), 'executablePayloadHash': payload_hash,
            'codeHash': digest(proposal['code']), 'configurationHash': digest(proposal),
            'formalScoringAuthorized': True, 'publicationEligibility': 'REQUIRES_EXACT_RELEASE',
            'formalLifecycle': {key: row['lifecycle'] for key, row in review['rubrics'].items() if 'lifecycle' in row},
            'methodology': method, 'methodologyHash': digest(method)}


def check_admitted_target(db, dataset):
    receipt = release.json_pin(dataset['receipt'])
    manifest = receipt['manifest']
    row = db.execute('SELECT body,body_hash FROM current_financial_dataset WHERE id=?', (dataset['id'],)).fetchone()
    require(row and sha256(row[0].encode()).hexdigest() == row[1] and
            json.loads(row[0]) == {key: receipt[key] for key in ('id', 'datasetHash', 'manifest')},
            'COMPANY_PARTIAL_TARGET_DATASET_BINDING')
    release.not_revoked(db, dataset['id'], dataset['registration']['sha256'], *(x['id'] for x in manifest['facts']))
    market = manifest['market']
    link = db.execute('SELECT market_id,raw_hash FROM market_boundary_ingest_link WHERE identity_key=? '
                      'AND NOT EXISTS (SELECT 1 FROM market_boundary_ingest_revocation WHERE identity_key=?)',
                      (market['identityKey'], market['identityKey'])).fetchone()
    bar = db.execute('SELECT body_hash FROM market_boundary_record WHERE id=?', (market['id'],)).fetchone()
    require(link == (market['id'], market['rawHash']) and bar == (market['hash'],),
            'COMPANY_PARTIAL_TARGET_MARKET_BINDING')


def check_live_authority(db, card):
    check_admitted_target(db, card['admittedDataset'])
    release.check_scoring_revocation(db, card)
    release.not_revoked(db, card['profileRegistration']['sha256'], card['reviewerAuthority']['sha256'])


def persist(db, card):
    record = card['methodology']
    if release.stored_methodology(db, card) is None:
        db.execute(f'INSERT INTO methodology_record ({",".join(record)}) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                   tuple(record.values()))
    if release.score_row(db, card) is None:
        db.execute('INSERT INTO current_score_artifact VALUES (?,?,?,?,?)',
                   (card['id'], card['datasetHash'], card['reviewHash'], canonical(card), digest(card)))
    return {'id': card['id'], 'scorecardHash': release.score_row(db, card), 'companyAssessmentScore': None}


def release_authority(entry, card):
    approval = entry.get('publicationAuthority')
    require(approval and entry.get('qualifiedRelease'), 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED')
    subject = release.release_subject(card)
    qualified = release.json_pin(entry['qualifiedRelease'])
    require(qualified['status'] == 'QUALIFIED' and qualified['subject'] == subject and
            qualified['target']['database'] == entry['database'] and qualified['codeHash'] == card['codeHash'] and
            bool(qualified['runtimeArtifacts']), 'COMPANY_PARTIAL_QUALIFIED_RELEASE_REQUIRED')
    for item in qualified['runtimeArtifacts']:
        pinned(ROOT, item)
    receipt = release.verify_owner(approval, 'company-assessment-publication-owner-v1',
        f"Approve company assessment READ and PUBLISH {digest(subject)} for {ca.PURPOSE}; "
        f"qualified release {entry['qualifiedRelease']['sha256']}", release.timestamp(card['calculatedAt']))
    require(receipt['subject'] == subject and receipt['database'] == entry['database'] and
            receipt['qualifiedRelease'] == entry['qualifiedRelease'] and receipt['permissions'] == ['READ', 'PUBLISH'],
            'COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION')
    return approval


def publication(db, card, approval, write=False):
    envelope = release.publication_envelope(card, approval)
    target = release.catalog_tuple(card, envelope)
    rows = release.catalog_rows(db, card)
    if not rows and not write:
        return None
    require(release.score_row(db, card) is not None, 'COMPANY_MATERIALIZED_RESULT_REQUIRED')
    if write and (not rows or rows[0][0] != card['id']):
        require(not rows or rows[0][4:6] < target[4:6], 'COMPANY_STALE_PUBLICATION')
        db.execute('INSERT INTO analytical_artifact (id,body,body_hash,methodology_id,as_of,calculated_at,kind) '
                   "VALUES (?,?,?,?,?,?,'SCORECARD')", target)
    else:
        require(rows[0] == target, 'COMPANY_ACTIVE_PUBLICATION_MISMATCH')
    return {'card': card, 'publication': envelope, 'publicationHash': digest(envelope)}


def verify_public_readback(api, html, expected):
    require(json.loads(api) == expected, 'COMPANY_PARTIAL_API_READBACK_MISMATCH')
    text = unescape(re.sub(r'<[^>]+>', '', re.sub(r'<!--.*?-->', '', html, flags=re.S)))
    normalized = ' '.join(text.split())
    card = expected['card']
    effective, unrated = card['coverage']['effective'], card['coverage']['genuineNR']
    expected_values = (
        f"{card['identity']['ticker']} — Company Assessment Score",
        'Full scoreNot Rated', f"Assessed points{effective['points']}/{effective['weight']}",
        f"Weighted coverage{100 * effective['weight'] / (effective['weight'] + unrated['weight']):g}%",
        f"Numeric rubrics{effective['count']}/{card['coverage']['completedAssessments']}",
        f"Confirmed current{card['coverage']['confirmedCurrent']['count']}",
        f"Provisional{card['coverage']['provisional']['count']}",
        f"Unrated{', '.join(card['missingRubrics'])} — N/R", 'Investment actionabilityBLOCKED',
        card['identity']['cutoff'],
    )
    require(all(value in normalized for value in expected_values) and 'null/100' not in normalized
            and f"{effective['points']}/100" not in normalized,
            'COMPANY_PARTIAL_WEBSITE_READBACK_MISMATCH')


def verify_http(symbol, path, port):
    expected = execute('read', symbol, path)
    require(expected is not None, 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED')
    bodies = []
    for route in (f'/api/company-assessment/{symbol}', f'/company-assessment/{symbol}'):
        with closing(HTTPConnection('127.0.0.1', port, timeout=10)) as connection:
            connection.request('GET', route)
            response = connection.getresponse()
            body = response.read(2_000_001)
            require(response.status == 200 and len(body) <= 2_000_000, 'COMPANY_PARTIAL_HTTP_READBACK_FAILED')
            bodies.append(body.decode())
    verify_public_readback(*bodies, expected)
    return {'status': 'VERIFIED', 'publicationHash': expected['publicationHash']}


def execute(mode, symbol, path):
    require(symbol == PILOT[0], 'COMPANY_PARTIAL_PILOT_SCOPE')
    if mode == 'prepare':
        packet, proposal = prepare(path)
        review = ca.review_request(packet)
        review.update(dispositions=sorted(set(review['dispositions']) | {'ACCEPTED_GENUINE_NR'}),
                      rubricReviewSubjects={row['id']: digest(row) for row in packet['rubrics']},
                      datasetHash=packet['admittedDataset']['hash'],
                      status='INDEPENDENT_REVIEW_SUBJECT_PREPARED_AWAITING_PROFILE_REGISTRATION')
        return {'candidate': packet, 'reviewRequest': review,
                'executableProposal': proposal, 'executableProposalHash': digest(proposal)}
    if not REGISTRY.is_file() and mode == 'read':
        return None
    require(REGISTRY.is_file(), 'COMPANY_SERVER_REGISTRATION_REQUIRED')
    entry = ca.read(REGISTRY)
    require(entry['profile'] == PROFILE and entry['ticker'] == symbol, 'COMPANY_PARTIAL_REGISTRY_SCOPE')
    if mode == 'read' and not entry.get('publicationAuthority'):
        return None
    if mode == 'check-scoring':
        packet, *_, payload_hash = reviewed_subject(entry, path)
        with closing(release.open_db(path)) as db:
            check_admitted_target(db, packet['admittedDataset'])
        return {'payloadHash': payload_hash, 'ownerStatement':
                f'Approve exact company assessment scoring authority {payload_hash} for {ca.PURPOSE}'}
    card = qualify(entry, path)
    if mode in ('check-materialization', 'materialize'):
        subject = {**release.release_subject(card), 'database': entry['database']}
        subject_hash = digest(subject)
        statement = f'Approve exact TCB partial Company Assessment materialization {subject_hash} for {ca.PURPOSE}'
        if mode == 'check-materialization':
            with closing(release.open_db(path)) as db:
                check_live_authority(db, card)
            return {'subject': subject, 'subjectHash': subject_hash, 'ownerStatement': statement}
        require(entry.get('materializationAuthority'), 'COMPANY_EXACT_MATERIALIZATION_APPROVAL_REQUIRED')
        receipt = release.verify_owner(entry['materializationAuthority'], 'company-assessment-materialization-owner-v1',
                                       statement, release.timestamp(card['calculatedAt']))
        require(receipt['subject'] == subject, 'COMPANY_EXACT_MATERIALIZATION_BINDING')
    approval = release_authority(entry, card) if mode in ('read', 'publish') else None
    with closing(release.open_db(path, write=mode in ('materialize', 'publish'))) as db, db:
        db.execute('BEGIN IMMEDIATE' if mode in ('materialize', 'publish') else 'BEGIN')
        check_live_authority(db, card)
        if mode == 'check-release':
            require(release.score_row(db, card) is not None, 'COMPANY_MATERIALIZED_RESULT_REQUIRED')
            subject = release.release_subject(card)
            return {'subject': subject, 'subjectHash': digest(subject), 'codeHash': card['codeHash']}
        if mode == 'materialize':
            release.not_revoked(db, entry['materializationAuthority']['sha256'])
            require(db.execute('PRAGMA quick_check').fetchone() == ('ok',), 'COMPANY_TARGET_INTEGRITY')
            return persist(db, card)
        release.not_revoked(db, approval['sha256'], entry['qualifiedRelease']['sha256'])
        return publication(db, card, approval, write=mode == 'publish')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--mode', choices=('prepare', 'check-scoring', 'check-materialization', 'materialize',
                                           'check-release', 'publish', 'read', 'verify-http'), required=True)
    parser.add_argument('--ticker', action='append', required=True)
    parser.add_argument('--database', required=True)
    parser.add_argument('--port', type=int)
    args = parser.parse_args()
    try:
        require(len(args.ticker) == 1, 'EXACTLY_ONE_TICKER_REQUIRED')
        if args.mode == 'verify-http':
            require(args.port is not None and 1 <= args.port <= 65535, 'COMPANY_PARTIAL_PORT_REQUIRED')
            result = verify_http(args.ticker[0], args.database, args.port)
        else:
            result = execute(args.mode, args.ticker[0], args.database)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, KeyError, TypeError, OSError, sqlite3.Error) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        sys.exit(1)
