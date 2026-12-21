# UTO-H2 isolated implementation status

Status: **NOT ACCEPTED; NO OPERATIONAL AUTHORITY**. This package is a
non-dispatching contract-validation prototype, not an enrolled operator,
authenticated host, release, grant, or production activation.

## Owner decision

`OWNER_DECISION_SUBJECT.json` preserves the approved canonical H1 bytes:
SHA-256 `9278a53eb949194691b0c4b3c0ee186983659d30f147ae2a6d802944e351864f`.
It authorizes isolated design and implementation only, not activation.

## Implementation and limits

`tools/scoring/vn30_uto_h2.py` adds separate versioned fixture contracts and
explicit route selection; the RSA route delegates to the legacy resolver and
does not fall back on failure. The personal route requires exact fixture
approval scope, host/provider/executor, issuer and cutoff, subject, pins,
validity and revocation. It rechecks fixture approval and checkpoint anchor.

| Operation | Isolated prototype behavior | Does not do |
|---|---|---|
| PERSONAL_OPERATOR_DISCOVERY | Validates identity and queries native research references. | Enroll an operator. |
| REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS | Validates the native SG-01 candidate and an accepting owner-attested review. | Register pins or supersede native signatures. |
| AUTHORIZE_EXACT_ISOLATED_RESEARCH | Invokes native WR01 intake and compares the complete binding. | Grant authority or dispatch research. |
| ATTEST_INDEPENDENT_ANALYTICAL_REVIEW | Validates review data and reports its actual disposition and `OWNER_ATTESTED` provenance. | Establish a reviewer signature or issue an attestation. |

Every successful personal result explicitly denies authority, dispatch and
production, and reports host authentication, review-origin authentication,
executable-integrity qualification and replay protection as false. The
caller-injected host and its owner, reviewer-source, evidence
and checkpoint callbacks are **not a qualified security boundary**. Passing
fixture data does not authenticate a human, original reviewer or actual host;
different names or AI providers do not prove independent control. The
prototype does not yet supply a trusted launcher, qualified review evidence
store, host credential, source policy or protected monotonic checkpoint.
In particular, its mandatory fixture pin set and caller-provided hashes do not
cover the complete dependency closure, execute before imports, or establish
an independently qualified executable identity. Native dual-signature, source, authority,
methodology, review, production and publication requirements remain in force.

## Validation

- `py -3.13 -m unittest tests.unit.test_vn30_uto_h2 -v` with
  `PYTHONPATH=tools\scoring;skills\vn30-rollout-orchestrator\scripts;.`
  passed 18 tests. They use mock owner/reviewer/host/checkpoint boundaries;
  the WR01 happy path mocks native intake. They are not platform acceptance
  or proof of authentic review, secure key custody, or rollback resistance.
- The native SG-01 candidate reproduced
  `f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8`.
  The original SG-01 release's signatures and native gates are unchanged.
- Real native WR01 intake fails closed with `SOURCE_PATH_ESCAPE_OR_MISSING`.
  The retained freeze references the missing
  `outputs/vn30-rollout/acceptance/vcb-2026-11-30/VCB_Q3_MAPPING_20261221.json`.
  The expected SHA-256 is
  `cd8618cc8655dc4ce8940d57b493f8b0dda4e2ab2cc441691faf8b540df8d5af`.
  The mapping and original freeze-candidate pointer are absent; 12,889 Git
  blobs up to 2 MB were scanned without a match. Their absence prevents
  establishing the mapping's exact original source from retained bytes.
  No mapping, grant or scoring result was invented.
- Pylance syntax checks passed for the new module and tests. Its module
  diagnostics report `reportMissingImports` for the existing `control`
  module; the isolated test command resolves it through the documented
  `PYTHONPATH`.
- Ten scoped artifacts match their Git index bytes and have `text: unset`.
  Seven recovered copies also match the working tree. With the three H2
  reviewed artifacts added, Windows `checkout-index` checks passed 13/13 with
  `core.autocrlf` both true and false. The latter is not a macOS checkout.
  No actual macOS host acceptance or full historical scoring replay is claimed.
- The ten approved tracked artifacts show no content diff; no economic
  methodology, scoring or publication record was intentionally modified.
  This is not a substitute for a complete historical replay.

## Independent review

A separately attributable AI reviewer examined the isolated branch.
The review found the native `pinned` helper accepts canonicalized line
endings. The fixture now additionally compares the returned raw bytes to each
requested hash; this is still not an independently anchored, pre-execution
integrity check. The implementation snapshots request inputs, validates the
identity shape and recognized platform, rejects missing/duplicate fixture pins,
returns `ISOLATED_FIXTURE_ONLY`, and reports its unqualified controls as false.

The final independent re-review classified H2-01 as
`CONTAINED_ISOLATED_ONLY`, H2-02 and H2-03 as
`BLOCKED_PENDING_OPERATIONAL_QUALIFICATION`, and H2-04 as
`CLOSED_AND_VERIFIED`. The final review is recorded in
`H2_INDEPENDENT_REREVIEW.md`. None of these findings grants authority; H2
remains unaccepted.

## Migration, rollback and H3

The prototype is additive and is not wired into the live resolver. The
existing RSA and qualified Personal Owner paths remain unchanged. Operational
migration and rollback have not been tested or approved; retaining or omitting
this isolated module does not alter historical authorizations.

Before any H3 activation, independently qualify actual macOS and Windows
credential, host, executor, provider, protected launcher and source/executable
pins; authenticate exact original reviewer evidence and the human Owner
authorization; establish and test same-user tampering protections, protected
anti-rollback, revocation, replay and resume; complete native source and
authority checks; obtain independent technical review and the exact separate
Owner approval required for a complete activation subject. The existing macOS
P-256 operation set does not automatically authorize H2 operations, and no
qualified Windows Personal Owner credential is assumed. Do not generate or
enroll a trust anchor under H2.

No complete future activation subject is presently eligible: host identity,
qualified implementation, reviewed evidence and enrollment bindings are not
established. Do not sign or approve a placeholder. The scoped qualification
requirements and candidate source hashes are in
`H3_QUALIFICATION_PREPARATION.md`.

## VCB continuation and next commands

Preserve the SG-01 subject, WR01 freeze, existing historical records and
publications. Restore or locate the exact already-authoritative missing mapping
only with verified provenance and approved hash; do not overwrite conflicts.
After that dependency changes, rerun native intake:

```powershell
$env:PYTHONPATH='tools\scoring;skills\vn30-rollout-orchestrator\scripts;.'
py -3.13 -c "from tools.scoring import vn30_uto as u; p=u.read(u.ROOT / 'docs/maintenance/uto-v1/wr01-VCB-2026-11-30.subject.json'); v,i=u.identity('VCB','2026-11-30',u.sg01.SCOPE[-1]); print(u.intake(v,i,p))"
```

The retained WR01 binding is not an issuer grant; the historical isolated grant
does not authorize its successor. Preserve the Codex analyst assignment and
do not execute it as GitHub Copilot. Further work needs qualified review,
host enrollment, complete exact successor authority and its required human
authorization before any eligible execution. No new grant was issued.

For the earlier H2 implementation turn, at 10:11:58 UTC on 2026-12-21, the local usage log recorded 52 model-usage
events for this H2 turn: 5,509,841 input tokens, 37,472 output tokens and
5,268,124 cache-read tokens. The first recorded event was at 09:25:00 UTC,
about 46 minutes 58 seconds earlier, including time waiting for user input.
These are a partial snapshot, not final totals, and are not a count of tool
calls; the latter is unavailable.

For the H2 remediation turn, the partial local log snapshot at 10:24:31 UTC
recorded 48 model-usage events, 5,838,511 input tokens, 43,894 output tokens
and 5,678,804 cache-read tokens. Its first event was at 10:16:29 UTC, about
8 minutes 2 seconds earlier. The log includes the AI reviewer context. These
are not final totals or tool-call counts; the latter are unavailable.
