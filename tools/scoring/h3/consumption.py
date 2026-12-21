"""Isolated checkpoint adapter. Ledger lives outside the restorable rollout tree.
No production entry point. The protected service must own the ledger and its lock.
"""
from contextlib import closing
from hashlib import sha256
import json
import re
import sqlite3

from tools.maintenance.native_lock import exclusive_lock

GENESIS = "0" * 64
SCHEMA = """CREATE TABLE receipts(
seq INTEGER PRIMARY KEY, execution TEXT UNIQUE NOT NULL, nonce TEXT UNIQUE NOT NULL,
previous TEXT NOT NULL, digest TEXT NOT NULL, body TEXT NOT NULL)"""


def consume(directory, checkpoint, previous, nonce, *, witness):
    """Consume a validated control.py checkpoint once. Never retry dispatch.
    Only an exact last receipt can be recovered. Missing or stale state fails closed.
    """
    # witness is a service dependency, never decoded from checkpoint data.
    body = json.dumps(checkpoint, allow_nan=False, sort_keys=True, separators=(",", ":"))
    record = json.loads(body)
    if (set(record) != {"executionId", "ticker", "step", "payload"}
            or not all(isinstance(record[k], str) and record[k].strip()
                       for k in ("executionId", "ticker", "step"))
            or not re.fullmatch("[0-9a-f]{64}", nonce)
            or not re.fullmatch("[0-9a-f]{64}", previous)):
        raise ValueError("CHECKPOINT_SCOPE")
    with (directory / "lock").open("r+b") as handle, exclusive_lock(handle, nonblocking=False):
        uri = (directory / "anchor.sqlite").as_uri() + "?mode=rw"
        with closing(sqlite3.connect(uri, uri=True, isolation_level=None)) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("PRAGMA fullfsync=ON")
            db.execute("BEGIN IMMEDIATE")
            head = GENESIS
            count = 0
            for seq, execution, used, parent, digest, content in db.execute(
                    "SELECT seq,execution,nonce,previous,digest,body FROM receipts ORDER BY seq"):
                count += 1
                if (seq != count or parent != head or json.loads(content)["executionId"] != execution
                        or digest != _digest(head, used, content)):
                    raise ValueError("CORRUPT_CHAIN")
                head = digest
            proposed = _digest(previous, nonce, body)
            observed = witness.head()
            if observed != head:
                # A crash after remote CAS but before SQLite commit. Only the
                # identical missing event can repair this prefix, receipt only.
                if observed != proposed or previous != head:
                    raise ValueError("ANCHOR_ROLLBACK")
            if head == proposed:
                return "RECEIPT_ONLY", head
            if head != previous:
                raise ValueError("STALE_CHECKPOINT")
            db.execute("INSERT INTO receipts VALUES (?,?,?,?,?,?)",
                       (count + 1, record["executionId"], nonce, head, proposed, body))
            if observed == head and witness.compare_exchange(head, proposed) is not True:
                raise ValueError("WITNESS_CONFLICT")
            db.execute("COMMIT")
            if observed != head:
                return "RECEIPT_ONLY", proposed
            return "ISOLATED_CONSUMED", proposed


def _digest(parent, nonce, body):
    return sha256(("H3-Q1:" + parent + nonce + body).encode()).hexdigest()
