#!/usr/bin/env python3
"""Capture VCB/VN30 mirror publication receipts and PDF hashes for one ticker."""
import argparse
import datetime as dt
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[3]
CONTROL = ROOT / "skills/vn30-rollout-orchestrator/scripts"
sys.path.insert(0, str(CONTROL))
from control import Universe, prepare  # noqa: E402


def require(condition, code):
    if not condition:
        raise ValueError(code)


def allowed_listing(url):
    host = urlparse(url).hostname or ""
    return host == "vietstock.vn" or host.endswith(".vietstock.vn")


def allowed_pdf(url):
    host = urlparse(url).hostname or ""
    return host == "static2.vietstock.vn"


def fetch(url, output=None):
    require(urlparse(url).scheme == "https", "HTTPS_SOURCE_REQUIRED")
    request = Request(url, headers={"User-Agent": "VN30-investment-research/1.0"})
    with urlopen(request, timeout=60) as response:
        status = response.status
        final_url = response.geturl()
        body = response.read()
    require(status == 200, "PUBLICATION_HTTP_NOT_200")
    require(final_url == url or allowed_listing(final_url) or allowed_pdf(final_url),
            "PUBLICATION_REDIRECT_HOST_BLOCKED")
    if output is not None:
        output.write_bytes(body)
    return status, final_url, body


def listing_publication(body):
    text = html.unescape(body.decode("utf-8", "replace"))
    match = re.search(
        r'<meta[^>]+(?:itemprop=["\']datePublished["\'][^>]+content=["\']([^"\']+)'
        r'["\']|property=["\']article:published_time["\'][^>]+content=["\']([^"\']+)["\'])',
        text,
        re.I,
    )
    if not match:
        match = re.search(r'class=["\']date["\'][^>]*>(\d{2}/\d{2}/\d{4})(?:\s+(\d{2}:\d{2}))?', text, re.I)
        if not match:
            return None
        date_text = match.group(1)
        time_text = match.group(2) or "00:00"
        return dt.datetime.strptime(f"{date_text} {time_text}", "%d/%m/%Y %H:%M").replace(
            tzinfo=dt.timezone(dt.timedelta(hours=7))
        ).isoformat()
    published = match.group(1) or match.group(2)
    return published


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--ticker", action="append", required=True)
    parser.add_argument("--cutoff", required=True)
    parser.add_argument("--universe-version", required=True)
    parser.add_argument("--sector", required=True)
    parser.add_argument("--documents-json", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    require(len(args.ticker) == 1, "EXACTLY_ONE_TICKER_REQUIRED")
    universe = Universe(args.universe_version, ROOT)
    context = prepare({
        "ticker": args.ticker[0],
        "skill": "equity-s1-s5-assessment",
        "referenceDate": args.cutoff,
        "purpose": "RETROSPECTIVE_RESEARCH",
        "sector": args.sector,
    }, universe)
    request = context["request"]

    documents = json.loads(Path(args.documents_json).read_text(encoding="utf-8-sig"))
    require(isinstance(documents, list) and documents, "DOCUMENT_LIST_REQUIRED")
    rows = []
    for document in documents:
        require(set(("period", "periodEnd", "scope", "listingUrl", "pdfUrl")) <= set(document),
                "PUBLICATION_DOCUMENT_FIELDS_REQUIRED")
        listing_url = document["listingUrl"]
        pdf_url = document["pdfUrl"]
        require(allowed_listing(listing_url), "PUBLICATION_LISTING_HOST_BLOCKED")
        require(allowed_pdf(pdf_url), "PUBLICATION_PDF_HOST_BLOCKED")

        listing_status, listing_final, listing_body = fetch(listing_url)
        published_at = listing_publication(listing_body)
        require(published_at is not None, "PUBLICATION_DATE_NOT_FOUND")
        require(listing_final == listing_url, "PUBLICATION_LISTING_REDIRECT_NOT_RETAINED")

        with tempfile.TemporaryDirectory(prefix="vn30-vietstock-") as temporary:
            pdf_path = Path(temporary) / "document.pdf"
            pdf_status, pdf_final, pdf_body = fetch(pdf_url, pdf_path)
            require(pdf_final == pdf_url, "PUBLICATION_PDF_REDIRECT_NOT_RETAINED")
            pdf_sha = hashlib.sha256(pdf_body).hexdigest()

        rows.append({
            "period": document["period"],
            "periodEnd": document["periodEnd"],
            "scope": document["scope"],
            "revision": document.get("revision"),
            "listingUrl": listing_url,
            "listingFinalUrl": listing_final,
            "listingHttpStatus": listing_status,
            "listingPublishedAt": published_at,
            "listingSha256": hashlib.sha256(listing_body).hexdigest(),
            "pdfUrl": pdf_url,
            "pdfFinalUrl": pdf_final,
            "pdfHttpStatus": pdf_status,
            "pdfSha256": pdf_sha,
            "pdfBytes": len(pdf_body),
        })

    retrieved_at = dt.datetime.now(dt.timezone.utc).isoformat()
    receipt = {
        "contract": "vn30-mirror-publication-receipts-v1",
        "status": "MIRROR_PUBLICATION_CLOCK_VERIFIED",
        "authorityEffect": "SOURCE_DISCLOSURE_RESEARCH_ONLY",
        "formalAdmissionGranted": False,
        "scoringAuthorized": False,
        "retrievedAt": retrieved_at,
        "ticker": request["ticker"],
        "securityId": request["securityId"],
        "sector": request["sector"],
        "cutoff": request["referenceDate"],
        "universeVersion": request["universe"]["version"],
        "sourceAuthority": "VIETSTOCK_MIRROR_UNDER_APPROVED_VIETSTOCK_ONLY_POLICY",
        "documents": rows,
        "limitations": [
            "Vietstock is a mirror, not an issuer-native first-party receipt",
            "Listing metadata and PDF hashes are evidence preparation, not formal source admission",
            "Actual period/scope/revision remains subject to document review",
        ],
    }

    output = Path(args.output)
    if not output.is_absolute():
        output = ROOT / output
    output = output.resolve()
    require(output.is_relative_to(ROOT), "OUTPUT_MUST_BE_IN_REPOSITORY")
    output.parent.mkdir(parents=True, exist_ok=True)
    body = (json.dumps(receipt, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")
    output.write_bytes(body)
    print(json.dumps({
        "status": "COMPLETED",
        "executionId": context["executionId"],
        "output": str(output.relative_to(ROOT)),
        "receiptSha256": hashlib.sha256(body).hexdigest(),
        "documentCount": len(rows),
        "formalAdmissionGranted": False,
        "scoringAuthorized": False,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
