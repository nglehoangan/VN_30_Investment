#!/usr/bin/env python3
"""Validate one retained-evidence M1 pilot and emit unadopted gate candidates."""
import argparse
from datetime import datetime
from decimal import Decimal
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from tools.scoring.vn30_research_readiness import ROOT, Universe, prepare, read, require, ticker
from control import day, digest, pinned

METHOD = 'vn30-m1-reasoned-risk-v1.0'
POLICY = {path: sha for path, sha in (
    ('docs/01 SYSTEM/RISK_POLICY_v1.0.md', '3785c1bb39b80435655a1621b2afbda992c38beaff82edebc0c67b0bc54ee744'),
    ('docs/01 SYSTEM/DECISION_FRAMEWORK_v1.0.md', 'e1929fd8d8fe337c3d80fe2c76dfbd48e1f41d2d4b4a0618b42269b2635f8b1d'),
)}
CHECKS = {'eligibility', 'viability', 'financialHealth', 'governance', 'evidenceSufficiency',
          'mandate', 'integrity', 'survivability', 'quantifiability', 'residualRisk'}
VETO = ('mandate', 'integrity', 'survivability', 'quantifiability')
MATERIALITY = {'NON_MATERIAL_LIMITATION', 'MATERIAL_BUT_BOUNDED', 'MATERIAL_OUTCOME_UNRESOLVED',
               'AFFIRMATIVE_VETO_EVIDENCE'}
RESIDUAL = {'LOW', 'MODERATE', 'ELEVATED_CONTROLLED', 'ELEVATED_WEAK', 'HIGH', 'UNACCEPTABLE'}
REJECTION_CODES = {f'MR{i:02d}' for i in range(1, 9)}


def text(value):
    return isinstance(value, str) and bool(value.strip())


def pointer(doc, path):
    require(isinstance(path, str) and path.startswith('/'), 'M1_SOURCE_POINTER_REQUIRED')
    for part in path.split('/')[1:]:
        part = part.replace('~1', '/').replace('~0', '~')
        if isinstance(doc, list):
            require(part.isascii() and part.isdecimal(), 'M1_SOURCE_POINTER_REQUIRED')
            doc = doc[int(part)]
        else:
            doc = doc[part]
    return doc


def number(value):
    require(type(value) in (int, str), 'M1_NUMBER_REQUIRED')
    result = Decimal(value)
    require(result.is_finite(), 'M1_NUMBER_REQUIRED')
    return result


def refs(ids, eligible, code):
    require(isinstance(ids, list) and bool(ids) and len(ids) == len(set(ids)) and set(ids) <= set(eligible), code)


def evidence_records(items, identity):
    verified = {}
    for item in items:
        key, kind = item['id'], item['type']
        require(text(key) and key not in verified and text(item['statement']), 'M1_EVIDENCE_ID_OR_STATEMENT')
        require(item['ticker'] == identity['ticker'], 'M1_EVIDENCE_ISSUER')
        require(item['scope'] in identity['scopes'] and text(item['unit']), 'M1_EVIDENCE_SCOPE_OR_UNIT')
        if kind == 'E1':
            require(day(item['periodEnd']) <= day(item['availableBy']) <= identity['cutoff'],
                    'M1_SOURCE_DATE_INELIGIBLE')
            raw = json.loads(pinned(ROOT, item['source']))
            if isinstance(raw, dict) and 'ticker' in raw:
                require(raw['ticker'] == identity['ticker'], 'M1_SOURCE_ISSUER')
            observed = pointer(raw, item['pointer'])
            if isinstance(observed, dict):
                require(observed.get('ticker', identity['ticker']) == identity['ticker'], 'M1_SOURCE_ISSUER')
                if 'publicBy' in observed:
                    require(day(observed['publicBy']) == item['availableBy'], 'M1_SOURCE_DATE_MISMATCH')
            expected = item['value']
            require(observed == expected or (type(observed) is int and str(observed) == expected),
                    'M1_SOURCE_VALUE_MISMATCH')
        else:
            refs(item['refs'], verified, 'M1_EVIDENCE_LINEAGE')
            if kind == 'E2':
                calculate(item, verified)
            elif kind == 'E3':
                require(text(item['assumption']) and text(item['uncertainty']) and item['observed'] is False,
                        'M1_UNSUPPORTED_ASSUMPTION')
                if 'value' in item:
                    number(item['value'])
                if 'retainedModel' in item:
                    model = json.loads(pinned(ROOT, item['retainedModel']))
                    require(pointer(model, item['modelPointer']) == item['scenario'], 'M1_RETAINED_MODEL_MISMATCH')
                if item.get('calculation') == 'STATIC_LIQUIDITY':
                    cash, deposits, obligations = (verified[k] for k in item['refs'])
                    require(all(e['scope'] == item['scope'] and e['unit'] == item['unit']
                                for e in (cash, deposits, obligations)), 'M1_CALCULATION_SCOPE')
                    fraction = number(item['fraction'])
                    require(0 <= fraction <= 1 and number(item['value']) ==
                            number(cash['value']) + fraction * number(deposits['value']) -
                            number(obligations['value']), 'M1_ARITHMETIC_MISMATCH')
                if item.get('calculation') == 'SEVERE_STRESS_REPLAY':
                    replay_stress(item['scenario'])
            else:
                require(kind == 'E4' and text(item['reasoning']), 'M1_JUDGMENT_REQUIRED')
                refs(item['counterevidence'], verified, 'M1_MATERIAL_COUNTEREVIDENCE_REQUIRED')
        verified[key] = item
    return verified


def calculate(item, verified):
    operands = [verified[k] for k in item['refs']]
    require(all(e['type'] != 'E4' and e['scope'] == item['scope'] for e in operands),
            'M1_CALCULATION_SCOPE')
    values = [number(e['value']) for e in operands]
    operator = item['operator']
    if operator == 'RATIO':
        require(len(values) == 2 and values[1] != 0 and operands[0]['unit'] == operands[1]['unit'] and
                item['unit'] == 'RATIO', 'M1_CALCULATION_OPERANDS')
        result = values[0] / values[1]
    else:
        require(all(e['unit'] == item['unit'] for e in operands), 'M1_CALCULATION_UNIT')
        if operator == 'SUM':
            result = sum(values)
        else:
            require(operator == 'DIFFERENCE' and len(values) == 2, 'M1_CALCULATION_OPERATOR')
            result = values[0] - values[1]
    require(abs(result - number(item['value'])) <= Decimal('0.00000001'), 'M1_ARITHMETIC_MISMATCH')


def replay_stress(scenario):
    def d(key):
        return Decimal(str(scenario[key]))

    revenue = d('revenue') * (1 - d('contraction'))
    ebit = revenue * d('margin')
    interest = d('interest') + d('debt') * d('rateShock')
    working_capital = revenue * d('workingCapitalRate')
    # Follow the retained scenario: tax on post-interest earnings, CAPEX once,
    # and principal and leases outside operating cash.
    operating = (ebit - interest) * (1 - d('tax')) - working_capital
    fcf = operating - d('capex')
    surplus = d('openingLiquidity') + d('committedFunding') + fcf - d('principal') - d('operatingLease')
    expected = {'stressedRevenue': revenue, 'ebit': ebit, 'stressedInterest': interest,
                'workingCapital': working_capital, 'operatingCashProxy': operating,
                'stressedFcfProxy': fcf, 'surplus': surplus}
    require(all(abs(d(key) - value) <= Decimal('1') for key, value in expected.items()) and
            abs(d('stressedInterestCoverage') - ebit / interest) <= Decimal('0.00000001'),
            'M1_STRESS_REPLAY_MISMATCH')


def from_observations(key, evidence):
    row = evidence[key]
    return (row['type'] == 'E1' and row.get('value') is not None) or (row['type'] == 'E2' and
                                   all(from_observations(ref, evidence) for ref in row['refs']))


def outcomes(checks, evidence):
    require(set(checks) == CHECKS, 'M1_REQUIREMENT_COVERAGE')
    states = {}
    for key, row in checks.items():
        require(text(row['policy']) and text(row['rationale']) and text(row['trigger']), 'M1_REASONING_REQUIRED')
        refs(row['support'], evidence, 'M1_SUPPORT_REQUIRED')
        refs(row['counterevidence'], evidence, 'M1_MATERIAL_COUNTEREVIDENCE_REQUIRED')
        require(row['judgment'] in evidence and evidence[row['judgment']]['type'] == 'E4',
                'M1_JUDGMENT_REQUIRED')
        require(evidence[row['judgment']]['refs'] == row['support'] and
                evidence[row['judgment']]['counterevidence'] == row['counterevidence'], 'M1_JUDGMENT_BINDING')
        issue = row['issue']
        require(issue['classification'] in MATERIALITY and
                all(text(issue[k]) for k in ('missing', 'channel', 'severity', 'plausibility', 'mitigants')) and
                type(issue['canChangeConclusion']) is bool, 'M1_MATERIALITY_REQUIRED')
        status = row['status']
        if key in VETO:
            require(status in ('PENDING', 'ACTIVE', 'CLEAR'), 'M1_VETO_STATUS')
            require((status == 'PENDING') == (issue['classification'] == 'MATERIAL_OUTCOME_UNRESOLVED') and
                    (status == 'ACTIVE') == (issue['classification'] == 'AFFIRMATIVE_VETO_EVIDENCE') and
                    (status != 'CLEAR' or not issue['canChangeConclusion']), 'M1_VETO_MATERIALITY_CONFLICT')
            if key == 'survivability' and status == 'CLEAR':
                refs(row.get('affirmativeSources'), row['support'], 'M1_AFFIRMATIVE_SURVIVAL_BASIS_REQUIRED')
                require(all(from_observations(k, evidence) for k in row['affirmativeSources']),
                        'M1_UNSUPPORTED_DEPOSIT_OR_FUNDING_ASSUMPTION')
        elif key == 'residualRisk':
            require(status in RESIDUAL | {'NOT_RATED'}, 'M1_RESIDUAL_STATUS')
        else:
            require(status in ('PASS', 'CONDITIONAL', 'FAIL', 'PENDING'), 'M1_STAGE_COMPONENT')
        states[key] = status
    veto = 'ACTIVE' if 'ACTIVE' in [states[k] for k in VETO] else (
        'PENDING' if 'PENDING' in [states[k] for k in VETO] else 'CLEAR')
    stage = next((label for applies, label in (
        (states['eligibility'] == 'FAIL', 'FAIL — INELIGIBLE'),
        (veto == 'ACTIVE', 'FAIL — RISK VETO'),
        (any(states[k] == 'FAIL' for k in ('viability', 'financialHealth', 'governance')), 'FAIL — INVESTABILITY'),
        (veto == 'PENDING', 'PENDING — RISK POLICY REVIEW'),
        (any(states[k] == 'PENDING' for k in CHECKS - set(VETO) - {'residualRisk'}),
         'PENDING — INSUFFICIENT EVIDENCE'),
        (any(states[k] == 'CONDITIONAL' for k in CHECKS - set(VETO) - {'residualRisk'}), 'PASS WITH CONDITIONS'),
        (True, 'PASS')) if applies))
    return stage, veto, states['residualRisk']


def validate_review(review, analyst, evidence):
    require(review['analystHash'] == digest(analyst) and text(review['reviewer']) and
            review['reviewer'] != analyst['analyst'], 'M1_DISTINCT_REVIEW_AND_HASH_REQUIRED')
    require(type(review['revision']) is int and review['revision'] in (0, 1) and
            review['revision'] == analyst['revision'], 'M1_REVIEW_REVISION_LIMIT')
    require(review['disposition'] in ('ACCEPTED_FOR_PILOT', 'REJECTED', 'REVISION_REQUIRED') and
            set(review['requirements']) == CHECKS, 'M1_REVIEW_DISPOSITION_REQUIRED')
    require(bool(review['findings']) == (review['disposition'] != 'ACCEPTED_FOR_PILOT'), 'M1_REVIEW_FINDINGS_REQUIRED')
    for finding in review['findings']:
        require(finding['code'] in REJECTION_CODES and finding['requirement'] in CHECKS and
                all(text(finding[k]) for k in ('disputedJudgment', 'defect', 'impact', 'minimumCorrection')),
                'M1_REVIEW_FINDING_INCOMPLETE')
        refs(finding['inspected'], evidence, 'M1_REVIEW_EVIDENCE_REQUIRED')


def validate(analyst, context, review=None):
    request = context['request']
    identity = analyst['identity']
    require(analyst['contract'] == 'vn30-m1-risk-analyst-v1' and analyst['methodology'] == METHOD and
            text(analyst['analyst']) and type(analyst['revision']) is int and analyst['revision'] in (0, 1),
            'M1_ANALYST_CONTRACT')
    require(all(identity[k] == request[source] for k, source in (
        ('ticker', 'ticker'), ('securityId', 'securityId'), ('cutoff', 'referenceDate'), ('sector', 'sector'))),
        'M1_EXECUTION_IDENTITY')
    require(analyst['policy'] == POLICY, 'M1_POLICY_IDENTITY')
    for path, sha in POLICY.items():
        pinned(ROOT, {'path': path, 'sha256': sha})
    require(set(analyst) <= {'contract', 'methodology', 'analyst', 'revision', 'identity', 'policy',
                            'evaluatedAt', 'freeze', 'checks', 'proposed', 'managementResponses'},
            'M1_AUTHORITY_OR_UNKNOWN_FIELD')
    evaluated = datetime.fromisoformat(analyst['evaluatedAt'])
    require(evaluated.utcoffset() is not None and evaluated.date().isoformat() >= identity['cutoff'],
            'M1_EVALUATION_DATE')
    freeze = json.loads(pinned(ROOT, analyst['freeze']))
    require(freeze['identity'] == identity and freeze['contract'] == 'vn30-m1-retained-freeze-v1',
            'M1_FREEZE_IDENTITY')
    evidence = evidence_records(freeze['evidence'], identity)
    stage, veto, risk = outcomes(analyst['checks'], evidence)
    require(analyst['proposed'] == {'stage0': stage, 'hardVeto': veto, 'residualRisk': risk},
            'M1_PROPOSED_GATES_INCONSISTENT')
    for response in analyst['managementResponses']:
        refs(response['refs'], evidence, 'M1_RESPONSE_EVIDENCE')
        require(all(text(response[k]) for k in ('response', 'timing', 'feasibility', 'amount',
                    'dependency', 'constraints', 'confidence', 'remainingRisk')) and response['committed'] is False,
                'M1_MANAGEMENT_RESPONSE_REQUIRED')
    if review is not None:
        validate_review(review, analyst, evidence)
    external_stage = 'UNKNOWN' if stage.startswith('PENDING') else 'FAIL' if stage.startswith('FAIL') else stage
    as_of = identity['cutoff'] + 'T23:59:59.999Z'
    gates = {}
    for key, status, owner, supporting_checks in (
        ('stage0', external_stage, 'M1_STAGE_0', sorted(CHECKS - {'residualRisk'})),
        ('hardVeto', veto, 'M1_RISK_POLICY', VETO),
        ('residualRisk', risk, 'M1_RISK_POLICY', ('residualRisk',)),
    ):
        gates[key] = None if status == 'NOT_RATED' else {
            'owner': owner, 'methodologyId': METHOD, 'asOf': as_of, 'evaluatedAt': analyst['evaluatedAt'],
            'status': status, 'evidenceRefs': [analyst['checks'][check]['judgment'] for check in supporting_checks],
        }
    return {'status': 'VALIDATED_PILOT_ONLY', 'identity': identity, 'methodology': METHOD, 'analystHash': digest(analyst),
            'freeze': analyst['freeze'], 'evidenceIds': list(evidence), 'detailedStage0': stage,
            'reviewStatus': review['disposition'] if review else 'INDEPENDENT_REVIEW_NOT_BOUND',
            'gateCandidates': gates, 'formalAdoptionAuthorized': False, 'productionAuthorized': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', required=True, action='append')
    for flag in ('cutoff', 'sector', 'universe-version', 'analyst'):
        parser.add_argument('--' + flag, required=True)
    parser.add_argument('--reviewer')
    args = parser.parse_args()
    try:
        require(len(args.ticker) == 1, 'EXACTLY_ONE_TICKER_REQUIRED')
        symbol = ticker(args.ticker[0])
        context = prepare({'ticker': symbol, 'referenceDate': args.cutoff, 'sector': args.sector,
                           'skill': 'equity-s1-s5-assessment', 'purpose': 'RETROSPECTIVE_RESEARCH'},
                          Universe(args.universe_version))
        print(json.dumps(validate(read(args.analyst), context, read(args.reviewer) if args.reviewer else None),
                         ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, TypeError, ArithmeticError, IndexError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error)}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
