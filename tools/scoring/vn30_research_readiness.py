#!/usr/bin/env python3
"""Prepare, stage or read back one governed VN30 research job."""
import argparse
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
CONTROL = ROOT / 'skills/vn30-rollout-orchestrator/scripts'
sys.path.insert(0, str(CONTROL))
from control import PERMISSIONS, Rollout, Universe, pinned, prepare, read, ticker  # noqa: E402

DIRECTORY = ROOT / 'docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0'
METHOD = 'vn30-unified-research-methodology-v1.0'


def require(ok, code):
    if not ok:
        raise ValueError(code)


def document(pin):
    return json.loads(pinned(ROOT, pin))


def validate_coverage(rows, coverage, full_score):
    require(len(rows) == 23 and len({row['id'] for row in rows}) == 23 and
            sum(row['max'] for row in rows) == 100, 'RESEARCH_RUBRIC_SCOPE')
    statuses = {'CONFIRMED_CURRENT', 'PROVISIONAL', 'N/R'}
    for row in rows:
        points = row['effectivePoints']
        status = row['status']
        require(status in statuses and ((points is None) == (status == 'N/R')) and
                (points is None or type(points) is int and 0 <= points <= row['max']),
                'RESEARCH_POINTS_OR_VALIDITY')
        if status == 'PROVISIONAL':
            require(row.get('historicalOrigin') and row.get('applicability') and row['directCurrentPoints'] is None,
                    'RESEARCH_PROVISIONAL_DISCLOSURE')

    def measure(selected):
        return {'count': len(selected), 'weight': sum(row['max'] for row in selected),
                'points': sum(row['effectivePoints'] or 0 for row in selected)}

    rated = [row for row in rows if row['effectivePoints'] is not None]
    groups = {'effective': rated, 'confirmedCurrent': [row for row in rows if row['status'] == 'CONFIRMED_CURRENT'],
              'provisional': [row for row in rows if row['status'] == 'PROVISIONAL'],
              'genuineNR': [row for row in rows if row['status'] == 'N/R']}
    require({**{key: measure(value) for key, value in groups.items()}, 'completedAssessments': len(rows)} == coverage,
            'RESEARCH_COVERAGE_MISMATCH')
    require(full_score == (measure(rated)['points'] if len(rated) == 23 else None), 'RESEARCH_FULL_VS_PARTIAL')


def readback(index, symbol, cutoff):
    require(index.get('contract') == 'vn30-accepted-research-index-v1' and index.get('ticker') == symbol and
            index.get('cutoff') == cutoff and index.get('status') == 'ACCEPTED_RESEARCH_ONLY', 'RESEARCH_INDEX_IDENTITY')
    require(all(index.get(key) is False for key in ('researchPublicationAuthorized', 'officialOverwriteAuthorized',
                                                    'rankingAuthorized')), 'RESEARCH_PUBLICATION_OR_RANKING_DENIED')
    record = document(index['acceptedResult'])
    owner = document(index['acceptance'])
    accepted = document(owner['approvedResult'])
    authority = ('formalScoringAuthorized', 'productionAuthorized', 'publicationAuthorized', 'investmentActionabilityAuthorized')
    owner_text = pinned(ROOT, owner['ownerDirection']).decode()
    execution = document(owner['execution'])
    require(owner.get('status') == record.get('authority') == 'ACCEPTED_RESEARCH_ONLY' and
            all(owner.get(key) is False for key in authority) and record['formalScore'] is None and
            'REJ v1.0 Implementation & FPT Validation Final Closure.' in owner_text and
            execution['status'] == 'COMPLETED' and execution['permissions'] == PERMISSIONS,
            'RESEARCH_ACCEPTANCE_REQUIRED')
    require(all(row['ticker'] == symbol and row['cutoff'] == cutoff and row['methodology'] == index['methodology']
                for row in (owner, record, accepted)) and record['source'] == owner['approvedResult'] and
            record['acceptance'] == index['acceptance'] and
            index['methodology'] == 'reasoned-economic-judgment-v1.0', 'RESEARCH_METHOD_OR_CUTOFF_MISMATCH')
    scored = next(row['result']['aggregation'] for row in execution['evidence'] if row['stage'] == 'SCORING')
    require(scored == accepted['aggregation'], 'RESEARCH_ACCEPTED_EXECUTION_MISMATCH')
    validate_coverage(record['rubrics'], record['coverage'], record['researchScore'])
    canonical = {row['id']: row for row in accepted['scorecard']}
    require(all((row['effectivePoints'], row['status'], row['max'], row['category']) ==
                (canonical[row['id']]['points'], canonical[row['id']]['validity'],
                 canonical[row['id']]['weight'], canonical[row['id']]['category']) for row in record['rubrics']) and
            record['researchScore'] == scored['completeResearchScore'] and
            record['ratedWeight'] == scored['ratedWeight'] and record['assessedPoints'] == scored['assessedPoints'] and
            record['categories'] == scored['categories'], 'RESEARCH_APPROVED_SCORE_MISMATCH')
    document(record['pending'])
    pinned(ROOT, index['formalRecord'])
    pinned(ROOT, index['humanReadable'])
    return {'contract': 'vn30-research-result-read-model-v1', 'record': record,
            'separateOfficialRecord': index['formalRecord'], 'authority': index['status'], 'workersInvoked': 0}


def run(args):
    require(len(args.ticker) == 1, 'EXACTLY_ONE_TICKER_REQUIRED')
    symbol = ticker(args.ticker[0])
    require(args.methodology_version == METHOD, 'UNSUPPORTED_RESEARCH_METHODOLOGY')
    from tools.scoring.vn30_research_worker import CAMPAIGN, MODES, WR01, execute, registration
    if args.authorization and (not args.universe_version or not args.mode or not args.store or not args.sector):
        registry = read(WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json')
        matches = [pin for pin in registry['grants'] if pin['sha256'] == args.authorization]
        require(len(matches) == 1, 'MATCHING_OWNER_EXECUTION_AUTHORIZATION_REQUIRED')
        from_grant = document(matches[0])
        if from_grant['contract'] == CAMPAIGN:
            identity = from_grant['identity']
            args.universe_version = args.universe_version or identity['universe']['version']
            args.mode = args.mode or identity['mode']
            args.sector = args.sector or identity['sector']
            args.store = args.store or str((ROOT / matches[0]['path']).parent)
    require(args.mode and args.universe_version, 'MODE_AND_UNIVERSE_REQUIRED')

    if getattr(args, 'worker_registry', False):
        require(args.mode == 'readback', 'WORKER_REGISTRY_REQUIRES_READBACK')
        return registration()
    universe = Universe(args.universe_version, ROOT)
    if args.mode == 'readback':
        index = read(DIRECTORY / 'FPT_APPROVED_RESEARCH_RESULT_INDEX.json')
        output = readback(index, symbol, args.cutoff)
        sector = output['record']['sector']
        require(args.sector is None or args.sector == sector, 'RETAINED_SECTOR_MISMATCH')
        prepare({'ticker': symbol, 'skill': 'equity-s1-s5-assessment', 'referenceDate': args.cutoff,
                 'purpose': 'RETROSPECTIVE_RESEARCH', 'sector': sector}, universe)
        return output
    readiness = read(DIRECTORY / 'VN30_ROLLOUT_READINESS_MATRIX.json')
    retained = readiness['contexts'].get(symbol)
    if retained and retained['cutoff'] == args.cutoff:
        require(args.sector is None or args.sector == retained['sector'], 'RETAINED_SECTOR_MISMATCH')
        pinned(ROOT, retained['source'])
        pinned(ROOT, retained['result'])
        sector = retained['sector']
    else:
        retained = None
        require(args.sector is not None, 'EXPLICIT_APPROVED_SECTOR_REQUIRED')
        sector = args.sector
    request = {'ticker': symbol, 'skill': 'equity-s1-s5-assessment', 'referenceDate': args.cutoff,
               'purpose': 'RETROSPECTIVE_RESEARCH', 'sector': sector,
               'parameters': {'methodologyVersion': METHOD, 'executionMode': args.mode,
                              'evidenceAcquisitionPolicy': 'RETAINED_ONLY', 'outputScope': 'READINESS_ONLY'}}
    if args.mode in MODES:
        standing = getattr(args, '_standing_execution', None)
        if standing and 'retainedNativeCandidates' in standing.subject and not args.result_readback:
            # Retained candidate verification is not an FR execution receipt.
            from tools.scoring.annual_reassessment import require_financial_execution
            require_financial_execution(dict(ticker=symbol, sector=sector, cutoff=args.cutoff,
                                             universe=universe.pin, mode=args.mode, methodology=METHOD),
                                        standing.subject.get('financialReporting'))
        if args.authorization and not args.analyst:
            from tools.scoring import vn30_research_worker as worker
            from tools.scoring import vn30_campaign_review as campaign
            pin, grant = worker.authorization(args, prepare(request, universe),
                                              worker.resolve_worker(args.mode, sector))
            if grant['contract'] == worker.CAMPAIGN:
                return campaign.run(args, universe, request, pin, grant)
        return execute(args, universe, request)
    context = prepare(request, universe)
    output = {'status': 'PREPARED', 'mode': args.mode, 'context': context, 'retainedContext': retained,
              'retainedInventoryStatus': 'EXACT_CONTEXT_FOUND' if retained else 'INVENTORY_REQUIRED',
              'retainedDataOrder': read(DIRECTORY / 'VN30_SKILL_RESPONSIBILITY_MATRIX.json')['retainedDataOrder'],
              'workersInvoked': 0, 'financialAssessmentsInvoked': 0, 'evidenceAcquired': 0, 'scoreWrites': 0}
    if args.mode != 'prepare-only':
        with TemporaryDirectory(prefix='vn30-readiness-') as temporary:
            serial = Rollout(Path(temporary), universe)
            queue = serial.plan([request])
            output['queue'] = {'id': queue, 'concurrency': 1, 'status': serial.status(queue)}
        output['status'] = 'DRY_RUN_COMPLETE' if args.mode == 'dry-run' else 'PLAN_COMPLETE'
        matrix = read(DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']
        output['routePlan'] = [{'id': row['rubric'], 'sector': sector, 'approvedSources': row['sources'],
                                'sectorDispatch': row['sectorDispatch'], 'proxy': row['approvedProxy'],
                                'rej': row['rejApplicability']} for row in matrix]
        output['economicWorkerStatus'] = ('STAGED_CODEX_RESEARCH_AVAILABLE_WITH_EXACT_OWNER_AUTHORIZATION'
                                          if any(sector in worker['sectors'] for worker in registration()['workers'])
                                          else 'SECTOR_NOT_EXECUTION_QUALIFIED')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--ticker', action='append', required=True)
    parser.add_argument('--cutoff', required=True)
    parser.add_argument('--mode', choices=('prepare-only', 'plan-only', 'dry-run', 'readback',
                                                         'full-research-assessment', 'incremental-research-assessment'))
    parser.add_argument('--universe-version')
    parser.add_argument('--sector')
    parser.add_argument('--methodology-version', default=METHOD)
    parser.add_argument('--authorization', help='SHA-256 of a registered owner grant')
    parser.add_argument('--store', help='Dedicated directory beneath the system temporary directory')
    parser.add_argument('--analyst', type=Path)
    parser.add_argument('--reviewer', type=Path)
    parser.add_argument('--result-readback', action='store_true')
    parser.add_argument('--worker-registry', action='store_true')
    try:
        args = parser.parse_args()
        require((args.mode is None and args.authorization) or args.mode in ('full-research-assessment', 'incremental-research-assessment') or
                not any((args.authorization, args.store, args.analyst, args.reviewer, args.result_readback)),
                'EXECUTION_OPTIONS_REQUIRE_ASSESSMENT_MODE')
        require(not args.result_readback or not (args.analyst or args.reviewer), 'READBACK_WITH_SUBMISSION_DENIED')
        print(json.dumps(run(args), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, TypeError, AttributeError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error), 'workersInvoked': 0}), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
