"""Small shared maintenance primitives; no application/authority policy."""
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
import time


def verify_canonical_text(raw, path, expected, *, canonical_contract=None):
    suffix = Path(path).suffix.lower()
    exact = hashlib.sha256(raw).hexdigest()
    if exact == expected:
        return 'EXACT'
    if canonical_contract == 'GIT_TEXT_BLOB' and suffix in {'.json', '.md', '.txt', '.csv', '.ts', '.tsx', '.mjs', '.cjs', '.py'}:
        canonical = raw.replace(b'\r\n', b'\n')
        if hashlib.sha256(canonical).hexdigest() == expected:
            return 'LF_NORMALIZED'
    raise ValueError('CANONICAL_HASH_OR_APPROVED_TEXT_CONVERSION_REQUIRED')

def canonical_json(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False)

def digest_json(value):
    return hashlib.sha256(canonical_json(value).encode()).hexdigest()

def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as source:
        for chunk in iter(lambda: source.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()

def require_ticker(value):
    if not isinstance(value, str):
        raise ValueError('EXACTLY_ONE_TICKER_REQUIRED')
    value = value.strip().upper()
    if value in ('ALL', 'VN30') or not re.fullmatch(r'[A-Z0-9]{3}', value):
        raise ValueError('BATCH_OR_INVALID_TICKER_REJECTED')
    return value

def atomic_json(path, value, immutable=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = canonical_json(value) + '\n'
    if path.exists() and immutable:
        with path.open('rb') as handle:
            existing = handle.read()
        if existing != text.encode('utf-8'):
            raise ValueError('IMMUTABLE_EXECUTION_OUTPUT_CONFLICT')
        return
    fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix='.atomic-', suffix='.tmp')
    temp = Path(temp_name)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='') as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        for attempt in range(50):
            try:
                if path.exists() and immutable:
                    raise ValueError('IMMUTABLE_EXECUTION_OUTPUT_CONFLICT')
                os.replace(temp, path)
                temp = None
                break
            except PermissionError as error:
                if path.exists():
                    with path.open('rb') as handle:
                        if handle.read() == text.encode('utf-8'):
                            temp = None
                            break
                if attempt == 49:
                    raise ValueError('ATOMIC_PUBLICATION_RETRY_EXHAUSTED') from error
                time.sleep(0.01)
            except OSError as error:
                if path.exists():
                    with path.open('rb') as handle:
                        if handle.read() == text.encode('utf-8'):
                            temp = None
                            break
                if attempt == 49:
                    raise ValueError('ATOMIC_PUBLICATION_RETRY_EXHAUSTED') from error
                time.sleep(0.01)
    finally:
        if temp is not None and temp.exists():
            temp.unlink(missing_ok=True)
