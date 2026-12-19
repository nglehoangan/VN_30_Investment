#!/usr/bin/env python3
"""Replay the owner-approved FPT REJ research amendment using the serial rollout."""
import argparse
from html import escape
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.scoring import vn30_fpt_targeted_capital_evidence as targeted  # noqa: E402

shared = targeted.shared
DIR = ROOT / 'docs/fundamental-data-engine/fpt-capital-allocation/rej-v1.0'
EVALUATOR = 'tools/scoring/evaluate_fpt_rej.mjs'
TARGETS = ('CA-REINV', 'CA-DIL')


def execute(args, store):
    universe, request, _ = shared.construct_candidate(args)
    candidate = shared.read(DIR / 'CANDIDATE.json')
    inputs = json.loads(shared.pinned(ROOT, candidate['inputs']))
    approval = json.loads(shared.pinned(ROOT, inputs['approval']))
    for role in ('host', 'evaluator', 'implementation'):
        shared.pinned(ROOT, candidate[role])
    shared.require(approval['status'] == 'APPROVED_RESEARCH_BASELINE' and request['ticker'] == 'FPT'
                   and args.cutoff == '2026-11-13' and candidate['evaluator']['path'] == EVALUATOR
                   and candidate['host']['path'] == str(Path(__file__).relative_to(ROOT)), 'REJ_CANDIDATE_SCOPE')
    raw = shared.pinned(ROOT, candidate['result'])

    def replay(fd=None):
        call = subprocess.run(['node', EVALUATOR, '--ticker', request['ticker']], cwd=ROOT, capture_output=True,
                              pass_fds=() if fd is None else (fd,))
        shared.require(call.returncode == 0 and call.stdout == raw,
                       'REJ_EXECUTABLE_REPLAY: ' + call.stderr.decode(errors='replace'))
        return json.loads(call.stdout)

    prior = json.loads(shared.pinned(ROOT, inputs['targeted']))
    request['parameters'] = {'category': 'CA', 'methodologyVersion': approval['id'],
                             'priorAcceptedCategories': ['BQ', 'FH', 'GQ', 'IC', 'VAL', 'RG'],
                             'executionScope': 'ISOLATED_REJ_RESEARCH_ONLY', 'researchCandidateHash': shared.digest(candidate)}
    request['bindings'] = [{'kind': 'ASSESSMENT', 'subjectTicker': request['ticker'],
                            'reference': inputs['approval']['path'], 'sha256': inputs['approval']['sha256']}]
    context = shared.prepare(request, universe)
    rollout = shared.Rollout(store, universe)
    queue = rollout.plan([request])

    def work(job, checkpoint):
        steps = []

        def record(stage, payload):
            checkpoint(stage, payload)
            steps.append({'subjectTicker': job['request']['ticker'], 'stage': stage, 'result': payload})

        digest = shared.digest
        initial = replay()
        shared.require_input_identity(job, initial)
        shared.require(job['permissions'] == shared.PERMISSIONS and not any(job['permissions'].values()) and
                       job['request']['parameters']['researchCandidateHash'] == digest(candidate), 'REJ_ISOLATED_AUTHORITY')
        review = json.loads(shared.pinned(ROOT, inputs['review']))
        record('DATA_FREEZE', inputs['freezes'])
        record('ANALYST_PROPOSAL', review['proposal'])
        record('INITIAL_REASONABLENESS_REVIEW', inputs['review'])
        record('ANALYST_REVISION', {'count': review['revisionCount']})
        record('FINAL_REASONABLENESS_REVIEW', inputs['review'])
        record('EXECUTABLE_VALIDATION', {'result': candidate['result'], 'assessments': {
            key: period['assessments'] for key, period in initial['periods'].items()}})
        record('EFFECTIVE_SCORE', initial['selected'])
        before = prior['aggregation']['effectiveScores']
        after = initial['aggregation']['effectiveScores']
        stable = lambda rows: [row for row in rows if row['id'] not in TARGETS]
        shared.require(len(stable(before)) == 21 and stable(before) == stable(after) and
                       initial['formalGates'] == prior['investmentDecisionInput']['gates'], 'REJ_PREPARE_PREDECESSOR_DRIFT')
        prepared = {'methodology': approval['id'], 'cutoff': args.cutoff, 'targetEffective': initial['selected'],
                    'baselineHashes': {'preservedScores': digest(stable(before)), 'prior': inputs['targeted']['sha256']},
                    'formalGates': initial['formalGates']}
        record('PREPARE', prepared)
        adoption = {'status': 'ADOPTED_FOR_ISOLATED_RESEARCH', 'executionId': job['executionId'],
                    'prepareHash': digest(prepared), 'owner': inputs['approval'], 'formalAssessmentAdoptionGranted': False}
        record('ASSESSMENT_ADOPTION', adoption)
        preflight = {'status': 'AUTHORIZED_FOR_ISOLATED_VALIDATION', 'adoptionHash': digest(adoption),
                     'evaluation': candidate['result'], 'permissions': shared.PERMISSIONS.copy()}
        record('PREFLIGHT', preflight)
        result = replay(rollout.lock_fd)
        shared.require(result == initial and result['aggregation']['formalScore'] is None and
                       not any(result[key] for key in ('formalRankingEligible', 'investmentActionable', 'productionAuthorized',
                                                       'publicationAuthorized')), 'REJ_SCORE_PREFLIGHT')
        record('SCORING', {'status': 'SCORED_RESEARCH_ONLY', 'preflightHash': digest(preflight),
                           'aggregation': result['aggregation'], 'scorecard': result['scorecard']})

        def line(values, cell):
            return '<tr>' + ''.join(f'<{cell}>{escape(str(value))}</{cell}>' for value in values) + '</tr>'

        def display(points):
            return 'N/R' if points is None else points

        rows = [line(['Rubric', 'Weight', 'Effective', 'Direct current', 'FY', 'Status', 'Route'], 'th')]
        for row in result['scorecard']:
            rows.append(line([row['id'], row['weight'], display(row['points']), display(row.get('currentAssessmentPoints', row['points'] if row['validity'] == 'CONFIRMED_CURRENT' else None)),
                              display(row['historicalPoints']), row['validity'], row['route'] or '—'], 'td'))
        score = display(result['aggregation']['completeResearchScore'])
        html = ('<!doctype html><html lang="en"><meta charset="utf-8"><title>FPT REJ research scorecard</title>'
                '<h1>FPT REJ v1.0 research scorecard</h1><p>13 November 2026</p>'
                f'<p>Full REJ research score {score}/100. Contains provisional research points. Formal score N/R.</p>'
                '<p>Versioned research semantics. Cross-version score equivalence is unverified.</p>'
                '<table>' + ''.join(rows) + '</table></html>\n')
        record('RESEARCH_SCORECARD', {'format': 'text/html', 'html': html})
        return {'ticker': job['request']['ticker'], 'executionId': job['executionId'], 'status': 'COMPLETED',
                'blockers': [], 'evidence': steps}

    completed = rollout.run_next(queue, shared.Worker(request['skill'], work, 'IDEMPOTENT'),
                                 retry_ticker=context['request']['ticker'])
    shared.require(completed is not None, 'REJ_EXECUTION_RECEIPT')
    return {'methodology': approval['id'], 'queueId': queue, **completed}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for flag in ('ticker', 'cutoff', 'universe-version'):
        parser.add_argument('--' + flag, action=shared.Once, required=True)
    args = parser.parse_args()
    try:
        with TemporaryDirectory(prefix='vn30-rej-') as store:
            result = execute(args, Path(store))
    except (ValueError, KeyError, OSError) as error:
        result = {'status': 'BLOCKED', 'blockers': [str(error)]}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status'] == 'COMPLETED' else 1


if __name__ == '__main__':
    sys.exit(main())
