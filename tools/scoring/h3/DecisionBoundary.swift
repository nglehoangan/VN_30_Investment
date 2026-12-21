// Isolated, non-exported protocol core. No listener, policy loader, signer or worker.
import Foundation
import CryptoKit

struct WitnessView: Equatable {
    let stream, generation, head, revocationDigest, policyDigest: String
    let sequence, revision: UInt64
}

struct Intent {
    let view: WitnessView
    let nonce, commitment: String
    let issued, expires: Int64
}

// Constructed by the service for one accepted connection, never decoded from caller bytes.
final class DecisionSession {
    private let socket: Int32
    private let challenge: String
    private let view: WitnessView
    private let policy: Q2Policy
    private let lock = NSLock()
    private var closed = false

    init(accepted: Int32, trusted: Q2Policy, snapshot: WitnessView) throws {
        try verifyQ2Host()
        try codexPeer(accepted)
        // Borrowed socket must stay private to the owner of this session.
        socket = accepted
        policy = trusted
        view = snapshot
        challenge = sha(SymmetricKey(size:.bits256).withUnsafeBytes { Data($0) })
    }

    // Canonical policy projection. The eventual loader must also verify provenance.
    static func policyBytes(_ policy: Q2Policy) throws -> Data {
        let r = policy.expected
        let request = frame([r.machine,r.account,r.provider,r.executorHash,r.operation,r.purpose,
            r.ticker,r.cutoff,r.securityID,r.subject,r.evidence,r.runtime,r.sourcePolicy,r.methodology,
            r.checkpoint,r.nonce,r.analyst,r.analystContext,r.reviewer,r.reviewerContext,r.source,
            r.decisionHash,String(r.issued),String(r.received),String(r.start),String(r.end)])
        let revocations = try revocationDigest(policy.revoked)
        return frame(["H3-POLICY-v1",sha(request),sha(frame(policy.activeIDs)),revocations,String(policy.freshUntil)])
    }

    static func transcript(policy: Q2Policy, view: WitnessView, connection: String,
                           original: Data, evidence: Data, subject: Data, now: Int64) throws -> Data {
        let policyDigest = try sha(policyBytes(policy))
        try check(view.policyDigest == policyDigest)
        let r = policy.expected
        let inner = try policy.challenge(r,original:original,evidence:evidence,subject:subject,now:now)
        let digest = try revocationDigest(policy.revoked)
        try check(view.head == r.checkpoint && view.revocationDigest == digest &&
                  view.stream == "vn30-h3-macos-codex-v1" && !view.generation.isEmpty)
        for v in [view.policyDigest,view.generation,connection] {
            try check(v.range(of:#"\A[0-9a-f]{64}\z"#,options:.regularExpression) != nil)
        }
        try check(policy.revoked.isDisjoint(with:[r.analystContext,r.subject,r.evidence,
                  r.methodology,r.sourcePolicy,r.securityID,executor,view.policyDigest,view.generation]))
        return frame(["H3-Q2-ISOLATED-INTENT-v1",sha(inner),connection,view.stream,view.generation,
                      String(view.sequence),String(view.revision),view.head,digest,view.policyDigest])
    }

    func message(original: Data, evidence: Data, subject: Data) throws -> Data {
        try codexPeer(socket)
        return try Self.transcript(policy:policy,view:view,connection:challenge,original:original,
                                   evidence:evidence,subject:subject,now:Int64(Date().timeIntervalSince1970))
    }

    func finish(original:Data, evidence:Data, subject:Data, proof:Proof) throws -> Intent {
        lock.lock()
        defer { lock.unlock() }
        try check(!closed)
        closed = true
        let bytes = try message(original:original,evidence:evidence,subject:subject)
        try proof.verify(ownerPin,bytes)
        let r = policy.expected
        return Intent(view:view,nonce:r.nonce,commitment:sha(bytes),issued:r.start,
                      expires:min(r.end,policy.freshUntil))
    }
}

// Reference transition for an independently administered atomic transaction.
// No durability or protection against joint restore is provided by this value.
struct IsolatedJournal {
    private(set) var view: WitnessView
    private var used: [String:String] = [:]
    init(_ initial: WitnessView) { view = initial }

    mutating func step(_ intent:Intent, at now:Int64) throws -> String {
        try check(now >= intent.issued && now < intent.expires &&
                  view.generation == intent.view.generation && view.stream == intent.view.stream &&
                  view.policyDigest == intent.view.policyDigest &&
                  view.revocationDigest == intent.view.revocationDigest && view.revision == intent.view.revision)
        if let previous = used[intent.nonce] {
            try check(previous == intent.commitment)
            return "RECEIPT_ONLY"
        }
        try check(view == intent.view && view.sequence < UInt64.max)
        let next = sha(frame(["H3-HEAD-v1",view.head,intent.commitment,intent.nonce,String(view.sequence + 1)]))
        used[intent.nonce] = intent.commitment
        view = WitnessView(stream:view.stream,generation:view.generation,head:next,
                           revocationDigest:view.revocationDigest,policyDigest:view.policyDigest,
                           sequence:view.sequence + 1,revision:view.revision)
        return "MODEL_ONLY_NO_DISPATCH"
    }
}
