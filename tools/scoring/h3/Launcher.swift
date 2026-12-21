import Foundation

// One fixed read-only executable under a root-controlled hierarchy.
// No plugin, caller-supplied command, working tree or Python runtime.
@main struct Launcher {
    static func main() {
        do {
            try check(CommandLine.arguments.count == 1 && getuid() == 501 && geteuid() == 501)
            try host()
            let target = base + "/probe"
            try protectedBytes(target,"142d3f4c38bdea84f2f92d076dd95d9da86dac2da3056b820740d37e80fc39ba")
            let child = Process()
            child.executableURL = URL(fileURLWithPath:target)
            child.environment = ["PATH":"/usr/bin:/bin","LC_ALL":"C"]
            child.arguments = []
            child.currentDirectoryURL = URL(fileURLWithPath:"/")
            child.standardInput = FileHandle.nullDevice
            try child.run()
            child.waitUntilExit()
            try check(child.terminationReason == .exit && child.terminationStatus == 0)
        } catch { print("DENIED"); exit(1) }
    }
}
