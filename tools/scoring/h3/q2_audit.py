"""Offline inventory and fail-closed inspection only. Never import inventory code."""
import ast
import hashlib
import json
import os
import re
from pathlib import Path
import stat
import sys

ROOT = Path(__file__).resolve().parents[3]
DOC = Path("docs/maintenance/uto-v1/h3")
SCRIPTS = Path("skills/vn30-rollout-orchestrator/scripts")
ENTRY = Path("tools/scoring/vn30_uto_h2.py")
FILES = [Path(p) for p in (
    "tools/scoring/h3/Guard.swift", "tools/scoring/h3/Q2.swift", "tests/unit/H3Q2Checks.swift",
    "tools/scoring/h3/q2_audit.py", "tools/scoring/h3/q2_witness.py",
    "tests/unit/test_h3_q2.py", "tests/unit/test_h3_q2_integrity.py", "outputs/h3-q2/checks", "docs/maintenance/uto-v1/h3/DRIFT.json",
    "docs/maintenance/uto-v1/h3/RUNTIME.json", "docs/maintenance/uto-v1/h3/q2/Q1_OWNER_ACCEPTANCE.json", "docs/maintenance/uto-v1/h3/q2/ISOLATED_VECTOR.txt",
    "docs/maintenance/uto-v1/h2-isolated/OWNER_DECISION_SUBJECT.json",
    "docs/maintenance/uto-v1/h2-isolated/H2_INDEPENDENT_REREVIEW.md",
    "package.json", "pnpm-lock.yaml")]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def snapshot(path, protected=False):
    if not path.is_absolute() or path.resolve() != path:
        raise ValueError("PATH_SUBSTITUTION")
    if protected:
        for part in (path, *path.parents):
            info = part.lstat()
            if info.st_uid or info.st_mode & 0o022 or os.access(part, os.W_OK):
                raise ValueError("UNPROTECTED_PATH")
    with path.open("rb") as f:
        info = os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise ValueError("FILE_SUBSTITUTION")
        return f.read()


def inventory():
    pending = [ENTRY, *FILES]
    pins, external, dynamic, configs = {}, set(), [], set()
    while pending:
        p = pending.pop()
        if str(p) in pins:
            continue
        raw = snapshot(ROOT / p)
        pins[str(p)] = digest(raw)
        if p.suffix in (".mjs", ".ts", ".js", ".tsx"):
            for match in re.finditer(r"""(?:from\s+|import\s*\(?|require\(\s*)["']([^"']+)["']""", raw.decode()):
                name = match[1]
                if name.startswith("node:"):
                    continue
                if name.startswith((".", "@/")):
                    target = (p.parent/name if name.startswith(".") else Path("src")/name[2:])
                    target = Path(os.path.normpath(target))
                    choices = [target, target/"index.ts", target.with_suffix(".ts"), target.with_suffix(".js"), target.with_suffix(".tsx")]
                    resolved = [x for x in choices if ".." not in x.parts and (ROOT/x).is_file()]
                    if resolved:
                        pending.extend(resolved)
                        continue
                external.add(name)
        if p.suffix != ".py":
            continue
        for node in ast.walk(ast.parse(raw)):
            if isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if value.endswith((".json", ".toml", ".mjs", ".ts", ".yaml")):
                    configs.add(value)
                    candidate = Path(value)
                    if candidate.parts and candidate.parts[0] not in {"data", "outputs", "tests"} and not candidate.is_absolute() and ".." not in candidate.parts and (ROOT/candidate).is_file():
                        pending.append(candidate)
            if isinstance(node, ast.Call) and ast.unparse(node.func) in {
                    "exec", "eval", "__import__", "importlib.import_module", "subprocess.run",
                    "subprocess.Popen", "subprocess.check_output", "run_leased"}:
                dynamic.append(f"{p}:{node.lineno}")
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            names = [a.name for a in node.names]
            if isinstance(node, ast.ImportFrom):
                prefix = node.module or ""
                names = [prefix] + [prefix + "." + n for n in names]
                if node.level:
                    dynamic.append(f"{p}:{node.lineno}")
            for name in names:
                if not name or name.split(".")[0] in sys.stdlib_module_names:
                    continue
                module = Path(*name.split("."))
                found = False
                for base in (Path("."), SCRIPTS, Path("tools/scoring")):
                    for item in (base/module.with_suffix(".py"), base/module/"__init__.py"):
                        if (ROOT/item).is_file():
                            pending.append(item)
                            found = True
                            for ancestor in item.parents:
                                init = ancestor/"__init__.py"
                                if (ROOT/init).is_file():
                                    pending.append(init)
                if not found and (isinstance(node, ast.Import) or name == node.module):
                    external.add(name)
    return dict(files=pins, unresolved=sorted(external), dynamicSites=sorted(set(dynamic)),
                configReferences=sorted(configs), operational=False, dispatch=False)


def verify(expected):
    if not sys.flags.isolated or not sys.flags.no_site or set(os.environ) - {
            "PATH", "LC_ALL", "__CF_USER_TEXT_ENCODING"} or os.environ.get("PATH") != "/usr/bin:/bin":
        raise ValueError("CLEAN_INSPECTOR_REQUIRED")
    raw = snapshot(ROOT/DOC/"q2/RUNTIME_CANDIDATE.json")
    if digest(raw) != expected:
        raise ValueError("MANIFEST_DRIFT")
    pinned = json.loads(raw)
    if inventory() != pinned:
        raise ValueError("SOURCE_OR_DEPENDENCY_DRIFT")
    installed = json.loads(snapshot(ROOT/DOC/"RUNTIME.json"))
    for name, item in installed["files"].items():
        path = Path(installed["installation"])/name
        if digest(snapshot(path, protected=True)) != item["sha256"]:
            raise ValueError("Q1_DRIFT")
    print("INVENTORY_MATCH_ONLY", len(pinned["files"]), "NO_AUTHORITY NO_DISPATCH")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Expected retained inventory digest")
    verify(sys.argv[1])
