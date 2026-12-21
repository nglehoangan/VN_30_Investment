import Foundation
import Darwin

func denied(_ body:() throws -> Void) throws {
    do { try body() } catch { return }
    throw Failure.denied
}

@main struct Q2Checks {
    static func main() {
        do { try exercise() } catch { print("DENIED",ProcessInfo.processInfo.environment.keys.sorted()); exit(1) }
    }
    static func exercise() throws {
        try verifyQ2Host()
        print("host verified")
        let subject = Data("qualification".utf8), evidence = Data("isolated".utf8)
        let review = AnalyticalDecision(contract:"vn30-independent-analytical-decision-v1",
            author:"Reviewer",reviewerContext:"context-b",subjectSha256:sha(subject),
            evidenceSha256:sha(evidence),disposition:"ACCEPT",rationale:"Only an isolated validation example.")
        let enc = JSONEncoder()
        enc.outputFormatting = [.sortedKeys,.withoutEscapingSlashes]
        let raw = try enc.encode(review)
        func request(_ change:[String:String] = [:]) -> Q2Request {
            Q2Request(machine:change["machine"] ?? machinePin,account:change["uid"] ?? "501",
                      provider:change["provider"] ?? "codex",executorHash:change["executor"] ?? executor,
                      operation:change["operation"] ?? "PERSONAL_OPERATOR_DISCOVERY",
                      purpose:change["purpose"] ?? "PROSPECTIVE_RESEARCH_QUALIFICATION",
                      ticker:change["ticker"] ?? "VCB",cutoff:change["cutoff"] ?? "2026-11-30",securityID:"test",
                      subject:sha(subject),evidence:sha(evidence),runtime:machinePin,sourcePolicy:ownerPin,
                      methodology:ownerPin,checkpoint:String(repeating:"0",count:64),nonce:machinePin,
                      analyst:change["analyst"] ?? "Analyst",analystContext:change["context"] ?? "context-a",
                      reviewer:"Reviewer",reviewerContext:"context-b",source:"test",decisionHash:change["decision"] ?? sha(raw),
                      issued:10,received:20,start:30,end:60)
        }
        let r = request()
        func policy(_ expected:Q2Request, _ ids:[String] = [machinePin], _ revoked:Set<String> = []) -> Q2Policy {
            Q2Policy(expected:expected,activeIDs:ids,revoked:revoked,freshUntil:100)
        }
        let p = policy(r)
        _ = try p.challenge(r,original:raw,evidence:evidence,subject:subject,now:40)
        for key in ["machine","uid","executor","provider","operation","purpose","ticker","cutoff"] {
            try denied { _ = try p.challenge(request([key:"PUBLISH"]),original:raw,evidence:evidence,subject:subject,now:40) }
        }
        for wrong in [request(["cutoff":"2026-02-30"]),request(["analyst":"reviewer"]),request(["context":"CONTEXT-B"]),request(["operation":"PUBLISH"])] {
            try denied { _ = try policy(wrong).challenge(wrong,original:raw,evidence:evidence,subject:subject,now:40) }
        }
        for other in [policy(r,[]),policy(r,[machinePin,machinePin]),policy(r,[machinePin],[ownerPin])] {
            try denied { _ = try other.challenge(r,original:raw,evidence:evidence,subject:subject,now:40) }
        }
        for tick:Int64 in [29,60,100] {
            try denied { _ = try p.challenge(r,original:raw,evidence:evidence,subject:subject,now:tick) }
        }
        try denied { _ = try p.challenge(r,original:raw,evidence:evidence,subject:evidence,now:40) }
        try denied { _ = try p.challenge(r,original:subject,evidence:evidence,subject:subject,now:40) }
        let reject = Data(String(decoding:raw,as:UTF8.self).replacingOccurrences(of:"ACCEPT",with:"REJECT").utf8)
        let negative = request(["decision":sha(reject)])
        try denied { _ = try policy(negative).challenge(negative,original:reject,evidence:evidence,subject:subject,now:40) }
        var pair = [Int32](repeating:0,count:2)
        try check(socketpair(AF_UNIX, SOCK_STREAM, 0, &pair) == 0)
        defer { close(pair[0]); close(pair[1]) }
        try denied { try codexPeer(pair[0]) }
        print("Mac host and installed Q1 pins verified. Synthetic challenge and negative tests passed.")
        let args = CommandLine.arguments
        try check(args.count == 4)
        func read(_ i:Int) throws -> Data { try Data(contentsOf:URL(fileURLWithPath:args[i])) }
        let proof = try Proof(key:read(1),signature:read(2))
        try proof.verify(ownerPin,read(3))
        let challenge = try p.challenge(r,original:raw,evidence:evidence,subject:subject,now:40)
        try denied { try proof.verify(ownerPin,challenge) }
        let sample:Set<String> = ["context/a", "revoked:7"]
        let isolated = policy(r,[machinePin],sample)
        let vector = try isolated.challenge(r,original:raw,evidence:evidence,subject:subject,now:40)
        print("TEST_VECTOR",try revocationDigest(sample),sha(vector),vector.base64EncodedString())
        print("Historical public proof valid. Q2 reuse rejected. NO_DISPATCH")
    }
}
