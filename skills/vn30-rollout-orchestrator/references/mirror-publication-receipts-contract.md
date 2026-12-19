# Vietstock mirror publication receipt contract

## Purpose

Resolve the public availability clock for one VN30 ticker without asking the owner to resend or approve routine mirror acquisition.

## Allowed identities

- exactly one ticker;
- exact cutoff;
- exact universe version;
- exact sector;
- report period end;
- consolidated/separate scope;
- revision label;
- Vietstock listing URL;
- static2 Vietstock PDF URL.

## Output

Contract: `vn30-mirror-publication-receipts-v1`.

Required fields:

- ticker, security ID, sector, cutoff, universe version;
- retrieval UTC;
- listing URL/final URL/HTTP status/page SHA-256;
- `listingPublishedAt`;
- PDF URL/final URL/HTTP status/bytes/SHA-256;
- period, period end, scope and revision;
- explicit mirror-research limitations.

## Authority boundary

The output is source-disclosure preparation only:

- `formalAdmissionGranted=false`
- `scoringAuthorized=false`
- `publicationAuthorized=false`

The existing FR01-FR12 planner may consume it to select a baseline and chronological H1/Q3/final checkpoints. It does not grant formal financial dataset admission or activate a scorer.

## Integrity rules

- no cross-ticker evidence;
- no latest-wins replacement;
- preserve byte variants with separate hashes;
- do not infer publication dates from period end or PDF signature metadata;
- keep missing metadata explicit;
- only `vietstock.vn` listing pages and `static2.vietstock.vn` PDF hosts;
- cleanup temporary bytes after hashes and receipt are retained.
