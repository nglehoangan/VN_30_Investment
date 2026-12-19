"""Exact ACB BANK release binding and CA02 check using the Company Assessment contracts."""
import argparse
import json
from contextlib import closing
from pathlib import Path

from tools.scoring import vn30_company_assessment as ca
from tools.scoring import vn30_company_assessment_release as release
from tools.scoring.acb_ca02_prepare import DIRECTORY, prepare

REGISTRATION = DIRECTORY / 'ACB_BANK_COMPANY_RELEASE_REGISTRATION.json'
AUTHORITY = DIRECTORY / 'ACB_CA02_OWNER_APPROVAL.json'


def check():
    from tools.scoring.vn30_company_assessment_prepare import prepare_company
    live = prepare_company(argparse.Namespace(ticker='ACB', cutoff='2026-11-30',
        universe_version='vn30-20260803-lifecycle-20261130', approved_bank_research=True))
    proposal = prepare(live)
    packet = live['candidate']
    payload = {**proposal['payload'], 'releaseExecutable': ca.source_pin(Path(__file__))}
    payload_hash = ca.digest(payload)
    registration = {'contract': 'company-assessment-bank-server-registration-v1',
                    'payloadHash': payload_hash, 'payload': payload}
    database = payload['database']
    with closing(release.open_db(database)) as db:
        release.not_revoked(db, payload_hash, payload['dataset']['id'], payload['dataset']['hash'],
                            payload['reviewHash'], payload['reviewPolicy']['sha256'])
        ca.require(db.execute('PRAGMA quick_check').fetchone() == ('ok',), 'COMPANY_TARGET_INTEGRITY')
    return registration, packet


def approve_statement(registration):
    return (f"Approve exact company assessment scoring authority {registration['payloadHash']} "
            f"for {ca.PURPOSE}")


def materialize(registration, packet, authority):
    payload = registration['payload']
    payload_hash = registration['payloadHash']
    score = packet['reconciledResearchPoints']
    ca.validate_coverage(packet['rubrics'], packet['coverage'], score)
    ca.require(score == 40, 'COMPANY_BANK_APPROVED_RESULT_MISMATCH')
    pins = {'formalAuthority': ca.source_pin(AUTHORITY), 'formalReview': payload['reviewCandidate'],
            'reviewPolicy': payload['reviewPolicy']}
    code_hash = ca.digest(payload['code'] + [payload['releaseExecutable']])
    config_hash = ca.digest(payload['methodology'])
    methodology = {
        'methodology_id': packet['methodologyId'], 'family': 'SCORING',
        'semantic_version': packet['methodologyVersion'], 'approval_reference': pins['formalAuthority']['path'],
        'effective_date': authority['recordedAt'][:10], 'configuration_reference': config_hash,
        'implementation_identity': registration['contract'],
        'governing_document_reference': payload['methodology']['methodologyRegistry']['path'],
        'recorded_at': authority['recordedAt'], 'governance_status': 'APPROVED', 'intended_use': 'PRODUCTION',
    }
    card = {**packet, **pins, 'contract': 'formal-company-assessment-v1',
            'id': f"acb-company-2026-11-30-{payload_hash[:16]}", 'companyAssessmentScore': score,
            'scoringValidity': 'VALID', 'reviewMode': release.MODE,
            'independentHumanReviewClaimed': False, 'independentAiReviewClaimed': False,
            'calculatedAt': authority['recordedAt'], 'codeHash': code_hash, 'configurationHash': config_hash,
            'datasetHash': payload['dataset']['hash'], 'reviewHash': payload['reviewHash'],
            'methodology': methodology, 'methodologyHash': ca.digest(methodology),
            'executablePayloadHash': payload_hash, 'publicationEligibility': 'REQUIRES_EXACT_RELEASE'}
    with closing(release.open_db(payload['database'], True)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        release.check_scoring_revocation(db, card)
        release.not_revoked(db, payload['dataset']['id'])
        ca.require(db.execute('PRAGMA quick_check').fetchone() == ('ok',), 'COMPANY_TARGET_INTEGRITY')
        if release.stored_methodology(db, card) is None:
            db.execute(f'INSERT INTO methodology_record ({",".join(methodology)}) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                       tuple(methodology.values()))
        if release.score_row(db, card) is None:
            db.execute('INSERT INTO current_score_artifact VALUES (?,?,?,?,?)',
                       (card['id'], card['datasetHash'], card['reviewHash'], release.canonical(card), ca.digest(card)))
        return {'id': card['id'], 'scorecardHash': release.score_row(db, card),
                'companyAssessmentScore': score, 'datasetHash': card['datasetHash'],
                'reviewHash': card['reviewHash'], 'executablePayloadHash': payload_hash}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--mode', choices=('register', 'check', 'score'), required=True)
    args = parser.parse_args()
    registration, packet = check()
    if args.mode == 'register':
        if REGISTRATION.exists():
            ca.require(json.loads(REGISTRATION.read_bytes()) == registration,
                       'COMPANY_BANK_REGISTRATION_CONFLICT')
        else:
            with REGISTRATION.open('x') as f:
                json.dump(registration, f, indent=2, ensure_ascii=False)
                f.write('\n')
    ca.require(REGISTRATION.is_file() and json.loads(REGISTRATION.read_bytes()) == registration,
               'COMPANY_BANK_SERVER_RELEASE_REGISTRATION_REQUIRED')
    authorized = False
    if AUTHORITY.is_file():
        receipt = release.verify_owner(ca.source_pin(AUTHORITY),
            'company-assessment-executable-owner-v1', approve_statement(registration),
            release.timestamp(release.json_pin(registration['payload']['reviewPolicy'])['recordedAt']))
        ca.require(receipt['payloadHash'] == registration['payloadHash'], 'COMPANY_EXECUTABLE_PAYLOAD_BINDING')
        authorized = True
    if args.mode == 'score':
        ca.require(authorized, 'COMPANY_EXACT_CA02_OWNER_APPROVAL_REQUIRED')
        print(json.dumps(materialize(registration, packet, receipt), indent=2))
        return 0
    print(json.dumps({'status': 'CA02_AUTHORIZED' if authorized else 'COMPANY_EXACT_CA02_OWNER_APPROVAL_REQUIRED',
        'registration': ca.source_pin(REGISTRATION), 'payloadHash': registration['payloadHash'],
        'reviewedPoints': packet['reconciledResearchPoints'], 'coverage': packet['coverage'],
        'ownerStatement': approve_statement(registration), 'formalScoringAuthorized': authorized}, indent=2))
    return 0 if authorized or args.mode == 'register' else 1


if __name__ == '__main__':
    raise SystemExit(main())
