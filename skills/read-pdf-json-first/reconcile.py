"""Reconcile existing Vietstock document routes. No changes to registries or admissions."""
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit


def sha(data):
    return hashlib.sha256(data).hexdigest()


def retained(path):
    # macOS SF_DATALESS. Avoid an indefinite cloud wait and never overwrite a placeholder.
    if getattr(path.stat(), 'st_flags', 0) & 0x40000000:
        raise BlockingIOError('CLOUD_PLACEHOLDER')
    return path.read_bytes()


def install(path, body):
    """Publish complete bytes exclusively, including under concurrent restorations."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent) as f:
        f.write(body)
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, path)


def reconcile(root, ticker, routes, notes, supplements, transport, acquire=False):
    folder = root / 'data/manual-download' / ticker
    if folder.resolve() != folder or not ticker.isalnum():
        raise ValueError('UNSAFE_SCOPE')
    sources = {}
    for row in routes:
        for key in row['observedBodyHashes']:
            sources.setdefault(key, []).append((row['retainedPath'], row['url']))
    links = {}
    for doc in notes:
        key = doc['sourceHash']
        links.setdefault(key, []).extend(doc['pdfPaths'])
        identity = doc.get('identity')
        if identity and (identity['ticker'] != ticker or identity['SHA256'] != key):
            raise ValueError('DOCUMENT_IDENTITY_CONFLICT')
    for item in supplements:
        if item['ticker'] != ticker:
            raise ValueError('SUPPLEMENT_SCOPE')
        sources.setdefault(item['sha256'], []).append((item['path'], item.get('sourceUrl')))
    local = {}
    for p in folder.rglob('*'):
        if p.suffix.lower() != '.pdf' or p.resolve() != p:
            continue
        try:
            body = retained(p)
            if body.startswith(b'%PDF-'):
                local[sha(body)] = p
        except OSError:
            continue
    results = []
    cache = {}
    for key in sorted(set(sources) | set(links)):
        refs = sources.get(key, [])
        paths = sorted(set(links.get(key, []) + [r[0] for r in refs]))
        row = dict(sha256=key, paths=paths, noteLinked=key in links, attempts=[], verified=[])
        results.append(row)
        for name in paths:
            p = root / name
            if p.resolve() != p or not p.is_relative_to(folder) or p.suffix.lower() != '.pdf':
                raise ValueError('UNSAFE_DOCUMENT_PATH')
            if p.exists():
                try:
                    actual = sha(retained(p))
                    if actual == key and key in local:
                        row['verified'].append(name)
                    else:
                        row['attempts'].append(dict(path=name, conflict=actual))
                except OSError:
                    row['attempts'].append(dict(path=name, error='LOCAL_BYTES_UNAVAILABLE'))
        if key in local:
            row['localMatch'] = str(local[key].relative_to(root))
        missing = [name for name in paths if not (root/name).exists()]
        if not missing or not acquire:
            continue
        body = retained(local[key]) if key in local else None
        if body is None and any('error' in x for x in row['attempts']):
            continue
        for _, url in refs:
            if body is not None:
                break
            if not url or urlsplit(url).hostname not in ('static2.vietstock.vn','finance.vietstock.vn'):
                continue
            try:
                if url not in cache:
                    time.sleep(1.25)
                    with tempfile.TemporaryDirectory() as tmp:
                        cache[url] = transport.request(url, Path(tmp))
                data, receipt = cache[url]
                row['attempts'].append(receipt)
                if data.startswith(b'%PDF-') and sha(data) == key == receipt['sha256']:
                    body = data
            except (ValueError, RuntimeError, OSError, TimeoutError) as e:
                row['attempts'].append(dict(url=url, error=str(e)[:140]))
        if body is None or sha(body) != key:
            continue
        for name in missing:
            # One path may have several historical revisions. Never choose one by order.
            if sum(name in links.get(k, []) or any(r[0]==name for r in sources.get(k, []))
                   for k in set(sources) | set(links)) != 1:
                row['attempts'].append(dict(path=name,error='AMBIGUOUS_REVISION'))
                continue
            try:
                install(root/name, body)
                if sha(retained(root/name)) == key:
                    row['verified'].append(name)
                    row.setdefault('restored', []).append(name)
            except OSError as e:
                row['attempts'].append(dict(path=name,error=type(e).__name__))
    return results


def extract_page(root, ticker, source, expected, page_number):
    """Targeted review only. No corpus writes. Compile the repository Vision helper for scans."""
    import subprocess
    import importlib.util
    import pymupdf
    path=root/source
    if path.resolve()!=path or not path.is_relative_to(root/'data/manual-download'/ticker):
        raise ValueError('INVALID_PDF_SCOPE')
    raw=retained(path)
    if sha(raw)!=expected or not raw.startswith(b'%PDF-') or page_number < 1:
        raise ValueError('INVALID_PAGE_OR_REVISION')
    lib=root/'scripts/lib'
    spec=importlib.util.spec_from_file_location('manual_display',lib/'manual_display.py')
    display=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(display)
    with pymupdf.open(stream=raw,filetype='pdf') as doc:
        page=doc[page_number-1]
        w,h=page.rect.width,page.rect.height
        words=[dict(x=x/w,y=y/h,width=(r-x)/w,height=(b-y)/h,text=t)
               for x,y,r,b,t,*_ in page.get_text('words')]
        method='NATIVE_TEXT'
        if not words:
            with tempfile.TemporaryDirectory() as tmp:
                image=Path(tmp)/'page.png'
                exe=Path(tmp)/'vision'
                page.get_pixmap(dpi=180).save(str(image))
                subprocess.run(['clang','-fobjc-arc','-framework','Foundation','-framework',
                                'Vision',str(lib/'vision-ocr.m'),'-o',str(exe)],check=True,timeout=90)
                words=json.loads(subprocess.check_output([str(exe),str(image)],timeout=120))
                method='APPLE_VISION'
    if not words:
        raise ValueError('EMPTY_PAGE')
    report,_=display.classify_page(words)
    return dict(ticker=ticker,path=source,sha256=expected,page=page_number,
                method=method,review='UNREVIEWED',words=words,
                columns=display.extract_table(words,report=report or 'bao-cao-bo-sung'),
                engines={name:sha(retained(lib/name)) for name in ['manual_display.py','vision-ocr.m']},
                pymupdf=pymupdf.__version__)
