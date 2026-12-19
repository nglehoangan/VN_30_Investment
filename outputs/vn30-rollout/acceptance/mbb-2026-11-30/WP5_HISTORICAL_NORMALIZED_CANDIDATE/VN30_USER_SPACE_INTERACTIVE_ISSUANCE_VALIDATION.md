# User-space interactive issuance verification

- Approval ID `43eadf57c35444df84001f57bde2171d`.
- Exact subject SHA-256 `c8019bd3a7b2f4cf5b9299006f6842e16edb4150266eb83311f1b00e0aba77e2`.
- Credential public key SHA-256 `e7c12938eaf43333f45de3f09347c15cd0d3708c3ebb22ec9147d0f3c6cca542`.
- Approved 15 December 2026 at 15:51:34 ICT. Expires 31 December 2026 at 23:59:59 ICT.
- The actual local record passed CryptoKit signature verification, public-key pin, Owner UID, Mac binding, executable pins, subject digest, expiry, revocation check and operation scope.
- The managed session could read the approval store but could not create verification scratch files there. Verification used disposable scratch under the managed temporary directory. This did not modify signed bytes, trust checks or the enrolled store.
- Scope is interactive issuance validation under ACTIVATE_PERSONAL_OWNER_USER. A request to consume the same approval for PUBLISH_COMPANY_ASSESSMENT failed with USER_OWNER_OPERATION_OUT_OF_SCOPE.
- This is an actual successful no-administrator approval issuance and verification. It does not register a production successor, issue a snapshot receipt or authorize mutation or publication.
