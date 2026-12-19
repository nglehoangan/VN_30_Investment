#!/usr/bin/env python3
"""Reconcile an immutable company assessment candidate before formal adoption."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.scoring.vn30_research_readiness import DIRECTORY, ROOT, read, readback, require, validate_coverage
from control import Universe, digest, pinned, prepare, ticker

POLICY_DIRECTORY = DIRECTORY.parent.parent / 'scoring-investment-eligibility-separation/v1.0'
METHODOLOGY = 'current-company-assessment-fpt-rej-v1.0'
PURPOSE = 'COMPANY_ASSESSMENT_ONLY'
RISK_DIRECTORY = DIRECTORY.parent.parent / 'fpt-m1-reasoned-risk-assessment/v1.0'
DISPOSITIONS = {'ACCEPTED', 'ACCEPTED_WITH_LIMITATIONS'}
REVIEW_CHECKS = {'evidence', 'route', 'band', 'counterevidence', 'confidence', 'lifecycle', 'scope'}


def source_pin(path):
    return {'path': str(path.relative_to(ROOT)), 'sha256': sha256(path.read_bytes()).hexdigest()}


def check_lifecycle(row, cutoff):
    if row['status'] == 'PROVISIONAL':
        review = row['applicability']
        through = review.get('reviewsThrough') or review.get('reviewThrough')
        expiry = review.get('validUntil') or row.get('expiryOrReview')
        require(row['directCurrentPoints'] is None and row['historicalOrigin'] < cutoff and
                through == cutoff and (expiry is None or expiry >= cutoff) and
                review.get('applicable', True) is True and review['status'] in
                ('MATERIAL_REVIEW_PENDING', 'UPDATE_PENDING') and
                not any(event['impact'] in ('INVALIDATING', 'MATERIAL_INVALIDATING', 'INVALIDATED')
                        for event in review.get('events', [])) and
                bool(expiry or row['reassessmentTriggers']), 'COMPANY_PROVISIONAL_LIFECYCLE')
    elif row['status'] == 'CONFIRMED_CURRENT':
        require(row['effectivePoints'] == row['directCurrentPoints'], 'COMPANY_DIRECT_POINT_REQUIRED')


def candidate(symbol, cutoff, universe_version):
    require((ticker(symbol), cutoff) == ('FPT', '2026-11-13'), 'COMPANY_PILOT_SCOPE')
    universe = Universe(universe_version)
    index_path = DIRECTORY / 'FPT_APPROVED_RESEARCH_RESULT_INDEX.json'
    index = read(index_path)
    accepted = readback(index, symbol, cutoff)['record']
    context = prepare({'ticker': symbol, 'referenceDate': cutoff, 'sector': accepted['sector'],
                       'skill': 'equity-s1-s5-assessment', 'purpose': 'RETROSPECTIVE_RESEARCH'}, universe)
    rows = accepted['rubrics']
    matrix_path = DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json'
    matrix = {x['rubric']: x for x in read(matrix_path)['rubrics']}
    require(set(matrix) == {row['id'] for row in rows}, 'COMPANY_RUBRIC_SCOPE')
    for row in rows:
        rubric = matrix[row['id']]
        require((row['max'], row['category']) == (rubric['maximum'], rubric['category']),
                'COMPANY_CANONICAL_WEIGHT')
        for evidence in row['lineage']['categoryArtifacts']:
            pinned(ROOT, evidence)
        check_lifecycle(row, cutoff)
    total = (sum(row['effectivePoints'] for row in rows)
             if all(row['effectivePoints'] is not None for row in rows) else None)
    validate_coverage(rows, accepted['coverage'], total)
    require(total == accepted['researchScore'], 'COMPANY_RECONCILIATION_MISMATCH')
    risk_path = RISK_DIRECTORY / 'FPT_M1_EXECUTABLE_VALIDATION.json'
    risk = read(risk_path)
    identity = {'ticker': symbol, 'cutoff': cutoff, 'sector': accepted['sector'],
                'securityId': context['request']['securityId'], 'universeVersion': universe_version}
    require(all(risk['identity'][k] == v for k, v in identity.items() if k != 'universeVersion') and
            risk['formalAdoptionAuthorized'] is False and risk['reviewStatus'] == 'INDEPENDENT_REVIEW_NOT_BOUND',
            'COMPANY_RISK_DISCLOSURE_IDENTITY')
    policy_path = POLICY_DIRECTORY / 'SEP01_SEP06_OWNER_APPROVAL.json'
    policy = read(policy_path)
    require(policy['status'] == 'APPROVED_BASELINE' and policy['scope'] == {
        'ticker': symbol, 'cutoff': cutoff, 'purpose': PURPOSE} and
        set(policy['decisions']) == {f'SEP0{i}' for i in range(1, 7)}, 'COMPANY_POLICY_SCOPE')
    return {'contract': 'company-assessment-candidate-v1', 'purpose': PURPOSE,
            'identity': identity, 'methodologyId': METHODOLOGY, 'methodologyVersion': '1.0.0',
            'scoringValidity': 'PENDING_FORMAL_REVIEW_AND_AUTHORITY',
            'reconciledResearchPoints': total, 'companyAssessmentScore': None,
            'coverage': accepted['coverage'], 'categories': accepted['categories'], 'rubrics': rows,
            'riskAssessment': {'stage0': risk['detailedStage0'],
                               'externalStage0': risk['gateCandidates']['stage0']['status'],
                               'hardVeto': risk['gateCandidates']['hardVeto']['status'],
                               'financialSurvivability': 'PENDING', 'formalResidualRisk': 'NOT_RATED',
                               'analystResidualRisk': risk['gateCandidates']['residualRisk']['status'],
                               'm1Review': risk['reviewStatus'],
                               'unresolved': 'Timely access to deposits and ordinary drawable funding at material maturities.'},
            'publicationEligibility': 'PENDING', 'rankingEligibility': 'INELIGIBLE',
            'investmentActionability': 'BLOCKED',
            'predecessor': index['acceptedResult'], 'reviewSources': {'index': source_pin(index_path),
            'matrix': source_pin(matrix_path), 'risk': source_pin(risk_path), 'policy': source_pin(policy_path)}}


def review_request(packet):
    """An exact submission target. No accepted review is inferred from research."""
    return {'contract': 'company-assessment-review-request-v1', 'candidateHash': digest(packet),
            'identity': packet['identity'], 'methodologyId': packet['methodologyId'],
            'requiredRubrics': [row['id'] for row in packet['rubrics']],
            'dispositions': sorted(DISPOSITIONS | {'REJECTED'}),
            'requirements': ['Exact candidate hash and independent trusted reviewer',
                             'Evidence eligibility, route, band and maximum prerequisites',
                             'Direct and provisional lifecycle with uncertainty and triggers',
                             'Risk rubric independence from formally adopted M1'],
            'status': 'COMPANY_INDEPENDENT_FORMAL_REVIEW_REQUIRED'}


def qualify(packet, trusted_review, exact_authority, proposal):
    """Validate the scoring contract. Trusted pins must come from an authorized host."""
    identity = packet['identity']
    require((identity['ticker'], identity['cutoff'], packet['methodologyId'], packet['purpose']) ==
            ('FPT', '2026-11-13', METHODOLOGY, PURPOSE), 'COMPANY_EXACT_PILOT_IDENTITY')
    require(trusted_review is not None, 'COMPANY_INDEPENDENT_FORMAL_REVIEW_REQUIRED')
    review = json.loads(pinned(ROOT, trusted_review))
    expected = review_request(packet)
    require(review['contract'] == 'company-assessment-formal-review-v1' and
            review['identity'] == expected['identity'] and review['candidateHash'] == expected['candidateHash'] and
            review['methodologyId'] == expected['methodologyId'] and
            review['reviewMode'] == 'INDEPENDENT_FORMAL' and bool(review['reviewerReference'].strip()),
            'COMPANY_EXACT_FORMAL_REVIEW_BINDING')
    require(set(review['rubrics']) == set(expected['requiredRubrics']), 'COMPANY_FORMAL_REVIEW_COVERAGE')
    rows = {row['id']: row for row in packet['rubrics']}
    for key, review_row in review['rubrics'].items():
        require(review_row['disposition'] in DISPOSITIONS and set(review_row['verifiedChecks']) == REVIEW_CHECKS and
                bool(review_row['rationale'].strip()) and
                isinstance(review_row['qualifiedEvidence'], list) and bool(review_row['qualifiedEvidence']),
                'COMPANY_RUBRIC_REVIEW_NOT_ACCEPTED')
        row = rows[key]
        check_lifecycle(row, packet['identity']['cutoff'])
        require(review_row['assessmentHash'] == digest(row), 'COMPANY_EXACT_RUBRIC_REVIEW_BINDING')
        for evidence in review_row['qualifiedEvidence']:
            pinned(ROOT, evidence)
    require(exact_authority is not None, 'COMPANY_EXACT_EXECUTABLE_OWNER_AUTHORIZATION_REQUIRED')
    authority = json.loads(pinned(ROOT, exact_authority))
    review_hash = digest(review)
    require(proposal == executable_proposal(packet), 'COMPANY_EXECUTABLE_IDENTITY_CHANGED')
    payload = {'proposal': digest(proposal), 'candidate': expected['candidateHash'],
               'review': review_hash, 'purpose': PURPOSE, 'identity': expected['identity']}
    statement = f'Approve exact company assessment scoring authority {digest(payload)} for {PURPOSE}'
    require(authority['contract'] == 'company-assessment-exact-authority-v1' and
            authority['ownerAuthority'] == 'PROJECT_OWNER' and authority['payload'] == payload and
            authority['statement'] == statement and statement in pinned(ROOT, authority['ownerSource']).decode(),
            'COMPANY_EXACT_EXECUTABLE_OWNER_AUTHORIZATION_REQUIRED')
    validate_coverage(packet['rubrics'], packet['coverage'], packet['reconciledResearchPoints'])
    require(packet['reconciledResearchPoints'] is not None, 'COMPANY_MANDATORY_COVERAGE')
    return {**packet, 'contract': 'formal-company-assessment-v1', 'scoringValidity': 'VALID',
            'companyAssessmentScore': packet['reconciledResearchPoints'],
            'formalReview': trusted_review, 'formalAuthority': exact_authority,
            'publicationEligibility': 'REQUIRES_GOVERNED_MATERIALIZATION_AND_EXACT_RELEASE',
            'rankingEligibility': 'INELIGIBLE', 'investmentActionability': 'BLOCKED'}


def executable_proposal(packet):
    code_paths = ('tools/scoring/vn30_company_assessment.py', 'tools/scoring/vn30_research_readiness.py',
                  'skills/vn30-rollout-orchestrator/scripts/control.py', 'tools/maintenance/common.py')
    code = [source_pin(ROOT / path) for path in code_paths]
    policy = [source_pin(ROOT / 'docs/01 SYSTEM' / name) for name in (
        'INVESTMENT_POLICY.md', 'RISK_POLICY_v1.0.md', 'SCORING_MODEL_v1.0.md', 'DECISION_FRAMEWORK_v1.0.md')]
    return {'contract': 'company-assessment-executable-proposal-v1', 'status': 'PROPOSED',
            'methodologyId': METHODOLOGY, 'methodologyVersion': '1.0.0', 'purpose': PURPOSE,
            'identity': packet['identity'], 'code': code, 'codeHash': digest(code),
            'configurationHash': digest({'policy': policy, 'reviews': packet['reviewSources'],
                                         'requiredChecks': sorted(REVIEW_CHECKS)}),
            'policy': policy, 'candidateHash': digest(packet)}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', required=True, action='append')
    parser.add_argument('--cutoff', required=True)
    parser.add_argument('--universe-version', required=True)
    args = parser.parse_args()
    try:
        require(len(args.ticker) == 1, 'EXACTLY_ONE_TICKER_REQUIRED')
        packet = candidate(args.ticker[0], args.cutoff, args.universe_version)
        print(json.dumps({'candidate': packet, 'reviewRequest': review_request(packet),
                          'executableProposal': executable_proposal(packet)}, indent=2, ensure_ascii=False))
    except (OSError, KeyError, TypeError, ValueError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
