"""Stage a hash-verified historical runtime and its retained evidence."""
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
archive, stage = map(lambda path: Path(path).resolve(), sys.argv[1:])
stage.mkdir()
register = json.loads((root / 'docs/fundamental-data-engine/acb-final-admission-infrastructure/2026-11-30/ACB_V4_HISTORICAL_RUNTIME_DRIFT.json').read_bytes())
overrides = {entry['path']: entry['sha256'] for entry in register['drift']}
for directory in ('src', 'app', 'tools', 'scripts', 'skills', 'prisma'):
    shutil.copytree(root / directory, stage / directory, ignore=shutil.ignore_patterns('__pycache__'))
for path, expected in overrides.items():
    data = (archive / path).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'HISTORICAL_RUNTIME_HASH: {path}')
    (stage / path).write_bytes(data)
for name in ('.git', 'node_modules'):
    (stage / name).symlink_to(root / name, target_is_directory=True)

seen = set()
def copy(path):
    if path in seen:
        return
    seen.add(path)
    source = root / path
    if not source.is_file() or not source.resolve().is_relative_to(root):
        return
    target = stage / path
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(source, target)
        except OSError:
            shutil.copy2(source, target)
    if target.suffix == '.json':
        def visit(value):
            if isinstance(value, dict):
                for item in value.values():
                    visit(item)
            elif isinstance(value, list):
                for item in value:
                    visit(item)
            elif isinstance(value, str) and (value in ('package.json', 'pnpm-lock.yaml') or
                    value.startswith(('docs/', 'data/', 'scripts/', 'src/', 'prisma/'))):
                copy(value)
        visit(json.loads(target.read_bytes()))

for filename in ('docs/fundamental-data-engine/acb-scoring-readiness/2026-11-22-v4/V4_PUBLICATION_AUTHORITY.json',
                 'docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/f1-successor/F1_RUNTIME_APPROVED_RECOVERY.json',
                 'docs/fundamental-data-engine/acb-scoring-readiness/2026-11-19/bank-admission/ACB_ADMISSION_ROUTE_REGISTERED.json'):
    copy(filename)
