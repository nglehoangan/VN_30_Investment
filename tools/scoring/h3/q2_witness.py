"""Isolated durable witness contract. No network, enrollment or dispatch.

Production requires a separately administered non-rewindable store. An ordinary
SQLite file cannot meet that condition, even when placed on a different volume.
"""
from contextlib import closing
from hashlib import sha256
import json
import re
import sqlite3

from tools.scoring.h3.consumption import GENESIS, _digest, consume

SCHEMA = """
CREATE TABLE scope(stream TEXT PRIMARY KEY, generation TEXT NOT NULL);
CREATE TABLE advances(position INTEGER PRIMARY KEY, digest TEXT UNIQUE NOT NULL,
                      nonce TEXT UNIQUE NOT NULL, execution TEXT UNIQUE NOT NULL, body TEXT NOT NULL);
CREATE TABLE revoked(identifier TEXT PRIMARY KEY);
"""


class IsolatedWitness:
    def __init__(self, path, stream, generation, checkpoint, nonce, revocation_pin):
        self.path = path
        self.revocation_pin = revocation_pin
        self.identity = (stream, generation)
        self.nonce = nonce
        self.body = json.dumps(checkpoint, sort_keys=True, allow_nan=False, separators=(",", ":"))
        self.execution = checkpoint["executionId"]

    def connection(self):
        if self.path.resolve() != self.path or not self.path.is_file():
            raise ValueError("WITNESS_CUSTODY")
        db = sqlite3.connect(self.path.as_uri() + "?mode=rw", uri=True, isolation_level=None)
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA fullfsync=ON")
        return db

    def _read(self, db):
        if db.execute("SELECT stream,generation FROM scope").fetchall() != [self.identity]:
            raise ValueError("WITNESS_SCOPE")
        if db.execute("SELECT 1 FROM revoked WHERE identifier=?", (self.nonce,)).fetchone():
            raise ValueError("REVOKED")
        revoked = [item[0] for item in db.execute("SELECT identifier FROM revoked ORDER BY identifier")]
        if any(not re.fullmatch("[A-Za-z0-9._:/-]{1,256}", value) for value in revoked):
            raise ValueError("REVOCATION_ID")
        if sha256(json.dumps(revoked,separators=(",", ":")).encode()).hexdigest() != self.revocation_pin:
            raise ValueError("REVOCATION_SNAPSHOT")
        head = GENESIS
        for i, row in enumerate(db.execute(
                "SELECT position,digest,nonce,execution,body FROM advances ORDER BY position"), 1):
            pos, digest, nonce, execution, body = row
            if (i != pos or _digest(head, nonce, body) != digest or
                    json.loads(body)["executionId"] != execution):
                raise ValueError("WITNESS_SEQUENCE")
            head = digest
        return head

    def head(self):
        with closing(self.connection()) as db:
            db.execute("BEGIN")
            return self._read(db)

    def compare_exchange(self, previous, proposed):
        with closing(self.connection()) as db:
            db.execute("BEGIN IMMEDIATE")
            if previous != self._read(db) or proposed != _digest(previous, self.nonce, self.body):
                return False
            db.execute("INSERT INTO advances(digest,nonce,execution,body) VALUES(?,?,?,?)",
                       (proposed, self.nonce, self.execution, self.body))
            db.execute("COMMIT")
            return True


def qualify(directory, path, stream, generation, checkpoint, nonce, previous, *, revocation_pin, challenge):
    if (not stream or not generation or directory in path.parents or path.parent in directory.parents or
            directory.resolve() != directory or
            any(p.resolve() != p or not p.is_file() or p.stat().st_nlink != 1
                for p in (directory / "lock", directory / "anchor.sqlite", path))):
        raise ValueError("STORE_BOUNDARY")
    frozen = json.loads(json.dumps(checkpoint, allow_nan=False))
    if not isinstance(challenge, str) or not re.fullmatch("[a-f0-9]{64}", challenge):
        raise ValueError("CHALLENGE")
    if type(frozen["payload"].get("dispatch")) is not bool or frozen["step"] != "H3_Q2_QUALIFICATION" or frozen["payload"] != {
            "stream": stream, "generation": generation, "nonce": nonce, "dispatch": False, "challenge": challenge, "revocations": revocation_pin}:
        raise ValueError("SCOPE")
    witness = IsolatedWitness(path, stream, generation, frozen, nonce, revocation_pin)
    status, digest = consume(directory, frozen, previous, nonce, witness=witness)
    return dict(status=status, digest=digest, dispatch=False, operational=False)
