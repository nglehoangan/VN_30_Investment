import Foundation

func refuses(_ f:() throws -> Void) throws {
    do { try f() } catch { return }
    throw Failure.denied
}
@main struct DecisionChecks {
    static func main() throws {
        let data = Data("isolated".utf8), h = sha(data)
        let review = AnalyticalDecision(contract:"vn30-independent-analytical-decision-v1",
            author:"Review",reviewerContext:"r",subjectSha256:h,evidenceSha256:h,
            disposition:"ACCEPT",rationale:"Isolated protocol test only.")
        let enc = JSONEncoder()
        enc.outputFormatting = [.sortedKeys,.withoutEscapingSlashes]
        let raw = try enc.encode(review)
        let request = Q2Request(machine:machinePin,account:"501",provider:"codex",executorHash:executor,
            operation:"PERSONAL_OPERATOR_DISCOVERY",purpose:"PROSPECTIVE_RESEARCH_QUALIFICATION",
            ticker:"VCB",cutoff:"2026-11-30",securityID:"test",subject:h,evidence:h,runtime:h,
            sourcePolicy:h,methodology:h,checkpoint:h,nonce:h,analyst:"Analyst",analystContext:"a",
            reviewer:"Review",reviewerContext:"r",source:"fixture",decisionHash:sha(raw),
            issued:10,received:11,start:12,end:50)
        let policy = Q2Policy(expected:request,activeIDs:[h],revoked:[],freshUntil:42)
        let pin = try sha(DecisionSession.policyBytes(policy))
        func state(_ revision:UInt64 = 1, _ generation:String = machinePin, head:String? = nil, seq:UInt64 = 0, policyHash:String? = nil, rev:String? = nil) throws -> WitnessView {
            WitnessView(stream:"vn30-h3-macos-codex-v1",generation:generation,head:head ?? h,
                        revocationDigest:try rev ?? revocationDigest([]),policyDigest:policyHash ?? pin,sequence:seq,revision:revision)
        }
        let current = try state()
        func token(_ connection:String) throws -> Intent {
            let bytes = try DecisionSession.transcript(policy:policy,view:current,connection:connection,
                original:raw,evidence:data,subject:data,now:20)
            return Intent(view:current,nonce:h,commitment:sha(bytes),issued:12,expires:42)
        }
        let a = try token(h), b = try token(ownerPin)
        try check(a.commitment != b.commitment)
        var journal = IsolatedJournal(current)
        let first = try journal.step(a,at:20)
        let retry = try journal.step(a,at:21)
        try check(first == "MODEL_ONLY_NO_DISPATCH" && retry == "RECEIPT_ONLY" && journal.view.sequence == 1)
        try refuses { _ = try journal.step(b,at:21) }
        try refuses { _ = try journal.step(a,at:42) }
        var changed = IsolatedJournal(try state(2))
        try refuses { _ = try changed.step(a,at:21) }
        var replaced = IsolatedJournal(try state(1,h))
        try refuses { _ = try replaced.step(a,at:21) }
        try refuses { _ = try token("invalid") }
        try refuses { _ = try DecisionSession.transcript(policy:policy,view:current,connection:h,
            original:Data(),evidence:data,subject:data,now:20) }
        for stale in [try state(head:ownerPin),try state(seq:1),try state(policyHash:h),try state(rev:h)] {
            var old = IsolatedJournal(stale)
            try refuses { _ = try old.step(a,at:20) }
        }
        for bad in [try state(policyHash:h),try state(rev:h),try state(head:ownerPin)] {
            try refuses { _ = try DecisionSession.transcript(policy:policy,view:bad,connection:h,
                original:raw,evidence:data,subject:data,now:20) }
        }
        let substituted = Q2Policy(expected:request,activeIDs:[h],revoked:[],freshUntil:41)
        try refuses { _ = try DecisionSession.transcript(policy:substituted,view:current,connection:h,
            original:raw,evidence:data,subject:data,now:20) }
        print("SESSION_TRANSCRIPT_AND_WITNESS_MODEL_PASS NO_AUTHORITY NO_DISPATCH")
    }
}
