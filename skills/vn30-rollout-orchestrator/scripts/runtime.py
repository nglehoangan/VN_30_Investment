#!/usr/bin/env python3
"""Offline planning, transfer and isolated research. No formal scoring or publication."""
import argparse
import hashlib
import json
import sys
import subprocess
from pathlib import Path
from tempfile import gettempdir
from control import ROOT, SKILLS, PURPOSES, Universe, Rollout, Worker, prepare, read, digest, pinned, ticker
from membership_lifecycle import resolve_universe
from tools.scoring.annual_reassessment import (
    FINANCIAL_REPORTING_POLICY, execute_financial_reporting, financial_reporting_plan, financial_blockers,
    replay_financial_decisions,
)


SG01_CONTRACT = {'path': 'docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_SG01_CONTRACT.json',
                 'sha256': '8c89fe18543f0372e270aa579936c2b231a4f13d29f13ee49c7391bb483afb50'}


# One archived implementation identity used by immutable SG-01 and MBB receipts.
_WR01_V1_PATH = "tools/scoring/vn30_research_worker.py"
_WR01_V1_HASH = "1007925104567a599e0ff1452c6d00317399d3141e1f6cd355d6e7ffe8857dff"
_WR01_V1_ARCHIVE = ("docs/fundamental-data-engine/vn30-research-consolidation/wr01-v1.0/"
                   "VN30_RESEARCH_WORKER_1_0.py.txt")


def historical_wr01_source(root, pin):
    """Resolve the exact old worker for receipt verification, never for dispatch."""
    if (pin["path"], pin["sha256"]) == (_WR01_V1_PATH, _WR01_V1_HASH):
        pin = {**pin, "path": _WR01_V1_ARCHIVE}
    return pinned(root, pin)


def prepare_sg01(raw, output):
    plan = json.loads(pinned(ROOT, SG01_CONTRACT))
    assessment = plan['proposedAssessment']
    request = output['request']
    identity = {'ticker': request['ticker'], 'securityId': request['securityId'], 'exchange': request['exchange'],
                'cutoff': request['referenceDate'], 'sector': request.get('sector'), 'purpose': request['purpose']}
    if (raw['skill'] != 'equity-s1-s5-assessment' or
            request['parameters'] != {'validationMode': 'SG01_SCOPE_PLAN'} or request['bindings'] or
            request['universe']['version'] != assessment['universeVersion'] or
            any(assessment[key] != value for key, value in identity.items())):
        raise ValueError('SG01_EXACT_PLANNING_SCOPE_REQUIRED')
    for key in ('predecessorPolicy', 'existingLifecycle'):
        pinned(ROOT, plan['personalMac'][key])
    historical_wr01_source(ROOT, plan['wr01']['worker'])
    for key in ('registry', 'researchCatalog', 'rubricMatrix'):
        pinned(ROOT, plan['wr01'][key])
    for key in ('releaseContract', 'partialContract'):
        pinned(ROOT, plan['companyAssessment'][key])
    for key in ('standingPilotArchive', 'approvedDesign'):
        pinned(ROOT, plan[key])
    pinned(ROOT, assessment['deferral'])
    request['sg01ScopePlan'] = {'contract': SG01_CONTRACT, 'rubrics': plan['wr01']['rubrics'],
                                'status': assessment['eligibility'], 'blockers': assessment['blockers'],
                                'approvalSubject': None, 'authorityGranted': False}
    key = digest(request)
    output.update(operationKey=key, executionId='exec-' + key[:24])
    return output


def prepare_research(raw, universe, financial_index=None):
    output = prepare(raw, universe)
    params = raw.get('parameters', {})
    sector = raw.get('sector')
    if raw['skill'] == 'equity-s1-s5-assessment' and not params.get('validationMode') and not params.get('rubric'):
        output['financialReporting'] = {
            'operatingModel': 'ANNUAL_BASELINE_FIRST',
            'annualBaselineFirst': True,
            'policy': FINANCIAL_REPORTING_POLICY, 'required': True,
            'plan': financial_reporting_plan(output['request'], financial_index) if financial_index is not None else None,
            'blocker': 'FR_DISCLOSURE_INDEX_REQUIRED' if financial_index is None else None,
        }
    if params.get('validationMode') == 'SG01_SCOPE_PLAN':
        return prepare_sg01(raw, output)
    if params.get('validationMode') == 'UNIFIED_RESOLUTION_PLAN':
        if raw['skill'] != 'equity-s1-s5-assessment' or raw['purpose'] not in ('RETROSPECTIVE_RESEARCH', 'HISTORICAL_PIT'):
            raise ValueError('UNIFIED_RESOLUTION_RESEARCH_PURPOSE_REQUIRED')
        path = 'docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_UNIFIED_RESOLUTION_PLAN_CATALOG.json'
        content = (ROOT / path).read_bytes()
        entry = json.loads(content)['rubrics'].get(params.get('rubric'))
        if not entry or 'methodology' in params:
            raise ValueError('UNIFIED_RESOLUTION_CANONICAL_RUBRIC_REQUIRED')
        standing_path = 'docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_STANDING_EXECUTABLE_READINESS_MANIFEST.json'
        standing_content = (ROOT / standing_path).read_bytes()
        standing = json.loads(standing_content)
        if standing['approvedContexts'] or standing['enabledExternalEdges']:
            raise ValueError('UNIFIED_STANDING_SELECTION_NOT_ACTIVATED')
        output['request']['rubricResolutionPlan'] = {
            'catalog': path, 'sha256': hashlib.sha256(content).hexdigest(),
            'rubric': params['rubric'], 'bindingStatus': entry['bindingStatus'],
            'executableAuthorityGranted': False,
            'standingReadinessManifest': standing_path,
            'standingReadinessSha256': hashlib.sha256(standing_content).hexdigest(),
            'standingPilotStatus': 'CLOSED_AUDIT_ONLY',
        }
        key = digest(output['request'])
        output.update(operationKey=key, executionId='exec-' + key[:24])
        return output
    if params.get('rubric') != 'RG-RISK':
        return output
    if raw['skill'] != 'equity-s1-s5-assessment' or raw['purpose'] not in ('RETROSPECTIVE_RESEARCH', 'HISTORICAL_PIT'):
        raise ValueError('RG_RISK_RESEARCH_PURPOSE_REQUIRED')
    registry_path = 'docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/VN30_RESEARCH_METHODOLOGY_REGISTRY_v1.4.json'
    registry_bytes = (ROOT / registry_path).read_bytes()
    policy = json.loads(registry_bytes)['rgRiskSelection']
    isolated = params.get('validationMode') == 'ISOLATED_CANDIDATE'
    selected = policy['candidate' if isolated else 'active']
    if not selected or selected['status'] != ('ISOLATED_CANDIDATE' if isolated else 'APPROVED_ACTIVE'):
        raise ValueError('RG_RISK_METHODOLOGY_UNAVAILABLE')
    mapping = selected['sectors'].get(sector)
    if mapping is None or params.get('methodology', selected['version']) != selected['version']:
        raise ValueError('RG_RISK_VERSION_OR_SECTOR_UNAVAILABLE')
    output['request']['researchMethodology'] = {
        'id': selected['version'], 'sector': mapping, 'status': selected['status'],
        'registry': registry_path, 'registrySha256': hashlib.sha256(registry_bytes).hexdigest(),
    }
    key = digest(output['request'])
    output.update(operationKey=key, executionId='exec-' + key[:24])
    return output



def run_financial_research(raw, universe, store, index=None, *, prior=None, assess=None, verified=None, applicable=None,
                           native_bundle=None, reconciled_state=None, adapter_revision=None, recheck=None):
    """Run FR checkpoints through the sequential queue and existing trusted adapters.

    The host authenticates every adapter and the indexed evidence before invoking
    this function. Queue results confer no assessment or publication authority.
    """
    if raw.get('skill') != 'equity-s1-s5-assessment' or raw.get('purpose') != 'RETROSPECTIVE_RESEARCH':
        raise ValueError('FR_ISOLATED_RESEARCH_SCOPE_REQUIRED')
    if raw.get('parameters', {}).get('validationMode') or raw.get('parameters', {}).get('rubric'):
        raise ValueError('FR_FULL_RESEARCH_CONTEXT_REQUIRED')
    if index is None:
        if native_bundle is None:
            raise ValueError('FR_DISCLOSURE_INDEX_REQUIRED')
        registration = json.loads(pinned(ROOT, native_bundle))
        source = registration.get('disclosureIndex')
        if source is None:
            raise ValueError('FR_DISCLOSURE_INDEX_REQUIRED')
        index = json.loads(pinned(ROOT, source))
    planned = prepare_research(raw, universe, index)
    if adapter_revision is not None and (native_bundle or not isinstance(adapter_revision, str) or not adapter_revision):
        raise ValueError('FR_ADAPTER_REVISION_REQUIRED')
    bound = {**raw, 'parameters': {**raw.get('parameters', {}), 'financialIndexSha256': digest(index)}}
    plan = planned['financialReporting']['plan']
    adapter = None
    if native_bundle is not None:
        from tools.scoring.vn30_wr01_native import FinancialNativeAdapter

        adapter = FinancialNativeAdapter(planned, native_bundle)
        if adapter.bundle['indexHash'] != digest(index):
            raise ValueError('FR_NATIVE_DISCLOSURE_INDEX_BINDING')
        prior, assess, verified, applicable = adapter.prior, adapter.assess, adapter.verified, adapter.applicable
        bound['parameters']['financialNativeBundle'] = native_bundle
    if not all(callable(service) for service in (prior, assess, verified, applicable)):
        raise ValueError('FR_TRUSTED_NATIVE_ADAPTER_REQUIRED')
    rollout = Rollout(store, universe)
    if adapter_revision is not None:
        bound['parameters']['financialAdapterRevision'] = adapter_revision
    # Completed queue results are cached before the worker runs. Bind the FR
    # implementation and predecessor registry here as well as on interruption.
    from tools.maintenance.common import sha256_file
    inputs = [ROOT / 'tools/scoring/annual_reassessment.py']
    if native_bundle:
        from tools.scoring.vn30_research_worker import WR01
        inputs.extend([WR01 / 'RESEARCH_EXECUTION_AUTHORIZATIONS.json',
                       ROOT / 'tools/scoring/vn30_wr01_native.py', ROOT / 'tools/scoring/vn30_wr01_native.mjs'])
    revision = digest([sha256_file(path) for path in inputs])
    if bound['parameters'].get('financialExecutionRevision', revision) != revision:
        raise ValueError('FR_RESUME_EXECUTION_REVISION_CHANGED')
    bound['parameters']['financialExecutionRevision'] = revision
    queue = rollout.plan([bound])
    executed = False

    def execute(context, checkpoint):
        nonlocal executed
        executed = True
        if adapter is not None:
            adapter.lease = rollout.lock_fd
        # Replay policy decisions against current reviews. Only the expensive assessment
        # callback is memoized, never applicability, acceptance or external effects.
        saved = {}
        cursor = context['resume']
        from tools.maintenance.common import sha256_file
        implementations = ['annual_reassessment.py']
        if adapter:
            implementations.extend(['vn30_wr01_native.py', 'vn30_wr01_native.mjs', 'vn30_research_worker.py'])
        binding = digest([context['operationKey'], plan, FINANCIAL_REPORTING_POLICY,
                          [sha256_file(ROOT / 'tools/scoring' / name) for name in implementations]])
        if cursor:
            payload = cursor['payload']
            if (cursor['step'] not in ('FR_CHECKPOINT', 'FR_ASSESSMENT') or
                    payload.get('binding') != binding or not (adapter or adapter_revision)):
                raise ValueError('FR_RESUME_BINDING_REQUIRED')
            saved = payload['assessments']
            if not isinstance(saved, dict):
                raise ValueError('FR_RESUME_SCHEMA')
        completed = dict(saved)
        replaying = set(saved)

        def save(step, data):
            # Re-validating an earlier event must never rewind the durable cursor.
            if not replaying:
                checkpoint(step, dict(binding=binding, assessments=completed, event=data))

        def assess_once(rubric, entry, assessment_id, previous, history):
            if recheck:
                recheck()
            key = digest([assessment_id, rubric])
            packet = digest([binding, rubric, entry, previous, history])
            if key in saved:
                record = saved[key]
                if record['packet'] != packet or digest(record['result']) != record['hash']:
                    raise ValueError('FR_RESUME_DEPENDENCY_CHANGED')
                result = record['result']
                if adapter:
                    adapter.validate_resume(rubric, entry, result)
                    adapter.history_errors.extend(record['errors'])
                replaying.remove(key)
                return result
            if replaying:
                raise ValueError('FR_RESUME_RECONCILE_CHANGED_HISTORY')
            start = len(adapter.history_errors) if adapter else 0
            result = assess(rubric, entry, assessment_id, previous, history)
            completed[key] = dict(packet=packet, result=result, hash=digest(result),
                                  errors=adapter.history_errors[start:] if adapter else [])
            save('FR_ASSESSMENT', dict(assessmentId=assessment_id, rubric=rubric))
            return result

        report = execute_financial_reporting(context['request'], plan, prior=prior, assess=assess_once,
                                            verified=verified, applicable=applicable, checkpoint=save)
        if replaying:
            raise ValueError('FR_RESUME_RECONCILE_CHANGED_HISTORY')
        response = {'ticker': raw['ticker'], 'executionId': context['executionId']}
        if report['status'] == 'BLOCKED':
            return {**response, 'status': 'BLOCKED', 'blockers': [report['reason']]}
        if adapter is not None:
            report['nativeBundle'] = native_bundle
            report['historicalReviewBlockers'] = adapter.history_errors
        # COMPLETED refers to the queue operation only. The admission gate
        # independently verifies the pinned trace, never this summary.
        report['executionBlockers'] = financial_blockers(report)
        report['researchClosureAuthorized'] = False
        return {**response, 'status': 'COMPLETED',
                'evidence': [{'subjectTicker': raw['ticker'], 'kind': 'FR_RESEARCH_TRACE', 'report': report}]}

    # Assessments are artifacts supplied by the host. The queue preserves
    # completed requests by operation key. Interrupted external effects must
    # be reconciled by the host before a retry.
    result = rollout.run_next(queue, Worker(raw['skill'], execute, reconciled_state=reconciled_state),
                              retry_ticker=raw['ticker'])
    if result and result['status'] == 'COMPLETED' and not executed:
        if recheck:
            recheck()
        report = result['evidence'][0]['report']
        with rollout.lock(queue):
            replay_financial_decisions(prepare(bound, universe)['request'], plan, report,
                                       prior=prior, verified=verified, applicable=applicable, adapter=adapter)
    return result


RETAINED_BINDINGS = 'docs/fundamental-data-engine/vn30-research-consolidation/system-consolidation-v1.0/VN30_UNIFIED_RETAINED_EXECUTION_BINDINGS.json'

RETAINED_BINDINGS_SHA256 = 'e8e22cd90ceaafbab363c7b507e4f52f9cbdbae088a0c4f64260597bb91404b3'


def validate_retained_resolution(symbol, cutoff, version, store):
    """Run an exact retained native compound under the existing single-ticker queue."""
    root = Path(store).resolve()
    scratch = Path(gettempdir()).resolve()
    if root == scratch or not root.is_relative_to(scratch) or root.is_relative_to(ROOT):
        raise ValueError('ISOLATED_TEMP_STORE_REQUIRED')
    symbol = ticker(symbol)
    manifest_bytes = (ROOT / RETAINED_BINDINGS).read_bytes()
    if hashlib.sha256(manifest_bytes).hexdigest() != RETAINED_BINDINGS_SHA256:
        raise ValueError('UNIFIED_RETAINED_BINDINGS_HASH_MISMATCH')
    manifest = json.loads(manifest_bytes)
    entry = manifest['contexts'].get(symbol)
    if (manifest['status'] != 'EXACT_RETAINED_VALIDATION_ONLY' or manifest['prospectiveExecutionEnabled'] is not False
            or not entry or entry['purpose'] != 'EXACT_REPLAY' or entry['cutoff'] != cutoff
            or entry['externalTransitions']):
        raise ValueError('EXACT_RETAINED_VALIDATION_SCOPE_REQUIRED')
    universe = resolve_universe(version, cutoff, ROOT)
    request = {'ticker': symbol, 'referenceDate': cutoff, 'sector': entry['sector'],
               'skill': 'equity-s1-s5-assessment', 'purpose': 'RETROSPECTIVE_RESEARCH',
               'parameters': {'validationMode': 'EXACT_UNIFIED_REPLAY', 'bindingHash': digest(entry),
                              'manifestSha256': hashlib.sha256(manifest_bytes).hexdigest()}}
    prepared = prepare(request, universe)
    if prepared['request']['securityId'] != entry['securityId']:
        raise ValueError('EXACT_RETAINED_SECURITY_BINDING_REQUIRED')
    rollout = Rollout(root, universe)
    pins = [manifest[k] for k in ('catalog', 'worker', 'resolver')]
    pins += [entry[k] for k in ('executable', 'retainedAuthority', 'retainedComparison')]
    # Recheck even when serial retry returns the cached result.
    for pin in pins:
        pinned(ROOT, pin)
    queue = rollout.plan([request])

    def invoke(context, checkpoint):
        resume = context['resume']
        if resume is None:
            result = subprocess.run(['node', str(ROOT / manifest['worker']['path']), '--ticker', symbol],
                                    cwd=ROOT, capture_output=True, text=True, timeout=120, check=True)
            report = json.loads(result.stdout)
        else:
            if resume['step'] != 'UNIFIED_RETAINED_NATIVE_VALIDATED' or resume['payload']['bindingHash'] != digest(entry):
                raise ValueError('EXACT_UNIFIED_CHECKPOINT_BINDING_REQUIRED')
            report = resume['payload']['report']
        if report['ticker'] != symbol or report['cutoff'] != cutoff or report['invocations'] != 1 or report['rows'] != 23:
            raise ValueError('EXACT_UNIFIED_NATIVE_RESULT_REQUIRED')
        if resume is None:
            checkpoint('UNIFIED_RETAINED_NATIVE_VALIDATED', {'bindingHash': digest(entry), 'report': report})
        return {'ticker': symbol, 'executionId': context['executionId'], 'status': 'COMPLETED',
                'evidence': [{'subjectTicker': symbol, 'kind': 'EXACT_RETAINED_REPLAY_ONLY', 'report': report}]}

    result = rollout.run_next(queue, Worker(request['skill'], invoke, 'IDEMPOTENT'), retry_ticker=symbol)
    if result is None:
        raise ValueError('UNIFIED_QUEUE_INTEGRITY_OR_RESULT_UNAVAILABLE')
    return result


def runtime_preflight(function, symbol, cutoff):
    """Report the registered gate without constructing a worker or granting authority."""
    from agent_registry import validate_phase_f
    from approved_snapshot_adapter import ApprovedSnapshotAdapter
    from datetime import date

    result = dict(function=function, workersInvoked=0, runtimeDispatchEnabled=False,
                  status='BLOCKED_BY_DATA', reason='PRODUCTION_RUNTIME_REQUIRES_APPROVED_SNAPSHOT')
    try:
        symbol = ticker(symbol)
        if date.fromisoformat(cutoff).isoformat() != cutoff:
            raise ValueError('INVALID_CUTOFF')
        config = read(ROOT / 'config/vn30-agent-registry.json')
        validate_phase_f(config)
        phase = config['phaseF']
        row = next(item for item in phase['functions'] if item['function'] == function)
        result.update(ticker=symbol, cutoff=cutoff, requiredArtifacts=row['inputArtifacts'],
                      nextAction=row['exactDependency'], registryGate=row['runtimeAuthorizationStatus'])
        pilot = phase['approvedSnapshotAdapter']['retainedPilot']
        if (symbol, cutoff) != (pilot['ticker'], pilot['cutoff']):
            return result
        binding = ApprovedSnapshotAdapter(ROOT).read_retained_acb_bundle()
        if (binding['scope']['ticker'], binding['scope']['cutoff']) != (symbol, cutoff):
            raise ValueError('SNAPSHOT_SCOPE_MISMATCH')
        result.update(status=row['runtimeAuthorizationStatus'], reason='READ_ONLY_SNAPSHOT_NO_DISPATCH',
                      closureSha256=binding['closureSha256'], purpose=binding['purpose'],
                      formalScoringAuthorized=binding['formalScoringAuthorized'],
                      rankingEligibility=binding['rankingEligibility'],
                      investmentActionability=binding['investmentActionability'])
    except (ValueError, KeyError, TypeError, OSError, AttributeError, StopIteration) as error:
        result['reason'] = str(error) if isinstance(error, ValueError) and str(error).isidentifier() else 'INVALID_RUNTIME_BINDING'
    return result


def resume_transferred_financial(args, symbol):
    """Only a previously admitted isolated FR request, never a production service."""
    from tools.maintenance.campaign_retention import isolated_store
    if not isolated_store(ROOT, args.store):
        raise ValueError('RESEARCH_STORE_REQUIRED')
    universe = Universe(args.universe_version)
    rollout = Rollout(args.store, universe)
    receipt = read(rollout.store / '.transfer-in.json')
    if args.manifest_sha256 != receipt['manifest']:
        raise ValueError('TRANSFER_RECEIPT_MISMATCH')
    queue_id = receipt['queueId']
    rollout.check_transfer_scope(queue_id)
    job, = rollout.jobs(queue_id)
    state = rollout.state(job)
    if (digest(state) != args.reconciled_state or receipt['operationKey'] != job['operationKey']
            or job['request']['ticker'] != symbol):
        raise ValueError('EXACT_RECONCILED_STATE_REQUIRED')
    raw = {k: v for k, v in job['request'].items() if k not in ('securityId', 'universe')}
    params = raw['parameters']
    bundle = params.get('financialNativeBundle')
    if not bundle or not params.get('financialIndexSha256') or params.get('contract'):
        raise ValueError('TRANSFERRED_NATIVE_FR_ONLY')
    index = json.loads(pinned(ROOT, json.loads(pinned(ROOT, bundle))['disclosureIndex']))
    if digest(index) != params['financialIndexSha256']:
        raise ValueError('FR_INDEX_DRIFT')
    result = run_financial_research(raw, universe, args.store, index, native_bundle=bundle,
                                    reconciled_state=args.reconciled_state)
    return {k: v for k, v in result.items() if k != 'evidence'}


def main(argv=None):
    # Read-only agent presentation. Never alter the native worker's payload or exit code.
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments[:1] == ['context']:
        from tools.maintenance import retained_context
        try:
            retained_context.main(arguments[1:])
        except (ValueError, KeyError, OSError, TypeError, AttributeError, IndexError, RecursionError) as error:
            print(json.dumps(dict(status='CONTEXT_UNAVAILABLE', kind=type(error).__name__,
                                  authorityReused=False, continueNativeChecks=True)))
            return 1
        return 0
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest='operation', required=True)
    for name in ('prepare', 'inventory', 'plan', 'status'):
        command = sub.add_parser(name, allow_abbrev=False)
        command.add_argument('--universe-version', required=True)
        if name in ('prepare', 'inventory'):
            command.add_argument('--reference-date', required=True)
        if name == 'prepare':
            command.add_argument('--ticker', action='append', required=True)
            command.add_argument('--skill', choices=SKILLS, required=True)
            command.add_argument('--purpose', choices=PURPOSES, required=True)
            command.add_argument('--exchange')
            command.add_argument('--sector')
            command.add_argument('--parameters-json')
            command.add_argument('--financial-index')
        if name in ('plan', 'status'):
            command.add_argument('--store', required=True)
        if name == 'plan': command.add_argument('--requests-json', required=True)
        if name == 'status': command.add_argument('--queue-id', required=True)
    bank = sub.add_parser('prepare-bank-readiness', allow_abbrev=False)
    bank.add_argument('--ticker', action='append', required=True)
    bank.add_argument('--reference-date', required=True)
    bank.add_argument('--universe-version', required=True)
    bank.add_argument('--store', required=True)
    bank.add_argument('--read-only', action='store_true')
    bank.add_argument('--retained-mapping', help='Resume an existing BANK preparation from its pinned mapping candidate')
    validation = sub.add_parser('validate-retained-resolution', allow_abbrev=False)
    validation.add_argument('--ticker', action='append', required=True)
    validation.add_argument('--reference-date', required=True)
    validation.add_argument('--universe-version', required=True)
    validation.add_argument('--store', required=True)
    execute = sub.add_parser('execute-runtime', allow_abbrev=False)
    execute.add_argument('--function', choices=('formal_scoring','ranking','decision','portfolio_review','dca_review','post_trade_reconciliation'), required=True)
    execute.add_argument('--scenario', choices=('initial','unchanged','price','financial','methodology','evidence_expiry','resume','retry'), default='initial')
    execute.add_argument('--fixture', action='store_true')
    execute.add_argument('--ticker', action='append')
    execute.add_argument('--cutoff', action='append')
    execute.add_argument('--timeout', type=int, default=120)
    for name in ('transfer-prepare', 'transfer-verify', 'transfer-accept', 'resume-financial'):
        cmd = sub.add_parser(name, allow_abbrev=False)
        cmd.add_argument('--ticker', required=True, action='append')
        if name != 'transfer-verify':
            cmd.add_argument('--store', required=True, type=Path)
        if name != 'resume-financial':
            cmd.add_argument('--package', required=True, type=Path)
        if name == 'transfer-prepare':
            cmd.add_argument('--universe-version', required=True)
            cmd.add_argument('--queue-id', required=True)
            cmd.add_argument('--evidence', action='append', default=[])
            cmd.add_argument('--owner-stopped-and-reconciled', action='store_true', required=True)
        else:
            cmd.add_argument('--manifest-sha256', required=True)
            if name != 'resume-financial':
                cmd.add_argument('--previous-store', type=Path)
        if name == 'transfer-accept':
            cmd.add_argument('--install-missing-evidence', action='store_true')
            cmd.add_argument('--owner-accepts-sole-execution', action='store_true', required=True)
        if name == 'resume-financial':
            cmd.add_argument('--universe-version', required=True)
            cmd.add_argument('--reconciled-state', required=True)
    args = parser.parse_args(arguments)
    if args.operation.startswith('transfer-') or args.operation == 'resume-financial':
        from tools.maintenance.campaign_retention import prepare_transfer, verify_transfer
        if len(args.ticker) != 1:
            parser.error('EXACTLY_ONE_TICKER_REQUIRED')
        symbol = ticker(args.ticker[0])
        if args.operation == 'transfer-prepare':
            result = prepare_transfer(Rollout(args.store, Universe(args.universe_version)), args.queue_id,
                                      symbol, args.package, args.evidence)
        elif args.operation == 'resume-financial':
            result = resume_transferred_financial(args, symbol)
        else:
            result = verify_transfer(args.package, args.manifest_sha256, symbol, args.previous_store,
                                     args.store if args.operation == 'transfer-accept' else None,
                                     getattr(args, 'install_missing_evidence', False))
        print(json.dumps(result, ensure_ascii=False))
        return int(result['status'] in ('FAILED', 'BLOCKED'))
    if args.operation == 'execute-runtime':
        if args.ticker or args.cutoff:
            if args.fixture or args.scenario != 'initial' or len(args.ticker or []) != 1 or len(args.cutoff or []) != 1:
                parser.error('REQUIRE_ONE_TICKER_AND_CUTOFF_WITHOUT_FIXTURE_OR_SCENARIO')
            print(json.dumps(runtime_preflight(args.function, args.ticker[0], args.cutoff[0])), file=sys.stderr)
            return 1
        if not args.fixture:
            print(json.dumps({'status': 'BLOCKED_BY_DATA', 'reason': 'PRODUCTION_RUNTIME_REQUIRES_APPROVED_SNAPSHOT',
                              'function': args.function, 'workersInvoked': 0}), file=sys.stderr)
            return 1
        result = subprocess.run(
            [sys.executable, '-B', str(ROOT / 'tools/phase-f3/runtime_entrypoint.py'),
             '--function', args.function, '--scenario', args.scenario, '--fixture',
             '--timeout', str(args.timeout)],
            cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=args.timeout,
            check=False)
        sys.stdout.write(result.stdout)
        sys.stderr.write(result.stderr)
        return result.returncode
    if args.operation == 'prepare-bank-readiness':
        from tools.scoring.vn30_issuer_preparation import checkpoint_bank, prepare_bank

        if len(args.ticker) != 1:
            parser.error('EXACTLY_ONE_TICKER_REQUIRED')
        if args.read_only and args.retained_mapping:
            parser.error('RETAINED_MAPPING_REQUIRES_CAMPAIGN_CHECKPOINT')
        universe = resolve_universe(args.universe_version, args.reference_date, ROOT)
        context = prepare({'ticker': args.ticker[0], 'referenceDate': args.reference_date,
                           'skill': 'equity-s1-s5-assessment', 'sector': 'BANK',
                           'purpose': 'RETROSPECTIVE_RESEARCH',
                           'parameters': {'validationMode': 'BANK_READINESS_PREPARATION'}}, universe)
        policy = json.loads(pinned(ROOT, SG01_CONTRACT))
        output = (prepare_bank(context, policy) if args.read_only else
                  checkpoint_bank(context, policy, args.store, universe, args.retained_mapping))
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return 0
    if args.operation == 'validate-retained-resolution':
        if len(args.ticker) != 1:
            parser.error('EXACTLY_ONE_TICKER_REQUIRED')
        output = validate_retained_resolution(args.ticker[0], args.reference_date, args.universe_version, args.store)
        print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))
        return 0 if output['status'] == 'COMPLETED' else 1
    if args.operation == 'prepare' and len(args.ticker) != 1:
        parser.error('EXACTLY_ONE_TICKER_REQUIRED; repeated --ticker is rejected')
    universe = (resolve_universe(args.universe_version, args.reference_date, ROOT)
                if args.operation in ('prepare', 'inventory') else Universe(args.universe_version, ROOT))
    if args.operation == 'prepare':
        request = {'ticker': args.ticker[0], 'skill': args.skill, 'referenceDate': args.reference_date,
                   'purpose': args.purpose, 'parameters': read(args.parameters_json) if args.parameters_json else {}}
        if args.exchange: request['exchange'] = args.exchange
        if args.sector: request['sector'] = args.sector
        output = prepare_research(request, universe, read(args.financial_index) if args.financial_index else None)
    elif args.operation == 'inventory':
        output = universe.inventory(args.reference_date)
    else:
        rollout = Rollout(args.store, universe)
        output = ({'queueId': rollout.plan(read(args.requests_json)), 'concurrency': 1, 'workersInvoked': 0}
                  if args.operation == 'plan' else rollout.status(args.queue_id))
    if args.operation == 'status':
        output['stateHashes'] = {
            row['executionId']: digest({k: v for k, v in row.items() if k not in ('ticker', 'executionId')})
            for row in output['jobs'] if row['status'] != 'INTEGRITY_BLOCKED'
        }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    try: sys.exit(main())
    except (ValueError, KeyError, OSError, TypeError, AttributeError, subprocess.CalledProcessError) as error:
        print(json.dumps({'status': 'BLOCKED', 'reason': str(error), 'workersInvoked': 0}), file=sys.stderr)
        sys.exit(1)
