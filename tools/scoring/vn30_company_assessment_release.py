#!/usr/bin/env python3
"""Governed Company Assessment materialization and publication in existing SQLite tables."""
import argparse
from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.scoring import vn30_company_assessment as ca
from control import canonical, digest, pinned, ticker
from tools.scoring.vn30_research_readiness import require

ROOT = ca.ROOT
DIRECTORY = ROOT / 'docs/fundamental-data-engine/fpt-consolidated-blocker-resolution/v1.0'
REGISTRY = DIRECTORY / 'COMPANY_ASSESSMENT_RELEASE_REGISTRY.json'
MODE = 'OWNER_AUTHORIZED_AI_SELF_REVIEW'
PUBLICATION = 'company-assessment-read-only-publication-v1'
PROFILE = 'COMPANY_ASSESSMENT_RELEASE_V1'
UNIVERSE = 'vn30-20260803-reviewed-20261115'


def json_pin(pin):
    return json.loads(pinned(ROOT, pin))


def timestamp(value):
    parsed = datetime.fromisoformat(value)
    require(parsed.utcoffset() is not None, 'COMPANY_EXACT_TIMESTAMP_REQUIRED')
    return parsed.astimezone(timezone.utc)


def now():
    return datetime.now(timezone.utc)


def registry_entry(symbol):
    registry = ca.read(REGISTRY)
    require(registry['contract'] == 'company-assessment-server-registry-v1', 'COMPANY_REGISTRY_CONTRACT')
    matches = [entry for entry in registry['entries'] if entry['ticker'] == symbol]
    require(len(matches) <= 1, 'COMPANY_AMBIGUOUS_REGISTRATION')
    return matches[0] if matches else None


def approval_payload(packet, review, database):
    paths = (
        'tools/scoring/vn30_company_assessment_release.py', 'tools/scoring/vn30_company_assessment.py',
        'tools/scoring/vn30_research_readiness.py', 'tools/maintenance/common.py',
        'skills/vn30-rollout-orchestrator/scripts/control.py', 'app/server/company-assessment.ts',
        'app/company-assessment/[ticker]/page.tsx', 'app/api/company-assessment/[ticker]/route.ts',
        'src/ui/company-assessment.tsx', 'app/server/dashboard.ts',
        'src/infrastructure/config/database.ts', 'src/infrastructure/repositories/analytical-artifacts.ts',
        'src/domain/scoring/eligibility.ts', 'src/domain/ranking/rank.ts',
        'src/application/scoring/purpose-aware-engine.ts', 'src/infrastructure/source-admission/current-publication.ts',
        'src/infrastructure/source-admission/pub04-registration.ts', 'app/layout.tsx', 'app/globals.css',
        'src/shared/errors/index.ts', 'next.config.ts', 'tsconfig.json', 'package.json', 'pnpm-lock.yaml',
        'prisma/proposals/current-scoring-artifact-v1.sql',
        'prisma/migrations/202609170001_scoring_artifacts/migration.sql',
    )
    code = [ca.source_pin(ROOT / path) for path in paths]
    v8 = ca.read(ROOT / 'tools/scoring/vn30-score-routes.json')
    route = next(row for row in v8['routes'] if row['subject']['ticker'] == 'FPT')
    legacy = json_pin(route['executable'])
    baseline = legacy['baseAuthority']
    base = json_pin(baseline)
    executable = next(row for row in base['authorities'] if row['type'] == 'SCORING_EXECUTABLE')
    manifest = json_pin(executable['artifact'])['manifest']
    require(json_pin(manifest)['contentHash'] == legacy['baselineManifestHash'], 'COMPANY_BASELINE_BINDING')
    fsa = ca.source_pin(ca.DIRECTORY.parent.parent / 'fpt-formal-scoring-authorization' /
                       'fsa-m1-formal-rej-v1.0/FPT_FORMAL_REJ_V1_0_OWNER_POLICY_APPROVAL.json')
    fsa_policy = json_pin(fsa)
    require(fsa_policy['status'] == 'APPROVED_POLICY_ONLY' and
            (fsa_policy['scope']['ticker'], fsa_policy['scope']['economicCutoff']) ==
            (packet['identity']['ticker'], packet['identity']['cutoff']) and
            set(fsa_policy['decisions']) == {f'FSA-D0{i}' for i in range(1, 7)}, 'COMPANY_FORMAL_REJ_POLICY_SCOPE')
    policy = {'separation': packet['reviewSources']['policy'], 'formalRej': fsa,
              'financialRules': ca.executable_proposal(packet)['policy']}
    return {'contract': 'company-assessment-executable-approval-payload-v1', 'profile': PROFILE,
            'purpose': ca.PURPOSE, 'intendedUse': 'PRODUCTION', 'identity': packet['identity'],
            'database': str(Path(database).resolve()),
            'methodologyId': ca.METHODOLOGY, 'semanticVersion': '1.0.0',
            'code': code, 'codeHash': digest(code), 'baselineManifestHash': legacy['baselineManifestHash'],
            'baselineAuthority': baseline, 'baselineManifest': manifest, 'configurationHash': digest(policy), 'policy': policy,
            'candidateHash': digest(packet), 'reviewHash': digest(review)}


def verify_owner(pin, contract, statement, after=None):
    receipt = json_pin(pin)
    require(receipt['contract'] == contract and receipt['ownerAuthority'] == 'PROJECT_OWNER' and
            receipt['statement'] == statement and statement in pinned(ROOT, receipt['ownerSource']).decode(),
            'COMPANY_EXACT_OWNER_APPROVAL_REQUIRED')
    at = timestamp(receipt['recordedAt'])
    require(at <= now() and (after is None or at >= after), 'COMPANY_OWNER_APPROVAL_TIME')
    return receipt


def review_policy_statement(packet, review):
    identity = packet['identity']
    return (f"Approve {MODE} for {identity['ticker']} {identity['cutoff']} "
            f"{ca.PURPOSE} review {digest(review)}; no independent review, investment actionability or ranking.")


def verify_review(packet, review, binding):
    require(review['contract'] == 'company-assessment-content-review-v1' and review['mode'] == MODE and
            review['independentHumanReviewClaimed'] is False and review['independentAiReviewClaimed'] is False and
            review['identity'] == packet['identity'] and review['hashes'] == review_hashes(packet) and
            bool(review['actor'].strip()), 'COMPANY_UNAUTHORIZED_REVIEW_MODE_OR_CONTENT')
    require(binding['reviewHash'] == digest(review) and binding['passes'] == review['passes'] and
            binding['toolEvidence'] == review['toolEvidence'], 'COMPANY_TRUSTED_REVIEW_BINDING_REQUIRED')
    require(len(review['passes']) == 2 and bool(review['toolEvidence']), 'COMPANY_REVIEW_TRACE_REQUIRED')
    for item in review['toolEvidence']:
        pinned(ROOT, item)
    previous = None
    required_ids = {row['id']: row for row in packet['rubrics']}
    for stage, pin in zip(('PREPARATION', 'CHALLENGE'), review['passes'], strict=True):
        artifact = json_pin(pin)
        at = timestamp(artifact['recordedAt'])
        require(artifact['contract'] == 'company-assessment-review-pass-v1' and artifact['stage'] == stage and
                artifact['actor'] == review['actor'] and artifact['hashes'] == review['hashes'] and
                artifact['sessionReference'] and artifact['toolEvidence'] == review['toolEvidence'] and
                (previous is None or at >= previous) and at <= now(), 'COMPANY_REVIEW_PASS_BINDING')
        require(artifact['priorPass'] == (None if previous is None else review['passes'][0]),
                'COMPANY_REVIEW_PASS_SEQUENCE')
        require(set(artifact['rubrics']) == set(review['hashes']['assessments']), 'COMPANY_FORMAL_REVIEW_COVERAGE')
        for key, row in artifact['rubrics'].items():
            require(row['assessmentHash'] == review['hashes']['assessments'][key] and
                    set(row['verifiedChecks']) == ca.REVIEW_CHECKS and
                    row['disposition'] in ca.DISPOSITIONS and row['rationale'].strip() and
                    row['counterevidence'].strip() and bool(row['qualifiedEvidence']), 'COMPANY_RUBRIC_REVIEW_NOT_ACCEPTED')
            expected = required_ids[key]
            require(row['qualifiedEvidence'] == expected['lineage']['categoryArtifacts'],
                    'COMPANY_RUBRIC_EVIDENCE_BINDING')
            ca.check_lifecycle(expected, packet['identity']['cutoff'])
            for evidence in row['qualifiedEvidence']:
                pinned(ROOT, evidence)
        previous = at
    return previous


def review_hashes(packet):
    return {'input': digest(packet), 'evidence': digest([row['lineage'] for row in packet['rubrics']]),
            'methodology': digest({'id': packet['methodologyId'], 'version': packet['methodologyVersion'],
                                   'routes': [row['methodology'] for row in packet['rubrics']]}),
            'financialRules': digest(ca.executable_proposal(packet)['policy']),
            'assessments': {row['id']: digest(row) for row in packet['rubrics']}}


def qualify(entry):
    require(entry is not None, 'COMPANY_SERVER_REGISTRATION_REQUIRED')
    require(entry.get('reviewPolicy') and entry.get('executableAuthority') and entry.get('reviewBinding'),
            'COMPANY_REVIEW_AND_EXECUTABLE_AUTHORITY_REQUIRED')
    packet = ca.candidate(entry['ticker'], entry['cutoff'], entry['universeVersion'])
    review = json_pin(entry['review'])
    reviewed = verify_review(packet, review, entry['reviewBinding'])
    policy = verify_owner(entry['reviewPolicy'], 'company-assessment-self-review-owner-v1',
                          review_policy_statement(packet, review), reviewed)
    payload = approval_payload(packet, review, entry['database'])
    payload_hash = digest(payload)
    authority = verify_owner(entry['executableAuthority'], 'company-assessment-executable-owner-v1',
                             f'Approve exact company assessment scoring authority {payload_hash} for {ca.PURPOSE}',
                             timestamp(policy['recordedAt']))
    require(authority['payloadHash'] == payload_hash, 'COMPANY_EXECUTABLE_PAYLOAD_BINDING')
    ca.validate_coverage(packet['rubrics'], packet['coverage'], packet['reconciledResearchPoints'])
    score = packet['reconciledResearchPoints']
    require(score is not None, 'COMPANY_MANDATORY_COVERAGE')
    require(entry['authorityScope'] == packet['identity'] and entry['executablePayloadHash'] == payload_hash,
            'COMPANY_REGISTERED_EXECUTABLE_SCOPE')
    method = {
        'methodology_id': packet['methodologyId'], 'family': 'SCORING',
        'semantic_version': packet['methodologyVersion'], 'approval_reference': entry['executableAuthority']['path'],
        'effective_date': authority['recordedAt'][:10], 'configuration_reference': payload['configurationHash'],
        'implementation_identity': PROFILE,
        'governing_document_reference': str((ca.POLICY_DIRECTORY /
                                            'SCORING_INVESTMENT_ELIGIBILITY_SEPARATION_v1.0.md').relative_to(ROOT)),
        'recorded_at': authority['recordedAt'], 'governance_status': 'APPROVED', 'intended_use': 'PRODUCTION',
    }
    return {**packet, 'contract': 'formal-company-assessment-v1',
            'id': f"{packet['identity']['ticker'].lower()}-company-{packet['identity']['cutoff']}-{payload_hash[:16]}",
            'companyAssessmentScore': score, 'scoringValidity': 'VALID',
            'rankingEligibility': 'INELIGIBLE', 'investmentActionability': 'BLOCKED',
            'reviewMode': MODE, 'independentHumanReviewClaimed': False,
            'independentAiReviewClaimed': False, 'formalReview': entry['review'],
            'formalAuthority': entry['executableAuthority'], 'reviewPolicy': entry['reviewPolicy'],
            'calculatedAt': authority['recordedAt'], 'codeHash': payload['codeHash'],
            'configurationHash': payload['configurationHash'], 'datasetHash': review['hashes']['evidence'],
            'reviewHash': digest(review), 'methodology': method, 'methodologyHash': digest(method),
            'executablePayloadHash': payload_hash,
            'publicationEligibility': 'REQUIRES_GOVERNED_MATERIALIZATION_AND_EXACT_RELEASE'}


def open_db(path, write=False):
    path = Path(path).resolve()
    require(path.is_file(), 'COMPANY_DATABASE_NOT_FOUND')
    db = sqlite3.connect(path.as_uri() + ('?mode=rw' if write else '?mode=ro'), uri=True)
    db.execute('PRAGMA foreign_keys=ON')
    return db


def check_target(entry, path):
    require(Path(entry['database']).resolve() == Path(path).resolve(), 'COMPANY_DATABASE_SCOPE')


def not_revoked(db, *ids):
    for ident in ids:
        require(not db.execute('SELECT 1 FROM source_admission_event WHERE kind=? AND target_id=? LIMIT 1',
                               ('REVOCATION', ident)).fetchone(), 'COMPANY_AUTHORITY_REVOKED')


def score_row(db, card):
    row = db.execute('SELECT body,body_hash,binding_id,data_acceptance_id FROM current_score_artifact WHERE id=?',
                     (card['id'],)).fetchone()
    if row is None:
        return None
    require(stored_methodology(db, card) is not None and
            row == (canonical(card), digest(card), card['datasetHash'], card['reviewHash']),
            'COMPANY_MATERIALIZED_RESULT_MISMATCH')
    return row[1]


def check_scoring_revocation(db, card):
    not_revoked(db, card['id'], card['datasetHash'], card['reviewHash'], card['executablePayloadHash'],
                card['formalAuthority']['sha256'], card['formalReview']['sha256'], card['reviewPolicy']['sha256'])


def stored_methodology(db, card):
    record = card['methodology']
    columns = ','.join(record)
    row = db.execute(f'SELECT {columns} FROM methodology_record WHERE methodology_id=?',
                     (card['methodologyId'],)).fetchone()
    require(row is None or row == tuple(record.values()), 'COMPANY_METHODOLOGY_CONFLICT')
    return row


def materialize(entry, path):
    check_target(entry, path)
    card = qualify(entry)
    with closing(open_db(path, True)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        check_scoring_revocation(db, card)
        require(db.execute('PRAGMA quick_check').fetchone() == ('ok',), 'COMPANY_TARGET_INTEGRITY')
        record = card['methodology']
        if stored_methodology(db, card) is None:
            columns = ','.join(record)
            db.execute(f'INSERT INTO methodology_record ({columns}) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                       tuple(record.values()))
        if score_row(db, card) is None:
            db.execute('INSERT INTO current_score_artifact VALUES (?,?,?,?,?)',
                       (card['id'], card['datasetHash'], card['reviewHash'], canonical(card), digest(card)))
        return {'id': card['id'], 'scorecardHash': score_row(db, card), 'companyAssessmentScore': card['companyAssessmentScore']}


def release_subject(card):
    return {'scorecardId': card['id'], 'scorecardHash': digest(card), 'datasetHash': card['datasetHash'],
            'methodologyHash': card['methodologyHash'], 'reviewHash': card['reviewHash'],
            'securityId': card['identity']['securityId'], 'ticker': card['identity']['ticker'],
            'purpose': ca.PURPOSE}


def publication_envelope(card, approval):
    return {'contract': PUBLICATION, **release_subject(card), 'asOf': card['identity']['cutoff'] + 'T23:59:59.999Z',
            'calculatedAt': card['calculatedAt'], 'authorityHash': approval['sha256'],
            'rankingEligible': False, 'investmentActionability': 'BLOCKED'}


def release_approval(entry, card):
    approval = entry.get('publicationAuthority')
    require(approval, 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED')
    subject = release_subject(card)
    receipt = verify_owner(approval, 'company-assessment-publication-owner-v1',
                           f'Approve company assessment READ and PUBLISH {digest(subject)} for {ca.PURPOSE}',
                           timestamp(card['calculatedAt']))
    require(receipt['subject'] == subject and receipt['permissions'] == ['READ', 'PUBLISH'] and
            receipt['database'] == str(Path(entry['database']).resolve()),
            'COMPANY_PUBLICATION_SUBJECT_OR_PERMISSION')
    return approval


def catalog_rows(db, card):
    return db.execute(
        "SELECT id,body,body_hash,methodology_id,as_of,calculated_at FROM analytical_artifact "
        "WHERE kind='SCORECARD' AND json_extract(body,'$.contract')=? AND json_extract(body,'$.securityId')=? "
        "ORDER BY as_of DESC, calculated_at DESC, id ASC", (PUBLICATION, card['identity']['securityId'])).fetchall()


def catalog_tuple(card, envelope):
    return (card['id'], canonical(envelope), digest(envelope), card['methodologyId'],
            envelope['asOf'], envelope['calculatedAt'])


def publish(entry, path):
    check_target(entry, path)
    card = qualify(entry)
    approval = release_approval(entry, card)
    envelope = publication_envelope(card, approval)
    target = catalog_tuple(card, envelope)
    with closing(open_db(path, True)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        check_scoring_revocation(db, card)
        not_revoked(db, approval['sha256'])
        require(score_row(db, card) is not None, 'COMPANY_MATERIALIZED_RESULT_REQUIRED')
        rows = catalog_rows(db, card)
        if rows and rows[0][0] == card['id']:
            require(rows[0] == target, 'COMPANY_PUBLICATION_CONFLICT')
        else:
            require(not rows or rows[0][4:6] < target[4:6], 'COMPANY_STALE_PUBLICATION')
            db.execute('INSERT INTO analytical_artifact (id,body,body_hash,methodology_id,as_of,calculated_at,kind) '
                       "VALUES (?,?,?,?,?,?,'SCORECARD')", target)
        return {'id': card['id'], 'publicationHash': target[2]}


def published(entry, path):
    if not entry or not entry.get('publicationAuthority'):
        return None
    check_target(entry, path)
    card = qualify(entry)
    approval = release_approval(entry, card)
    envelope = publication_envelope(card, approval)
    with closing(open_db(path)) as db, db:
        db.execute('BEGIN')
        check_scoring_revocation(db, card)
        not_revoked(db, approval['sha256'])
        rows = catalog_rows(db, card)
        if not rows:
            return None
        require(rows[0] == catalog_tuple(card, envelope) and score_row(db, card) is not None,
                'COMPANY_ACTIVE_PUBLICATION_MISMATCH')
        return {'card': card, 'publication': envelope, 'publicationHash': digest(envelope)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', action='append', required=True)
    parser.add_argument('--mode', choices=('materialize', 'publish', 'read'), required=True)
    parser.add_argument('--database', required=True)
    args = parser.parse_args()
    try:
        require(len(args.ticker) == 1, 'EXACTLY_ONE_TICKER_REQUIRED')
        entry = registry_entry(ticker(args.ticker[0]))
        if args.mode == 'read':
            result = published(entry, args.database)
        else:
            require(entry is not None, 'COMPANY_SERVER_REGISTRATION_REQUIRED')
            operation = materialize if args.mode == 'materialize' else publish
            result = operation(entry, args.database)
        print(json.dumps(result, ensure_ascii=False))
    except (ValueError, KeyError, OSError, sqlite3.Error, TypeError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
