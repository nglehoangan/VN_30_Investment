"""Measure Phase F registry preflight while approved snapshots remain unavailable."""
import json
from pathlib import Path
import sys
from time import perf_counter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'skills/vn30-rollout-orchestrator/scripts'))
from agent_registry import PHASE_F, validate_phase_f

CASES = (
    ('full_decision_run', 'decision'),
    ('unchanged_scorecard', 'decision'),
    ('price_only_update', 'decision'),
    ('portfolio_only_update', 'decision'),
    ('dca_hold_cash', 'dca_review'),
    ('blocked_approval_path', 'formal_scoring'),
)


def run():
    config = json.loads((ROOT / 'config/vn30-agent-registry.json').read_text(encoding='utf-8'))
    validate_phase_f(config)
    functions = {row['function']: row for row in config['phaseF']['functions']}
    rows = []
    for label, function in CASES:
        start = perf_counter()
        validate_phase_f(config)
        binding = functions[function]
        if binding['status'] != 'PLANNED' or binding['implementation'] != 'IMPLEMENTATION_PENDING' or binding['dispatch']:
            raise AssertionError('PLANNED_FUNCTION_DISPATCHED')
        elapsed_ms = round((perf_counter() - start) * 1000, 3)
        rows.append({
            'case': label,
            'status': 'BLOCKED_BY_APPROVED_SNAPSHOT_ADAPTER',
            'preflightBlocker': 'IMPLEMENTATION_PENDING',
            'artifactReads': 0,
            'agentInvocations': 0,
            'functionDispatches': 0,
            'contextBytes': 0,
            'rubricsReused': 0,
            'candidatesExcludedBeforeDecision': None,
            'decisionReruns': 0,
            'checkpoints': 0,
            'blockers': 1,
            'wallClockMs': elapsed_ms,
        })
    return {
        'contract': 'phase-f-blocked-preflight-benchmark-v1',
        'measurement': 'approved-snapshot registry preflight only; no artifact or business input loaded',
        'availableFunctions': sorted(PHASE_F),
        'cases': rows,
        'decisionComparisons': 'BLOCKED; no approved snapshot adapter is available',
    }


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, separators=(',', ':')))
