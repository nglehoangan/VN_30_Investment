// Non-dispatching macOS qualification boundary. Never load repository code.
import Foundation
import CryptoKit
import Security
import IOKit

enum Failure: Error { case denied }
func check(_ ok: Bool) throws { if !ok { throw Failure.denied } }
func sha(_ bytes: Data) -> String {
    SHA256.hash(data: bytes).map { String(format:"%02x", $0) }.joined()
}
let base = "/Library/Application Support/VN30/H3-Q1"
let machinePin = "24d4e794dfbeab7268c417b00e0e2ffd63a6c0985424c903d592ed9d209c58a4"
let ownerPin = "e7c12938eaf43333f45de3f09347c15cd0d3708c3ebb22ec9147d0f3c6cca542"
let executor = "d72c3c3c47d1d6bc4178592b5d1376c1a4d98f5d"

func host() throws {
    let service = IOServiceGetMatchingService(kIOMainPortDefault, IOServiceMatching("IOPlatformExpertDevice"))
    try check(service != 0)
    defer { IOObjectRelease(service) }
    let uuid = IORegistryEntryCreateCFProperty(service, "IOPlatformUUID" as CFString, kCFAllocatorDefault, 0)
    guard let value = uuid?.takeRetainedValue() as? String else { throw Failure.denied }
    try check(sha(Data(value.utf8)) == machinePin)
}

// Only the service's accepted socket is eligible. Never accept a PID or token from a request.
func codexPeer(_ socket: Int32) throws {
    try host()
    var token = audit_token_t()
    var size = socklen_t(MemoryLayout.size(ofValue: token))
    try check(getsockopt(socket, SOL_LOCAL, LOCAL_PEERTOKEN, &token, &size) == 0 &&
              size == MemoryLayout<audit_token_t>.size && token.val.1 == 501 && token.val.3 == 501)
    let audit = withUnsafeBytes(of: token) { Data($0) }
    var code: SecCode?
    var requirement: SecRequirement?
    let rule = "anchor apple generic and identifier \"codex\" and certificate leaf[subject.OU] = \"2DC432GLL2\" and cdhash H\"" + executor + "\""
    try check(SecRequirementCreateWithString(rule as CFString, [], &requirement) == errSecSuccess)
    try check(SecCodeCopyGuestWithAttributes(nil, [kSecGuestAttributeAudit:audit] as CFDictionary, [], &code) == errSecSuccess)
    guard let live = code, let required = requirement else { throw Failure.denied }
    try check(SecCodeCheckValidity(live, [], required) == errSecSuccess)
}

func frame(_ fields:[String]) -> Data {
    Data(fields.map { String($0.utf8.count) + ":" + $0 }.joined().utf8)
}
struct Scope {
    let operation, subject, evidence, runtime, checkpoint, nonce: String
    let start, end: Int64
    func message(_ role:String, now:Int64) throws -> Data {
        try check(["PERSONAL_OPERATOR_DISCOVERY","REGISTER_EXACT_RESEARCH_PREFLIGHT_PINS",
                   "AUTHORIZE_EXACT_ISOLATED_RESEARCH","ATTEST_INDEPENDENT_ANALYTICAL_REVIEW"].contains(operation))
        for hex in [subject,evidence,runtime,checkpoint,nonce] {
            try check(hex.utf8.count == 64 && hex.utf8.allSatisfy { (48...57).contains($0) || (97...102).contains($0) })
        }
        try check(start >= 0 && start <= now && now < end && end - start <= 300)
        return frame(["H3-QUALIFICATION-ONLY-v1",role,machinePin,"501","codex",executor,
                      operation,subject,evidence,runtime,checkpoint,nonce,String(start),String(end)])
    }
}

// No reviewer key is provisioned. A protected policy must supply the review pin,
// revocation state and expected scope. No request parser or signing path.
struct Proof {
    let key, signature: Data
    func verify(_ pin:String, _ message:Data) throws {
        try check(key.count == 65 && sha(key) == pin)
        let publicKey = try P256.Signing.PublicKey(x963Representation:key)
        let sig = try P256.Signing.ECDSASignature(derRepresentation:signature)
        try check(publicKey.isValidSignature(sig, for:message))
    }
}
func verifyEvidence(_ scope:Scope, _ owner:Proof, _ reviewer:Proof,
                    trustedReviewer:String, revoked:Set<String>) throws {
    let now = Int64(Date().timeIntervalSince1970)
    try check(trustedReviewer != ownerPin && revoked.isDisjoint(with:[ownerPin,trustedReviewer,scope.nonce]))
    try owner.verify(ownerPin, scope.message("owner",now:now))
    try reviewer.verify(trustedReviewer, scope.message("reviewer",now:now))
}

func protectedBytes(_ path:String, _ pin:String) throws {
    var current = ""
    for component in path.split(separator:"/") {
        current += "/" + component
        // Reject even a mode-clean path writable through an ACL by the operator.
        try check(getuid() == 501 && geteuid() == 501 && access(current, W_OK) != 0 && errno == EACCES)
        var s = stat()
        try check(lstat(current,&s) == 0 && s.st_uid == 0 && s.st_mode & 0o022 == 0 &&
                  s.st_mode & S_IFMT == (current == path ? S_IFREG : S_IFDIR))
    }
    let bytes = try Data(contentsOf:URL(fileURLWithPath:path))
    try check(sha(bytes) == pin)
}
