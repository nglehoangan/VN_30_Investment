import Foundation
import LocalAuthentication
import CryptoKit

@main struct Probe {
    static func main() {
        do {
            try check(CommandLine.arguments.count == 1 && getuid() == 501 && geteuid() == 501)
            try host()
            try protectedBytes("/Library/Application Support/VN30/PersonalOwner/vn30_personal_owner.py",
                               "ec23d728c6338ebd1ebd52f0ae0e7e84d0a365094c05830204a504a9c89e59cf")
            try check(SecureEnclave.isAvailable && LAContext().canEvaluatePolicy(.deviceOwnerAuthentication,error:nil))
            print("HOST_PROBE_ONLY NO_AUTHORITY NO_DISPATCH")
        } catch { print("DENIED"); exit(1) }
    }
}
