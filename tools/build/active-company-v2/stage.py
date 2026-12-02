#!/usr/bin/env python3
"""Stage an active Next project without changing the historical repository."""
import json
import shutil
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[3]
stage = Path(sys.argv[1]).resolve()
if stage == root or stage.is_relative_to(root) or not stage.is_dir() or any(stage.iterdir()):
    raise SystemExit('A separate empty build directory is required')
if (root / 'node_modules').is_dir():
    (stage / 'node_modules').symlink_to(root / 'node_modules', target_is_directory=True)
for name in ('app', 'src', 'tools', 'scripts', 'skills', 'tests', 'prisma', 'public', 'api'):
    if (root / name).is_dir():
        shutil.copytree(root / name, stage / name, ignore=shutil.ignore_patterns('generated', '__pycache__', '.env*'))
for path in root.iterdir():
    if path.is_file() and (path.suffix in ('.json', '.ts', '.mjs', '.yaml', '.css') or path.name == 'AGENTS.md'):
        shutil.copy2(path, stage / path.name)
for name in ('data', 'docs', '.git'):
    (stage / name).symlink_to(root / name, target_is_directory=True)

shutil.move(stage / 'tsconfig.json', stage / 'tsconfig.historical.json')
shutil.copy2(Path(__file__).with_name('tsconfig.json'), stage / 'tsconfig.json')
def replace(path, old, new):
    target = stage / path
    text = target.read_text()
    if text.count(old) != 1:
        raise SystemExit(f'Staging input changed: {path}')
    target.write_text(text.replace(old, new))

legacy = stage / 'tools/scoring/acb-bank-adapter.ts'
successor = legacy.with_name('acb-bank-active-adapter.ts')
successor.write_text(legacy.read_text().replace('/acb-bank-admission\'', '/acb-bank-admission-v2\''))
replace('src/infrastructure/source-admission/acb-publication.ts',
        "from '../../../tools/scoring/acb-bank-adapter'",
        "from '../../../tools/scoring/acb-bank-active-adapter'")
replace('src/infrastructure/source-admission/acb-publication.ts',
        'export function acbPublications(db: PrismaClient, root: string) {',
        'export function acbPublications(db: PrismaClient, _activeRoot: string) {\n'
        f'  const root = {json.dumps(str(root))};')
replace('app/server/company-assessment.ts', 'const root = process.cwd();',
        f'const root = {json.dumps(str(root))};')
replace('next.config.ts', 'const config: NextConfig = {',
        'const config: NextConfig = {\n  turbopack: { root: "/" },')
print(stage)
