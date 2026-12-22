"""Read-only diagnostics. No trust changes, grant issuance or dispatch."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT), str(ROOT/'tools/scoring'), str(ROOT/'skills/vn30-rollout-orchestrator/scripts')]
from tools.scoring import vn30_uto as checks, vn30_sg01_release as sg
from tools.scoring.vn30_delegation_operator import OperatorStore


def exact(path, digest):
    raw = path.read_bytes()
    if path.is_symlink() or hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f'Pin mismatch {path.name}')
    return json.loads(raw)


def main():
    docs = ROOT/'docs/maintenance'
    universe, identity = checks.identity('VCB', '2026-11-30', sg.SCOPE[-1])
    release = exact(docs/'VCB_SG01_PREFLIGHT_20261130.json',
                    'f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8')
    if sg.candidate(identity) != release:
        raise ValueError('SG01 executable subject drift')
    directory = os.environ.get('VN30_OPERATOR_STORE')
    executor = os.environ.get('VN30_DELEGATION_EXECUTOR')
    if directory:
        store = OperatorStore(directory)
        if hashlib.sha256(store.key.read_bytes()).hexdigest() != 'e5e24770d92f9838365949f2b9114923d023031224a719232bbb96e8c2531277':
            raise ValueError('Unexpected Owner fingerprint')
    registered = sg.registered(release)
    print('SG01 subject matched. Registered:', registered)
    path = docs/'uto-v1/wr01-VCB-2026-11-30.subject.json'
    digest = '9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244'
    subject = exact(path, digest)
    direct = checks.vn30_goal.exact_grant(identity)
    if direct['status'] != 'COMPLETED' and not (directory and executor):
        print('Validated freeze:', checks.intake(universe, identity, subject)['freezeHash'])
        print('Direct matches:', direct['matchingGrants'])
        print('Standing discovery missing:', [k for k in ('VN30_OPERATOR_STORE','VN30_DELEGATION_EXECUTOR') if not os.getenv(k)])
        return 1
    if direct['status'] != 'COMPLETED':
        exact(store.path('wr01-VCB-2026-11-30', 'subject'), digest)
    result = checks.resolve_wr01(store if directory else None,
        dict(id=executor, reviewerKeySha256=sg.REVIEWER), universe, identity, subject)
    print('WR01 route:', result['route'], 'Discovery only')
    return int(not registered)


if __name__ == '__main__':
    sys.exit(main())
