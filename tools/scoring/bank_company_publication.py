"""Serve a registered BANK Company Assessment through the existing publication contract."""
import argparse
import hashlib
import json
from contextlib import closing
from pathlib import Path

from tools.scoring import acb_bank_company_release as bank
from tools.scoring import vn30_company_assessment_release as release
from tools.scoring import vn30_company_assessment as ca

CA03_AUTHORITY = bank.DIRECTORY / 'ACB_CA03_OWNER_APPROVAL.json'


def persisted(db, registration, packet):
    payload = registration['payload']
    approval = ca.source_pin(bank.AUTHORITY)
    ca02 = release.verify_owner(approval, 'company-assessment-executable-owner-v1',
        bank.approve_statement(registration),
        release.timestamp(release.json_pin(payload['reviewPolicy'])['recordedAt']))
    ca.require(ca02['payloadHash'] == registration['payloadHash'], 'COMPANY_EXECUTABLE_PAYLOAD_BINDING')
    receipt = release.json_pin(ca.source_pin(bank.DIRECTORY / 'ACB_CA02_LIVE_MATERIALIZATION_RECEIPT.json'))
    row = db.execute('SELECT body,body_hash FROM current_score_artifact WHERE id=?', (receipt['id'],)).fetchone()
    ca.require(row is not None, 'COMPANY_MATERIALIZED_RESULT_REQUIRED')
    card = json.loads(row[0])
    ca.require(card['id'] == receipt['id'] == f"acb-company-2026-11-30-{registration['payloadHash'][:16]}"
        and card['contract'] == 'formal-company-assessment-v1'
        and card['formalAuthority'] == approval and card['calculatedAt'] == ca02['recordedAt']
        and card['reviewPolicy'] == payload['reviewPolicy'] and card['formalReview'] == payload['reviewCandidate']
        and card['datasetHash'] == payload['dataset']['hash'] and card['reviewHash'] == payload['reviewHash']
        and card['executablePayloadHash'] == registration['payloadHash']
        and card['codeHash'] == ca.digest(payload['code'] + [payload['releaseExecutable']])
        and card['configurationHash'] == ca.digest(payload['methodology'])
        and card['methodologyHash'] == ca.digest(card['methodology'])
        and card['rubrics'] == packet['rubrics'] and card['coverage'] == packet['coverage']
        and card['identity'] == packet['identity'] and card['purpose'] == ca.PURPOSE
        and card['companyAssessmentScore'] == 40 and card['investmentActionability'] == 'BLOCKED'
        and card['rankingEligibility'] == 'INELIGIBLE'
        and row[1] == receipt['scorecardHash'] == release.score_row(db, card),
        'COMPANY_BANK_PERSISTED_SCORE_MISMATCH')
    release.check_scoring_revocation(db, card)
    return card



def qualified_release(pin, subject, database):
    readiness = release.json_pin(pin)
    ca.require(readiness['status'] == 'QUALIFIED' and readiness['subject'] == subject
        and readiness['target']['database'] == database, 'COMPANY_BANK_QUALIFIED_RELEASE_REQUIRED')
    for source in readiness['code']:
        ca.pinned(ca.ROOT, source)
    for artifact in readiness['runtimeArtifacts']:
        path = Path(artifact['path'])
        ca.require(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == artifact['sha256'],
            'COMPANY_BANK_RELEASE_RUNTIME_DRIFT')
    return readiness


def check(mode, database):
    registration, packet = bank.check()
    ca.require(release.json_pin(ca.source_pin(bank.REGISTRATION)) == registration,
        'COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED')
    entry = {'database': registration['payload']['database']}
    release.check_target(entry, database)
    with closing(release.open_db(database)) as db:
        db.execute('BEGIN')
        card = persisted(db, registration, packet)
        rows = release.catalog_rows(db, card)
        if mode == 'check':
            return {'subject': release.release_subject(card), 'subjectHash': ca.digest(release.release_subject(card)),
                    'published': bool(rows and rows[0][0] == card['id'])}
        if not CA03_AUTHORITY.is_file():
            ca.require(not rows, 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED')
            return None
        entry['publicationAuthority'] = ca.source_pin(CA03_AUTHORITY)
        approval = entry['publicationAuthority']
        authority = release.json_pin(approval)
        subject = release.release_subject(card)
        qualified_release(authority['qualifiedRelease'], subject, entry['database'])
        ca.require(authority['subject'] == subject and authority['permissions'] == ['READ', 'PUBLISH']
            and authority['database'] == entry['database'],
            'COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION')
        release.verify_owner(approval, 'company-assessment-publication-owner-v1',
            f"Approve company assessment READ and PUBLISH {ca.digest(subject)} for "
            f"{ca.PURPOSE}; qualified release {authority['qualifiedRelease']['sha256']}",
            release.timestamp(card['calculatedAt']))
        if db.execute('SELECT 1 FROM source_admission_event WHERE kind=? AND target_id=? LIMIT 1',
                      ('REVOCATION', approval['sha256'])).fetchone():
            return None
        if not rows:
            return None
        envelope = release.publication_envelope(card, approval)
        ca.require(rows[0] == release.catalog_tuple(card, envelope), 'COMPANY_ACTIVE_PUBLICATION_MISMATCH')
        return {'card': card, 'publication': envelope, 'publicationHash': ca.digest(envelope)}


def publish(database):
    registration, packet = bank.check()
    ca.require(release.json_pin(ca.source_pin(bank.REGISTRATION)) == registration,
        'COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED')
    entry = {'database': registration['payload']['database']}
    release.check_target(entry, database)
    ca.require(CA03_AUTHORITY.is_file(), 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED')
    entry['publicationAuthority'] = ca.source_pin(CA03_AUTHORITY)
    authority = release.json_pin(entry['publicationAuthority'])
    qualified_release(authority['qualifiedRelease'], authority['subject'], entry['database'])
    release.verify_owner(entry['publicationAuthority'], 'company-assessment-publication-owner-v1',
        f"Approve company assessment READ and PUBLISH {ca.digest(authority['subject'])} for "
        f"{ca.PURPOSE}; qualified release {authority['qualifiedRelease']['sha256']}")
    with closing(release.open_db(database, True)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        card = persisted(db, registration, packet)
        approval = entry['publicationAuthority']
        ca.require(authority['subject'] == release.release_subject(card)
            and authority['permissions'] == ['READ', 'PUBLISH']
            and authority['database'] == entry['database']
            and release.timestamp(authority['recordedAt']) >= release.timestamp(card['calculatedAt']),
            'COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION')
        release.not_revoked(db, approval['sha256'])
        envelope = release.publication_envelope(card, approval)
        target = release.catalog_tuple(card, envelope)
        rows = release.catalog_rows(db, card)
        if rows and rows[0][0] == card['id']:
            ca.require(rows[0] == target, 'COMPANY_PUBLICATION_CONFLICT')
        else:
            ca.require(not rows or rows[0][4:6] < target[4:6], 'COMPANY_STALE_PUBLICATION')
            db.execute('INSERT INTO analytical_artifact (id,body,body_hash,methodology_id,as_of,calculated_at,kind) '
                       "VALUES (?,?,?,?,?,?,'SCORECARD')", target)
        return {'id': card['id'], 'publicationHash': target[2]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('check', 'read', 'publish'), required=True)
    parser.add_argument('--database', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(publish(args.database) if args.mode == 'publish' else check(args.mode, args.database), ensure_ascii=False))
