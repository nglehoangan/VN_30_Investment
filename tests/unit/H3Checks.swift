import Foundation
import Darwin

func deny(_ work:() throws -> Void) throws {
    do { try work() } catch { return }
    throw Failure.denied
}
@main struct Checks {
    static func main() throws {
        try host()
        var pair = [Int32](repeating:0,count:2)
        try check(socketpair(AF_UNIX, SOCK_STREAM, 0, &pair) == 0)
        defer { close(pair[0]); close(pair[1]) }
        try deny { try codexPeer(pair[0]) }
        try deny { try protectedBytes("/tmp/forged", machinePin) }
        try deny { try protectedBytes("/Library/Application Support/VN30/PersonalOwner/vn30_personal_owner.py", machinePin) }
        func scope(_ op:String) -> Scope {
            Scope(operation:op,subject:ownerPin,evidence:machinePin,runtime:ownerPin,
                  checkpoint:machinePin,nonce:ownerPin,start:100,end:200)
        }
        let s = scope("PERSONAL_OPERATOR_DISCOVERY")
        let msg = try s.message("owner",now:150)
        let other = try s.message("reviewer",now:150)
        try check(msg != other)
        try deny { _ = try s.message("owner",now:200) }
        try deny { _ = try s.message("owner",now:99) }
        try deny { _ = try scope("PUBLISH").message("owner",now:150) }
        let proof = Proof(key:Data(),signature:Data())
        try deny { try proof.verify(ownerPin,msg) }
        try deny { try verifyEvidence(s,proof,proof,trustedReviewer:ownerPin,revoked:[]) }
        try deny { try verifyEvidence(s,proof,proof,trustedReviewer:machinePin,revoked:[ownerPin]) }
        print("H3 isolated negative controls passed")
    }
}
