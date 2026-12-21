"""Filesystem boundary for durable, isolated acceptance artifacts."""
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir
import re
import shutil
import subprocess
import sys

from tools.maintenance.common import atomic_json, canonical_json, digest_json, sha256_file


CAMPAIGNS = Path("outputs/vn30-rollout/acceptance")


def protected(root, path):
    base = Path(root).resolve() / CAMPAIGNS
    candidate = Path(path)
    return candidate.absolute().is_relative_to(base) or candidate.resolve().is_relative_to(base.resolve())


def durable_store(root, path):
    base = Path(root).resolve() / CAMPAIGNS
    candidate = Path(path).absolute()
    return (base.resolve() == base and candidate.resolve() == candidate
            and candidate.parent == base and candidate.is_dir())


def isolated_store(root, path):
    candidate = Path(path).resolve()
    scratch = Path(gettempdir()).resolve()
    return durable_store(root, path) or (
        candidate != scratch and candidate.is_relative_to(scratch)
        and not candidate.is_relative_to(Path(root).resolve())
    )


# Sequential offline handoff of a dedicated single-ticker research store.
# A package is transport only. The receiver reconstructs the existing Rollout layout.
def _check(ok, reason):
    if not ok:
        raise ValueError(reason)


def _host():
    return {'darwin': 'macOS', 'win32': 'Windows'}.get(sys.platform, 'unsupported')


def _revision(root):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root).decode().strip()
    # Include actual working bytes: equal HEADs alone do not prove equal executable code.
    names = git('ls-files', '--', 'tools', 'skills', 'config', 'src', 'package.json', 'pnpm-lock.yaml')
    return dict(commit=git('rev-parse', 'HEAD'),
                sourceHash=digest_json({name: sha256_file(root / name) for name in names.splitlines()}))


def _regular(root, relative):
    parts = relative.split('/')
    _check(all(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_. -]*', part)
               and not part.endswith(('.', ' ')) and
               not re.fullmatch(r'(?i)(con|nul|prn|aux|com[0-9]|lpt[0-9])(\..*)?', part)
               for part in parts), 'NONPORTABLE_TRANSFER_PATH')
    path = root / relative
    _check(not path.is_symlink() and path.resolve() == path and path.is_file() and path.stat().st_nlink == 1,
           'MISSING_OR_ALIASED_TRANSFER_FILE')
    return path


def _research_inventory(rollout, queue_id, evidence, destination, previous, evidence_root=None):
    from control import ROOT, prepare, read
    from handoff import Handoff, artifact_id, registry
    from agent_registry import ALIAS
    from incremental import CONTRACT

    jobs = rollout.jobs(queue_id)
    _check(len(jobs) == 1, 'SINGLE_JOB_TRANSFER_ONLY')
    job, store = jobs[0], rollout.store
    req = job['request']
    symbol = req['ticker']
    handoff = Handoff(store, rollout.universe.pin['version'])
    files, visited, sources, required = {}, set(), {}, set()
    embedded = set()
    forbidden = re.compile(r'(?i)(private.?key|password|credential|secret|access.?token|refresh.?token|'
                           r'authorization.?header|cookie|machine.?id|ownerUid|enrollment|operator.?store|api.?key|session.?token|'
                           r'personal.?owner|BEGIN [A-Z ]*PRIVATE KEY|Bearer\s+\S+)')

    def record(path, role, rel):
        _check(not forbidden.search(rel), 'RESTRICTED_TRANSFER_FILE')
        files[role + '/' + rel] = dict(bytes=path.stat().st_size, sha256=sha256_file(path))

    def evidence_file(rel, expected=None):
        _check(rel.startswith(('data/manual-download/', 'data/manual-extracted-pdf/',
                               'data/manual-extracted-api/', 'data/combine/', 'data/market-history/cafef/',
                               'outputs/vn30-rollout/acceptance/', 'docs/fundamental-data-engine/'))
               and Path(rel).suffix.lower() in ('.json', '.pdf', '.csv', '.txt')
               and not re.search(r'(?i)(operator|approval|delegation|revocation|authority|receipt|'
                                 r'\.tmp\.|\.lock|\.pem|\.sqlite|keychain|signed-review)', rel),
               'RESTRICTED_EVIDENCE_PATH')
        path = _regular(evidence_root or ROOT, rel)
        actual = sha256_file(path)
        _check(expected is None or actual == expected, 'EVIDENCE_DIGEST_MISMATCH')
        if 'evidence/' + rel in files:
            return
        sources[actual] = rel
        record(path, 'evidence', rel)
        if path.suffix.lower() == '.json':
            scan(read(path))
        elif path.suffix.lower() != '.pdf':
            _check(not forbidden.search(path.read_text(encoding='utf-8')), 'RESTRICTED_EVIDENCE_CONTENT')
        else:
            with path.open('rb') as handle:
                _check(handle.read(5) == b'%PDF-', 'INVALID_EVIDENCE_PDF')

    def scan(value):
        if isinstance(value, list):
            for part in value:
                scan(part)
        elif isinstance(value, dict):
            for name in value:
                _check(not forbidden.search(name) and name not in ('machine', 'destination', 'database'),
                       'HOST_BOUND_OR_SECRET_FIELD')
            if value == rollout.universe.pin['profile']:
                return  # Already resolved by Universe on both hosts, not a transfer payload.
            if 'sha256' in value and ('path' in value or 'reference' in value):
                evidence_file(value.get('path', value.get('reference')), value['sha256'])
            if value.get('sourceHash'):
                required.add(value['sourceHash'])
            inline = value.get('artifactId') if 'valueHash' in value and 'sourceHash' in value else None
            if inline:
                embedded.add(inline)
                _check(inline == 'art-' + digest_json({k: v for k, v in value.items()
                        if k not in ('calculatedAt', 'artifactId')}), 'INLINE_INPUT_IDENTITY')
            for name, part in value.items():
                if name != 'artifactId' or not inline:
                    scan(part)
        elif isinstance(value, str):
            _check(not forbidden.search(value) and not re.match(r'^(?:[A-Za-z]:[\\/]|/Users/|/private/|/home/|\\\\)', value),
                   'HOST_BOUND_OR_SECRET_VALUE')
            if artifact_id(value) and value not in embedded:
                artifact(value)

    def stored(rel):
        path = _regular(store, rel)
        obj = read(path)
        _check(path.read_bytes() == (canonical_json(obj) + '\n').encode(), 'NONCANONICAL_STORE_BYTES')
        record(path, 'store', rel)
        return obj

    def artifact(key):
        if key in visited:
            return
        visited.add(key)
        locations = [name for name in ('handoff-v1', CONTRACT) if (store / name / (key + '.json')).exists()]
        _check(len(locations) == 1, 'ARTIFACT_MISSING_OR_AMBIGUOUS')
        row = stored(locations[0] + '/' + key + '.json')
        if locations[0] == 'handoff-v1':
            if row['executionId'] == job['executionId'] and rollout.state(job)['status'] != 'COMPLETED':
                handoff.load(key, req)
            else:
                handoff.input_record(key, req)
        else:
            _check('art-' + digest_json(row) == key, 'ARTIFACT_INTEGRITY')
        if 'executionId' in row:
            execution(row['executionId'])
        scan(row)

    def execution(eid):
        _check(re.fullmatch(r'exec-[a-f0-9]{24}', eid), 'INVALID_TRANSFER_EXECUTION')
        if eid in visited:
            return
        visited.add(eid)
        prefix = 'executions/' + symbol + '/' + eid + '/'
        source = stored(prefix + 'REQUEST.json')
        raw = {k: v for k, v in source['request'].items() if k not in ('securityId', 'universe')}
        _check(prepare(raw, rollout.universe) == source and source['executionId'] == eid and
               raw['ticker'] == symbol and raw.get('sector') == req.get('sector') and
               raw['referenceDate'] <= req['referenceDate'] and raw['purpose'] == 'RETROSPECTIVE_RESEARCH',
               'TRANSFER_SUBJECT_MISMATCH')
        params = raw.get('parameters', {})
        _check(params.get('contract') in ('handoff-v1', CONTRACT) or 'financialIndexSha256' in params,
               'HOST_BOUND_STAGE_NOT_TRANSFERABLE')
        state = rollout.state(source)
        _check(state == stored(prefix + 'STATE.json'), 'STATE_CHANGED')
        _check(state['status'] == 'COMPLETED' or (eid == job['executionId'] and state.get('checkpointFile')),
               'UNVERIFIED_RESUME_POINT')
        if 'financialIndexSha256' in params and state['status'] != 'COMPLETED':
            cursor = read(store / prefix / state['checkpointFile'])
            _check(cursor['step'] in ('FR_ASSESSMENT', 'FR_CHECKPOINT') and
                   cursor['payload'].get('binding') and isinstance(cursor['payload'].get('assessments'), dict)
                   and (params.get('financialNativeBundle') or params.get('financialAdapterRevision')),
                   'FR_RESUME_BINDING_REQUIRED')
        scan(source)
        if params.get('contract') == 'handoff-v1':
            route = ALIAS.get(params.get('function'), params.get('function'))
            routes = registry()
            _check(route in routes and route != 'publication', 'RESTRICTED_HANDOFF_STAGE')
            _check(handoff._prepare(routes[route], symbol, raw['referenceDate'], raw['sector'],
                                    params['inputArtifactIds'], params['parentArtifactId'],
                                    params['sourceHash']) == source, 'CHANGED_HANDOFF_BINDING')
        elif params.get('contract') == CONTRACT:
            _check(params.get('function') == 'incremental_scoring', 'RESTRICTED_INCREMENTAL_STAGE')
        else:
            _check(raw['skill'] == 'equity-s1-s5-assessment' and 'financialNativeBundle' in params,
                   'NATIVE_FR_TRANSFER_ONLY')
        latest = None
        for path in sorted((store / prefix).iterdir()):
            if path.name in ('REQUEST.json', 'STATE.json') or path.name.startswith('.atomic-'):
                continue
            _check(re.fullmatch(r'attempt-\d{4,}', path.name) and path.is_dir() and path.resolve() == path
                   and int(path.name[8:]) <= state['attempt'], 'DIVERGENT_OR_RESTRICTED_EXECUTION')
            for entry in path.iterdir():
                if entry.name.startswith('.atomic-') and entry.name.endswith('.tmp'):
                    continue
                _check(re.fullmatch(r'(?:START|RESULT|checkpoint-\d{4,})\.json', entry.name),
                       'UNEXPECTED_ATTEMPT_FILE')
                obj = stored(prefix + path.name + '/' + entry.name)
                _check(obj['executionId'] == eid and obj['ticker'] == symbol, 'ATTEMPT_SCOPE')
                if entry.name.startswith('checkpoint-'):
                    seq = (int(path.name[8:]), int(entry.stem.split('-')[1]))
                    latest = max(latest or (0, 0), seq)
                if entry.name == 'START.json':
                    _check(obj['operationKey'] == source['operationKey'], 'START_OPERATION_MISMATCH')
                if entry.name == 'RESULT.json':
                    _check(int(path.name[8:]) < state['attempt'] or
                           state.get('resultFile') == path.name + '/RESULT.json', 'DIVERGENT_RESULT')
                    _check(obj['operationKey'] == source['operationKey'] and
                           (obj['status'] != 'COMPLETED' or state.get('resultFile') == path.name + '/RESULT.json'),
                           'DIVERGENT_COMPLETION')
                scan(obj)
        if latest:
            _check(state.get('checkpointFile') == 'attempt-%04d/checkpoint-%04d.json' % latest,
                   'DIVERGENT_CHECKPOINT')
        return state

    stored(queue_id + '/PLAN.json')
    state = execution(job['executionId'])
    pending = set(evidence)
    while pending:
        resolved = {rel for rel in pending if 'evidence/' + rel in files or
                    sha256_file(_regular(evidence_root or ROOT, rel)) in required}
        _check(resolved, 'UNREFERENCED_EVIDENCE')
        for rel in resolved:
            evidence_file(rel)
        pending -= resolved
    required -= {key[4:] for key in visited if artifact_id(key)}
    _check(required <= sources.keys(), 'UNRESOLVED_EVIDENCE_SOURCE_HASH')
    _check(state['attempt'] > 0 and (store / 'executions' / symbol / job['executionId'] /
           f"attempt-{state['attempt']:04d}" / 'START.json').is_file(), 'INCOMPLETE_ATTEMPT')
    _check(len(set(k.casefold() for k in files)) == len(files), 'TRANSFER_PATH_COLLISION')
    return dict(contract='vn30-research-transfer-v1', revision=_revision(ROOT), ticker=symbol,
                stage=req['parameters'].get('function', 'financial_reporting'),
                cutoff=req['referenceDate'], universe=rollout.universe.pin, queueId=queue_id,
                executionId=job['executionId'], operationKey=job['operationKey'], state=state,
                stateHash=digest_json(state), artifactIds=sorted(k for k in visited if artifact_id(k)), embeddedInputs=sorted(embedded),
                destinationHost=destination, previousManifest=previous,
                authority='ISOLATED_RESEARCH_ONLY_NO_GRANTS', database='NONE_MAC_ONLY_PRODUCTION',
                files=files)


def check_incoming(rollout, queue_id, owner):
    from control import ROOT
    _check(queue_id and owner['queueId'] == queue_id and owner['host'] == _host(),
           'TRANSFER_QUEUE_OR_HOST_MISMATCH')
    baseline = owner['baseline']
    _check(sha256((canonical_json(baseline) + '\n').encode()).hexdigest() == owner['manifest']
           and baseline['queueId'] == queue_id and baseline['destinationHost'] == _host()
           and baseline['revision'] == _revision(ROOT), 'INCOMING_IDENTITY_DRIFT')
    job, = rollout.jobs(queue_id)
    current = rollout.state(job)
    _check(current['attempt'] >= baseline['state']['attempt'], 'TRANSFER_STATE_ROLLBACK')
    mutable = 'store/executions/' + baseline['ticker'] + '/' + baseline['executionId'] + '/STATE.json'
    for name, info in baseline['files'].items():
        if name == mutable and current['attempt'] > baseline['state']['attempt']:
            continue
        role, rel = name.split('/', 1)
        path = _regular(ROOT if role == 'evidence' else rollout.store, rel)
        _check(sha256_file(path) == info['sha256'], 'INCOMING_FILE_DRIFT')


def prepare_transfer(rollout, queue_id, symbol, package, evidence=()):
    """Called only after explicit operator shutdown and child/effect reconciliation."""
    from control import read, ROOT
    store = rollout.store
    _check(_host() in ('Windows', 'macOS') and isolated_store(ROOT, store), 'RESEARCH_STORE_REQUIRED')
    destination = 'Windows' if _host() == 'macOS' else 'macOS'
    package = Path(package).absolute()
    _check(package.resolve() == package and not package.is_relative_to(store)
           and not package.is_relative_to(ROOT), 'EXTERNAL_PACKAGE_REQUIRED')
    with rollout.lock(queue_id):
        incoming = store / '.transfer-in.json'
        parent = read(incoming) if incoming.exists() else None
        if parent:
            _check(parent['queueId'] == queue_id and parent['host'] == _host(), 'TRANSFER_CHAIN_SCOPE')
            evidence = set(evidence) | set(parent['evidence'])
        _check(rollout.jobs(queue_id)[0]['request']['ticker'] == symbol, 'TRANSFER_TICKER')
        _check(all(p.name == symbol for p in (store / 'executions').iterdir()), 'DEDICATED_STORE_REQUIRED')
        manifest = _research_inventory(rollout, queue_id, evidence, destination,
                                       parent['manifest'] if parent else None)
        _check(manifest['ticker'] == symbol, 'TRANSFER_TICKER')
        package.mkdir(mode=0o700)
        for name, info in manifest['files'].items():
            role, rel = name.split('/', 1)
            target = package / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(_regular(store if role == 'store' else ROOT, rel), target)
            _check(sha256_file(target) == info['sha256'], 'SOURCE_CHANGED_DURING_TRANSFER')
        # A failed copy never releases a package. Park before emitting its manifest.
        _check(rollout.state(rollout.jobs(queue_id)[0]) == manifest['state'], 'STATE_CHANGED')
        atomic_json(store / '.transfer-out.json', manifest, immutable=True)
        atomic_json(package / 'MANIFEST.json', manifest, immutable=True)
        return dict(status='SOURCE_PARKED', manifestSha256=sha256_file(package / 'MANIFEST.json'),
                    executionId=manifest['executionId'], stateHash=manifest['stateHash'],
                    destinationHost=destination, files=len(manifest['files']))


def verify_transfer(package, expected, symbol, previous_store=None, destination=None, install_missing=False):
    """Verify an Owner-pinned package before optionally installing to a fresh store."""
    from control import ROOT, Universe, Rollout, read
    package = Path(package).absolute()
    _check(package.resolve() == package, 'TRANSFER_ALIAS')
    path = _regular(package, 'MANIFEST.json')
    _check(sha256_file(path) == expected, 'MANIFEST_DIGEST')
    manifest = read(path)
    _check(_host() in ('macOS', 'Windows') and manifest['contract'] == 'vn30-research-transfer-v1' and manifest['ticker'] == symbol
           and manifest['destinationHost'] == _host(), 'WRONG_DESTINATION_OR_SUBJECT')
    files = manifest['files']
    _check(all(not p.is_symlink() and p.resolve() == p for p in package.rglob('*')), 'PACKAGE_ALIAS')
    _check({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
           == set(files) | {'MANIFEST.json'}, 'UNEXPECTED_OR_MISSING_FILES')
    for name, info in files.items():
        item = _regular(package, name)
        _check(item.stat().st_size == info['bytes'] and sha256_file(item) == info['sha256'],
               'TRANSFER_FILE_INTEGRITY')
    evidence = [k[9:] for k in files if k.startswith('evidence/')]
    rollout = Rollout(package / 'store', Universe(manifest['universe']['version']))
    actual = _research_inventory(rollout, manifest['queueId'], evidence, _host(),
                                 manifest['previousManifest'], package / 'evidence')
    _check(actual == manifest, 'TRANSFER_DEPENDENCY_OR_REVISION_DRIFT')
    if previous_store or manifest['previousManifest']:
        _check(previous_store is not None, 'PREVIOUS_PARKED_STORE_REQUIRED')
        parked = Path(previous_store).resolve() / '.transfer-out.json'
        _check(sha256_file(parked) == manifest['previousManifest'], 'DIVERGENT_HANDOFF_CHAIN')
        old = read(parked)
        _check(old['operationKey'] == manifest['operationKey'] and old['revision'] == manifest['revision']
               and old['state']['attempt'] <= manifest['state']['attempt'], 'DIVERGENT_EXECUTION')
        for name, info in old['files'].items():
            if name.startswith('store/'):
                local = _regular(parked.parent, name[6:])
                _check(sha256_file(local) == info['sha256'], 'PARKED_STORE_DIVERGED')
            if (name == 'store/executions/' + symbol + '/' + old['executionId'] + '/STATE.json'
                    and old['state']['attempt'] < manifest['state']['attempt']):
                continue
            _check(files.get(name) == info, 'HISTORICAL_TRANSFER_DRIFT')
    missing = []
    for rel in evidence:
        location = ROOT / rel
        _check(location.resolve() == location, 'LOCAL_EVIDENCE_ALIAS')
        if not location.exists():
            missing.append(rel)
        else:
            _check(sha256_file(_regular(ROOT, rel)) == files['evidence/' + rel]['sha256'],
                   'LOCAL_EVIDENCE_CONFLICT')
    report = dict(status='TRANSFER_VERIFIED', executionId=manifest['executionId'], missingEvidence=missing,
                  queueId=manifest['queueId'], stateHash=manifest['stateHash'],
                  workersInvoked=0, authority=manifest['authority'])
    if destination is None:
        return report
    target = Path(destination).absolute()
    _check(target.resolve() == target and not target.exists() and not target.is_relative_to(package),
           'FRESH_DESTINATION_REQUIRED')
    _check((target.parent == ROOT / CAMPAIGNS or isolated_store(ROOT, target)), 'RESEARCH_STORE_REQUIRED')
    # Explicit, missing-only installation. Never replace local files or install into docs.
    _check(not missing or (install_missing and all(rel.startswith(('data/', 'outputs/')) for rel in missing)),
           'INSTALL_EXACT_RESEARCH_EVIDENCE_FIRST')
    for rel in missing:
        location = ROOT / rel
        location.parent.mkdir(parents=True, exist_ok=True)
        _check(location.resolve() == location and not location.is_relative_to(target), 'LOCAL_EVIDENCE_ALIAS')
        with _regular(package, 'evidence/' + rel).open('rb') as src, location.open('xb') as dst:
            shutil.copyfileobj(src, dst)
        _check(sha256_file(location) == files['evidence/' + rel]['sha256'], 'EVIDENCE_COPY_FAILED')
    report['installedEvidence'] = missing
    report['missingEvidence'] = []
    target.mkdir(mode=0o700)
    pending = target / '.transfer-pending'
    pending.touch(exist_ok=False)
    for name, info in files.items():
        if name.startswith('store/'):
            out = target / name[6:]
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(_regular(package, name), out)
            _check(sha256_file(out) == info['sha256'], 'DESTINATION_COPY_FAILED')
    atomic_json(target / '.transfer-in.json', dict(manifest=expected, queueId=manifest['queueId'],
                host=_host(), evidence=evidence, operationKey=manifest['operationKey'],
                stateHash=manifest['stateHash'], baseline=manifest), immutable=True)
    pending.unlink()
    return dict(report, status='ACCEPTED_ISOLATED_RESEARCH_ONLY')
