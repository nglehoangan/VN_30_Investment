"""Offline handoffs only. A trusted host supplies an idempotent, read-only skill adapter."""
from datetime import datetime, timezone
from copy import deepcopy
import re
import json

from agent_registry import ALIAS, PLANNED, TCB, operation_row, validate_config, wrapper_specs
from control import ROOT, SKILLS, Rollout, Universe, Worker, atomic, day, digest, prepare, read, ticker
from tools.maintenance.common import sha256_file

REGISTRY = ROOT / 'config/vn30-agent-registry.json'
STEPS = ('REQUEST_VALIDATED', 'IDENTITY_BOUND', 'INPUTS_VALIDATED', 'ANALYSIS_COMPLETED',
         'ARTIFACT_PERSISTED', 'READBACK_VERIFIED', 'CLOSED')
GATES = ('REVIEW_REQUIRED', 'APPROVAL_REQUIRED')
STATUSES = ('PENDING', 'RUNNING', 'COMPLETED', 'BLOCKED', 'FAILED', 'CLOSED', *GATES)
FIELDS = set('executionId agent skill ticker cutoff universeVersion inputArtifactIds checkpoint status '
             'outputArtifactId blockers nextAction retryPolicy createdAt updatedAt'.split())


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def token(value):
    return isinstance(value, str) and re.fullmatch('[A-Z][A-Z0-9_]{0,127}', value)


def blocker(value):
    # Native Rollout includes the exception class name, e.g. WORKER_FAILED_OSError.
    return token(value) or (isinstance(value, str) and re.fullmatch('WORKER_FAILED_[A-Za-z0-9_]+', value))


def artifact_id(value):
    return isinstance(value, str) and re.fullmatch('art-[a-f0-9]{64}', value)


def registry():
    """Return only validated, dispatchable handoffs. Planned roles never enter Rollout."""
    try:
        return validate_config(read(REGISTRY), [*STEPS[:4], *GATES, *STEPS[4:]])
    except (KeyError, TypeError, OSError, AttributeError) as error:
        raise ValueError('REGISTRY_SCHEMA') from error


def validate(envelope, row):
    e = envelope
    require(isinstance(e, dict) and set(e) == FIELDS, 'ENVELOPE_FIELDS')
    require(all(isinstance(e[k], str) and e[k] for k in FIELDS - {
        'inputArtifactIds', 'blockers', 'outputArtifactId'}), 'ENVELOPE_TYPES')
    require(re.fullmatch('exec-[a-f0-9]{24}', e['executionId']) and e['ticker'] == ticker(e['ticker'])
            and day(e['cutoff']) and all(e[k] == row[k] for k in ('agent', 'skill', 'retryPolicy'))
            and e['status'] in STATUSES and e['checkpoint'] in (*STEPS, *GATES)
            and token(e['nextAction']), 'ENVELOPE_IDENTITY')
    for field, check in [('inputArtifactIds', artifact_id), ('blockers', blocker)]:
        values = e[field]
        require(isinstance(values, list) and all(map(check, values))
                and len(values) == len(set(values)), 'ENVELOPE_LIST')
    start, end = (datetime.fromisoformat(e[k]) for k in ('createdAt', 'updatedAt'))
    require(start.tzinfo and end.tzinfo and start <= end, 'ENVELOPE_CLOCK')
    complete = e['status'] in ('COMPLETED', 'CLOSED')
    require((artifact_id(e['outputArtifactId']) if complete else e['outputArtifactId'] is None)
            and (not complete or e['checkpoint'] in ('READBACK_VERIFIED', 'CLOSED'))
            and bool(e['blockers']) == (e['status'] in ('BLOCKED', 'FAILED', *GATES))
            and (e['status'] not in GATES or e['checkpoint'] == e['status']), 'ENVELOPE_STATE')
    return e


def now():
    return datetime.now(timezone.utc).isoformat()


def check_body(body):
    require(isinstance(body, dict) and set(body) == {'reference', 'sha256'}
            and isinstance(body['reference'], str)
            and re.fullmatch(r'[A-Za-z0-9_./:-]{1,256}', body['reference'])
            and isinstance(body['sha256'], str) and re.fullmatch('[0-9a-f]{64}', body['sha256']),
            'INVALID_SKILL_REFERENCE')
    require(body['sha256'] != TCB and not body['reference'].endswith('vn30_score_worker.mjs'),
            'REPLAY_WORKER_NOT_HANDOFF')


def decode_request(text):
    """Use at the JSON boundary, before a parser can silently collapse repeated tickers."""
    def unique(pairs):
        require(len(pairs) == len(dict(pairs)), 'DUPLICATE_REQUEST_FIELD')
        return dict(pairs)
    return json.loads(text, object_pairs_hook=unique)


def peer_message(result, *, affected=(), reused=()):
    """Project references only. Rubric selection is supplied by the trusted research host."""
    message = {k: deepcopy(result[k]) for k in ('outputArtifactId', 'status', 'blockers', 'nextAction',
                                                'bodyHash', 'reusedArtifactIds', 'newlyCreatedArtifactIds')}
    require(message['status'] in STATUSES and token(message['nextAction'])
            and isinstance(message['blockers'], list) and all(map(blocker, message['blockers'])),
            'INVALID_PEER_STATUS')
    for field in ('reusedArtifactIds', 'newlyCreatedArtifactIds'):
        require(isinstance(message[field], list) and all(map(artifact_id, message[field])), 'INVALID_PEER_IDS')
    key, body_hash = message['outputArtifactId'], message['bodyHash']
    if message['status'] in ('COMPLETED', 'CLOSED'):
        require(artifact_id(key) and isinstance(body_hash, str) and re.fullmatch('[a-f0-9]{64}', body_hash)
                and key in message['reusedArtifactIds'] + message['newlyCreatedArtifactIds'], 'INVALID_PEER_OUTPUT')
    else:
        require(key is None and body_hash is None and not message['newlyCreatedArtifactIds'], 'INVALID_PEER_OUTPUT')
    if affected or reused:
        from tools.scoring.annual_reassessment import RUBRIC_DEPENDENCIES
        seen = set()
        for field, values in [('affectedRubricIds', affected), ('reusedRubricIds', reused)]:
            require(isinstance(values, (list, tuple)), 'RUBRIC_IDS')
            for value in values:
                require(isinstance(value, str) and value in RUBRIC_DEPENDENCIES and value not in seen, 'RUBRIC_IDS')
                seen.add(value)
            if values:
                message[field] = list(values)
    return message


class Handoff:
    def __init__(self, store, universe_version):
        self.queue = Rollout(store, Universe(universe_version))
        self.directory = self.queue.store / 'handoff-v1'

    def path(self, key):
        require(artifact_id(key), 'INVALID_ARTIFACT_ID')
        path = self.directory / (key + '.json')
        require(path.resolve() == path, 'ARTIFACT_PATH_ALIAS')
        return path

    def load(self, key, request):
        value = read(self.path(key))
        require(value.pop('artifactId') == key == 'art-' + digest(value)
                and value['bodyHash'] == digest(value['body']), 'ARTIFACT_INTEGRITY')
        check_body(value['body'])
        require(value['ticker'] == request['ticker'] and value['securityId'] == request['securityId']
                and value['universeVersion'] == request['universe']['version']
                and day(value['cutoff']) <= request['referenceDate'], 'ARTIFACT_SCOPE')
        return dict(value, artifactId=key)

    def input_record(self, key, request):
        # A valid digest alone cannot turn an orphan or an interrupted write into a prerequisite.
        record = self.load(key, request)
        eid = record['executionId']
        require(isinstance(eid, str) and re.fullmatch('exec-[a-f0-9]{24}', eid), 'INPUT_EXECUTION')
        home = self.queue.home(dict(request=request, executionId=eid))
        source = read(home / 'REQUEST.json')
        raw = {k: v for k, v in source['request'].items() if k not in ('securityId', 'universe')}
        require(source == prepare(raw, self.queue.universe) and source['executionId'] == eid
                and raw['ticker'] == request['ticker'] and raw.get('sector') == request.get('sector'),
                'INPUT_EXECUTION_SCOPE')
        state = self.queue.state(source)
        require(state['status'] == 'COMPLETED', 'INPUT_EXECUTION_INCOMPLETE')
        receipt = read(home / state['resultFile'])['evidence'][0]['envelope']
        require(receipt['outputArtifactId'] == key and receipt['status'] == 'COMPLETED',
                'INPUT_RECEIPT_MISMATCH')
        return record

    def run(self, function, symbol, cutoff, sector, inputs, adapter, *, parent=None, expected_id=None, source_hash=None):
        """A changed request starts a new operation. Supply expected_id on explicit resume."""
        rows = registry()
        function = ALIAS.get(function, function)
        require(function not in PLANNED, 'IMPLEMENTATION_PENDING')
        require(function in rows, 'UNREGISTERED_HANDOFF')
        row = rows[function]
        job = self._prepare(row, symbol, cutoff, sector, inputs, parent, source_hash)
        require(expected_id is None or expected_id == job['executionId'], 'IMMUTABLE_REQUEST_CHANGED')
        return self._execute(row, job, adapter)

    def _prepare(self, row, symbol, cutoff, sector, inputs, parent, source_hash):
        transport = operation_row(row)
        function = transport['function']
        require(source_hash != TCB, 'REPLAY_WORKER_NOT_HANDOFF')
        require(source_hash is None or (isinstance(source_hash, str) and
                re.fullmatch('[0-9a-f]{64}', source_hash)), 'SOURCE_HASH')
        require(isinstance(inputs, list) and all(map(artifact_id, inputs))
                and len(set(inputs)) == len(inputs) and (parent is None or artifact_id(parent)),
                'INPUT_ARTIFACT_IDS')
        # Manual skills have no native Worker token. Keep control.py hash-stable.
        # Their queue carrier is the isolated assessment guard, never a live assessment.
        carrier = row['skill'] if row['skill'] in SKILLS else 'equity-s1-s5-assessment'
        params = dict(contract='handoff-v1', sourceHash=source_hash, function=function, skill=row['skill'], registryHash=digest(transport),
                      skillHash=sha256_file(ROOT / 'skills' / row['skill'] / 'SKILL.md'),
                      inputArtifactIds=inputs.copy(), parentArtifactId=parent)
        raw = dict(ticker=symbol, referenceDate=cutoff, purpose='RETROSPECTIVE_RESEARCH',
                   sector=sector, skill=carrier, parameters=params)
        return prepare(raw, self.queue.universe)

    def _skill_job(self, skill, symbol, cutoff, sector, inputs, parent, source_hash):
        rows = registry()
        specs = {r['skill']: r for r in wrapper_specs([*STEPS[:4], *GATES, *STEPS[4:]])}
        require(isinstance(skill, str) and skill in specs, 'UNREGISTERED_SKILL')
        spec = specs[skill]
        route = spec['route']
        row = rows.get(route, dict(spec, function=route))
        require(isinstance(sector, str) and sector in self.queue.universe.sectors, 'APPROVED_SECTOR_REQUIRED')
        job = self._prepare(row, symbol, cutoff, sector, inputs, parent, source_hash)
        return spec, row, job

    def prepare_skill(self, skill, ticker, cutoff, sector, input_artifact_ids, *,
                      purpose='RETROSPECTIVE_RESEARCH', parent=None, source_hash=None, resume=None):
        """Offline request envelope. An optional resume step is a claim, never a state override."""
        spec, row, job = self._skill_job(skill, ticker, cutoff, sector, input_artifact_ids, parent, source_hash)
        require(purpose == spec['purpose'], 'HANDOFF_PURPOSE')
        require(resume is None or resume in spec['checkpoints'], 'INVALID_CHECKPOINT')
        return dict(executionId=job['executionId'], agent=row['agent'], skill=skill,
                    ticker=job['request']['ticker'], cutoff=cutoff, sector=sector, purpose=purpose,
                    universeVersion=self.queue.universe.pin['version'], inputArtifactIds=input_artifact_ids.copy(),
                    sourceHash=source_hash, parentArtifactId=parent, resumeCheckpoint=resume,
                    handoffType=spec['handoffType'])

    def wrap(self, envelope, adapter):
        """Validate the entire request before entering the existing sequential queue."""
        e = decode_request(envelope) if isinstance(envelope, str) else deepcopy(envelope)
        require(isinstance(e, dict), 'SKILL_REQUEST')
        fields = set('executionId agent skill ticker cutoff sector purpose universeVersion inputArtifactIds '
                     'sourceHash parentArtifactId resumeCheckpoint handoffType'.split())
        require(set(e) == fields, 'SKILL_REQUEST_FIELDS')
        spec, row, job = self._skill_job(e['skill'], e['ticker'], e['cutoff'], e['sector'],
                                         e['inputArtifactIds'], e['parentArtifactId'], e['sourceHash'])
        require(e['executionId'] == job['executionId'] and e['ticker'] == job['request']['ticker']
                and e['universeVersion'] == self.queue.universe.pin['version']
                and all(e[k] == spec[k] for k in ('purpose','agent','handoffType')), 'HANDOFF_SCOPE')
        require(e['resumeCheckpoint'] is None or e['resumeCheckpoint'] in spec['checkpoints'],
                'INVALID_CHECKPOINT')
        return self._execute(row, job, adapter, e)

    def _execute(self, row, job, adapter, request=None):
        eid, req = job['executionId'], job['request']
        cutoff, carrier = req['referenceDate'], req['skill']
        parent = req['parameters']['parentArtifactId']
        raw = {k: v for k, v in req.items() if k not in ('securityId', 'universe')}
        created_ids = []
        ids = req['parameters']['inputArtifactIds']
        identity = dict(ticker=req['ticker'], executionId=eid, cutoff=cutoff,
                        universeVersion=req['universe']['version'], inputArtifactIds=ids)
        scope = dict(identity, securityId=req['securityId'], kind=row['outputArtifact'], parentArtifactId=parent)
        records = [self.input_record(key, req) for key in ids]
        require(all(record['cutoff'] == cutoff for record in records), 'INPUT_CUTOFF_MISMATCH')
        if parent is not None:
            require(self.input_record(parent, req)['kind'] == scope['kind'], 'PARENT_KIND')
        kinds = [record['kind'] for record in records]
        require(len(set(kinds)) == len(kinds) and set(kinds) <= set(row['inputArtifacts']), 'INPUT_KIND')
        missing = ['MISSING_' + k for k in row['inputArtifacts'] if k not in kinds]
        queue_id = self.queue.plan([raw])
        home = self.queue.home(job)

        if request and request['resumeCheckpoint'] is not None:
            state = self.queue.state(job)
            require('checkpointFile' in state and read(home / state['checkpointFile'])['step']
                    == request['resumeCheckpoint'], 'RESUME_CHECKPOINT_MISMATCH')

        def envelope(status, step, blockers, action, output=None):
            created = datetime.fromtimestamp((home / 'REQUEST.json').stat().st_mtime, timezone.utc)
            return validate(dict(identity, agent=row['agent'], skill=row['skill'], retryPolicy=row['retryPolicy'],
                                 status=status, checkpoint=step, blockers=blockers, nextAction=action,
                                 outputArtifactId=output, createdAt=created.isoformat(), updatedAt=now()), row)

        def execute(context, checkpoint):
            previous = context['resume']
            step = previous['step'] if previous else None
            payload = previous['payload'] if previous else {}
            pending_gate = step if step in GATES else None
            if pending_gate:
                step = 'INPUTS_VALIDATED'
            require(step is None or step in STEPS, 'INVALID_CHECKPOINT')
            index = STEPS.index(step) if step else -1

            # Rollout starts each retry with a fresh state pointer. Carry the verified
            # checkpoint into this attempt before any fallible work.
            if previous:
                checkpoint(pending_gate or step, payload)

            def advance(name, data):
                nonlocal index
                if STEPS.index(name) > index:
                    checkpoint(name, data)
                    index = STEPS.index(name)

            def finish(e):
                return dict(ticker=req['ticker'], executionId=eid,
                            status='COMPLETED' if e['status'] == 'COMPLETED' else 'BLOCKED',
                            blockers=e['blockers'], evidence=[dict(subjectTicker=req['ticker'], envelope=e)])

            advance('REQUEST_VALIDATED', {})
            advance('IDENTITY_BOUND', {})
            if missing:
                return finish(envelope('BLOCKED', 'IDENTITY_BOUND', missing, 'SUPPLY_INPUTS'))
            advance('INPUTS_VALIDATED', {})
            if index < STEPS.index('ANALYSIS_COMPLETED'):
                # No conversation, credentials, grants or arbitrary commands cross this boundary.
                handoff = (envelope(pending_gate, pending_gate, payload['blockers'], payload['nextAction'])
                           if pending_gate else envelope('RUNNING', 'INPUTS_VALIDATED', [], 'PREPARE_HANDOFF'))
                if request:
                    # Local callback gets scope and IDs only. Source content stays in its owning store.
                    handoff = dict(handoff, purpose=req['purpose'], sector=req['sector'],
                                   handoffType=request['handoffType'], parentArtifactId=parent,
                                   sourceHash=request['sourceHash'])
                result = deepcopy(adapter(deepcopy(handoff)))
                require(isinstance(result, dict) and result.get('ticker') == req['ticker']
                        and result.get('executionId') == eid, 'CROSS_TICKER_RESULT')
                if 'blockers' in result:
                    require(set(result) == {'ticker','executionId','status','blockers','nextAction'}
                            and result['status'] in ('BLOCKED', *GATES), 'INVALID_BLOCKER')
                    gate = result['status']
                    blocked = envelope(gate, gate if gate in GATES else 'INPUTS_VALIDATED',
                                       result['blockers'], result['nextAction'])
                    if gate in GATES:
                        checkpoint(gate, {'blockers': blocked['blockers'], 'nextAction': blocked['nextAction']})
                    return finish(blocked)
                require(set(result) == {'ticker','executionId','body'}, 'UNEXPECTED_SKILL_OUTPUT')
                check_body(result['body'])
                payload = {'body': result['body']}
                advance('ANALYSIS_COMPLETED', payload)
            if index == STEPS.index('ANALYSIS_COMPLETED'):
                body = payload['body']
                check_body(body)
                record = dict(scope, body=body, bodyHash=digest(body))
                key = 'art-' + digest(record)
                path = self.path(key)
                existed = path.exists()
                atomic(path, dict(record, artifactId=key), immutable=True)
                if not existed:
                    created_ids.append(key)
                advance('ARTIFACT_PERSISTED', {'artifactId': key})
            else:
                key = payload['artifactId']
            self.verify_output(key, req, scope)
            advance('READBACK_VERIFIED', {'artifactId': key})
            advance('CLOSED', {'artifactId': key})
            return finish(envelope('COMPLETED', 'CLOSED', [], 'HANDOFF_ONLY', key))

        result = self.queue.run_next(queue_id, Worker(carrier, execute, 'IDEMPOTENT'), retry_ticker=req['ticker'])
        require(result is not None, 'QUEUE_INTEGRITY')
        if result['status'] == 'FAILED':
            state = self.queue.state(job)
            step = read(home / state['checkpointFile'])['step'] if 'checkpointFile' in state else 'REQUEST_VALIDATED'
            e = envelope('FAILED', step, result['blockers'], 'RETRY_SAME_REQUEST')
        else:
            e = validate(result['evidence'][0]['envelope'], row)
        require(all(e[k] == v for k, v in identity.items()), 'ENVELOPE_SCOPE')
        if e['outputArtifactId']:
            self.verify_output(e['outputArtifactId'], req, scope)
        if request is None:
            return e
        key = e['outputArtifactId']
        reused = ids.copy()
        if parent:
            reused.append(parent)
        if key and key not in created_ids:
            reused.append(key)
        return dict(e, handoffType=request['handoffType'],
                    bodyHash=self.load(key, req)['bodyHash'] if key else None,
                    reusedArtifactIds=reused, newlyCreatedArtifactIds=created_ids if key else [])

    def verify_output(self, key, req, scope):
        output = self.load(key, req)
        require(all(output[k] == v for k, v in scope.items()), 'OUTPUT_LINKAGE')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Validate the registry without running a worker.')
    parser.add_argument('--validate-registry', action='store_true', required=True)
    parser.parse_args()
    print('HANDOFF_ONLY', *registry())
    print('IMPLEMENTATION_PENDING', *PLANNED)
    print('SKILL_WRAPPERS', *(item['skill'] for item in read(REGISTRY)['skillWrappers']))
