// Q2 qualification adapter. No dispatch or authority resolver.
import Foundation

struct AnalyticalDecision: Codable {
    let contract, author, reviewerContext, subjectSha256, evidenceSha256, disposition, rationale: String
}

struct Q2Request: Equatable {
    let machine, account, provider, executorHash, operation, purpose, ticker, cutoff, securityID: String
    let subject, evidence, runtime, sourcePolicy, methodology, checkpoint, nonce: String
    let analyst, analystContext, reviewer, reviewerContext, source, decisionHash: String
    let issued, received, start, end: Int64
}

struct Q2Policy {
    // Only from a protected host. No policy decoder or caller-controlled fallback.
    let expected: Q2Request
    let activeIDs: [String]
    let revoked: Set<String>
    let freshUntil: Int64

    func challenge(_ r: Q2Request, original: Data, evidence: Data, subject: Data,
                   now: Int64) throws -> Data {
        try check(r == expected && activeIDs == [r.nonce] && freshUntil > now)
        try check(r.machine == machinePin && r.account == "501" && r.provider == "codex"
                  && r.executorHash == executor && r.purpose == "PROSPECTIVE_RESEARCH_QUALIFICATION")
        try check(r.issued > 0 && r.issued <= r.received && r.received <= r.start)
        try check(revoked.isDisjoint(with: [ownerPin, r.nonce, r.decisionHash, r.runtime, r.reviewerContext]))
        try check(!original.isEmpty && !subject.isEmpty && !evidence.isEmpty &&
                  sha(original) == r.decisionHash && sha(subject) == r.subject && sha(evidence) == r.evidence)
        for id in [r.analyst, r.reviewer, r.analystContext, r.reviewerContext, r.source, r.securityID] {
            try check(id.range(of: #"\A[A-Za-z0-9._:/-]{1,256}\z"#, options:.regularExpression) != nil)
        }
        try check(r.analyst.lowercased() != r.reviewer.lowercased() &&
                  r.analystContext.lowercased() != r.reviewerContext.lowercased())
        try check(r.ticker.range(of: #"\A[A-Z]{3}\z"#, options:.regularExpression) != nil &&
                  r.cutoff.range(of: #"\A[0-9]{4}-[0-9]{2}-[0-9]{2}\z"#, options:.regularExpression) != nil)
        let calendar = DateFormatter()
        calendar.locale = Locale(identifier:"en_US_POSIX")
        calendar.timeZone = TimeZone(secondsFromGMT:0)
        calendar.dateFormat = "yyyy-MM-dd"
        calendar.isLenient = false
        guard let day = calendar.date(from:r.cutoff), calendar.string(from:day) == r.cutoff else { throw Failure.denied }
        for pin in [r.sourcePolicy, r.methodology] {
            try check(pin.utf8.count == 64 && pin.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) })
        }
        let decision = try JSONDecoder().decode(AnalyticalDecision.self, from:original)
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.sortedKeys, .withoutEscapingSlashes]
        // Reject duplicate keys and unknown fields. Preserve original bytes unchanged.
        let canonical = try encoder.encode(decision)
        try check(canonical == original && decision.contract == "vn30-independent-analytical-decision-v1" &&
                  decision.author == r.reviewer && decision.reviewerContext == r.reviewerContext &&
                  decision.subjectSha256 == r.subject && decision.evidenceSha256 == r.evidence &&
                  decision.rationale.trimmingCharacters(in:.whitespacesAndNewlines).count >= 20 &&
                  decision.disposition == "ACCEPT")
        let scope = Scope(operation:r.operation, subject:r.subject, evidence:r.evidence, runtime:r.runtime,
                          checkpoint:r.checkpoint, nonce:r.nonce, start:r.start, end:r.end)
        let inner = try scope.message("owner", now:now)
        let revocations = try revocationDigest(revoked)
        return frame(["VN30-H3-Q2-QUALIFICATION-ONLY",sha(inner),revocations,String(freshUntil),r.purpose,r.ticker,r.cutoff,
                      r.securityID,r.sourcePolicy,r.methodology,r.analyst,r.analystContext,
                      r.reviewer,r.reviewerContext,"INDEPENDENT_ANALYTICAL_REVIEWER","OWNER_ATTESTED",
                      r.source,r.decisionHash,String(r.issued),String(r.received)])
    }

    func verify(acceptedSocket:Int32, request:Q2Request, original:Data,
                evidence:Data, subject:Data, owner:Proof) throws {
        try verifyQ2Host()
        try codexPeer(acceptedSocket)
        let message = try challenge(request,original:original,evidence:evidence,subject:subject,
                                    now:Int64(Date().timeIntervalSince1970))
        try owner.verify(ownerPin,message)
        // No positive dispatch path. Credential and policy custody still need acceptance.
    }
}

func verifyQ2Host() throws {
    try host()
    try check(getuid() == 501 && geteuid() == 501)
    try check(ProcessInfo.processInfo.environment == ["PATH":"/usr/bin:/bin","LC_ALL":"C","__CF_USER_TEXT_ENCODING":"0x1F5:0x0:0x0"])
    try protectedBytes(base+"/launcher","d794bc0d8f45669ffc474d12e4e3d91c2db74571165238e660fff8a67db1f0fc")
    try protectedBytes(base+"/probe","142d3f4c38bdea84f2f92d076dd95d9da86dac2da3056b820740d37e80fc39ba")
}

// Shared, sorted ASCII identifiers. Include key, decision, runtime, context and nonce revocations.
func revocationDigest(_ identifiers:Set<String>) throws -> String {
    for id in identifiers {
        try check(id.range(of: #"\A[A-Za-z0-9._:/-]{1,256}\z"#, options:.regularExpression) != nil)
    }
    let encoder = JSONEncoder()
    encoder.outputFormatting = [.withoutEscapingSlashes]
    return sha(try encoder.encode(identifiers.sorted()))
}
