# macOS Codex handoff: UTO-H2

The repository revision containing this file is the handoff unit. Verify the
revision communicated by the Windows operator before reading this file:

```sh
git status --short
git log -1 --format='%H'
git show HEAD:docs/maintenance/uto-v1/h2-isolated/MACOS_HANDOFF.md
```

If that revision is not present locally, stop until it is transferred through
the Owner's authorized repository synchronization process. Preserve any
unrelated local modifications. Do not assume a detached or older checkout is
the handoff revision.

Read `H2_STATUS.md`, `H2_INDEPENDENT_REREVIEW.md` and
`H3_QUALIFICATION_PREPARATION.md` in this directory. The approved H1 decision
is `OWNER_DECISION_SUBJECT.json`, SHA-256
`9278a53eb949194691b0c4b3c0ee186983659d30f147ae2a6d802944e351864f`.
The isolated implementation and Windows test evidence are already retained;
do not repeat implementation or tests unless an input changes.

Continue only platform-specific H3 qualification that is authorized and
feasible. Existing Secure Enclave Personal Owner credentials and operations
do not automatically authorize H2, and P-256 is not RSA authorization. Do not
enroll a new key, trust anchor, operator or production credential; do not
activate a route or issue a grant. Preserve existing publications, historical
authority, the approved SG-01 subject and WR01 freeze.

VCB WR01 native intake is blocked on the missing exact Q3 mapping identified
in the H3 preparation. Do not reconstruct it or change the freeze. Any later
VCB execution requires its own eligible exact authority and the assigned
analyst; this handoff grants none.
