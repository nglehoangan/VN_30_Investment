"""Staged, retained-only research adapter for the VN30 readiness front door."""
import json
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
import subprocess
from tools.scoring.vn30_research_readiness import DIRECTORY, METHOD, ROOT, require, validate_coverage
from platform_lock import run_leased
from tools.maintenance.campaign_retention import isolated_store

from control import Rollout, Worker, atomic, day, digest, pinned, prepare, read, require_input_identity

WR01 = DIRECTORY.parent / 'wr01-v1.0'
MODES = ('full-research-assessment', 'incremental-research-assessment')
POLICY = {'evidencePolicy': 'RETAINED_ONLY', 'outputScope': 'ISOLATED_RESEARCH_ONLY'}
CAMPAIGN = 'vn30-wr01-campaign-grant-v2'
CAMPAIGN_POLICY = {'evidencePolicy': 'QUALIFIED_PUBLIC_RESEARCH',
                   'outputScope': 'ISOLATED_RESEARCH_ONLY'}
REJ = 'reasoned-economic-judgment-v1.0'
CHECKS = {f'RV0{i}' for i in range(1, 7)}
NR_CODES = {'DATA_MAPPING_GAP', 'DATA_UTILIZATION_GAP', 'SOURCE_QUALIFICATION_GAP',
            'ANALYTICAL_METHOD_GAP', 'MATERIAL_COMPARABILITY_GAP', 'MATERIAL_ECONOMIC_INSUFFICIENCY'}


# Only these already-registered exact historical grants retain their prior
# resolver semantics. Newly registered subjects cannot select this behavior.
HISTORICAL_EXECUTION_GRANTS = frozenset({
    'fc6727bbe3875dd73b4d0a622c7780e630991302e9dde8365a953864e2605374',
    'c5f4101709c56fd1869541557d578b32aad11029b6cacc6e011aa81af886c2f3',
    'e63c43608c9f65ccfe9b9541ffacf86c6720bfb1a496aff9ed612860aa68342a',
})


def financial_trace(pin, grant):
    if pin['sha256'] in HISTORICAL_EXECUTION_GRANTS:
        return None
    from tools.scoring.annual_reassessment import require_financial_execution

    return require_financial_execution(grant['identity'], grant.get('financialReporting'))


def text(value):
    return isinstance(value, str) and bool(value.strip())


def registration():
    registry = read(WR01 / 'RESEARCH_WORKER_REGISTRY.json')
    require(registry['contract'] == 'vn30-research-worker-registry-v1', 'RESEARCH_WORKER_REGISTRY_INVALID')
    return registry


def resolve_worker(mode, sector):
    matches = [row for row in registration()['workers']
               if (row['id'], row['version'], row['methodology']) == ('vn30-codex-research', '1.0', METHOD)
               and mode in row['modes']]
    require(len(matches) == 1, 'RESEARCH_WORKER_NOT_REGISTERED')
    require(sector in matches[0]['sectors'], 'SECTOR_NOT_EXECUTION_QUALIFIED')
    return matches[0]


def authorization(args, context, worker):
    registry = read(WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json')
    require(registry['contract'] == 'vn30-wr01-owner-authorizations-v1', 'OWNER_AUTHORITY_REGISTRY_INVALID')
    matches = [pin for pin in registry['grants'] if pin['sha256'] == args.authorization]
    require(len(matches) == 1, 'MATCHING_OWNER_EXECUTION_AUTHORIZATION_REQUIRED')
    pin = matches[0]
    grant = json.loads(pinned(ROOT, pin))
    request = context['request']
    identity = {'ticker': request['ticker'], 'cutoff': request['referenceDate'], 'sector': request['sector'],
                'mode': args.mode, 'universe': request['universe'], 'methodology': METHOD}
    if grant.get('contract') == CAMPAIGN:
        expected = {'contract': CAMPAIGN, 'status': 'OWNER_AUTHORIZED',
                    'identity': identity, 'worker': digest(worker),
                    'implementation': campaign_implementation(), 'methodologyPins': methodology_pins(),
                    **CAMPAIGN_POLICY}
        require(args.mode == MODES[0] and
                set(grant) - {'financialReporting'} == set(expected) | {'ownerDirection', 'analyst', 'reviewer'} and
                all(grant[key] == value for key, value in expected.items()),
                'RESEARCH_CAMPAIGN_AUTHORITY_SCOPE')
        validate_roles(grant)
        financial_trace(pin, grant)
        return pin, grant
    expected = {'contract': 'vn30-wr01-grant-v1', 'status': 'OWNER_AUTHORIZED',
                'identity': identity, 'worker': digest(worker), 'methodologyPins': methodology_pins(), **POLICY}
    require(all(grant.get(key) == value for key, value in expected.items()) and
            set(grant) - {'financialReporting'} == set(expected) | {'ownerDirection', 'freeze', 'analyst', 'reviewer',
                                          'alternateRoutes', 'incremental'},
            'RESEARCH_EXECUTION_AUTHORITY_SCOPE')
    validate_roles(grant)
    financial_trace(pin, grant)
    return pin, grant


def validate_roles(grant):
    require(text(pinned(ROOT, grant['ownerDirection']).decode()) and
            text(grant['analyst']) and text(grant['reviewer']) and grant['analyst'] != grant['reviewer'],
            'OWNER_DIRECTION_AND_DISTINCT_REVIEW_ROLES_REQUIRED')


def campaign_implementation():
    names = ('vn30_research_worker.py', 'vn30_wr01_native.py', 'vn30_wr01_native.mjs')
    pins = {name: sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in names}
    for module in ('risk-governance-research', 'valuation-research-v20', 'capital-allocation-research'):
        field = f'src/domain/current-scoring/{module}-campaign.ts'
        pins[field] = sha256((ROOT / field).read_bytes()).hexdigest()
    return pins


def campaign_evidence(grant, context, rubric, sources):
    """Build an invocation-local source inventory from the evidence actually used."""
    require(isinstance(sources, dict) and sources and 'analystInput' not in sources, 'CAMPAIGN_SOURCE_INVENTORY_REQUIRED')
    for ref, source in sources.items():
        require_input_identity(context, source)
        require(text(ref) and source['cutoff'] == grant['identity']['cutoff'] and
                day(source['periodEnd']) <= day(source['availableBy']) <= source['cutoff'] and
                all(text(source[key]) for key in ('scope', 'unit', 'locator', 'sourcePolicy',
                                                   'qualificationBasis')) and
                source['qualification'] == 'QUALIFIED_PUBLIC_RESEARCH',
                'CAMPAIGN_EVIDENCE_SCOPE')
        pin = source['pin']
        source_path = (ROOT / pin['path']).resolve()
        require(source_path.is_relative_to(ROOT / 'data') or
                source_path.is_relative_to(ROOT / 'docs') or
                source_path.is_relative_to(ROOT / 'outputs/vn30-rollout/acceptance'),
                'CAMPAIGN_EVIDENCE_PATH')
        # Databases, environment files and credentials are not evidence products.
        require(source_path.suffix.lower() in {'.json', '.pdf', '.txt', '.html', '.csv'},
                'CAMPAIGN_EVIDENCE_FILE_TYPE')
        raw = pinned(ROOT, pin)
        if source_path.suffix.lower() == '.json':
            pointer = source['locator']
            require(pointer.startswith('/'), 'CAMPAIGN_JSON_POINTER_REQUIRED')
            node = json.loads(raw)
            try:
                for segment in pointer[1:].split('/'):
                    token = segment.replace('~1', '/').replace('~0', '~')
                    if isinstance(node, list) and token.isascii() and token.isdecimal():
                        node = node[int(token)]
                    else:
                        node = node[token]
            except (KeyError, IndexError, TypeError):
                raise ValueError('CAMPAIGN_JSON_POINTER_MISSING') from None
    return {'identity': grant['identity'], 'sources': sources,
            'dependencies': {rubric: list(sources)}}


def execute_campaign(args, pin, grant, context, matrix, registry, store, universe):
    from tools.scoring.vn30_wr01_native import exact_alternates, execute as native_execute

    require(not args.reviewer and not args.result_readback, 'CAMPAIGN_PROPOSAL_ONLY')
    if not args.analyst:
        return {'status': 'AWAITING_ANALYST', 'authorization': pin, 'rubricIds': list(matrix), 'scoreWrites': 0}
    submission = read(args.analyst)
    require(set(submission) == {'contract', 'authorization', 'author', 'rubric', 'input', 'evidence'} and
            submission['contract'] == 'vn30-wr01-campaign-rubric-v2' and
            submission['authorization'] == pin['sha256'] and submission['author'] == grant['analyst'] and
            submission['rubric'] in matrix and isinstance(submission['input'], dict),
            'CAMPAIGN_ANALYST_SUBMISSION_SCOPE')
    rubric = submission['rubric']
    evidence = campaign_evidence(grant, context, rubric, submission['evidence'])
    def recheck():
        pinned(ROOT, pin)
        require(grant['implementation'] == campaign_implementation(), 'CAMPAIGN_EXECUTABLE_CHANGED')
        campaign_evidence(grant, context, rubric, submission['evidence'])
    rollout = Rollout(store, universe)
    with rollout.lock():
        receipt = native_execute(evidence, grant['analyst'], {rubric: submission['input']},
                                 recheck=recheck, lease=rollout.lock_fd, proposal_only=True)[rubric]
        alternates = exact_alternates({rubric: receipt}, matrix, registry)
        if receipt['status'] == 'NATIVE_NUMERIC':
            receipt['status'] = 'NATIVE_PROPOSED_NUMERIC'
        retained = {}
        source_pins = {ref: source['pin'] for ref, source in evidence['sources'].items()}
        source_pins['analystInput'] = submission['input']
        for ref, source_pin in source_pins.items():
            raw = pinned(ROOT, source_pin)
            destination = store / ('evidence-' + source_pin['sha256'])
            require(not destination.is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
            if destination.exists():
                require(destination.is_file() and destination.read_bytes() == raw, 'CAMPAIGN_EVIDENCE_SNAPSHOT_MISMATCH')
            else:
                with destination.open('xb') as output:
                    output.write(raw)
            retained[ref] = {'file': destination.name, 'sha256': source_pin['sha256']}
        result = {'contract': 'vn30-wr01-native-proposal-v2', 'authorization': pin,
                  'identity': grant['identity'], 'rubric': rubric, 'evidence': evidence['sources'],
                  'submissionHash': digest(submission), 'retained': retained, 'receipt': receipt,
                  'alternateRoutes': alternates, 'status': 'PROPOSED_ONLY', 'scoreWrites': 0}
        destination = store / ('proposal-' + digest(result) + '.json')
        require(not destination.is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
        atomic(destination, result, True)
        return result


def load_freeze(grant, context, matrix):
    freeze = json.loads(pinned(ROOT, grant['freeze']))
    require(freeze['contract'] == 'vn30-wr01-freeze-v1' and freeze['identity'] == grant['identity'] and
            freeze['evidencePolicy'] == 'RETAINED_ONLY' and text(freeze['sectorNormalization']) and
            text(freeze['utilization']), 'RETAINED_FREEZE_SCOPE')
    entries = freeze['sources']
    require(isinstance(entries, dict), 'RETAINED_SOURCE_INVENTORY_REQUIRED')
    for source in entries.values():
        require_input_identity(context, source)
        require(source['cutoff'] == freeze['identity']['cutoff'] and
                day(source['periodEnd']) <= day(source['availableBy']) <= freeze['identity']['cutoff'] and
                all(text(source[key]) for key in ('scope', 'unit', 'qualification', 'locator')),
                'RETAINED_SOURCE_TEMPORAL_OR_SCOPE')
        pinned(ROOT, source['pin'])
    require(set(freeze['dependencies']) == set(matrix), 'RUBRIC_DEPENDENCY_INVENTORY_REQUIRED')
    for refs in freeze['dependencies'].values():
        require(isinstance(refs, list) and len(refs) == len(set(refs)) and set(refs) <= set(entries),
                'INVALID_RUBRIC_DEPENDENCIES')
    return freeze


def assessment_scope(grant, freeze, matrix):
    change = grant['incremental']
    if grant['identity']['mode'] == MODES[0]:
        require(change is None, 'FULL_MODE_PREDECESSOR_DENIED')
        return list(matrix), {}, None
    require(change is not None, 'EXACT_PREDECESSOR_REQUIRED')
    previous = json.loads(pinned(ROOT, change['result']))
    identity = grant['identity']
    require(previous['contract'] == 'vn30-wr01-scorecard-v1' and
            previous['identity']['methodology'] == identity['methodology'] and
            previous['methodologyPins'] == methodology_pins() and
            previous['identity']['ticker'] == identity['ticker'] and previous['identity']['sector'] == identity['sector']
            and day(previous['identity']['cutoff']) < identity['cutoff'],
            'INCREMENTAL_COMPARABILITY_REQUIRED_SCOPE_DECISION')
    approval = json.loads(pinned(ROOT, change['acceptance']))
    require(approval == {'contract': 'vn30-wr01-accepted-predecessor-v1', 'status': 'ACCEPTED_RESEARCH_ONLY',
                         'result': change['result'], 'identity': previous['identity'],
                         'executionAuthorization': previous['authorization']},
            'PREDECESSOR_RESEARCH_ACCEPTANCE_REQUIRED')
    predecessor_grant = json.loads(pinned(ROOT, previous['authorization']))
    require(predecessor_grant['contract'] == 'vn30-wr01-grant-v1' and
            predecessor_grant['status'] == 'OWNER_AUTHORIZED' and
            predecessor_grant['identity'] == previous['identity'] and
            predecessor_grant['methodologyPins'] == previous['methodologyPins'] and
            all(predecessor_grant[key] == value for key, value in POLICY.items()),
            'PREDECESSOR_AUTHORITY_SCOPE')
    require(previous['formalScore'] is None and previous['scope'] == POLICY['outputScope'],
            'PREDECESSOR_AUTHORITY_SCOPE')
    validate_coverage(previous['rubrics'], previous['coverage'], previous['researchScore'])
    prior = {row['id']: row for row in previous['rubrics']}
    require(set(prior) == set(matrix) and all(prior[key]['max'] == row['maximum'] and
            prior[key]['category'] == row['category'] for key, row in matrix.items()), 'PREDECESSOR_RUBRIC_DRIFT')
    current = dependency_pins(freeze)
    changed = {key for key in matrix if previous['dependencies'][key] != current[key] or
               predecessor_grant['alternateRoutes'].get(key) != grant['alternateRoutes'].get(key)}
    additional = change['materialChanges']
    require(set(additional) <= set(matrix) and all(text(reason) for reason in additional.values()),
            'INVALID_MATERIAL_DEPENDENCY_REVIEW')
    affected = changed | set(additional)
    require(0 < len(affected) < len(matrix) and sorted(affected) == sorted(change['authorizedRubrics']),
            'INCREMENTAL_REQUIRED_SCOPE_DECISION')
    require(set(change['applicability']) == set(matrix) - affected, 'DATED_UNAFFECTED_REVIEW_REQUIRED')
    for key, review in change['applicability'].items():
        applicability(review, identity['cutoff'], set(freeze['dependencies'][key]), prior[key]['status'] == 'PROVISIONAL')
        if prior[key]['status'] == 'PROVISIONAL':
            old_expiry = prior[key]['applicability']['expiresOn']
            prior_change = previous.get('predecessor')
            if prior_change and key in prior_change['applicability']:
                old_expiry = min(old_expiry, prior_change['applicability'][key]['expiresOn'])
            require(identity['cutoff'] < day(old_expiry) and review['expiresOn'] <= old_expiry,
                    'INCREMENTAL_PROVISIONAL_EXPIRY_SCOPE_DECISION')
    return [key for key in matrix if key in affected], prior, previous


def methodology_pins():
    names = ('VN30_RESEARCH_METHODOLOGY_REGISTRY.json', 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json',
             'VN30_UNIFIED_RESEARCH_METHODOLOGY_v1.0.md', 'VN30_ANALYST_REVIEWER_EXECUTABLE_CONTRACT.md')
    return {name: sha256((DIRECTORY / name).read_bytes()).hexdigest() for name in names}


def dependency_pins(freeze):
    # The freeze cutoff is a binding, not a source change.
    return {key: {ref: digest({k: v for k, v in freeze['sources'][ref].items() if k != 'cutoff'})
                  for ref in refs} for key, refs in freeze['dependencies'].items()}


def record_rows(packet, contract, scope, role, dispatch):
    keys = {'contract', 'dispatchHash', 'identity', 'author', 'rows'}
    keys |= {'analystHash'} if contract == 'vn30-wr01-review-v1' else {'supersedes'}
    require(set(packet) <= keys and packet['contract'] == contract and packet['dispatchHash'] == digest(dispatch) and
            packet['identity'] == dispatch['identity'] and packet['author'] == role,
            'SUBMISSION_IDENTITY_OR_ROLE')
    require(isinstance(packet['rows'], dict) and set(packet['rows']) == set(scope), 'ASSESSMENT_RUBRIC_SCOPE')
    return packet['rows']


def qualified(entry, eligible):
    return (text(entry['statement']) and isinstance(entry['refs'], list) and bool(entry['refs'])
            and all(ref in eligible for ref in entry['refs']))


def applicability(review, cutoff, eligible, provisional):
    require(review['reviewedAt'] == cutoff and review['applicable'] is True and
            review['materialInvalidation'] is False and qualified(review['basis'], eligible),
            'DATED_APPLICABILITY_REQUIRED')
    if provisional:
        from tools.scoring.vn30_wr01_compatibility import applicability_expiry

        require(cutoff < applicability_expiry(review) and text(review['nextReviewTrigger']),
                'PROVISIONAL_EXPIRY_OR_TRIGGER_REQUIRED')


def validate_calculations(entries):
    # Narrative calculations can be challenged by the Reviewer. Machine-readable
    # calculations carry exact operands and a tolerance in the same unit.
    for entry in entries:
        calculation = entry.get('arithmetic')
        if calculation is None:
            continue
        try:
            left, right = map(Decimal, calculation['operands'])
            expected = Decimal(calculation['result'])
            tolerance = Decimal(calculation['tolerance'])
            require(all(value.is_finite() for value in (left, right, expected, tolerance)) and tolerance >= 0,
                    'ASSESSMENT_ARITHMETIC_MISMATCH')
            operation = calculation['operator']
            operators = {'ADD': Decimal.__add__, 'SUBTRACT': Decimal.__sub__,
                         'MULTIPLY': Decimal.__mul__, 'DIVIDE': Decimal.__truediv__}
            require(operation in operators and (operation != 'DIVIDE' or right != 0) and
                    abs(operators[operation](left, right) - expected) <= tolerance,
                    'ASSESSMENT_ARITHMETIC_MISMATCH')
        except (ArithmeticError, InvalidOperation, TypeError):
            raise ValueError('ASSESSMENT_ARITHMETIC_MISMATCH') from None


def validate_judgment(key, proposal, review, eligible, rubric, alternate, rej_requests, *, allow_open=False):
    require(review['proposalHash'] == digest(proposal), 'REVIEW_PROPOSAL_HASH_MISMATCH')
    judgment = proposal['judgment']
    points = proposal['points']
    require(judgment['rubric'] == key and
            (points is None or type(points) is int and 0 <= points <= rubric['maximum']),
            'INVALID_RUBRIC_BAND')
    require(set(review['checks']) == CHECKS and all(qualified(check, eligible) for check in review['checks'].values()),
            'REVIEW_CHECKS_REQUIRED')
    require(text(judgment['judgment']) and text(judgment['limitations']) and
            all(isinstance(judgment[name], list) for name in ('facts', 'calculations', 'estimates', 'support', 'counterevidence')) and
            all(qualified(entry, eligible) for name in ('facts', 'calculations', 'estimates', 'support', 'counterevidence')
                for entry in judgment[name]), 'ASSESSMENT_FACTUAL_FOUNDATION_REQUIRED')
    validate_calculations(judgment['calculations'])
    confidence = judgment['confidence']
    require(len(confidence) == 5 and all(type(value) is int and value in (0, 1, 2) for value in confidence),
            'ASSESSMENT_CONFIDENCE_REQUIRED')
    blockers = review['blockers']
    require(isinstance(blockers, list) and all(b['code'] in {f'RB0{i}' for i in range(1, 6)} and
            all(text(b[field]) for field in ('challenge', 'requirement', 'defect', 'effectOnBand', 'alternative'))
            for b in blockers), 'REVIEW_BLOCKER_CONTRACT')
    if points is None and allow_open and review['disposition'] == 'RETAIN_OPEN':
        require(judgment['band'] is None and text(judgment['dependency']) and text(judgment['whyNoBand'])
                and blockers, 'FR_OPEN_REVIEW_REQUIRED')
        return
    if points is None:
        require(judgment['band'] is None and proposal['nrCode'] in NR_CODES and text(judgment['dependency']) and
                text(judgment['whyNoBand']) and review['disposition'] == 'RETAIN_NR' and blockers,
                'GENUINE_NR_REVIEW_REQUIRED')
    else:
        require(all(judgment[field] for field in ('facts', 'calculations', 'support', 'counterevidence')),
                'ASSESSMENT_FACTUAL_FOUNDATION_REQUIRED')
        require(review['disposition'] == 'ACCEPTED_WITH_LIMITATIONS' and not blockers, 'REVIEW_REJECTION_OR_REVISION_REQUIRED')
        if points == rubric['maximum']:
            require(qualified(judgment.get('maximum', {'statement': None, 'refs': []}), eligible),
                    'MAXIMUM_BAND_PREREQUISITE')
    route = proposal['route']
    if route == 'REJ':
        require(rubric['rejApplicability'] == 'APPROVED_RUBRIC_ROUTE', 'REJ_RUBRIC_SCOPE')
        rej_requests.append((points, {'judgment': judgment, 'review': review, 'eligible': sorted(eligible)}))
    else:
        require(judgment['methodology'] == METHOD, 'ASSESSMENT_METHODOLOGY_MISMATCH')
        if route == 'CANONICAL':
            bands = rubric['canonicalBands']
        else:
            require(route in alternate, 'UNBOUND_ALTERNATE_RUBRIC_ROUTE')
            bands = alternate[route]['bands']
        require(points is None or any(b['label'] == judgment['band'] and b['min'] <= points <= b['max']
                                      for b in bands), 'INVALID_RUBRIC_BAND')


def validate_rej(requests, lock_fd):
    if requests:
        process = run_leased(['node', 'tools/scoring/validate_wr01_rej.mjs'], cwd=ROOT,
                                 input=json.dumps([payload for _, payload in requests]), text=True,
                                 capture_output=True, timeout=60, lease=lock_fd)
        require(process.returncode == 0, 'REJ_EXECUTABLE_VALIDATOR_FAILED')
        outcomes = json.loads(process.stdout)
        require(len(outcomes) == len(requests) and all(not output['gaps'] and output['points'] == points
                for (points, _), output in zip(requests, outcomes)), 'REJ_EXECUTABLE_VALIDATION_DENIED')


def resolve_rows(dispatch, freeze, matrix, grant, prior, analyst, reviewer, lock_fd):
    scope = dispatch['rubricIds']
    proposals = record_rows(analyst, 'vn30-wr01-analyst-v1', scope, grant['analyst'], dispatch)
    reviews = record_rows(reviewer, 'vn30-wr01-review-v1', scope, grant['reviewer'], dispatch)
    require(reviewer['analystHash'] == digest(analyst), 'REVIEW_ANALYST_HASH_MISMATCH')
    cutoff = dispatch['identity']['cutoff']
    results, rej_requests = {}, []
    for key in matrix:
        if key not in scope:
            results[key] = prior[key]
            continue
        proposal, review = proposals[key], reviews[key]
        rubric = matrix[key]
        refs = set(freeze['dependencies'][key])
        alternate = grant['alternateRoutes'].get(key, {})
        current = proposal['current']
        validate_judgment(key, current, review['current'], refs, rubric, alternate, rej_requests,
                          allow_open=bool(dispatch.get('financialReporting')))
        direct = current['points']
        effective, origin, carry = direct, None, None
        if dispatch.get('financialReporting'):
            trace = financial_trace(dispatch['authorization'], grant)
            verified = next(row for row in trace['rows'] if row['rubric'] == key)
            effective_row = verified['effective']
            original = effective_row['original'] if effective_row else None
            expected = original['points'] if effective_row and effective_row['basis'] != 'INHERITED' else None
            require(direct == expected, 'FR_WR01_CURRENT_SCORE_DRIFT')
            require(verified['disposition'] != 'N/R' or review['current']['disposition'] == 'RETAIN_NR',
                    'FR_GENUINE_NR_REVIEW_REQUIRED')
            result_status = ('PROVISIONAL_CURRENT' if effective_row and effective_row['basis'] == 'PROVISIONAL'
                             else 'PROVISIONAL' if effective_row and effective_row['basis'] == 'INHERITED'
                             else 'CONFIRMED_CURRENT' if direct is not None
                             else 'N/R' if verified['disposition'] == 'N/R' else 'OPEN')
            results[key] = {'id': key, 'max': rubric['maximum'], 'category': rubric['category'],
                            'directCurrentPoints': direct, 'effectivePoints': original['points'] if original else None,
                            'status': result_status, 'assessmentCutoff': cutoff,
                            'historicalOrigin': original if effective_row and effective_row['basis'] == 'INHERITED' else None,
                            'applicability': verified['historicalApplicability'],
                            'proposal': proposal, 'review': review}
            continue
        historical = proposal.get('historical')
        require((historical is None) == (review.get('historical') is None), 'HISTORICAL_REVIEW_REQUIRED')
        if historical is not None:
            history_date = day(historical['cutoff'])
            require(direct is None and history_date < cutoff and historical['assessment']['points'] is not None and
                    key in grant['alternateRoutes'] and historical['assessment']['route'] in alternate and
                    alternate[historical['assessment']['route']]['provisionalAllowed'] is True,
                    'HISTORICAL_ROUTE_OR_DIRECT_SCORE_CONFLICT')
            historical_refs = {ref for ref in refs if freeze['sources'][ref]['availableBy'] <= history_date}
            validate_judgment(key, historical['assessment'], review['historical'], historical_refs, rubric,
                              alternate, rej_requests)
            carry = review['applicability']
            applicability(carry, cutoff, refs, True)
            native_carry = dispatch.get('nativeResults', {}).get(key, {}).get('output', {}).get('historicalCarry')
            if native_carry is not None:
                require(carry == native_carry['applicability'], 'WR01_NATIVE_HISTORICAL_APPLICABILITY_CHANGED')
            effective, origin = historical['assessment']['points'], historical
        results[key] = {'id': key, 'max': rubric['maximum'], 'category': rubric['category'],
                        'directCurrentPoints': direct, 'effectivePoints': effective,
                        'status': 'CONFIRMED_CURRENT' if direct is not None else 'PROVISIONAL' if origin else 'N/R',
                        'assessmentCutoff': cutoff, 'historicalOrigin': origin, 'applicability': carry,
                        'proposal': proposal, 'review': review}
    validate_rej(rej_requests, lock_fd)
    return list(results.values())


def aggregate(rows, *, financial=False):
    groups = {'effective': [row for row in rows if row['effectivePoints'] is not None]}
    groups.update({name: [row for row in rows if row['status'] == status] for name, status in
                   [('confirmedCurrent', 'CONFIRMED_CURRENT'), ('provisional', 'PROVISIONAL'), ('genuineNR', 'N/R')]})
    if financial:
        groups['open'] = [row for row in rows if row['status'] == 'OPEN']
        groups['provisionalCurrent'] = [row for row in rows if row['status'] == 'PROVISIONAL_CURRENT']
    coverage = {name: {'count': len(group), 'weight': sum(row['max'] for row in group),
                       'points': sum(row['effectivePoints'] or 0 for row in group)} for name, group in groups.items()}
    full = coverage['effective']['points'] if len(groups['effective']) == 23 else None
    coverage['completedAssessments'] = len(rows)
    if financial:
        require(len(rows) == 23 and len({row['id'] for row in rows}) == 23 and
                sum(row['max'] for row in rows) == 100 and
                sum(group['count'] for key, group in coverage.items()
                    if key not in ('effective', 'completedAssessments')) == 23, 'FR_RESEARCH_RUBRIC_SCOPE')
    else:
        validate_coverage(rows, coverage, full)
    categories = {}
    for row in rows:
        category = categories.setdefault(row['category'], {'max': 0, 'ratedWeight': 0, 'assessedPoints': 0,
                                                          'includesProvisional': False})
        category['max'] += row['max']
        if row['effectivePoints'] is not None:
            category['ratedWeight'] += row['max']
            category['assessedPoints'] += row['effectivePoints']
        category['includesProvisional'] |= row['status'] in ('PROVISIONAL', 'PROVISIONAL_CURRENT')
    for category in categories.values():
        category['points'] = category['assessedPoints'] if category['max'] == category['ratedWeight'] else None
    return coverage, full, categories


def execute(args, universe, request):
    standing = getattr(args, "_standing_execution", None)
    worker = resolve_worker(args.mode, request['sector'])
    context = prepare(request, universe)
    if standing is None:
        pin, grant = authorization(args, context, worker)
    else:
        require(not args.authorization and not args.reviewer, 'STANDING_WR01_REQUIRES_SIGNED_REVIEW_PATH')
        worker = standing.worker_identity(worker)
        pin, grant = standing.authorize(args, context, worker, universe)
    trace = None if getattr(standing, "retained", None) else financial_trace(pin, grant)
    require(args.store is not None, 'ISOLATED_SCRATCH_STORE_REQUIRED')
    store = Path(args.store).resolve()
    require(isolated_store(ROOT, args.store), 'ISOLATED_SCRATCH_STORE_REQUIRED')
    registry = read(DIRECTORY / 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')
    require(registry['id'] == METHOD, 'RESEARCH_METHODOLOGY_REGISTRY_MISMATCH')
    for method in registry['methods']:
        if method['status'] in ('APPROVED_RESEARCH', 'APPROVED_CANONICAL'):
            for source in method['approvalAndSources']:
                pinned(ROOT, source)
    matrix = {row['rubric']: row for row in read(DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
    if grant.get('contract') == CAMPAIGN:
        return execute_campaign(args, pin, grant, context, matrix, registry, store, universe)
    for key, routes in grant['alternateRoutes'].items():
        require(key in matrix, 'INVALID_ALTERNATE_RUBRIC')
        for route, policy in routes.items():
            require(route != 'CANONICAL' and policy['method'] in matrix[key]['sources'] and
                    isinstance(policy['provisionalAllowed'], bool), 'UNAPPROVED_ROUTE_SOURCE')
            approved = [m for m in registry['methods'] if m['id'] == policy['method']]
            require(len(approved) == 1 and approved[0]['status'] in ('APPROVED_RESEARCH', 'APPROVED_CANONICAL') and
                    policy['source'] in approved[0]['approvalAndSources'], 'UNAPPROVED_ROUTE_SOURCE')
            pinned(ROOT, policy['source'])
    freeze = load_freeze(grant, context, matrix)
    scope, prior, previous = assessment_scope(grant, freeze, matrix)
    request['parameters'] = {**request['parameters'], 'outputScope': POLICY['outputScope'],
                             'grantHash': pin['sha256'], 'worker': digest(worker),
                             'methodologyPins': methodology_pins()}
    job = prepare(request, universe)
    rollout = Rollout(store, universe)
    home = rollout.home(job)
    require(not any(path.is_symlink() for path in store.rglob('*')), 'EXECUTION_PATH_ALIAS_REJECTED')
    if args.result_readback:
        require((home / 'STATE.json').is_file(), 'RESEARCH_RESULT_NOT_COMPLETE')
    queue = rollout.plan([request])
    dispatch = {'identity': grant['identity'], 'executionId': job['executionId'],
                'authorization': pin, 'worker': worker, 'freeze': grant['freeze'],
                'methodologyPins': request['parameters']['methodologyPins'],
                'rubricIds': scope, 'routes': [matrix[key] for key in scope],
                'alternateRoutes': grant['alternateRoutes'],
                'analyst': grant['analyst'], 'reviewer': grant['reviewer'],
                'predecessor': grant['incremental']}
    with rollout.lock():
        state = rollout.state(job)
        native = standing.prepare_native(freeze, home, rollout.lock_fd) if standing is not None else {}
        replay_routes = {}
        if standing and standing.subject.get("historicalReplayInputs"):
            from tools.scoring.vn30_wr01_compatibility import historical_replay_binding, replay_alternate

            for rubric, pins in standing.subject["historicalReplayInputs"].items():
                require(rubric in scope and rubric not in native, 'WR01_HISTORICAL_REPLAY_RUBRIC_CONFLICT')
                standing.recheck()
                proof = historical_replay_binding(identity=grant["identity"], rubric=rubric,
                    approval_pin=pins["approval"], replay_pin=pins["replay"])
                route = replay_alternate(proof, matrix[rubric])
                output = {"rubricId": rubric, "route": proof["route"], "points": proof["points"],
                          "band": route["bands"][0]["label"], "exactHistoricalReplay": proof}
                native[rubric] = {"status": "NATIVE_NUMERIC", "source": proof["result"], "inputHash": digest(proof),
                                 "outputHash": digest(output), "output": output}
                replay_routes[rubric] = {proof["route"]: route}
        if native:
            from tools.scoring.vn30_wr01_native import exact_alternates
            grant['alternateRoutes'] = exact_alternates(native, matrix, registry) | replay_routes
            dispatch['alternateRoutes'] = grant['alternateRoutes']
            dispatch['nativeResults'] = native
        if trace is not None:
            dispatch['financialReporting'] = grant['financialReporting']
        base = {'queueId': queue, 'executionId': job['executionId'], 'dispatchHash': digest(dispatch)}
        for name in ('DISPATCH.json', 'ANALYST.json', 'REVIEW.json', 'REQUEST.json', 'STATE.json'):
            require(not (home / name).is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
        if state['status'] == 'COMPLETED':
            require(not (args.analyst or args.reviewer or (standing and standing.review)), 'COMPLETED_SCORE_MUTATION_DENIED')
            if standing is not None:
                standing.recheck()
            result = read(home / state['resultFile'])
            return {**base, **result}
        require(not args.result_readback, 'RESEARCH_RESULT_NOT_COMPLETE')
        if standing is not None:
            standing.recheck()
        atomic(home / 'DISPATCH.json', dispatch, True)
        active_analyst = home / 'ANALYST.json'
        revision = home / 'REVISION.json'
        require(not revision.is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
        if args.analyst:
            analyst = read(args.analyst)
            if analyst.get('contract') == 'vn30-wr01-native-judgments-v1':
                require(native, 'WR01_NATIVE_JUDGMENT_RESULT_UNAVAILABLE')
                from tools.scoring.vn30_wr01_native import assemble_analyst

                submission = analyst
                analyst = assemble_analyst(dispatch, freeze, submission)
                source = home / ('native-judgments-' + digest(submission) + '.json')
                require(not source.is_symlink(), 'EXECUTION_PATH_ALIAS_REJECTED')
                atomic(source, submission, True)
            record_rows(analyst, 'vn30-wr01-analyst-v1', scope, grant['analyst'], dispatch)
            if native:
                from tools.scoring.vn30_wr01_native import verify_proposal
                verify_proposal(analyst['rows'], native, grant['alternateRoutes'])
            if analyst.get('supersedes'):
                challenge = read(home / 'CHALLENGE.json')
                initial = read(active_analyst)
                require(analyst['supersedes'] == challenge['analystHash'] == digest(initial),
                        'ANALYST_REVISION_LINEAGE_REQUIRED')
                atomic(revision, analyst, True)
            else:
                atomic(active_analyst, analyst, True)
        if revision.is_file():
            active_analyst = revision
        if not (home / 'ANALYST.json').is_file():
            require(not args.reviewer and not (standing and standing.review), 'ANALYST_OUTPUT_REQUIRED_BEFORE_REVIEW')
            return {**base, 'status': 'AWAITING_ANALYST', 'dispatch': dispatch, 'scoreWrites': 0}
        analyst = read(active_analyst)
        if args.reviewer or (standing and standing.review):
            reviewer = read(args.reviewer) if args.reviewer else standing.review_submission(dispatch, analyst, home)
            record_rows(reviewer, 'vn30-wr01-review-v1', scope, grant['reviewer'], dispatch)
            require(reviewer['analystHash'] == digest(analyst), 'REVIEW_ANALYST_HASH_MISMATCH')
            challenged = [key for key in scope if reviewer['rows'][key]['current']['disposition']
                          in ('REJECTED', 'REVISION_REQUIRED')]
            if challenged:
                for key in challenged:
                    reviewed = reviewer['rows'][key]['current']
                    require(reviewed['proposalHash'] == digest(analyst['rows'][key]['current']) and
                            reviewed['blockers'] and all(
                                all(text(item[field]) for field in ('code', 'challenge', 'requirement',
                                                                   'defect', 'effectOnBand', 'alternative'))
                                for item in reviewed['blockers']), 'REVIEW_BLOCKER_CONTRACT')
                require(active_analyst != revision, 'BOUNDED_REVISION_EXHAUSTED')
                atomic(home / 'CHALLENGE.json', reviewer, True)
                return {**base, 'status': 'REVIEW_CHALLENGE_RECORDED', 'rubrics': challenged, 'scoreWrites': 0}
        elif (home / 'REVIEW.json').is_file():
            reviewer = read(home / 'REVIEW.json')
        else:
            return {**base, 'status': 'AWAITING_REVIEWER', 'analystHash': digest(analyst), 'scoreWrites': 0}
        require(not (home / 'CHALLENGE.json').exists() or active_analyst == revision,
                'REVIEW_CHALLENGE_REQUIRES_REVISION')
        # Validate before locking submissions so a defective attempt can be corrected.
        rows = resolve_rows(dispatch, freeze, matrix, grant, prior, analyst, reviewer, rollout.lock_fd)
        atomic(home / 'REVIEW.json', reviewer, True)

    def work(bound_job, checkpoint):
        # Recheck frozen inputs and the persisted staged records under the serial lock.
        if standing is not None:
            standing.recheck()
        load_freeze(grant, bound_job, matrix)
        require(read(home / 'DISPATCH.json') == dispatch and read(active_analyst) == analyst and
                read(home / 'REVIEW.json') == reviewer, 'STAGED_RESEARCH_INPUT_CHANGED')
        steps = []

        def record(stage, payload):
            checkpoint(stage, payload)
            steps.append({'stage': stage, 'subjectTicker': request['ticker'], 'result': payload})

        record('PREPARE', dispatch)
        record('DATA_FREEZE', grant['freeze'])
        record('ANALYST_PROPOSAL', {'hash': digest(analyst)})
        record('REASONABLENESS_REVIEW', {'hash': digest(reviewer)})
        record('EXECUTABLE_VALIDATION', {'effectiveRowsHash': digest(rows)})
        record('ASSESSMENT_ADOPTION', {'scope': POLICY['outputScope'], 'reviewHash': digest(reviewer)})
        record('PREFLIGHT', {'executionAuthorization': pin, 'permissions': bound_job['permissions']})
        coverage, total, categories = aggregate(rows, financial=trace is not None)
        pending = [{'id': row['id'], 'status': row['status'],
                    'limitations': row['proposal']['current']['judgment']['limitations'],
                    'dependency': row['proposal']['current']['judgment'].get('dependency')}
                   for row in rows]
        scorecard = {'contract': 'vn30-wr01-scorecard-v1', 'identity': grant['identity'], 'scope': POLICY['outputScope'],
                     'status': 'PENDING_OWNER_ACCEPTANCE', 'authorization': pin, 'executionId': job['executionId'],
                     'methodologyPins': dispatch['methodologyPins'], 'dispatchHash': digest(dispatch),
                     'analystHash': digest(analyst), 'reviewHash': digest(reviewer), 'freeze': grant['freeze'],
                     'dependencies': dependency_pins(freeze), 'rubrics': rows, 'coverage': coverage,
                     'categories': categories, 'pending': pending, 'researchScore': total, 'formalScore': None, 'publicationAuthorized': False,
                     'predecessor': grant['incremental'], 'version': 1 if previous is None else previous['version'] + 1}
        record('SCORING', scorecard)
        return {'ticker': request['ticker'], 'executionId': job['executionId'], 'status': 'COMPLETED',
                'evidence': steps, 'blockers': []}

    return {**base, **rollout.run_next(queue, Worker(request['skill'], work, 'IDEMPOTENT'), request['ticker'])}
