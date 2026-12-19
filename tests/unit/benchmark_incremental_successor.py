"""Serial synthetic measurement. No live adapters and no SQLite connections."""
from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter
from unittest.mock import patch

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests/unit'))
sys.path.insert(0, str(ROOT))
from test_incremental_successor import Fixture, fixture, scenario
import control


def benchmark(directory):
    host = Fixture(directory)
    runs = {}
    base, runs['initial'] = host.runner.run(fixture())
    prior = base['newScorecardId']

    def measure(name, data):
        card, metrics = host.runner.run(data, prior=prior)
        metrics.update(scorecardId=card['newScorecardId'], affected=card['affectedRubrics'],
                       invalidated=card['invalidatedRubrics'], coverage=card['coverageChanges'],
                       simulatedAgentCalls=metrics['rubricCalls'])
        runs[name] = metrics
        return card

    runs['initial'].update(simulatedAgentCalls=23, scorecardId=prior, affected=base['affectedRubrics'],
                           invalidated=[], coverage=base['coverageChanges'])
    for name in ('unchanged', 'price', 'shares', 'report', 'methodology', 'expiry', 'blocked', 'portfolio'):
        measure(name, scenario(name))

    # Fault injection only after the native second checkpoint pointer is durable.
    data = scenario('price')
    data['inputs']['price']['revision'] = 'resume-test'
    original = control.atomic
    def interrupt(path, record, *args):
        original(path, record, *args)
        if path.name == 'STATE.json' and record.get('status') == 'RUNNING' and (
                record.get('checkpointFile','').endswith('checkpoint-0002.json')):
            raise ValueError('SIMULATED_INTERRUPT')
    start = perf_counter()
    with patch('control.atomic', interrupt):
        try:
            measure('interrupted', data)
        except ValueError as ex:
            if str(ex) != 'SIMULATED_INTERRUPT':
                raise
        else:
            raise AssertionError('interruption did not fire')
    before = deepcopy(host.runner.metrics)
    before.update(wallMs=round((perf_counter()-start)*1000,3), reused=0, scoreDelta=None, blockers=1,
                  simulatedAgentCalls=before['rubricCalls'], checkpoints=2)
    runs['interrupted'] = before
    resume = measure('resume', data)
    assert before['rubricCalls'] == runs['resume']['rubricCalls'] == 2
    assert measure('retry', data)['newScorecardId'] == resume['newScorecardId']
    for item in runs.values():
        item['agentInvocations'] = 0  # This benchmark supplies only the local fixture.
        assert sum(x['bytes'] for x in item['contextManifest']) == item['contextBytes']
    return dict(contract='offline-context-byte-proxy-v1', baseline='initial', fixtureOnly=True,
                actualModelTokens=None, runs=runs)


if __name__ == '__main__':
    with TemporaryDirectory() as directory:
        data = benchmark(directory)
    for name, metrics in data['runs'].items():
        print(name, *(metrics[k] for k in ('rubricCalls','reused','artifactReads','contextBytes',
                                          'checkpoints','wallMs','deterministicChecks','blockers','scoreDelta')))
    Path('docs/architecture/PHASE_E_BENCHMARK.json').write_text(json.dumps(data, indent=2)+'\n')
