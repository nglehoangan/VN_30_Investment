"""Start the single local website and restore exact retained ACB runtime assets."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path.home() / "Library/Application Support/VN30/website"
ACB_RELEASE = ROOT / ("docs/fundamental-data-engine/acb-autonomous-production/2026-11-30/"
                      "ACB_CA03_QUALIFIED_RELEASE.json")


def restore_acb_runtime():
    release = json.loads(ACB_RELEASE.read_bytes())
    for item in release["runtimeArtifacts"]:
        target = Path(item["path"])
        if not target.is_relative_to("/private/tmp") or target.resolve() != target:
            raise ValueError("ACB_RUNTIME_PATH")
        data = (RUNTIME / "acb-qualified-assets" / item["sha256"]).read_bytes()
        if sha256(data).hexdigest() != item["sha256"]:
            raise ValueError(f"ACB retained asset failed its release pin: {target.name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            with target.open("xb") as handle:
                handle.write(data)
        except FileExistsError:
            if sha256(target.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError(f"ACB runtime asset differs from its release pin: {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    restore_acb_runtime()
    for ticker in ("ACB", "FPT", "TCB"):
        if not (RUNTIME / "legacy" / ticker).is_dir():
            raise ValueError(f"Missing retained {ticker} verifier")
    node = RUNTIME / "node-v22.23.2"
    os.chdir(ROOT)
    os.environ.update(
        VN30_LEGACY_PUBLICATION_REPLAY="1",
        VN30_TCB_PERSONAL_MAC_HOST=str(RUNTIME.parent / "tcb-personal-mac"),
        NEXT_TELEMETRY_DISABLED="1",
    )
    os.execv(node, [str(node), str(ROOT / "node_modules/next/dist/bin/next"),
                     "dev", "--hostname", "127.0.0.1", "--port", str(args.port)])


if __name__ == "__main__":
    main()
