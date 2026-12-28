"""Offline research successors. The host owns evidence admission and rubric judgments."""
from copy import deepcopy
import re
from time import perf_counter

from control import ROOT, Worker, atomic, canonical, day, digest, prepare, read
from handoff import Handoff, TCB, artifact_id, require, token, registry
from tools.maintenance.common import sha256_file
from tools.scoring.annual_reassessment import (
    RUBRIC_DEPENDENCIES, FY_REQUIRED, MARKET_SENSITIVE, METHODOLOGY, _rubrics,
    assessment_basis, financial_reporting_plan,
)

GROUPS = {
    'market_price': ['price'], 'share_count': ['shares', 'corporate_actions'],
    'financial_statement': ['earnings', 'cash_flow', 'funding', 'asset_quality'],
    'financial_ratio': ['financial_leverage', 'returns', 'per_share_history'],
    'valuation_input': ['discount', 'terminal', 'scenario'], 'growth_input': ['growth'],
    'industry_input': ['competitive_position', 'industry'], 'risk_input': ['governance', 'stress'],
    'capital_allocation_input': ['capital_allocation', 'distributions'],
    'methodology': ['methodology'], 'sector_normalization': ['sector'],
    'source_evidence': ['evidence'], 'portfolio_context': ['portfolio'],
}
GROUP = {k: g for g, keys in GROUPS.items() for k in keys}
GLOBAL = {'methodology', 'sector', 'evidence'}
FIELDS = set('artifactId sourceHash effectiveDate knownAt calculatedAt methodologyId sectorRuleId '
             'unit scope revision validThrough valueHash ticker'.split())
SKILL = 'vn30-incremental-scoring'
CONTRACT = 'research-successor-v1'


def graph():
    result = {}
    for rubric, deps in RUBRIC_DEPENDENCIES.items():
        extra = ['shares'] if 'per_share_history' in deps and 'shares' not in deps else []
        result[rubric] = dict(required=list(deps), supporting=extra,
                              requiredGroups=sorted({GROUP[k] for k in deps} | {GROUP[k] for k in GLOBAL}),
                              supportingGroups=sorted({GROUP[k] for k in extra}),
                              methodology='methodology', sector='sector', freshness='ALL_REFERENCES',
                              annual=rubric in FY_REQUIRED, portfolio='DOWNSTREAM_ONLY',
                              affectedBy='BOUND_INPUT_OR_VALIDITY_CHANGE',
                              invalidateOn='MISSING_EXPIRED_UNQUALIFIED_OR_INCOMPATIBLE')
    return result


def economic_hash(row):
    # The calculation clock still participates in eligibility and the immutable snapshot ID.
    return digest({k: v for k, v in row.items() if k != 'calculatedAt'})


def fingerprints(snapshot, subject, verify):
    cutoff = subject['referenceDate']
    rows = snapshot['inputs']
    require(isinstance(rows, dict) and rows.keys() <= GROUP.keys(), 'UNKNOWN_DEPENDENCY')
    hashes, invalid = {}, {}
    for key, row in rows.items():
        require(type(row) is dict and set(row) == FIELDS and
                all(isinstance(v, str) and v.strip() for v in row.values()), 'FINGERPRINT_SCHEMA')
        require(row['ticker'] == subject['ticker'] and artifact_id(row['artifactId']), 'INPUT_IDENTITY')
        require(row['sourceHash'] != TCB, 'REPLAY_ONLY')
        require(all(re.fullmatch('[a-f0-9]{64}', row[k]) for k in ('sourceHash','valueHash')), 'INPUT_HASH')
        effective, known, calculated, expiry = (day(row[k]) for k in
                                               ('effectiveDate','knownAt','calculatedAt','validThrough'))
        if not effective <= known <= calculated <= cutoff or expiry < cutoff:
            invalid[key] = 'TIME_OR_EXPIRY'
        elif verify(key, deepcopy(row), deepcopy(subject)) is not True:
            invalid[key] = 'SOURCE_NOT_QUALIFIED'
        # Recalculation time is retained and revalidated, but alone never changes economics.
        hashes[key] = economic_hash(row)
    for key in GROUP.keys() - rows.keys():
        if key != 'portfolio':
            invalid[key] = 'MISSING_INPUT'
    return hashes, invalid


def check_result(result, definition, cutoff):
    require(isinstance(result, dict) and set(result) == {
        'points','band','confidence','validThrough','reviewHash','state'}, 'RESULT_SCHEMA')
    require(type(result['confidence']) is int and 0 <= result['confidence'] <= 100
            and day(result['validThrough']) >= cutoff and isinstance(result['reviewHash'], str)
            and re.fullmatch('[a-f0-9]{64}', result['reviewHash']), 'RESULT_REVIEW')
    if result['state'] == 'N/R':
        require(result['points'] is None and result['band'] is None, 'NR_NOT_ZERO')
    else:
        require(result['state'] in ('VERIFIED','CONSERVATIVE') and type(result['points']) is int
                and any(b['label'] == result['band'] and b['min'] <= result['points'] <= b['max']
                        and (result['state'] != 'CONSERVATIVE' or result['points'] == b['min'])
                        for b in definition['bands']), 'INVALID_BAND')


def clean_snapshot(snapshot, subject, previous):
    if 'displayHash' in snapshot:
        require(isinstance(snapshot['displayHash'], str) and re.fullmatch('[0-9a-f]{64}', snapshot['displayHash']),
                'DISPLAY_HASH')
    require(set(snapshot) - {'displayHash'} == {'ticker','cutoff','sector','inputs','disclosures','complete'}
            and snapshot['ticker'] == subject['ticker'] and snapshot['cutoff'] == subject['referenceDate']
            and snapshot['sector'] == subject['sector'], 'SNAPSHOT_SCOPE')
    require(snapshot['complete'] is True, 'FR_INVENTORY_INCOMPLETE')
    plan = financial_reporting_plan(subject, snapshot['disclosures'])
    require(not plan['blocker'], plan['blocker'])
    anchor_date = plan['checkpoints'][0]['date']
    if previous and previous['baseline'] != plan['baseline']:
        require(snapshot['cutoff'] == anchor_date and previous['cutoff'] < anchor_date,
                'FR_BASELINE_SNAPSHOT_REQUIRED')
    # One snapshot per economic checkpoint. Do not jump over a disclosure.
    start = previous['cutoff'] if previous else anchor_date
    require(previous is not None or snapshot['cutoff'] == start, 'FR_BASELINE_SNAPSHOT_REQUIRED')
    require(not any(start < step['date'] < snapshot['cutoff'] for step in plan['checkpoints']),
            'FR_INTERMEDIATE_SNAPSHOT_REQUIRED')
    return plan


class IncrementalRunner:
    """One Rollout lease. Only the rubric adapter receives a compact context."""
    def __init__(self, store, version, *, verify, applicable, assess, adapter_hash):
        self.host = Handoff(store, version)
        self.queue = self.host.queue
        self.root = self.queue.store / CONTRACT
        self.verify, self.applicable, self.assess = verify, applicable, assess
        require(adapter_hash != TCB and re.fullmatch('[a-f0-9]{64}', adapter_hash), 'ADAPTER_HASH')
        self.adapter_hash = adapter_hash

    def path(self, key):
        require(artifact_id(key), 'ARTIFACT_ID')
        p = self.root / (key + '.json')
        require(p.resolve() == p, 'ARTIFACT_ALIAS')
        return p

    def put(self, body):
        key = 'art-' + digest(body)
        atomic(self.path(key), body, immutable=True)
        return key

    def get(self, key):
        obj = read(self.path(key))
        self.metrics['artifactReads'] += 1
        require(key == 'art-' + digest(obj), 'ARTIFACT_INTEGRITY')
        return obj

    def prior(self, key, subject):
        if key is None:
            return None
        card = self.get(key)
        require(card.get('contract') == CONTRACT and card['ticker'] == subject['ticker']
                and card['securityId'] == subject['securityId'] and card['universe'] == subject['universe']
                and card['sector'] == subject['sector'] and card['cutoff'] <= subject['referenceDate'],
                'PRIOR_SCOPE')
        require(card['priorScorecardHash'] == (card['priorScorecardId'][4:] if card['priorScorecardId'] else None)
                and set(card['states']) == RUBRIC_DEPENDENCIES.keys(), 'PRIOR_LINEAGE')
        require(re.fullmatch('exec-[a-f0-9]{24}', card['executionId']), 'PRIOR_EXECUTION')
        home = self.queue.home(dict(request=subject, executionId=card['executionId']))
        job = read(home / 'REQUEST.json')
        raw = {k: v for k, v in job['request'].items() if k not in ('securityId','universe')}
        require(job == prepare(raw, self.queue.universe) and job['executionId'] == card['executionId']
                and raw['parameters']['prior'] == card['priorScorecardId']
                and raw['parameters']['snapshot'] == card['newDataSnapshotId'], 'PRIOR_REQUEST')
        state = self.queue.state(job)
        require(state['status'] == 'COMPLETED' and
                read(home / state['resultFile'])['evidence'][0]['scorecardId'] == key, 'PRIOR_RECEIPT')
        return card

    def run(self, snapshot, *, prior=None):
        start = perf_counter()
        self.metrics = dict(artifactReads=0, rubricCalls=0, agentInvocations=None, contextBytes=0,
                            deterministicChecks=0, checkpoints=0, contextManifest=[])
        snapshot = deepcopy(snapshot)
        route = registry()['incremental_scoring']
        pin = dict(path=METHODOLOGY, sha256=sha256_file(ROOT / METHODOLOGY))
        definitions = _rubrics(pin)
        snapshot_id = 'art-' + digest(snapshot)
        require(snapshot['sector'] in self.queue.universe.sectors, 'SECTOR_REQUIRED')
        job = self.host._prepare(route, snapshot['ticker'], snapshot['cutoff'], snapshot['sector'],
                                 [], None, digest(snapshot))
        raw = {k: v for k, v in job['request'].items() if k not in ('securityId','universe')}
        raw['parameters'].update(contract=CONTRACT, snapshot=snapshot_id, prior=prior, adapter=self.adapter_hash,
                                 graph=digest(graph()), methodology=pin['sha256'], runner=sha256_file(__file__))
        job = prepare(raw, self.queue.universe)
        subject = job['request']
        old = self.prior(prior, subject)
        plan = clean_snapshot(snapshot, subject, old)
        hashes, invalid = fingerprints(snapshot, subject, self.verify)
        self.metrics['deterministicChecks'] += len(hashes)
        if old:
            previous = self.get(old['newDataSnapshotId'])
            require(previous['ticker'] == snapshot['ticker'] and previous['cutoff'] == old['cutoff']
                    and previous['sector'] == old['sector'], 'PRIOR_SNAPSHOT')
            require(old['fingerprints'] == {k: economic_hash(row)
                    for k,row in previous['inputs'].items()}, 'PRIOR_FINGERPRINT')
        # Re-evaluate eligibility before a cached receipt can be returned.
        eligible = {k: v['validThrough'] >= snapshot['cutoff'] and
                    self.applicable(k, deepcopy(v), deepcopy(subject), 'CARRY') is True
                    for k, v in (old['results'] if old else {}).items()}
        raw['parameters']['eligibilityHash'] = digest([invalid, eligible])
        self.metrics['deterministicChecks'] += len(eligible)
        job = prepare(raw, self.queue.universe)
        queue_id = self.queue.plan([raw])

        def execute(context, checkpoint):
            require(self.put(snapshot) == snapshot_id, 'SNAPSHOT_CHANGED')
            def save(step, payload):
                checkpoint(step, payload)
                self.metrics['checkpoints'] += 1
            card = self.build(context, save, snapshot, old, eligible, plan, hashes, invalid, definitions)
            key = self.put(card)
            require(self.get(key) == card, 'READBACK_FAILED')
            save('SUCCESSOR_VERIFIED', {'card': key})
            return dict(ticker=subject['ticker'], executionId=job['executionId'], status='COMPLETED',
                        evidence=[dict(subjectTicker=subject['ticker'], scorecardId=key,
                                       successorHash=key[4:], contextManifest=self.metrics['contextManifest'])])

        response = self.queue.run_next(queue_id, Worker(raw['skill'], execute, 'IDEMPOTENT'),
                                       retry_ticker=subject['ticker'])
        require(response is not None, 'QUEUE_INTEGRITY')
        if response['status'] != 'COMPLETED':
            raise ValueError(response['blockers'][0])
        key = response['evidence'][0]['scorecardId']
        card = self.get(key)
        require(response['evidence'][0]['successorHash'] == key[4:], 'RECEIPT_HASH')
        require(card['executionId'] == job['executionId'] and card['newDataSnapshotId'] == snapshot_id
                and self.get(snapshot_id) == snapshot, 'CACHED_LINEAGE')
        # Recheck historical decisions even on a completed queue hit. An
        # unchanged current N/R does not imply unchanged carry eligibility.
        if not self.metrics['checkpoints']:
            for rubric, status in card['historicalChecks'].items():
                if status in ('CURRENT_NUMERIC_PRECEDENCE', 'INELIGIBLE_INPUTS'):
                    continue
                inherited, checks = {}, {}
                self.history(rubric, old, subject, set(card['changedKeys']), inherited, checks)
                require(checks[rubric] == status and inherited.get(rubric) == card['historicalCandidates'].get(rubric),
                        'CACHED_HISTORICAL_APPLICABILITY_CHANGED')
            for rubric, result in card['results'].items():
                require(self.applicable(rubric, deepcopy(result), deepcopy(subject), 'READBACK') is True,
                        'CACHED_RESULT_NOT_QUALIFIED')
                self.metrics['deterministicChecks'] += 1
        self.metrics.update(wallMs=round((perf_counter()-start)*1000, 3), reused=len(card['reusedRubrics']),
                            blockers=len(card['blockers']), scoreDelta=card['scoreDelta'])
        return dict(card, newScorecardId=key, successorHash=key[4:]), deepcopy(self.metrics)

    def rubric_wrapper(self, packet, definition, subject):
        encoded = canonical(packet).encode()
        self.metrics['rubricCalls'] += 1
        self.metrics['contextBytes'] += len(encoded)
        self.metrics['contextManifest'].append(dict(rubric=packet['affectedRubricIds'][0],
                                                    bytes=len(encoded), hash=digest(packet),
                                                    inputArtifactIds=packet['inputArtifactIds']))
        result = self.assess(deepcopy(packet))
        if isinstance(result, dict) and set(result) == {'blocker'}:
            require(token(result['blocker']), 'BLOCKER_SCHEMA')
            return None, result['blocker']
        check_result(result, definition, subject['referenceDate'])
        require(self.applicable(definition['id'], deepcopy(result), deepcopy(subject), 'CURRENT') is True,
                'CURRENT_REVIEW_REQUIRED')
        return deepcopy(result), None

    def build(self, context, save, snapshot, old, eligible, plan, hashes, invalid, definitions):
        subject = context['request']
        params = subject['parameters']
        cutoff = snapshot['cutoff']
        prior_results = old['results'] if old else {}
        prior_hashes = old['fingerprints'] if old else {}
        changes = {k for k in hashes.keys() | prior_hashes.keys() if hashes.get(k) != prior_hashes.get(k)}
        changes.update(invalid)
        if old and old['implementation'] != self.implementation(params):
            changes.add('methodology')
        excluded = {e['id'] for e in plan['excluded']}
        events = {e['id']: e for e in snapshot['disclosures']['events'] if e['id'] not in excluded}
        prior_events = old['events'] if old else {}
        for name in events.keys() | prior_events.keys():
            if events.get(name) != prior_events.get(name):
                for event in (events.get(name), prior_events.get(name)):
                    if event:
                        require(event['dependencies'] and set(event['dependencies']) <= GROUP.keys(),
                                'UNKNOWN_DEPENDENCY')
                        changes.update(event['dependencies'])
        base = plan['baseline']
        annual_reset = old is not None and old['baseline'] != base
        resume = context['resume']
        if resume and resume['step'] == 'SUCCESSOR_VERIFIED':
            card = self.get(resume['payload']['card'])
            require(card['executionId'] == context['executionId'], 'CHECKPOINT_BINDING')
            return card
        saved = {}
        if resume:
            require(resume['step'] == 'RUBRIC_VERIFIED', 'CHECKPOINT_STEP')
            saved = resume['payload']['completed']
            require(set(saved) <= definitions.keys(), 'CHECKPOINT_RUBRICS')
            save('RUBRIC_VERIFIED', resume['payload'])
        results, states, reasons, bases, blockers, inherited = {}, {}, {}, {}, {}, {}
        affected, reused, reassessed, invalidated = [], [], [], []
        history_checks = {}
        origins = {}
        for rubric, rule in graph().items():
            self.metrics['deterministicChecks'] += 1
            keys = set(rule['required'] + rule['supporting']) | GLOBAL
            missing = sorted(keys & invalid.keys())
            changed = sorted(keys & changes)
            prior = prior_results.get(rubric)
            basis = assessment_basis(rubric, base, hashes, {
                'global': {k: hashes.get(k) for k in GLOBAL}, 'implementation': self.implementation(params),
                'support': {k: hashes.get(k) for k in rule['supporting']}}, None)
            bases[rubric] = basis
            valid = eligible.get(rubric, False)
            if valid and not annual_reset and not missing and not changed and old['bases'][rubric] == basis:
                check_result(prior, definitions[rubric], cutoff)
                results[rubric] = prior
                origins[rubric] = old['origins'][rubric]
                states[rubric] = 'N_R_RETAINED' if prior['points'] is None else 'REUSED_UNCHANGED'
                reasons[rubric] = dict(basis=basis, resultHash=digest(prior), reason='REVALIDATED_UNCHANGED')
                reused.append(rubric)
                if prior['points'] is None:
                    self.history(rubric, old, subject, changes, inherited, history_checks)
                continue
            affected.append(rubric)
            if prior:
                invalidated.append(rubric)
            if missing:
                states[rubric] = 'INVALIDATED' if prior else 'BLOCKED'
                blockers[rubric] = [invalid[k] + ':' + k for k in missing]
                history_checks[rubric] = 'INELIGIBLE_INPUTS'
                continue
            packet = dict(ticker=subject['ticker'], cutoff=cutoff, skill=SKILL, affectedRubricIds=[rubric],
                          inputArtifactIds=sorted({snapshot['inputs'][k]['artifactId'] for k in keys}),
                          changedInputs=changed or ['APPLICABILITY_OR_BASELINE'],
                          method=snapshot['inputs']['methodology']['methodologyId'],
                          sectorRule=snapshot['inputs']['sector']['sectorRuleId'], priorResult=prior,
                          blockers=[], nextAction='ASSESS_ONE_RUBRIC')
            if rubric in saved:
                row = self.get(saved[rubric])
                require(row['executionId'] == context['executionId'] and row['packetHash'] == digest(packet),
                        'CHECKPOINT_BINDING')
                result, error = row['result'], row['blocker']
                if result:
                    check_result(result, definitions[rubric], cutoff)
                    require(self.applicable(rubric, deepcopy(result), deepcopy(subject), 'CURRENT') is True,
                            'CHECKPOINT_REVIEW')
            else:
                result, error = self.rubric_wrapper(packet, definitions[rubric], subject)
                saved[rubric] = self.put(dict(executionId=context['executionId'], packetHash=digest(packet),
                                              result=result, blocker=error))
                save('RUBRIC_VERIFIED', dict(completed=saved.copy()))
            reassessed.append(rubric)
            if error:
                blockers[rubric] = [error]
                states[rubric] = 'BLOCKED'
            else:
                results[rubric] = result
                origins[rubric] = dict(cutoff=cutoff, executionId=context['executionId'], resultId=saved[rubric])
                states[rubric] = 'REASSESSED_CHANGED' if prior else 'NEW'
            if error or result['points'] is None:
                self.history(rubric, old, subject, changes, inherited, history_checks)
        require(set(states) == definitions.keys() and not set(affected) & set(reused), 'INCOMPLETE_SUCCESSOR')

        def coverage(rows):
            rated = [k for k, v in rows.items() if v['points'] is not None]
            return dict(weight=sum(definitions[k]['max'] for k in rated), count=len(rated),
                        points=sum(rows[k]['points'] for k in rated))

        # Preserve the direct row (or the reason it could not run). Only
        # affirmative historical review supplies an inherited effective value.
        effective = {k: v for k, v in results.items() if v['points'] is not None}
        for rubric in effective:
            history_checks[rubric] = 'CURRENT_NUMERIC_PRECEDENCE'
        for rubric, proof in inherited.items():
            original = self.prior(proof['scorecardId'], subject)['results'][rubric]
            check_result(original, definitions[rubric], cutoff)
            require(digest(original) == proof['resultHash'], 'HISTORICAL_SOURCE_CHANGED')
            effective[rubric] = original
        require(set(history_checks) == definitions.keys(), 'FR_HISTORICAL_OUTCOME_REQUIRED')
        for rubric, outcome in history_checks.items():
            if outcome in ('REVIEW_REQUIRED', 'RECALCULATION_REQUIRED'):
                blockers.setdefault(rubric, []).append(outcome)
        prior_effective = old.get('effectiveResults', prior_results) if old else {}
        before, after = coverage(prior_effective), coverage(effective)
        common = {k for k in effective.keys() & prior_effective.keys()
                  if prior_effective[k]['points'] is not None}
        return dict(contract=CONTRACT, executionId=context['executionId'], ticker=subject['ticker'],
                    securityId=subject['securityId'], sector=subject['sector'], universe=subject['universe'],
                    cutoff=cutoff, priorScorecardId=params['prior'],
                    priorScorecardHash=params['prior'][4:] if old else None, newDataSnapshotId=params['snapshot'],
                    changedInputGroups=sorted({GROUP[k] for k in changes}), changedKeys=sorted(changes),
                    affectedRubrics=affected, reusedRubrics=reused, invalidatedRubrics=invalidated,
                    reassessedRubrics=reassessed, carriedForwardResults={k:digest(results[k]) for k in reused},
                    newResults={k:digest(results[k]) for k in reassessed if k in results},
                    reuseReasons=reasons, states=states, results=results, historicalCandidates=inherited,
                    effectiveResults=effective,
                    effectiveBasis={k: ('INHERITED' if k in inherited else 'DIRECT' if k in effective
                                        else 'OPEN' if k in blockers else 'N/R') for k in definitions},
                    coverageChanges=dict(before=before, after=after, weightDelta=after['weight']-before['weight']),
                    scoreDelta=sum(effective[k]['points']-prior_effective[k]['points'] for k in common) if old else None,
                    confidenceDelta={k:effective[k]['confidence']-prior_effective[k]['confidence'] for k in sorted(common)},
                    blockers=blockers, nextAction='RESOLVE_BLOCKERS' if blockers else 'INDEPENDENT_REVIEW',
                    downstreamReview='portfolio' in changes, authority='RESEARCH_ONLY', fingerprints=hashes,
                    bases=bases, events=events, baseline=base, historicalChecks=history_checks, origins=origins,
                    inputValidity=invalid, implementation=self.implementation(params))

    def history(self, rubric, history, subject, changes, inherited, checks):
        # Historical review is separate from current points. Never reinstate an invalidated route.
        checks[rubric] = 'NO_ELIGIBLE_PREDECESSOR'
        changes = set(changes)
        while history:
            if history['states'][rubric] == 'INVALIDATED':
                checks[rubric] = 'INVALIDATED_PREDECESSOR'
                return
            candidate = history['results'].get(rubric)
            if candidate and candidate['points'] is not None:
                if candidate['validThrough'] < subject['referenceDate']:
                    checks[rubric] = 'EXPIRED'
                    return
                review = self.applicable(rubric, deepcopy(candidate), deepcopy(subject), 'HISTORICAL')
                if GLOBAL & changes or (rubric in MARKET_SENSITIVE and {'price','shares','corporate_actions'} & changes):
                    checks[rubric] = 'RECALCULATION_REQUIRED'
                    return
                if review is True:
                    inherited[rubric] = dict(scorecardId='art-' + digest(history), resultHash=digest(candidate),
                                             origin=history['origins'][rubric])
                    checks[rubric] = 'APPLICABLE'
                    return
                if review in ('CONTRADICTED', 'MATERIAL_INVALIDATION'):
                    checks[rubric] = review
                    return
                if review != 'INCOMPATIBLE':
                    checks[rubric] = 'REVIEW_REQUIRED'
                    return
            if history.get('historicalChecks', {}).get(rubric) in ('CONTRADICTED', 'MATERIAL_INVALIDATION'):
                checks[rubric] = 'INVALIDATED_PREDECESSOR'
                return
            changes.update(history['changedKeys'])
            older = history['priorScorecardId']
            history = self.prior(older, subject) if older else None

    def timeline(self, snapshots, *, prior=None):
        # The host provides snapshots frozen at actual disclosure dates, never reconstructed from T2.
        chain = []
        for snapshot in sorted(snapshots, key=lambda row: day(row['cutoff'])):
            card, metrics = self.run(snapshot, prior=prior)
            chain.append((card, metrics))
            prior = card['newScorecardId']
        return chain

    @staticmethod
    def implementation(params):
        return {k:params[k] for k in ('adapter','methodology','graph','runner','skillHash')}
