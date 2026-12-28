"""Read-only SEGM v1.2 planning over pinned, reviewed evidence indexes."""

from decimal import Decimal, InvalidOperation
from hashlib import sha256
from pathlib import Path
import json
from zoneinfo import ZoneInfo

from tools.scoring.structural_nr import METHODOLOGY, artifact, day, digest, require, source, timestamp

# Dependency routing only. The approved rubric registry supplies the anchors and weights.
RUBRIC_DEPENDENCIES = {
    'BQ-EQ': ('returns', 'earnings', 'financial_leverage'),
    'BQ-MOAT': ('competitive_position',),
    'BQ-CASH': ('cash_flow', 'earnings'),
    'BQ-RES': ('competitive_position', 'industry', 'earnings', 'stress'),
    'FH-BS': ('financial_leverage', 'funding', 'asset_quality'),
    'FH-LIQ': ('funding', 'cash_flow'),
    'FH-STRESS': ('stress', 'funding', 'financial_leverage', 'cash_flow', 'growth'),
    'GQ-HIST': ('growth', 'per_share_history', 'corporate_actions'),
    'GQ-FWD': ('growth', 'capital_allocation', 'funding'),
    'GQ-INC': ('returns', 'growth', 'capital_allocation'),
    'IC-IND': ('industry',),
    'IC-POS': ('competitive_position', 'industry'),
    'IC-CYCLE': ('industry', 'growth', 'stress'),
    'VAL-PRIMARY': ('earnings', 'cash_flow', 'financial_leverage', 'shares', 'corporate_actions', 'price', 'growth', 'discount', 'terminal', 'scenario'),
    'VAL-RET': ('earnings', 'cash_flow', 'financial_leverage', 'shares', 'corporate_actions', 'price', 'growth', 'discount', 'terminal', 'distributions', 'scenario'),
    'VAL-MOS': ('earnings', 'cash_flow', 'financial_leverage', 'shares', 'corporate_actions', 'price', 'growth', 'discount', 'terminal', 'scenario'),
    'RG-GOV': ('governance',),
    'RG-RISK': ('governance', 'stress', 'funding', 'financial_leverage', 'industry'),
    'RG-UNC': ('earnings', 'cash_flow', 'growth', 'discount', 'terminal', 'scenario', 'price', 'shares', 'corporate_actions', 'financial_leverage'),
    'CA-REINV': ('capital_allocation', 'returns'),
    'CA-DIST': ('distributions', 'cash_flow', 'funding'),
    'CA-DIL': ('shares', 'corporate_actions', 'capital_allocation'),
    'CA-PSV': ('per_share_history', 'shares', 'corporate_actions', 'capital_allocation', 'earnings', 'cash_flow'),
}
VALUATION = {key for name in ('VAL-PRIMARY', 'VAL-RET', 'VAL-MOS', 'RG-UNC') for key in RUBRIC_DEPENDENCIES[name]}
DECISION_INPUTS = {'thesis', 'risk', 'portfolio', 'opportunity_cost', 'stage0', 'veto', 'authorization'}
KEYS = {key for keys in RUBRIC_DEPENDENCIES.values() for key in keys} | DECISION_INPUTS
FY_REQUIRED = {'BQ-EQ', 'BQ-CASH', 'FH-BS', 'FH-LIQ', 'FH-STRESS', 'GQ-HIST', 'GQ-INC',
               'VAL-PRIMARY', 'VAL-RET', 'VAL-MOS', 'CA-REINV', 'CA-DIST', 'CA-PSV'}
LOCAL = ZoneInfo('Asia/Ho_Chi_Minh')


def _rubrics(pin):
    pinned_path = pin['path'].replace('\\', '/')
    require(pinned_path == METHODOLOGY, 'APPROVED_RUBRIC_REGISTRY_REQUIRED')
    text = source(pin).read_text().split('export const RUBRICS = deepFreeze(', 1)[1]
    definitions, _ = json.JSONDecoder().raw_decode(text)
    rubric_map = {row['id']: row for row in definitions}
    require(len(definitions) == len(rubric_map) == 23 and rubric_map.keys() == RUBRIC_DEPENDENCIES.keys(),
            'RUBRIC_DEPENDENCY_MAP_INCOMPLETE')
    require(sum(row['max'] for row in rubric_map.values()) == 100, 'RUBRIC_CANONICAL_WEIGHT_TOTAL')
    return rubric_map


def _identity(row, subject):
    require(all(row[k] == subject[k] for k in ('ticker', 'securityId')), 'FY_EVIDENCE_IDENTITY_MISMATCH')


def _clock(row, cutoff, knowledge, purpose, market=False):
    known = timestamp(row['knownAt'])
    published = timestamp(row['publishedAt']) if row['publishedAt'] else None
    require(published is None or published <= known, 'PUBLICATION_AFTER_KNOWLEDGE')
    require(row['eligibility'] in ('CURRENT_ONLY', 'HISTORICAL_PIT'), 'UNKNOWN_SOURCE_ELIGIBILITY')
    # A governed current assessment is later review metadata, rather than a financial release.
    current_review = (purpose == 'CURRENT_FORMAL_VALUATION' and row['eligibility'] == 'CURRENT_ONLY'
                      and row.get('normalization') == 'GOVERNED_ASSESSMENT_EVIDENCE'
                      and row.get('unit') == 'TEXT' and row.get('source') == row.get('admission'))
    return (day(row['periodEnd']) <= cutoff and known <= knowledge
            and (current_review or published is None or published.astimezone(LOCAL).date().isoformat() <= cutoff)
            and (purpose != 'HISTORICAL_PIT' or (row['eligibility'] == 'HISTORICAL_PIT' and published is not None
                 and known.astimezone(LOCAL).date().isoformat() <= cutoff))
            and (not market or day(row['periodEnd']) == cutoff))


def _snapshot(ref, subject, methodology, purpose, publication_proof=None):
    snap = artifact(ref)
    _identity(snap, subject)
    require(snap['sector'] == subject['sector'] and snap['methodology'] == methodology, 'FY_SNAPSHOT_SCOPE')
    cutoff, knowledge = day(snap['cutoff']), timestamp(snap['knownAt'])
    require(knowledge.astimezone(LOCAL).date().isoformat() >= cutoff, 'KNOWLEDGE_BEFORE_ECONOMIC_CUTOFF')
    if purpose == 'HISTORICAL_PIT':
        require(knowledge.astimezone(LOCAL).date().isoformat() == cutoff, 'PIT_CUTOFF_MISMATCH')
    eligible_fy = []
    proof = artifact(publication_proof) if publication_proof else None
    if proof:
        _identity(proof, subject)
        require(purpose == 'CURRENT_FORMAL_VALUATION' and proof['issuerUrl'].startswith('https://')
                and proof['documentTitle'].strip(), 'CURRENT_FY_PUBLICATION_PROOF_REQUIRED')
        targets = [row for row in snap['annualReports'] if row['statementVersion'] == proof['statementVersion']]
        require(len(targets) == 1 and targets[0]['source'] == proof['statementSource']
                and not targets[0]['publishedAt'] and targets[0]['eligibility'] == 'CURRENT_ONLY',
                'FY_PUBLICATION_PROOF_SCOPE_MISMATCH')
    for report in snap['annualReports']:
        if proof and report['statementVersion'] == proof['statementVersion']:
            report = {**report, 'publicationDateProof': publication_proof,
                      'publishedAt': day(proof['publicationDate']) + 'T23:59:59+07:00',
                      'publicationPrecision': 'DATE_ONLY_UPPER_BOUND'}
        _identity(report, subject)
        require(report['periodType'] == 'FY' and type(report['fiscalYear']) is int and int(day(report['periodEnd'])[:4]) == report['fiscalYear']
                and report['status'] in ('AUDITED_FINAL', 'FINAL', 'PROVISIONAL')
                and type(report['admitted']) is bool and type(report['revoked']) is bool
                and all(report[k] for k in ('statementVersion', 'metricVersions', 'normalization', 'corporateActionComparability')),
                'INVALID_FY_REPORT')
        if (report['publishedAt'] and timestamp(report['publishedAt']).astimezone(LOCAL).date().isoformat() <= cutoff
                and _clock(report, cutoff, knowledge, purpose) and report['admitted'] and not report['revoked']):
            source(report['source'])
            source(report['admission'])
            eligible_fy.append(report)
    annual = None
    final = [row for row in eligible_fy if row['status'] != 'PROVISIONAL']
    if final:
        ordering = lambda row: (row['fiscalYear'], timestamp(row['publishedAt']))
        best = max(final, key=ordering)
        peers = {digest(row) for row in final if ordering(row) == ordering(best)}
        require(len(peers) == 1, 'CONFLICTING_FINAL_FY_REVISION')
        annual = {'report': best, 'baselineHash': digest({'report': best, 'methodology': methodology})}
    evidence = {}
    seen = set()
    for row in snap['observations']:
        _identity(row, subject)
        key = row['dependency']
        require(key in KEYS and row['id'] not in seen and type(row['admitted']) is bool
                and type(row['revoked']) is bool and row['unit'] and row['scope'], 'INVALID_DEPENDENCY_OBSERVATION')
        seen.add(row['id'])
        if (_clock(row, cutoff, knowledge, purpose, key == 'price') and row['admitted']
                and not row['revoked'] and (not row.get('validThrough') or cutoff <= day(row['validThrough']))):
            source(row['source'])
            source(row['admission'])
            evidence.setdefault(key, {})[row['id']] = row
    return snap, annual, evidence, [r['statementVersion'] for r in eligible_fy if r['status'] == 'PROVISIONAL']


def reported_fcf(active, operands):
    """Reconstruct an as-reported metric from two matched, admitted observations."""
    cash = active.get('cash_flow', {})
    inputs = []
    for concept in ('CFO', 'ASSET_PURCHASE_CASH_OUTFLOW'):
        ref = operands[concept]
        observation = cash.get(ref['observationId'])
        require(observation is not None, 'FCF_OPERAND_NOT_ELIGIBLE')
        cell = artifact({**observation['source'], 'pointer': ref['pointer']})
        require(cell['concept'] == concept and cell['period']['end'] == observation['periodEnd']
                and all(cell[k] == observation[k] for k in ('ticker', 'unit', 'scope', 'value')),
                'FCF_OPERAND_LINEAGE_MISMATCH')
        inputs.append((observation, cell))
    (cfo, a), (capex, b) = inputs
    require(a['period'] == b['period'] and a['scope'] == b['scope'] and a['unit'] == b['unit'] == 'VND'
            and a['sourceHash'] == b['sourceHash'], 'FCF_OPERAND_BASIS_MISMATCH')
    operating, spending = Decimal(cfo['value']), Decimal(capex['value'])
    require(operating.is_finite() and spending.is_finite() and spending >= 0, 'INVALID_FCF_OPERAND')
    return {'value': str(operating - spending), 'unit': a['unit'], 'scope': a['scope'],
            'period': a['period'], 'normalization': 'AS_REPORTED_NOT_NORMALIZED',
            'inputs': operands, 'consumers': ['BQ-CASH', 'FH-STRESS', 'VAL-PRIMARY', 'VAL-RET', 'VAL-MOS', 'RG-UNC']}


def _assessment(row, rubric, active, cutoff, knowledge):
    if row is None:
        return False
    require(row['state'] in ('VERIFIED', 'CONSERVATIVE', 'N/R'), 'UNKNOWN_RUBRIC_DISPOSITION')
    require(row['rationale'] and row['bandReview'], 'RUBRIC_REVIEW_REQUIRED')
    # Substitutions need an existing authorized consumer; the diagnostic cannot approve a new proxy.
    require(not row.get('proxy') and not row.get('proxies'), 'PROXY_REQUIRES_GOVERNED_CONSUMER')
    source(row['review'])
    if row['state'] == 'N/R':
        require(row['points'] is None and row['band'] is None and row['rootCause'], 'NR_DISPOSITION_REQUIRED')
    else:
        bands = [b for b in rubric['bands'] if b['label'] == row['band']]
        require(len(bands) == 1 and type(row['points']) is int
                and bands[0]['min'] <= row['points'] <= bands[0]['max']
                and (row['state'] != 'CONSERVATIVE' or row['points'] == bands[0]['min']), 'UNSUPPORTED_SCORING_BAND')
        require(set(row['topics']) == set(rubric['topics']) and all(row['topics'].values()), 'REQUIRED_RUBRIC_TOPICS')
    ids = {id for refs in row['topics'].values() for id in refs}
    return ((bool(ids) or row['state'] == 'N/R') and ids <= active and cutoff <= day(row['validThrough'])
            and timestamp(row['reviewedAt']) <= timestamp(knowledge))


def assessment_basis(id, annual, active, methodology, scenarios):
    return digest({
        'annual': annual if id in FY_REQUIRED else None,
        'evidence': {k: active[k] for k in sorted(set(RUBRIC_DEPENDENCIES[id]) & active.keys())},
        'methodology': methodology,
        'assumptions': scenarios if id.startswith('VAL-') or id == 'RG-UNC' else None,
    })


def _outcome(previous, current):
    if previous is None:
        return 'REVIEW_REQUIRED'
    before, after = previous['points'], current['points']
    if before == after:
        return 'KEEP'
    if before is None:
        return 'N/R_TO_RATED'
    if after is None:
        return 'RATED_TO_N/R'
    return 'UPGRADE' if after > before else 'DOWNGRADE'


def _materiality(before, after):
    if not before or not after:
        return 'ELIGIBILITY_OR_AVAILABILITY_CHANGED'
    def semantics(rows):
        return sorted(digest({k: row[k] for k in ('value', 'unit', 'scope', 'normalization')}) for row in rows.values())
    if semantics(before) == semantics(after):
        return 'LINEAGE_OR_TIME_CHANGED'
    if len(before) == len(after) == 1:
        old, new = next(iter(before.values())), next(iter(after.values()))
        if all(old[k] == new[k] for k in ('unit', 'scope', 'normalization')):
            try:
                delta = Decimal(str(new['value'])) - Decimal(str(old['value']))
                if delta.is_finite():
                    return {'absoluteDelta': str(delta), 'unit': new['unit'], 'bandChange': 'REQUIRES_ASSESSMENT'}
            except (InvalidOperation, ValueError):
                pass
    return 'SEMANTICS_CHANGED'


def evaluate_annual(job, packet):
    req = job['request']
    subject = {k: req[k] for k in ('ticker', 'securityId', 'sector')}
    subject.update(cutoff=req['referenceDate'], universeVersion=req['universe']['version'])
    require(packet['contract'] == 'segm-annual-reassessment-v1' and packet['subject'] == subject, 'FY_PACKET_SUBJECT')
    purpose = packet['purpose']
    require(purpose in ('CURRENT_FORMAL_VALUATION', 'HISTORICAL_PIT'), 'UNKNOWN_FY_PURPOSE')
    methodology = packet['methodology']
    source(methodology)
    rubrics = _rubrics(packet['rubrics'])
    snap, annual, active, provisional = _snapshot(
        packet['current'], subject, methodology, purpose, packet.get('currentPublicationProof'))
    require(snap['cutoff'] == subject['cutoff'], 'FY_PACKET_CUTOFF')
    old, old_fy, old_active = None, None, {}
    if packet.get('prior'):
        old, old_fy, old_active, _ = _snapshot(packet['prior'], subject, methodology, purpose)
        require(day(old['cutoff']) < day(snap['cutoff']) and timestamp(old['knownAt']) <= timestamp(snap['knownAt']),
                'SUCCESSOR_CLOCK_ORDER')
        require(old['assessments'].keys() == rubrics.keys(), 'INCOMPLETE_PRIOR_RUBRIC_INVENTORY')
    require(snap['assessments'].keys() <= rubrics.keys(), 'UNKNOWN_RUBRIC')
    changed = {key for key in KEYS if digest(active.get(key, {})) != digest(old_active.get(key, {}))}
    annual_changed = annual != old_fy
    scenarios, old_scenarios = snap.get('valuationAssumptions'), (old or {}).get('valuationAssumptions')
    for assumptions in (scenarios, old_scenarios):
        if assumptions:
            source(assumptions)
    scenario_changed = scenarios != old_scenarios
    results = {}
    for id, rubric in rubrics.items():
        dependencies = set(RUBRIC_DEPENDENCIES[id])
        before = old['assessments'].get(id) if old else None
        current = snap['assessments'].get(id)
        ids = {id for key in dependencies for id in active.get(key, {})}
        impacted = bool(changed & dependencies) or (annual_changed and id in FY_REQUIRED) or (
            scenario_changed and (id.startswith('VAL-') or id == 'RG-UNC'))
        if before:
            prior_ids = {key for dep in dependencies for key in old_active.get(dep, {})}
            if not (_assessment(before, rubric, prior_ids, day(old['cutoff']), old['knownAt']) and
                    before['snapshotHash'] == assessment_basis(id, old_fy, old_active, methodology, old_scenarios)
                    and (old_fy is not None or id not in FY_REQUIRED)):
                before = None
        eligible = annual is not None or id not in FY_REQUIRED or (current or before or {}).get('state') == 'N/R'
        explicit = _assessment(current, rubric, ids, day(snap['cutoff']), snap['knownAt'])
        if explicit and eligible and current['snapshotHash'] == assessment_basis(id, annual, active, methodology, scenarios):
            outcome, assessment = _outcome(before, current), current
        elif before and not impacted and eligible and _assessment(before, rubric, ids, day(snap['cutoff']), snap['knownAt']):
            outcome, assessment = 'KEEP', before
        else:
            outcome, assessment = 'REVIEW_REQUIRED', None
        results[id] = {'outcome': outcome, 'assessment': assessment, 'impacted': impacted,
                       'changedDependencies': sorted(changed & dependencies)}
    state_counts = dict.fromkeys(('VERIFIED', 'CONSERVATIVE', 'N/R', 'REVIEW_REQUIRED'), 0)
    rated_points = rated_weight = 0
    for id, result in results.items():
        assessment = result['assessment']
        state_counts[assessment['state'] if assessment else 'REVIEW_REQUIRED'] += 1
        if assessment and assessment['points'] is not None:
            rated_points += assessment['points']
            rated_weight += rubrics[id]['max']
    valuation_dirty = bool(changed & VALUATION) or annual_changed or scenario_changed
    missing_valuation = [key for key in ('price', 'shares') if not active.get(key)]
    if not any(row['normalization'] in ('NORMALIZED_EPS', 'NORMALIZED_FCFE', 'NORMALIZED_FCF')
               for key in ('earnings', 'cash_flow') for row in active.get(key, {}).values()):
        missing_valuation.append('normalized_earnings_or_cash_flow')
    if not annual:
        missing_valuation.append('annualBaseline')
    if not scenarios:
        missing_valuation.append('valuationAssumptions')
    derived = {}
    if packet.get('reportedFcf'):
        try:
            derived['reportedFcf'] = reported_fcf(active, packet['reportedFcf'])
        except (ValueError, InvalidOperation, KeyError, OSError, TypeError) as error:
            derived['reportedFcf'] = {'status': 'BLOCKED', 'reason': str(error)}
    return {
        'operatingModel': 'ANNUAL_BASELINE_FIRST',
        'annualBaselineFirst': True,
        'sharedMetrics': derived,
        'status': 'PASS WITH LIMITATIONS' if not annual or any(r['outcome'] == 'REVIEW_REQUIRED' for r in results.values()) else 'PASS',
        'annualBaseline': annual, 'eligibleProvisionalVersions': provisional,
        'annualBaselineChanged': annual_changed, 'rubrics': results,
        'diagnosticCoverage': {'totalRubrics': len(rubrics), 'states': state_counts,
                               'ratedPoints': rated_points, 'ratedWeight': rated_weight,
                               'totalWeight': sum(r['max'] for r in rubrics.values())},
        'materiality': {key: _materiality(old_active.get(key), active.get(key)) for key in sorted(changed)},
        'valuation': {'reassess': valuation_dirty, 'assumptions': scenarios,
                      'status': 'BLOCKED' if missing_valuation else 'PASS WITH LIMITATIONS',
                      'missingInputs': missing_valuation,
                      'changedInputs': sorted(changed & VALUATION)},
        'decision': {'reassess': valuation_dirty or bool(changed & DECISION_INPUTS) or
                     any(r['impacted'] for r in results.values()), 'status': 'BLOCKED',
                     'changedInputs': sorted(changed & DECISION_INPUTS), 'authorizationRequired': True,
                     'reviewDependencies': sorted(DECISION_INPUTS | {'valuation', 'required_return'}), 'authorityEffect': 'NONE'},
        'authorityEffect': 'NONE', 'packetHash': digest(packet),
    }


# FR01–FR12 orchestration. The existing host supplies scoped evidence and review
# adapters. This layer selects checkpoints and preserves decisions and lineage.
FINANCIAL_REPORT_KINDS = {'ANNUAL', 'QUARTERLY', 'INTERIM'}
MARKET_SENSITIVE = {rubric for rubric, dependencies in RUBRIC_DEPENDENCIES.items() if 'price' in dependencies}
FINANCIAL_REPORTING_POLICY = 'docs/03 SCORING/FINANCIAL_REPORTING_BASELINE_AND_INCREMENTAL_SCORING.md'


def reporting_clock(event):
    return max(day(event['publishedOn']), day(event.get('availableBy', event['publishedOn'])))


def financial_reporting_plan(subject, index, *, historical_readback=False):
    """Prepare the complete event order from a source-qualified disclosure index."""
    require(index['ticker'] == subject['ticker'] and index['sector'] == subject['sector']
            and index['cutoff'] == subject['referenceDate'], 'FR_INDEX_IDENTITY')
    cutoff = day(index['cutoff'])
    seen, eligible, excluded = set(), [], []
    for event in index['events']:
        identity = event['id']
        require(identity and identity not in seen and event['source'], 'FR_EVENT_IDENTITY')
        seen.add(identity)
        kind = event['kind']
        require(kind in FINANCIAL_REPORT_KINDS | {'MATERIAL_EVENT'}, 'FR_EVENT_KIND')
        published = day(event['publishedOn']) if event.get('publishedOn') else None
        period = day(event['periodEnd'])
        dependencies = set(event['dependencies'])
        require(dependencies <= KEYS, 'FR_UNKNOWN_DEPENDENCY')
        require(not published or period <= published, 'FR_PUBLICATION_PRECEDES_EVENT')
        if not published or published > cutoff or event['qualified'] is not True:
            excluded.append({'id': identity, 'reason': 'AFTER_CUTOFF' if published and published > cutoff
                             else 'DISCLOSURE_NOT_QUALIFIED'})
            continue
        if 'availableBy' in event and (not event['availableBy'] or reporting_clock(event) > cutoff):
            excluded.append({'id': identity, 'reason': 'AVAILABILITY_UNVERIFIED_BY_CUTOFF'})
            continue
        eligible.append(event)
    eligible.sort(key=lambda event: (reporting_clock(event), event['periodEnd'], event['id']))
    if index.get('complete') is False:
        return dict(operatingModel='ANNUAL_BASELINE_FIRST', annualBaselineFirst=True,
                    baseline=None, checkpoints=[], excluded=excluded, blocker='FR_INVENTORY_INCOMPLETE')
    reports = [event for event in eligible if event['kind'] in FINANCIAL_REPORT_KINDS]
    annuals = [event for event in reports if event['kind'] == 'ANNUAL']
    choices = [event for event in annuals if event.get('audited') is True]
    if historical_readback:
        # Only inspect immutable pre-enforcement receipts using their original clock.
        choices = [e for e in reports if e['id'] in index.get('acceptedBaselineReports', [])] or annuals or reports
    baseline = max(choices, key=lambda event: (event['periodEnd'], reporting_clock(event), event['id']), default=None)
    if baseline is None:
        return {'operatingModel': 'ANNUAL_BASELINE_FIRST', 'annualBaselineFirst': True,
                'baseline': None, 'checkpoints': [], 'excluded': excluded, 'blocker':
                'FR_AUDITED_ANNUAL_REQUIRED' if reports else 'FR_NO_ELIGIBLE_REPORT'}
    checkpoints = [{
        'date': reporting_clock(baseline), 'kind': 'BASELINE',
        'events': [event for event in eligible if reporting_clock(event) == reporting_clock(baseline)],
        'rubrics': list(RUBRIC_DEPENDENCIES),
    }]
    for event in eligible:
        if reporting_clock(event) <= reporting_clock(baseline):
            continue
        if checkpoints[-1]['date'] != reporting_clock(event):
            checkpoints.append({'date': reporting_clock(event), 'kind': 'DISCLOSURE', 'events': [], 'rubrics': []})
        checkpoints[-1]['events'].append(event)
    if checkpoints[-1]['date'] != cutoff:
        checkpoints.append({'date': cutoff, 'kind': 'FINAL', 'events': [], 'rubrics': []})
    for entry in checkpoints[1:]:
        changed = {dep for event in entry['events'] for dep in event['dependencies']}
        entry['rubrics'] = [rubric for rubric, keys in RUBRIC_DEPENDENCIES.items() if changed.intersection(keys)]
    # Refresh is required even when a market feed has no newly indexed event.
    checkpoints[-1]['marketRefresh'] = sorted(MARKET_SENSITIVE)
    checkpoints[-1]['rubrics'] = [rubric for rubric in RUBRIC_DEPENDENCIES
                                  if rubric in checkpoints[-1]['rubrics'] or rubric in MARKET_SENSITIVE]
    annual_history = [e for e in choices if reporting_clock(e) <= reporting_clock(baseline)]
    return {'operatingModel': 'ANNUAL_BASELINE_FIRST',
            'annualBaselineFirst': True,
            'baseline': baseline, 'checkpoints': checkpoints, 'excluded': excluded, 'blocker': None,
            'annualHistory': annual_history}


def require_annual_baseline_first(plan):
    """Fail closed if a caller tries to start at cutoff or omit the 23-rubric annual stage."""
    require(plan.get('annualBaselineFirst') is True
            and plan.get('operatingModel') == 'ANNUAL_BASELINE_FIRST',
            'FR_ANNUAL_BASELINE_FIRST_REQUIRED')
    require(plan.get('baseline') is not None, 'FR_AUDITED_ANNUAL_REQUIRED')
    checkpoints = plan.get('checkpoints')
    require(isinstance(checkpoints, list) and checkpoints
            and checkpoints[0].get('kind') == 'BASELINE'
            and checkpoints[0].get('rubrics') == list(RUBRIC_DEPENDENCIES),
            'FR_ANNUAL_SEQUENCE_REQUIRED')
    return True


def execute_financial_reporting(subject, plan, *, prior, assess, verified, applicable, checkpoint):
    """Drive existing adapters one rubric at a time. Return a research trace."""
    require_annual_baseline_first(plan)
    definitions = Path(__file__).resolve().parents[2] / METHODOLOGY
    rubric_map = _rubrics({'path': METHODOLOGY, 'sha256': sha256(definitions.read_bytes()).hexdigest()})
    if plan['blocker']:
        return {'status': 'BLOCKED', 'operatingModel': 'ANNUAL_BASELINE_FIRST',
                'annualBaselineFirst': True, 'reason': plan['blocker'], 'rows': [], 'checkpoints': []}
    steps = plan['checkpoints']
    anchor = plan['baseline']
    require(anchor['kind'] == 'ANNUAL' and anchor.get('audited') is True and anchor['qualified'] is True
            and steps and steps[0]['kind'] == 'BASELINE' and steps[0]['date'] == reporting_clock(anchor)
            and anchor in steps[0]['events'] and steps[0]['rubrics'] == list(RUBRIC_DEPENDENCIES)
            and steps[-1]['date'] == subject['referenceDate']
            and all(reporting_clock(e) == s['date'] and e['qualified'] is True for s in steps for e in s['events'])
            and all(a['date'] < b['date'] for a, b in zip(steps, steps[1:])), 'FR_ANNUAL_SEQUENCE_REQUIRED')
    predecessor, history, invalidated, rows, lineage = None, {}, {}, {}, []
    invalidated_through = {}

    def usable(candidate, rubric, at):
        if not candidate or candidate.get('ticker') != subject['ticker'] or candidate.get('sector') != subject['sector'] or candidate.get('rubric') != rubric:
            return False
        points = candidate.get('points')
        return (
            candidate.get('status') in {'CONFIRMED_CURRENT', 'PROVISIONAL'}
            and type(points) is int and 0 <= points <= rubric_map[rubric]['max']
            and all(candidate.get(key) for key in ('id', 'methodology', 'evidence', 'review', 'expiresOn', 'acceptedOn'))
            and day(candidate['cutoff']) <= day(candidate['acceptedOn']) <= at <= day(candidate['expiresOn'])
            and verified(candidate, rubric, at) is True
        )

    for entry in plan['checkpoints']:
        at = entry['date']
        assessment_id = digest({'subject': subject, 'checkpoint': entry, 'predecessor': predecessor})
        for rubric in RUBRIC_DEPENDENCIES:
            previous = rows.get(rubric)
            candidates = history.setdefault(rubric, [])
            disqualified = invalidated.setdefault(rubric, {})
            # A newly accepted predecessor can become visible even on an
            # otherwise unaffected date. Never use a later acceptance at T1.
            known = {row['id']: row for row in candidates}
            for candidate in prior(rubric, at):
                if rubric in invalidated_through and candidate.get('cutoff', at) <= invalidated_through[rubric][0]:
                    disqualified[candidate['id']] = invalidated_through[rubric][1]
                if usable(candidate, rubric, at):
                    require(known.setdefault(candidate['id'], candidate) == candidate, 'FR_PREDECESSOR_CONFLICT')
            candidates[:] = sorted(known.values(), key=lambda row: (
                row['cutoff'], row['acceptedOn'], row['id']), reverse=True)
            outcomes = []
            effective = None
            reused_baseline = False
            if previous is None or rubric in entry['rubrics']:
                exact = next((row for row in candidates if row['cutoff'] == at and
                              row['id'] not in disqualified and usable(row, rubric, at)), None)
                if exact and applicable(exact, rubric, entry) == 'APPLICABLE':
                    current = exact
                    reused_baseline = True
                else:
                    current = assess(rubric, entry, assessment_id, previous, tuple(candidates))
                    if not current:
                        current = {'status': 'OPEN', 'points': None, 'reason': 'FR_ASSESSMENT_UNAVAILABLE'}
                    if current and current.get('points') is not None and (
                        current.get('cutoff') != at or not usable(current, rubric, at)
                    ):
                        current = {**current, 'status': 'OPEN', 'proposedPoints': current['points'],
                                   'points': None, 'reason': 'FR_CURRENT_REVIEW_OR_APPLICABILITY_UNQUALIFIED'}
                    if current.get('points') is None and current.get('status') != 'N/R':
                        current = {**current, 'status': 'OPEN',
                                   'reason': current.get('reason') or 'FR_ASSESSMENT_UNAVAILABLE'}
                    if current.get('status') == 'N/R' and (not current.get('review') or
                            not current.get('evidence') or verified(current, rubric, at) is not True):
                        current = {**current, 'status': 'OPEN', 'reason': 'FR_GENUINE_NR_REVIEW_REQUIRED'}
            else:
                current = previous['current']
            if usable(current, rubric, at) and current['cutoff'] == at and rubric in entry['rubrics']:
                effective = {'basis': current['status'], 'original': current}
                if not candidates or candidates[0]['id'] != current['id']:
                    candidates.insert(0, current)
            else:
                # Evaluate each predecessor, including on OPEN. A contradiction
                # or invalidation is a stop, since older results may share it.
                for candidate in candidates:
                    if candidate['id'] in disqualified:
                        outcomes.append({'id': candidate['id'], 'reason': disqualified[candidate['id']]})
                        continue
                    if not usable(candidate, rubric, at):
                        outcomes.append({'id': candidate['id'], 'reason': 'EXPIRED_OR_UNVERIFIED'})
                        continue
                    decision = applicable(candidate, rubric, entry)
                    require(decision in {'APPLICABLE', 'INCOMPATIBLE', 'CONTRADICTED', 'MATERIAL_INVALIDATION',
                                         'REVIEW_REQUIRED', 'MARKET_RECALCULATION_REQUIRED'}, 'FR_APPLICABILITY_DISPOSITION')
                    if rubric in entry.get('marketRefresh', []) and decision == 'APPLICABLE':
                        decision = 'MARKET_RECALCULATION_REQUIRED'
                    outcomes.append({'id': candidate['id'], 'reason': decision})
                    if decision == 'APPLICABLE':
                        effective = {'basis': 'INHERITED', 'original': candidate}
                        break
                    if decision in {'CONTRADICTED', 'MATERIAL_INVALIDATION'}:
                        disqualified.update({row['id']: decision for row in candidates})
                        invalidated_through[rubric] = (at, decision)
                    if decision != 'INCOMPATIBLE':
                        break
            if effective and effective['basis'] == 'INHERITED' and current.get('status') == 'N/R':
                current = {**current, 'status': 'OPEN', 'reason': 'FR_INHERITED_EFFECTIVE_AVAILABLE'}
            if not effective and current.get('status') == 'N/R' and outcomes and outcomes[-1]['reason'] in (
                    'REVIEW_REQUIRED', 'MARKET_RECALCULATION_REQUIRED'):
                current = {**current, 'status': 'OPEN', 'reason': outcomes[-1]['reason']}
            unaffected = previous is not None and rubric not in entry['rubrics']
            rows[rubric] = {
                'rubric': rubric, 'weight': rubric_map[rubric]['max'], 'assessmentId': assessment_id, 'predecessor': predecessor,
                'disposition': current.get('status', 'OPEN') if current else 'OPEN',
                'current': current, 'effective': effective,
                'historicalApplicability': outcomes,
                'historicalApplicabilityStatus': ('EVALUATED' if outcomes else 'CURRENT_NUMERIC_PRECEDENCE'
                                                  if effective else 'NO_ELIGIBLE_PREDECESSOR'),
                'reuse': unaffected or reused_baseline,
            }
        state = {'assessmentId': assessment_id, 'predecessor': predecessor, **entry, 'rows': list(rows.values())}
        if not lineage:
            require(len(rows) == 23 and all(r['effective'] or r['current'].get('reason') or
                    r['disposition'] == 'N/R' for r in rows.values()), 'FR_ANNUAL_DISPOSITIONS_REQUIRED')
        checkpoint('FR_CHECKPOINT', state)
        lineage.append(state)
        predecessor = assessment_id
    coverage = {basis: {'count': 0, 'points': 0, 'weight': 0} for basis in (
        'CONFIRMED_CURRENT', 'PROVISIONAL', 'INHERITED', 'OPEN', 'N/R',
    )}
    for rubric, row in rows.items():
        effective = row['effective']
        basis = effective['basis'] if effective else 'N/R' if row['disposition'] == 'N/R' else 'OPEN'
        coverage[basis]['count'] += 1
        coverage[basis]['weight'] += rubric_map[rubric]['max']
        if effective:
            coverage[basis]['points'] += effective['original']['points']
    return {'status': 'COMPLETE_TRACE', 'operatingModel': 'ANNUAL_BASELINE_FIRST',
            'annualBaselineFirst': True, 'subject': subject, 'baseline': plan['baseline'], 'cutoff': subject['referenceDate'],
            'checkpoints': lineage, 'rows': list(rows.values()), 'coverage': coverage,
            'annualHistory': plan.get('annualHistory', []), 'effectiveScorecard': effective_scorecard(lineage),
            'formalScore': None, 'rankingEligible': False}


def effective_scorecard(lineage):
    # Keep exact decisions in the checkpoints. Reference them by assessment ID.
    card = {}
    for step in lineage:
        for row in step['rows']:
            key = row['rubric']
            current = row['current']
            effective = row['effective']
            origin = effective['original'] if effective else None
            direct = current if key in step['rubrics'] and current.get('cutoff', step['date']) == step['date'] else None
            outcome = dict(date=step['date'], assessmentId=step['assessmentId'],
                           points=origin['points'] if origin else None,
                           basis=effective['basis'] if effective else row['disposition'],
                           reason=current.get('reason'), reused=row['reuse'])
            if step is lineage[0]:
                card[key] = dict(weight=row['weight'], annualBaseline=outcome,
                                 annualOrigin=origin, intermediate=[], limitations=[])
            item = card[key]
            if outcome['reason'] and (not row['reuse'] or not effective):
                item['limitations'].append(outcome)
            if step is lineage[-1]:
                item.update(directCurrent=direct, inherited=origin if outcome['basis'] == 'INHERITED' else None,
                            finalEffective=effective, finalPoints=outcome['points'],
                            historicalApplicability=row['historicalApplicability'])
            elif step is not lineage[0]:
                item['intermediate'].append(outcome)
    return card


def inspect_financial_execution(identity, pin):
    """Structural readback only. This cannot qualify economic execution."""
    require(isinstance(pin, dict) and set(pin) == {'path', 'sha256'}, 'FR_EXECUTION_RECEIPT_REQUIRED')
    record = artifact(pin)
    require(record.get('contract') == 'vn30-fr-native-execution-v1' and
            record.get('identity') == identity, 'FR_EXECUTION_RECEIPT_SCOPE')
    index = artifact(record['index'])
    cutoff = identity['cutoff']
    subject = {**identity, 'referenceDate': cutoff}
    trace = record.get('trace')
    plan = financial_reporting_plan(subject, index, historical_readback=isinstance(trace, dict)
                                    and 'effectiveScorecard' not in trace)
    require(not plan['blocker'], plan['blocker'])
    require(isinstance(trace, dict) and trace.get('status') == 'COMPLETE_TRACE',
            'FR_EXECUTION_RECEIPT_TRACE_REQUIRED')
    require(trace['status'] == 'COMPLETE_TRACE' and trace['cutoff'] == cutoff and
            trace['baseline'] == plan['baseline'] and trace.get('nativeBundle'), 'FR_EXECUTION_RECEIPT_BASELINE')
    bundle = artifact(trace['nativeBundle'])
    require(bundle['contract'] == 'vn30-fr-native-inputs-v1' and bundle['indexHash'] == digest(index) and
            all(bundle['identity'][field] == identity[field] for field in ('ticker', 'sector', 'cutoff')),
            'FR_EXECUTION_RECEIPT_NATIVE_SCOPE')
    require(len(trace['checkpoints']) == len(plan['checkpoints']), 'FR_EXECUTION_RECEIPT_CHECKPOINTS')
    previous = None
    for recorded, expected in zip(trace['checkpoints'], plan['checkpoints']):
        require(all(recorded.get(key) == value for key, value in expected.items()) and
                recorded['predecessor'] == previous, 'FR_EXECUTION_RECEIPT_LINEAGE')
        require(len(recorded['rows']) == len(RUBRIC_DEPENDENCIES) and
                {row['rubric'] for row in recorded['rows']} == set(RUBRIC_DEPENDENCIES) and
                all(row['assessmentId'] == recorded['assessmentId'] and row['predecessor'] == previous
                    for row in recorded['rows']), 'FR_EXECUTION_RECEIPT_RUBRICS')
        for row in recorded['rows']:
            current = row.get('current') or {}
            if row['rubric'] in expected['rubrics']:
                require(current.get('native') or current.get('evidence') and current.get('review') or
                        current.get('reason') in record.get('authorizedOpenReasons', []),
                        'FR_REQUIRED_NATIVE_OPERATION_UNVERIFIED')
        previous = recorded['assessmentId']
    require(trace['rows'] == trace['checkpoints'][-1]['rows'], 'FR_EXECUTION_RECEIPT_FINAL_ROWS')
    return trace


def financial_blockers(trace):
    """An operationally complete queue may still have unfinished economic work."""
    problems = []
    for step in trace['checkpoints']:
        for row in step['rows']:
            key = row['rubric']
            current = row.get('current') or {}
            effective = row.get('effective')
            history = row.get('historicalApplicability')
            status = row.get('historicalApplicabilityStatus')
            reason = None
            if not isinstance(history, list) or status != (
                    'EVALUATED' if history else 'CURRENT_NUMERIC_PRECEDENCE' if effective else 'NO_ELIGIBLE_PREDECESSOR'):
                reason = 'FR_HISTORICAL_OUTCOME_REQUIRED'
            elif effective and effective['basis'] == 'INHERITED' and (
                    not history or history[-1] != {'id': effective['original']['id'], 'reason': 'APPLICABLE'}):
                reason = 'FR_INHERITANCE_PROOF_REQUIRED'
            elif row['disposition'] == 'N/R' and not current.get('review'):
                reason = 'FR_GENUINE_NR_REVIEW_REQUIRED'
            elif key in step['rubrics'] and current.get('points') is None:
                native = current.get('native') or {}
                output = native.get('output') or {}
                if (native.get('status') not in ('NATIVE_NUMERIC', 'NATIVE_UNQUALIFIED') or
                        not native.get('inputHash') or output.get('rubricId') != key or
                        native.get('outputHash') != digest(output)):
                    reason = native.get('reason') or current.get('reason') or 'FR_REQUIRED_NATIVE_OPERATION_UNVERIFIED'
                elif output.get('points') is not None:
                    reason = 'FR_INDEPENDENT_ACCEPTANCE_REQUIRED'
            if not reason and not effective and history and history[-1]['reason'] in (
                    'REVIEW_REQUIRED', 'MARKET_RECALCULATION_REQUIRED'):
                reason = history[-1]['reason']
            if not reason and not effective and step is trace['checkpoints'][-1] and row['disposition'] != 'N/R':
                reason = current.get('reason') or 'FR_EFFECTIVE_RESULT_UNRESOLVED'
            if reason:
                problems.append(dict(date=step['date'], rubric=key, reason=reason))
    return problems + list(trace.get('historicalReviewBlockers', []))


def require_financial_execution(identity, pin):
    """Prospective consumers must reproduce FR decisions from verified lineage."""
    trace = inspect_financial_execution(identity, pin)
    blockers = financial_blockers(trace)
    if blockers:
        first = blockers[0]
        raise ValueError(f"FR_EXECUTION_INCOMPLETE:{first.get('date')}:{first.get('rubric')}:{first['reason']}")
    from tools.scoring.vn30_wr01_native import FinancialNativeAdapter
    from control import Universe, prepare

    record = artifact(pin)
    subject = trace.get('subject') or {}
    universe = Universe(identity['universe']['version'])
    expected = prepare(dict(ticker=identity['ticker'], sector=identity['sector'], referenceDate=identity['cutoff'],
                            purpose='RETROSPECTIVE_RESEARCH', skill='equity-s1-s5-assessment',
                            parameters=subject.get('parameters', {}), bindings=subject.get('bindings', [])), universe)
    require(subject == expected['request'] and subject['universe'] == identity['universe'] and
            identity.get('securityId', subject['securityId']) == subject['securityId'], 'FR_TRACE_SUBJECT_MISMATCH')
    adapter = FinancialNativeAdapter(expected, trace['nativeBundle'])
    require(subject['parameters'].get('financialNativeBundle') == trace['nativeBundle'] and
            subject['parameters'].get('financialIndexSha256') == adapter.bundle['indexHash'] and
            record.get('nativeBundle', trace['nativeBundle']) == trace['nativeBundle'], 'FR_TRACE_SOURCE_MISMATCH')
    plan = financial_reporting_plan(subject, artifact(record['index']))
    replay_financial_decisions(subject, plan, trace, prior=adapter.prior, verified=adapter.verified,
                               applicable=adapter.applicable, adapter=adapter, strict=True)
    return trace


def replay_financial_decisions(subject, plan, trace, *, prior, verified, applicable, adapter=None, strict=False):
    # Use the same reducer on readback. Never invoke a selector merely to
    # rediscover an accepted result or to serve an unchanged checkpoint.
    require(not plan['blocker'], plan['blocker'])
    require(trace.get('subject') == subject and trace['baseline'] == plan['baseline'] and
            trace['rows'] == trace['checkpoints'][-1]['rows'], 'FR_CACHED_TRACE_SCOPE')
    by_date = {step['date']: {r['rubric']: r for r in step['rows']} for step in trace['checkpoints']}

    def read_current(rubric, entry, assessment_id, previous, history):
        current = by_date[entry['date']][rubric]['current']
        require(not by_date[entry['date']][rubric]['reuse'], 'FR_CACHED_PREDECESSOR_CHANGED')
        if adapter:
            adapter.validate_resume(rubric, entry, current)
        if strict and current.get('points') is None:
            binding = adapter.bundle['inputs'].get(entry['date'], {}).get(rubric)
            source_pin = binding['input'] if binding else adapter.workpaper_pin
            require(source_pin and current['native'].get('source') == source_pin, 'FR_NATIVE_INPUT_BINDING')
            packet = artifact(source_pin)
            data = packet if binding else packet['checkpoints'][entry['date']][rubric]
            require(data.get('assessment') and (binding or data).get('sources'), 'FR_EMPTY_ASSESSMENT')
        return current

    replay = execute_financial_reporting(subject, plan, prior=prior, assess=read_current,
                                         verified=verified, applicable=applicable,
                                         checkpoint=lambda *_: None)
    require((not adapter or not adapter.history_errors) and replay['checkpoints'] == trace['checkpoints'] and
            replay['coverage'] == trace['coverage'] and replay['annualHistory'] == trace.get('annualHistory')
            and replay['effectiveScorecard'] == trace.get('effectiveScorecard'), 'FR_EXECUTION_DECISION_DRIFT')
    return trace
