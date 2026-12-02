"""Filesystem boundary for durable, isolated acceptance artifacts."""
from pathlib import Path
from tempfile import gettempdir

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
