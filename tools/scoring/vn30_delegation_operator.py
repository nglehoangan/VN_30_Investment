"""Manage owner-signed VN30 delegations using an operator-controlled trust directory."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import re
import stat
import subprocess

from tools.maintenance.campaign_retention import protected
from tools.maintenance.common import atomic_json, canonical_json, digest_json, require_ticker
from tools.scoring.delegated_approval import ISOLATED_COMPANY_OPERATIONS, ISOLATED_RESEARCH_ACCEPT, OPERATIONS, SCOPE, instant, require, verify_signature

IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}")
REVOCATION = "vn30-owner-delegation-revocation-v1"


def read(path):
    return json.loads(path.read_text())


def envelope(payload, private_key):
    # The operator supplies a pre-existing key. This tool never generates or stores one.
    repository = Path(__file__).resolve().parents[2]
    require(not protected(repository, private_key), "PRIVATE_KEY_OUTSIDE_RETAINED_CAMPAIGN_REQUIRED")
    signed = subprocess.run(
        ["/usr/bin/openssl", "dgst", "-sha256", "-sign", str(private_key)],
        input=canonical_json(payload).encode(), stdout=subprocess.PIPE, check=True,
    ).stdout
    return {"payload": payload, "sha256": digest_json(payload), "signature": signed.hex()}


def qualify(payload):
    require(payload["contract"] == "vn30-owner-delegation-v1", "DELEGATION_CONTRACT")
    require(IDENTIFIER.fullmatch(payload["id"]), "INVALID_DELEGATION_ID")
    for field in ("executor", "ownerAuthorizationReference", "acceptanceCriteriaVersion"):
        require(isinstance(payload[field], str) and payload[field].strip(), "DELEGATION_METADATA_REQUIRED")
    scope = payload["scope"]
    require(set(scope) == set(SCOPE), "EXACT_DELEGATION_SCOPE_REQUIRED")
    require(require_ticker(scope["ticker"]) == scope["ticker"], "INVALID_TICKER_SCOPE")
    require(all(isinstance(scope[key], str) and scope[key].strip() for key in SCOPE if key != "universe"),
            "INCOMPLETE_SCOPE")
    require(datetime.strptime(scope["cutoff"], "%Y-%m-%d").date().isoformat() == scope["cutoff"],
            "INVALID_CUTOFF")
    require(isinstance(scope["universe"], dict) and bool(scope["universe"].get("version")),
            "PINNED_UNIVERSE_REQUIRED")
    for field in ("allowedOperations", "forbiddenOperations", "methodologyVersions"):
        values = payload[field]
        require(isinstance(values, list) and all(isinstance(v, str) and v.strip() for v in values)
                and len(values) == len(set(values)), "INVALID_DELEGATION_LIST")
    allowed, forbidden = set(payload["allowedOperations"]), set(payload["forbiddenOperations"])
    require(bool(allowed) and allowed <= OPERATIONS and not allowed & forbidden, "UNSUPPORTED_OR_CONFLICTING_OPERATION")
    if ISOLATED_RESEARCH_ACCEPT in allowed:
        require(scope["environment"] == "ISOLATED_FIXTURE" and allowed == {ISOLATED_RESEARCH_ACCEPT},
                "ISOLATED_RESEARCH_OPERATION_SCOPE_REQUIRED")
    if allowed & ISOLATED_COMPANY_OPERATIONS:
        require(scope["environment"] == "ISOLATED_FIXTURE" and allowed <= ISOLATED_COMPANY_OPERATIONS,
                "ISOLATED_COMPANY_OPERATION_SCOPE_REQUIRED")
    require(payload["methodologyVersions"] and payload["revoked"] is False, "INVALID_GRANT_POLICY")
    require(type(payload["maximumRetries"]) is int and 0 <= payload["maximumRetries"] <= 2, "RETRY_LIMIT")
    require(payload["materialChangePolicy"] == "EXACT_SUBJECT_REVALIDATION_REQUIRED", "MATERIAL_CHANGE_POLICY")
    require(instant(payload["validFrom"]) < instant(payload["expiresAt"]), "INVALID_VALIDITY_PERIOD")


class OperatorStore:
    def __init__(self, directory):
        self.directory = Path(directory).resolve(strict=True)
        mode = stat.S_IMODE(self.directory.stat().st_mode)
        require(self.directory.is_dir() and not mode & 0o022, "OPERATOR_STORE_MUST_NOT_BE_GROUP_OR_WORLD_WRITABLE")
        self.key = self.directory / "owner-public.pem"
        require(self.key.is_file() and not self.key.is_symlink()
                and not stat.S_IMODE(self.key.stat().st_mode) & 0o022, "OPERATOR_PUBLIC_KEY_REQUIRED")

    def path(self, identity, kind):
        require(isinstance(identity, str) and IDENTIFIER.fullmatch(identity), "INVALID_DELEGATION_ID")
        path = self.directory / f"{identity}.{kind}.json"
        require(not path.is_symlink(), "OPERATOR_RECORD_PATH_ALIAS")
        return path

    @contextmanager
    def lock(self):
        path = self.directory / ".operator.lock"
        require(not path.is_symlink(), "OPERATOR_LOCK_PATH_ALIAS")
        with path.open("a") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            yield

    def verify(self, signed):
        payload = signed["payload"]
        require(signed["sha256"] == digest_json(payload), "DELEGATION_HASH_MISMATCH")
        verify_signature(self.key, payload, signed["signature"])
        return payload

    def load(self, identity):
        signed = read(self.path(identity, "delegation"))
        payload = self.verify(signed)
        qualify(payload)
        require(payload["id"] == identity, "DELEGATION_ID_MISMATCH")
        return signed

    def revoked(self, identity, parent_hash):
        signed = self.load(identity)
        require(signed["sha256"] == parent_hash, "DELEGATION_HASH_MISMATCH")
        path = self.path(identity, "revocation")
        if not path.exists():
            return False
        record = self.verify(read(path))
        require(record["contract"] == REVOCATION and record["id"] == identity
                and record["delegationHash"] == parent_hash, "REVOCATION_SCOPE_MISMATCH")
        instant(record["revokedAt"])
        return True

    def inspect(self, identity):
        signed = self.load(identity)
        payload = signed["payload"]
        now = datetime.now(timezone.utc)
        status = "ACTIVE"
        if self.revoked(identity, signed["sha256"]):
            status = "REVOKED"
        elif now >= instant(payload["expiresAt"]):
            status = "EXPIRED"
        elif now < instant(payload["validFrom"]):
            status = "NOT_YET_ACTIVE"
        allowed = frozenset(payload["allowedOperations"]) if status == "ACTIVE" else frozenset()
        return {"id": identity, "status": status, "sha256": signed["sha256"], "payload": payload,
                "allowed": sorted(allowed),
                "rejected": {op: status if status != "ACTIVE" else "NOT_IN_SIGNED_SCOPE"
                             for op in sorted((OPERATIONS | set(payload["forbiddenOperations"])) - allowed)}}

    def issue(self, payload, private_key):
        qualify(payload)
        signed = envelope(payload, private_key)
        self.verify(signed)
        with self.lock():
            path = self.path(payload["id"], "delegation")
            require(not path.exists(), "DELEGATION_ID_ALREADY_ISSUED")
            atomic_json(path, signed, immutable=True)
        return self.inspect(payload["id"])

    def revoke(self, identity, private_key, reason):
        require(bool(reason.strip()), "REVOCATION_REASON_REQUIRED")
        with self.lock():
            signed = self.load(identity)
            if self.revoked(identity, signed["sha256"]):
                return self.inspect(identity)
            payload = {"contract": REVOCATION, "id": identity, "delegationHash": signed["sha256"],
                       "revokedAt": datetime.now(timezone.utc).isoformat(), "reason": reason}
            record = envelope(payload, private_key)
            self.verify(record)
            atomic_json(self.path(identity, "revocation"), record, immutable=True)
        return self.inspect(identity)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    issue = commands.add_parser("issue")
    issue.add_argument("--payload", required=True, type=Path)
    issue.add_argument("--key", required=True, type=Path)
    for name in ("inspect", "verify"):
        command = commands.add_parser(name)
        command.add_argument("--id", required=True)
        command.add_argument("--operation")
    commands.add_parser("list")
    revoke = commands.add_parser("revoke")
    revoke.add_argument("--id", required=True)
    revoke.add_argument("--key", required=True, type=Path)
    revoke.add_argument("--reason", required=True)
    args = parser.parse_args()
    try:
        store = OperatorStore(args.store)
        if args.command == "issue":
            result = store.issue(read(args.payload), args.key)
        elif args.command == "revoke":
            result = store.revoke(args.id, args.key, args.reason)
        elif args.command == "list":
            records = [store.inspect(path.name.removesuffix(".delegation.json"))
                       for path in sorted(store.directory.glob("*.delegation.json"))]
            result = [row for row in records if row["status"] == "ACTIVE"]
        else:
            result = store.inspect(args.id)
            if args.operation:
                permitted = args.operation in result["allowed"]
                result["operationDecision"] = {
                    "operation": args.operation, "permitted": permitted,
                    "reason": "IN_SIGNED_ACTIVE_SCOPE" if permitted else
                    result["rejected"].get(args.operation, "UNSUPPORTED_OPERATION"),
                }
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return int(args.command == "verify" and (result["status"] != "ACTIVE"
                   or not result.get("operationDecision", {}).get("permitted", True)))
    except (KeyError, ValueError, OSError, TypeError, subprocess.SubprocessError) as error:
        print(json.dumps({"status": "REJECTED", "reason": str(error)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
