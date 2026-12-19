"""User-space Personal Owner credential and exact-subject approval backend.

This backend makes no production mutation and does not import legacy grants.
An integrating host must configure a separately approved public-key fingerprint.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import TemporaryDirectory
from uuid import uuid4

from tools.maintenance.common import canonical_json
from tools.scoring.vn30_personal_owner import machine, require
from tools.scoring.wp5_bank_host import ROOT, pin

CONTRACT = "vn30-personal-owner-user-approval-v2"
SUBJECT = "vn30-personal-owner-user-exact-subject-v2"
BRIDGE = Path(__file__).with_name("vn30_owner_presence.swift")
STORE = Path.home() / "Library/Application Support/VN30/PersonalOwnerUser"
OPERATIONS = frozenset({
    "ACTIVATE_PERSONAL_OWNER_USER", "ATTEST_CIO_REVIEW", "ACCEPT_CURRENT_SNAPSHOT",
    "ISSUE_CURRENT_SNAPSHOT_RECEIPT", "ADMIT_EFFECTIVE_SCORE", "MATERIALIZE_COMPANY_ASSESSMENT",
    "PUBLISH_COMPANY_ASSESSMENT", "VERIFY_PUBLICATION_READBACK",
})


def digest(data):
    return sha256(data).hexdigest()


def canonical(value):
    return canonical_json(value).encode()


def instant(value):
    result = datetime.fromisoformat(value)
    require(result.utcoffset() is not None, "USER_OWNER_TIMESTAMP")
    return result


def now():
    return datetime.now(timezone.utc)


def check_private(path, directory=False):
    info = path.lstat()
    require(path == path.resolve() and info.st_uid == os.getuid()
            and not info.st_mode & 0o077
            and (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode)),
            "USER_OWNER_STORE_CUSTODY")


def save(path, data):
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "wb") as out:
        out.write(data)
        out.flush()
        os.fsync(out.fileno())


def swift(*args):
    result = subprocess.run(["/usr/bin/swift", str(BRIDGE), *map(str, args)],
                            check=True, capture_output=True, text=True)
    return result.stdout


def enroll(store):
    """Create a proposed credential. Public-key activation is separate."""
    store.mkdir(mode=0o700, parents=True, exist_ok=False)
    check_private(store, directory=True)
    with TemporaryDirectory(dir=store) as scratch:
        key, public = (Path(scratch) / name for name in ("key", "public"))
        swift("generate", key, public)
        save(store / "enclave-key", key.read_bytes())
        save(store / "public-key", public.read_bytes())
    return digest((store / "public-key").read_bytes())


def subject_bytes(raw, expected, at):
    require(digest(raw) == expected, "USER_OWNER_SUBJECT_CHANGED")
    subject = json.loads(raw)
    ops = subject["operations"]
    require(subject["contract"] == SUBJECT and isinstance(ops, list)
            and bool(ops) and len(ops) == len(set(ops)) and set(ops) <= OPERATIONS
            and subject["repository"] == str(ROOT) and subject["ownerUid"] == os.getuid()
            and subject["machine"] == machine() and instant(subject["expiresAt"]) > at
            and subject["historicalPitEligible"] is False and subject["investmentActionability"] is False
            and bool(subject["executablePins"]), "USER_OWNER_SUBJECT_SCOPE")
    for item in subject["executablePins"]:
        pin(ROOT, item)
    return subject


def public_key(store, fingerprint):
    check_private(store, directory=True)
    path = store / "public-key"
    check_private(path)
    raw = path.read_bytes()
    require(digest(raw) == fingerprint, "USER_OWNER_PUBLIC_KEY_PIN")
    return raw


def signed_record(store, payload):
    key = store / "enclave-key"
    check_private(key)
    with TemporaryDirectory(dir=store) as scratch:
        body, signature = (Path(scratch) / name for name in ("body", "signature"))
        save(body, canonical(payload))
        swift("sign", key, body, signature)
        return {"payload": payload, "signature": signature.read_bytes().hex()}


def verify_record(store, path, fingerprint):
    key = public_key(store, fingerprint)
    check_private(path)
    record = json.loads(path.read_bytes())
    require(set(record) == {"payload", "signature"}, "USER_OWNER_RECORD_SCHEMA")
    with TemporaryDirectory(dir=store) as scratch:
        body, signature = (Path(scratch) / name for name in ("body", "signature"))
        save(body, canonical(record["payload"]))
        save(signature, bytes.fromhex(record["signature"]))
        public = Path(scratch) / "public"
        save(public, key)
        swift("verify", public, body, signature)
    return record["payload"]


def issue(store, path, expected, fingerprint):
    public_key(store, fingerprint)
    raw = path.read_bytes()
    subject_bytes(raw, expected, now())
    with open("/dev/tty", "r") as prompt, open("/dev/tty", "w") as display:
        display.write(raw.decode() + f"\nType APPROVE {expected} to confirm these exact bytes: ")
        display.flush()
        require(prompt.readline().strip() == f"APPROVE {expected}", "USER_OWNER_CONFIRMATION_DECLINED")
    issued = now()
    subject = subject_bytes(path.read_bytes(), expected, issued)
    approval_id = uuid4().hex
    payload = {"contract": CONTRACT, "approvalId": approval_id, "approvedAt": issued.isoformat(),
               "subjectSha256": expected, "subject": subject, "publicKeySha256": fingerprint}
    record = signed_record(store, payload)
    require(now() < instant(subject["expiresAt"]), "USER_OWNER_EXPIRED")
    save(store / f"{approval_id}.json", canonical(record))
    return approval_id


def load_approval(store, approval_id, path, operation, fingerprint):
    require(re.fullmatch(r"[a-f0-9]{32}", approval_id) is not None, "USER_OWNER_APPROVAL_ID")
    payload = verify_record(store, store / f"{approval_id}.json", fingerprint)
    at = now()
    revocation = store / f"{approval_id}.revoked.json"
    if os.path.lexists(revocation):
        record = verify_record(store, revocation, fingerprint)
        require(record["approvalId"] == approval_id and record["contract"] == CONTRACT + "/revocation"
                and record["subjectSha256"] == payload["subjectSha256"], "USER_OWNER_REVOCATION_SCOPE")
        raise ValueError("USER_OWNER_REVOKED")
    subject = subject_bytes(path.read_bytes(), payload["subjectSha256"], at)
    require(payload["contract"] == CONTRACT and payload["approvalId"] == approval_id
            and payload["publicKeySha256"] == fingerprint and payload["subject"] == subject
            and instant(payload["approvedAt"]) <= at and operation in subject["operations"],
            "USER_OWNER_OPERATION_OUT_OF_SCOPE")
    return payload


def revoke(store, approval_id, path, operation, fingerprint):
    payload = load_approval(store, approval_id, path, operation, fingerprint)
    revocation = {"contract": CONTRACT + "/revocation", "approvalId": approval_id,
                  "subjectSha256": payload["subjectSha256"], "revokedAt": now().isoformat()}
    record = signed_record(store, revocation)
    save(store / f"{approval_id}.revoked.json", canonical(record))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--store", type=Path, default=STORE)
    command = parser.add_subparsers(dest="action", required=True)
    command.add_parser("probe")
    command.add_parser("generate-proposed-key")
    for name in ("approve", "verify", "revoke"):
        action = command.add_parser(name)
        action.add_argument("--subject", type=Path, required=True)
        action.add_argument("--key-sha256", required=True)
        if name == "approve":
            action.add_argument("--sha256", required=True)
        else:
            action.add_argument("--approval-id", required=True)
            action.add_argument("--operation", choices=sorted(OPERATIONS), required=True)
    args = parser.parse_args()
    try:
        if args.action == "probe":
            print(swift("probe").strip())
        elif args.action == "generate-proposed-key":
            print(json.dumps({"publicKeySha256": enroll(args.store), "activated": False}))
        elif args.action == "approve":
            print(json.dumps({"approvalId": issue(args.store, args.subject, args.sha256, args.key_sha256)}))
        else:
            action = revoke if args.action == "revoke" else load_approval
            print(json.dumps(action(args.store, args.approval_id, args.subject, args.operation, args.key_sha256)))
        return 0
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as error:
        print(json.dumps({"status": "BLOCKED", "reason": str(error),
                          "detail": getattr(error, "stderr", None)}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
