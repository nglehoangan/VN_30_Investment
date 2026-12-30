"""Validate offline host capabilities before planning any execution."""
import inspect
import re

from control import ROOT, Rollout, read, digest

MATRIX = ROOT / ('docs/fundamental-data-engine/vn30-research-consolidation/fa01-fa05-v1.0/'
                 'VN30_SKILL_RESPONSIBILITY_MATRIX.json')
CLASSES = ['ACTIVE_RUNTIME', 'RESEARCH_ONLY', 'HISTORICAL_REPLAY', 'PUBLICATION_ONLY', 'TEST_ONLY', 'ARCHIVED']
FLAGS = ('canScore', 'canRank', 'canAllocate', 'canPublish', 'canTrade')
# Actual callback contract, independent of the editable routing document.
# agent, skill, input kinds, output kind, external gate
HOST = {
    'intake': ('intake', 'vn30-rollout-orchestrator', [], 'REQUEST', 'MEMBERSHIP'),
    'data_readiness': ('data-readiness', 'vn30-market-price-corporate-actions',
                       ['REQUEST'], 'MARKET_REVIEW', 'SOURCE_ADMISSION'),
    'evidence': ('evidence', 'vn30-evidence-coverage-closure', ['REQUEST'], 'EVIDENCE_REVIEW', 'EVIDENCE_REVIEW'),
    'company_assessment': ('assessment', 'equity-s1-s5-assessment', ['EVIDENCE_REVIEW'],
                           'ASSESSMENT_REVIEW', 'INDEPENDENT_REVIEW'),
    'incremental_scoring': ('scoring', 'vn30-incremental-scoring', ['ASSESSMENT_REVIEW', 'MARKET_REVIEW'],
                            'DELTA_REVIEW', 'EXACT_SCORING_AUTHORITY'),
    'publication': ('publication', 'vn30-scoring-publication-hygiene', ['DELTA_REVIEW'],
                    'PUBLICATION_CHECK', 'SEPARATE_PUBLICATION_AUTHORITY'),
}
PLANNED = {'formal_scoring': 'scoring', 'ranking': 'ranking', 'decision': 'decision',
           'portfolio_review': 'portfolio', 'dca_review': 'portfolio', 'post_trade_reconciliation': 'portfolio'}
PHASE_F = {
    'formal_scoring': (
        'src/application/scoring/engine.ts#ScoringEngine.score',
        'src/domain/scoring/scorecard.ts#calculateScorecard',
        ['APPROVED_COMPANY_ASSESSMENT', 'APPROVED_EVIDENCE_FREEZE', 'APPROVED_DATA_SNAPSHOT',
         'APPROVED_METHODOLOGY_IDENTITY', 'APPROVED_SECTOR_NORMALIZATION'],
        'FORMAL_SCORECARD',
        'Bind the approved Company Assessment/evidence/snapshot lineage to ScoreInput and the existing scoring-dataset authorization for the same ticker and cutoff.',
    ),
    'ranking': (
        'src/application/scoring/engine.ts#ScoringEngine.rank',
        'src/domain/ranking/rank.ts#rankScorecards',
        ['APPROVED_SCORECARD', 'APPROVED_METHODOLOGY_IDENTITY', 'APPROVED_SECTOR_NORMALIZATION',
         'PINNED_WHOLE_UNIVERSE'],
        'FULL_AND_ACTIONABLE_RANKING',
        'Bind all 30 pinned universe identities to their approved scorecard or explicit non-scorable disposition before invoking the existing full-universe ranker; separate actionable, non-actionable, research-only, and not-reliably-scorable candidates.',
    ),
    'decision': (
        'src/application/decision/engine.ts#DecisionEngine.create',
        'src/domain/decision/engine.ts#decide',
        ['APPROVED_SCORECARD', 'APPROVED_RANKING', 'APPROVED_VALUATION', 'APPROVED_RISK',
         'APPROVED_PORTFOLIO_SNAPSHOT', 'APPROVED_METHODOLOGY_IDENTITY', 'APPROVED_OWNERSHIP_STATE'],
        'FORMAL_DECISION',
        'Read exact persisted formal upstream artifacts and bind the current portfolio, sector exposure, cash, drawdown, opportunity comparators, ownership, and M4 method approvals into DecisionEngine.create.',
    ),
    'portfolio_review': (
        'src/application/workflow/engine.ts#WorkflowEngine.create',
        'src/domain/workflow/reviews.ts#createReview',
        ['APPROVED_PORTFOLIO_SNAPSHOT', 'APPROVED_DECISIONS', 'APPROVED_RANKING',
         'APPROVED_REVIEW_EVIDENCE'],
        'PORTFOLIO_REVIEW',
        'Bind the approved M6.3 snapshot, reconciliation and holdings/cost basis to current decisions, thesis evidence, risk/concentration, opportunity cost, behavioral review, and review triggers.',
    ),
    'dca_review': (
        'src/application/workflow/engine.ts#WorkflowEngine.createMonthlyReview',
        'src/domain/workflow/allocation.ts#allocate',
        ['APPROVED_CONTRIBUTION', 'APPROVED_PORTFOLIO_SNAPSHOT', 'APPROVED_SCORECARDS',
         'APPROVED_RANKING', 'APPROVED_DECISIONS', 'APPROVED_RISK_AND_OPPORTUNITY'],
        'DCA_RECOMMENDATION',
        'Bind posted contribution/cash refresh and the approved scoring-to-lot chain to the existing monthly workflow; enforce the 100-share minimum and post-trade weight, preserve HOLD CASH, and require human confirmation without treating recommendation as execution.',
    ),
    'post_trade_reconciliation': (
        'src/application/portfolio/engine.ts#PortfolioEngine.snapshot',
        'src/domain/portfolio/reconciliation.ts#reconcilePortfolio',
        ['APPROVED_RECOMMENDATION', 'HUMAN_APPROVAL', 'ACTUAL_BROKER_FILL',
         'LEDGER_TRANSACTION', 'BROKER_RECONCILIATION_EVIDENCE'],
        'POST_TRADE_RECONCILIATION',
        'Bind a human-approved recommendation to independently received actual broker fills and committed ledger transactions including quantity, cash, fee, and tax evidence; never infer fills from recommendation fields.',
    ),
}
ALIAS = {'market': 'data_readiness'}
TCB = '09d1e5376a2e70850686aaa3f567d4aac557610e02c1e218f10505d338de8886'
SCHEMAS = dict(executionEnvelope='src/domain/agent/index.ts#ExecutionEnvelope',
               inputSchema='src/domain/artifact/index.ts#ArtifactId',
               outputSchema='src/domain/artifact/index.ts#Artifact')


def check(ok, reason='REGISTRY_CONTRACT'):
    if not ok:
        raise ValueError(reason)


def skill_file(name):
    path = ROOT / 'skills' / name / 'SKILL.md'
    check(path.is_file() and path.resolve() == path and
          path.read_text(encoding='utf-8').splitlines()[:2] == ['---', 'name: ' + name], 'REGISTRY_SKILL')
    return path


def check_matrix(config):
    refs = ['vn30-external-research-evidence', 'vn30-structural-nr-remediation']
    outside = ['vn30-market-price-corporate-actions']
    check(config['referenceOnly'] == refs and config['outsideResearchMatrix'] == outside, 'REGISTRY_MATRIX_SCOPE')
    matrix = read(MATRIX)['skills']
    skills = {row['skill'] for row in matrix}
    mapped = {spec[1] for spec in HOST.values()}
    check(len(matrix) == len(skills) and skills - mapped == set(refs) and mapped - skills == set(outside)
          and set(config['responsibilities']) == skills, 'REGISTRY_MATRIX_COVERAGE')
    for item in matrix:
        name = item['skill']
        check(name in mapped | set(refs) and item['path'] == skill_file(name).relative_to(ROOT).as_posix(),
              'REGISTRY_MATRIX_SKILL')
        expected = {k: item[k] for k in ('upstream','downstream','authority','stop','errorHandling','input','output')}
        check(config['responsibilities'][name] == expected, 'REGISTRY_MATRIX_MISMATCH_' + name)


def validate_phase_f(config):
    snapshot_kinds = ['APPROVED_EVIDENCE_FREEZE', 'APPROVED_DATA_SNAPSHOT',
                      'APPROVED_COMPANY_ASSESSMENT', 'APPROVED_SCORECARD',
                      'APPROVED_PORTFOLIO_SNAPSHOT', 'APPROVED_METHODOLOGY_IDENTITY',
                      'APPROVED_SECTOR_NORMALIZATION']
    bindings = ['exactArtifactId', 'bodyHash', 'ticker', 'cutoff', 'universeVersion',
                'methodologyHash', 'approvalAndAuthorityScope', 'sourceAndLineageHashes']
    phase_f = dict(status='BLOCKED_BY_APPROVED_SNAPSHOT_ADAPTER',
                   approvedSnapshotAdapter=dict(status='IMPLEMENTED_VALIDATED_READ_ONLY',
                                                entrypoint='skills/vn30-rollout-orchestrator/scripts/approved_snapshot_adapter.py#ApprovedSnapshotAdapter',
                                                retainedPilot=dict(status='VALIDATED_READ_ONLY_ACB',
                                                                  ticker='ACB', cutoff='2026-11-30',
                                                                  purpose='COMPANY_ASSESSMENT_ONLY',
                                                                  formalScoringAuthorized=False,
                                                                  rankingEligibility='INELIGIBLE',
                                                                  investmentActionability='BLOCKED',
                                                                  dispatch=False),
                                                requiredArtifactKinds=snapshot_kinds,
                                                requiredBindings=bindings, fixturePromotion=False),
                   dispatch=False, authorityScope='NONE',
                   phaseF3=dict(status='PHASE_F3_TECHNICAL_ACCEPTANCE_PASS_RUNTIME_GATED',
                                e2e='ORCHESTRATOR_REGISTRY_ADAPTER_INCREMENTAL_BRIDGE_BUSINESS_ENGINE_ARTIFACT_CHECKPOINT_RESUME',
                                runtimeDispatchEnabled=False,
                                productionSQLite='UNAVAILABLE',
                                productionAuthorization='BLOCKED_BY_DATA_OR_AUTHORITY'),
                   phaseG=dict(status='PHASE_G_CONSOLIDATION_PASS_RUNTIME_GATED',
                               cleanupAuthorized=True, runtimeDispatchEnabled=False),
                   phaseH=dict(status='PHASE_H_TECHNICAL_ACCEPTANCE_PASS_RUNTIME_GATED',
                               productionSQLite='UNAVAILABLE', fullAcceptance=False,
                               runtimeDispatchEnabled=False),
                   **dict.fromkeys(FLAGS, False))
    phase_f['functions'] = [
        dict(function=name, existingService=service, existingMath=math,
             inputArtifacts=inputs, outputArtifact=output, exactDependency=dependency,
             status='IMPLEMENTED',
             implementation='INTEGRATION_VALIDATED',
             implementationStatus='IMPLEMENTED',
             integrationTestStatus='INTEGRATION_VALIDATED',
             realArtifactBindingStatus=('BLOCKED_BY_AUTHORITY' if name != 'post_trade_reconciliation'
                                        else 'BLOCKED_BY_DATA'),
             runtimeAuthorizationStatus=('BLOCKED_BY_AUTHORITY' if name != 'post_trade_reconciliation'
                                         else 'BLOCKED_BY_DATA'),
             runtimeDispatchEnabled=False,
             dispatch=False)
        for name, (service, math, inputs, output, dependency) in PHASE_F.items()
    ]
    check(digest(config['phaseF']) == digest(phase_f), 'PHASE_F_APPROVED_SNAPSHOT_GATE')
    check([row['function'] for row in phase_f['functions']] == list(PHASE_F), 'PHASE_F_FUNCTION_COVERAGE')
    for service, math, *_ in PHASE_F.values():
        for reference in (service, math):
            path, symbol = reference.split('#')
            source = ROOT / path
            members = symbol.split('.')
            check(source.is_file(), 'PHASE_F_EXISTING_SERVICE_BINDING')
            source_text = source.read_text(encoding='utf-8')
            check(all(member in source_text for member in members), 'PHASE_F_EXISTING_SERVICE_BINDING')


def validate_config(config, checkpoints):
    check(set(config) == {'version','classes','functions','aliases','responsibilities','referenceOnly',
                          'outsideResearchMatrix','replayOnly','skillWrappers','researchSuccessor','phaseF'} and config['version'] == 2
          and config['classes'] == CLASSES and config['aliases'] == ALIAS)
    rows = config['functions']
    check(isinstance(rows, list) and len(rows) == len(HOST) + len(PLANNED)
          and {r['function'] for r in rows} == HOST.keys() | PLANNED.keys(), 'REGISTRY_FUNCTIONS')
    check(inspect.getfile(Rollout) == str(ROOT / 'skills/vn30-rollout-orchestrator/scripts/control.py')
          and callable(Rollout.run_next) and callable(Rollout.plan), 'REGISTRY_HARNESS')
    for ref in SCHEMAS.values():
        path, symbol = ref.split('#')
        check((ROOT / path).is_file() and re.search(r'export (?:interface|type) ' + symbol + r'\b',
                                                   (ROOT / path).read_text(encoding='utf-8')), 'REGISTRY_SCHEMA')
    active = {}
    for row in rows:
        fn = row['function']
        deny = dict.fromkeys(FLAGS, False)
        if fn in PLANNED:
            expected = dict(function=fn, agent='vn30-' + PLANNED[fn] + '-agent', skill=None, harness=None,
                            status='PLANNED', implementation='IMPLEMENTATION_PENDING', dispatch=False,
                            authorityScope='NONE', **deny)
        else:
            agent, skill, inputs, output, gate = HOST[fn]
            skill_file(skill)
            role = {'intake':'ACTIVE_RUNTIME', 'publication':'PUBLICATION_ONLY'}.get(fn, 'RESEARCH_ONLY')
            expected = dict(function=fn, agent='vn30-' + agent + '-agent', skill=skill, harness='control.Rollout',
                            inputArtifacts=inputs, outputArtifact=output, prerequisites=['PINNED_IDENTITY', *inputs],
                            approvalGates=[gate], authorityScope='HANDOFF_ONLY', retryPolicy='IDEMPOTENT',
                            resumePolicy='LAST_VERIFIED_CHECKPOINT', status='ACTIVE_RUNTIME',
                            implementation='HANDOFF_ONLY', classification=role, dispatch=True,
                            blockerFormat='handoff.blocker', nextAction='handoff.token',
                            crossTickerProtection='PINNED_SINGLE_TICKER', checkpoints=checkpoints, **SCHEMAS, **deny)
            active[fn] = row
        # Canonical comparison also rejects JSON numeric substitutes for booleans.
        check(digest(row) == digest(expected))
    validate_phase_f(config)
    check_matrix(config)
    successor = dict(path='skills/vn30-rollout-orchestrator/scripts/incremental.py',
                     entrypoint='IncrementalRunner.run', function='incremental_scoring',
                     skill='vn30-incremental-scoring', contract='research-successor-v1',
                     authorityScope='RESEARCH_ONLY', **dict.fromkeys(FLAGS, False))
    check(digest(config["researchSuccessor"]) == digest(successor) and (ROOT / successor["path"]).is_file(),
          "RESEARCH_SUCCESSOR_CONTRACT")
    check(digest(config['skillWrappers']) == digest(wrapper_specs(checkpoints)), 'WRAPPER_CONTRACT')
    for spec in config['skillWrappers']:
        skill_file(spec['skill'])
    check((ROOT / WRAPPER).is_file(), 'WRAPPER_PATH')
    for name in ('SkillRequest', 'SkillResult'):
        check('export interface ' + name in (ROOT / 'src/domain/agent/index.ts').read_text(encoding='utf-8'), 'WRAPPER_SCHEMA')
    replay = dict(ticker='TCB', path='tools/scoring/vn30_score_worker.mjs', sha256=TCB,
                  classification='HISTORICAL_REPLAY', handoffType='HISTORICAL_REPLAY_HANDOFF', disposition='KEEP_ACTIVE_REPLAY', dispatch=False)
    check(digest(config['replayOnly']) == digest([replay]), 'REGISTRY_REPLAY_SCOPE')
    manifest = read(ROOT / 'docs/architecture/cleanup-manifest.json')
    pin = manifest['verifiedHistoricalDependencies'][TCB]
    check(all(pin[k] == replay[k] for k in ('path','sha256','disposition'))
          and pin['status'] == 'VERIFIED_HISTORICAL_WORKER' and pin['identityReplay'] == 'PASS'
          and (ROOT / pin['path']).is_file(), 'REGISTRY_REPLAY_IDENTITY')
    return active


def operation_row(row):
    """Keep Phase B queue keys stable for the same validated transport contract."""
    keys = ('function','agent','skill','harness','inputArtifacts','outputArtifact','prerequisites',
            'approvalGates','authorityScope','retryPolicy','resumePolicy', *FLAGS)
    original = {k: row[k] for k in keys}
    if original['function'] == 'data_readiness':
        original['function'] = 'market'
    return original


# Additional offline skill routes are not new business functions.
AUXILIARY = {
    'external': ('evidence', 'vn30-external-research-evidence', ['EVIDENCE_REVIEW'],
                 'EXTERNAL_REVIEW', 'DIRECTED_SOURCE_SCOPE'),
    'structural': ('assessment', 'vn30-structural-nr-remediation', ['ASSESSMENT_REVIEW'],
                   'NR_DIAGNOSTIC', 'PERSISTED_GAP_REVIEW'),
    'pdf': ('evidence', 'read-pdf-json-first', ['REQUEST'], 'PDF_REFERENCE', 'RETAINED_JSON_FIRST'),
    'cafef': ('data-readiness', 'fetch-cafef-price-history', ['REQUEST'], 'RAW_CLOSE_REFERENCE', 'RAW_ONLY'),
    'vietstock': ('data-readiness', 'fetch-vietstock-dividend-pdfs', ['REQUEST'],
                  'ACTION_REFERENCE', 'DOCUMENT_SCOPE'),
}
ORDER = ('evidence', 'company_assessment', 'incremental_scoring', 'data_readiness', 'publication', *AUXILIARY)
CATEGORIES = dict(company_assessment='ASSESSMENT_HANDOFF', incremental_scoring='INCREMENTAL_SUCCESSOR_HANDOFF',
                  publication='PUBLICATION_HANDOFF')
WRAPPER = 'skills/vn30-rollout-orchestrator/scripts/handoff.py'


def wrapper_specs(checkpoints):
    specs = []
    for route in ORDER:
        agent, skill, inputs, output, gate = (HOST | AUXILIARY)[route]
        specs.append(dict(route=route, skill=skill, agent='vn30-' + agent + '-agent',
                          handoffType=CATEGORIES.get(route, 'RESEARCH_HANDOFF'),
                          wrapper=WRAPPER + '#Handoff.wrap', harness='control.Rollout',
                          inputSchema='src/domain/agent/index.ts#SkillRequest',
                          outputSchema='src/domain/agent/index.ts#SkillResult',
                          inputArtifacts=inputs, outputArtifact=output, prerequisites=['PINNED_IDENTITY', *inputs],
                          checkpoints=checkpoints, approvalGates=[gate], authorityScope='HANDOFF_ONLY',
                          purpose='RETROSPECTIVE_RESEARCH', retryPolicy='IDEMPOTENT',
                          resumePolicy='LAST_VERIFIED_CHECKPOINT', crossTickerProtection='PINNED_SINGLE_TICKER',
                          **dict.fromkeys(FLAGS, False)))
    return specs


def scoring_roles(policy):
    """The legacy HOST table describes lower-level capabilities only."""
    steps = ('DATA_COLLECTION', 'INPUT_VALIDATION', 'SCORING', 'AI_REVIEW', 'OWNER_ACCEPTANCE')
    roles = ('AI_ANALYST',) * 3 + ('INDEPENDENT_AI_REVIEWER', 'HUMAN_OWNER')
    check(tuple(policy['steps']) == steps and tuple(policy['roles']) == roles, 'SCORING_ROUTING')
    return roles
