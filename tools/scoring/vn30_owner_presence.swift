// Narrow macOS credential bridge. Never falls back to a software key.
import CryptoKit
import Foundation
import LocalAuthentication
import Security

enum CredentialError: Error {
    case unsupported
    case invalidArguments
    case presenceUnavailable
    case invalidSignature
}

func input(_ path: String) throws -> Data {
    try Data(contentsOf: URL(fileURLWithPath: path))
}

func save(_ data: Data, _ path: String) throws {
    try data.write(to: URL(fileURLWithPath: path), options: .withoutOverwriting)
}

func presenceContext() throws -> LAContext {
    let context = LAContext()
    context.localizedReason = "Authorize the exact VN30 Personal Owner subject displayed in Terminal."
    context.touchIDAuthenticationAllowableReuseDuration = 0
    guard context.canEvaluatePolicy(.deviceOwnerAuthentication, error: nil) else {
        throw CredentialError.presenceUnavailable
    }
    return context
}

func run(_ args: [String]) throws {
    switch args.first {
    case "probe" where args.count == 1:
        let context = LAContext()
        var error: NSError?
        let available = context.canEvaluatePolicy(.deviceOwnerAuthentication, error: &error)
        let result: [String: Any] = [
            "secureEnclave": SecureEnclave.isAvailable,
            "deviceOwnerAuthentication": available,
            "error": error?.localizedDescription as Any? ?? NSNull(),
        ]
        print(String(decoding: try JSONSerialization.data(withJSONObject: result, options: [.sortedKeys]), as: UTF8.self))
    case "generate" where args.count == 3:
        guard SecureEnclave.isAvailable else { throw CredentialError.unsupported }
        let context = try presenceContext()
        guard let control = SecAccessControlCreateWithFlags(
            nil, kSecAttrAccessibleWhenUnlockedThisDeviceOnly, [.privateKeyUsage, .userPresence], nil
        ) else { throw CredentialError.unsupported }
        let key = try SecureEnclave.P256.Signing.PrivateKey(accessControl: control, authenticationContext: context)
        try save(key.dataRepresentation, args[1])
        try save(key.publicKey.x963Representation, args[2])
    case "sign" where args.count == 4:
        let context = try presenceContext()
        let key = try SecureEnclave.P256.Signing.PrivateKey(dataRepresentation: input(args[1]), authenticationContext: context)
        let signature = try key.signature(for: input(args[2]))
        try save(signature.derRepresentation, args[3])
    case "verify" where args.count == 4:
        let key = try P256.Signing.PublicKey(x963Representation: input(args[1]))
        let signature = try P256.Signing.ECDSASignature(derRepresentation: input(args[3]))
        guard try key.isValidSignature(signature, for: input(args[2])) else { throw CredentialError.invalidSignature }
    default:
        throw CredentialError.invalidArguments
    }
}

do {
    try run(Array(CommandLine.arguments.dropFirst()))
} catch {
    FileHandle.standardError.write(Data("\(error)\n".utf8))
    exit(1)
}
