"""Isolated protocol model. No real credentials, service dispatch or target argument."""
from hashlib import sha256
import json
import secrets
import sqlite3
import tempfile
from pathlib import Path
from threading import RLock

POLICY = 'a64449e7709df04575910d95e7dff7df3a878783d0d4f7af4cb0c9f69d6668a2'
STAGES = ('SG01_PREFLIGHT_ONLY', 'RESEARCH_EVALUATE_ISOLATED', 'ADOPT_REVIEWED',
          'FR_PREPARE', 'ADMIT_DATASET', 'CONSUMER_READBACK', 'COMPANY_ASSESSMENT',
          'FORMAL_MATERIALIZE', 'PUBLISH_EXACT', 'READBACK')
GATES = ('technical_review', 'intake', 'analysis_review', 'trusted_fr',
         'mirror_receipts', 'consumer_binding', 'coverage_and_cio',
         'registered_executable', 'exact_card_and_prior', 'catalog_and_score')
DAY = 86400


class Denied(Exception):
    pass


def require(ok, reason):
    if not ok:
        raise Denied(reason)


def encode(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def digest(data):
    return sha256(data).hexdigest()


class Simulation:
    def __init__(self):
        self.temp = tempfile.TemporaryDirectory()
        self.lock = RLock()
        self.db = sqlite3.connect(Path(self.temp.name)/'test.db', check_same_thread=False)
        self.db.executescript("""
        CREATE TABLE journal(seq INTEGER PRIMARY KEY, nonce TEXT UNIQUE, original BLOB UNIQUE,
                             state TEXT, receipt TEXT);
        CREATE TABLE effects(seq INTEGER PRIMARY KEY, marker TEXT UNIQUE);
        """)
        self.activation = secrets.token_hex(16)
        self.wall = self.mono = self.last = 0
        self.duration = 30 * DAY
        self.revoked = set()
        self.health = dict(clock=True, counter=True, revocations=True, presence=True,
                           clean_environment=True, protected_paths=True, legacy_conflict_free=True)
        self.identity = dict(host='SIM_MAC', uid=501, provider='codex', executor='TEST_ONLY',
                             repository='SIM_REPO', credential=digest(b'SIMULATED_PRESENCE'))
        self.runtime = {k: digest(k.encode()) for k in
                        'launcher os interpreters imports libraries worker methods adapters config'.split()}
        self.baseline = encode([self.identity, self.runtime])
        self.gates = {g: True for g in GATES}
        self.review = dict(analyst='AI_A', reviewer='AI_B', independent_recompute=True,
                           unresolved=False, provenance='OWNER_ATTESTED')
        self.anchor = self.snapshot()  # test oracle outside the disposable DB, volatile
        self.confirmed = {}

    def close(self):
        self.db.close()
        self.temp.cleanup()

    def rows(self):
        return list(self.db.execute('SELECT seq,nonce,hex(original),state,receipt FROM journal ORDER BY seq'))

    def snapshot(self):
        return digest(encode([self.rows(), list(self.db.execute('SELECT * FROM effects ORDER BY seq'))]))

    def check(self):
        require(all(v is True for v in self.health.values()), 'UNCERTAIN')
        require(self.anchor == self.snapshot(), 'DIVERGENCE')
        require(self.last <= self.wall == self.mono < self.duration <= 30*DAY, 'CLOCK_OR_ACTIVATION')
        self.last = self.wall
        require(encode([self.identity, self.runtime]) == self.baseline, 'RUNTIME')
        require(not self.revoked.intersection([self.identity['credential'], self.activation]), 'REVOKED')

    def subject(self, i, nonce, issued, expires):
        rows = self.rows()
        prior = rows[i-1][-1] if i else digest(b'EMPTY_TEST_TARGET')
        dispatch = rows[1][-1] if i >= 2 else prior
        analyst = digest(encode(['SIM_ANALYST', dispatch, prior, i]))
        review = dict(self.review, analystHash=analyst, dispatch=dispatch,
                      record=digest(encode(['SIM_REVIEW', analyst, dispatch])))
        return dict(policy=POLICY, version='ISOLATED_ONLY_V1', activation=self.activation,
                    identity=self.identity, runtime=digest(encode(self.runtime)),
                    ticker='VCB', cutoff='2026-11-30', sector='BANK', exchange='HOSE',
                    security='32002fe9-b6cd-4760-91ba-8b7a59d4758e',
                    universe='vn30-20260803-lifecycle-20261130', target='TEMP_MARKERS_ONLY',
                    sg01='f0fc846631d8e62cdd6ebe61b07446905d4d6d4c1c8e43cfee47dd931f5040a8',
                    intake='9c9883425f0b14863f748145ec115c0cc489dd98610b93b39c3346cfa3cb4244',
                    freeze='a7eebdb4bd26f3ff3d21fa304502e4dc4b1b15e03a506d854f84090366c1229c',
                    operation=STAGES[i], prior=prior, review=review,
                    inputHash=digest(encode([GATES[i], prior, 'SIMULATED'])),
                    nonce=nonce, decision=digest(encode([self.activation, nonce])),
                    child=digest(encode([nonce, STAGES[i]])), issued=issued, expires=expires)

    def simulate_confirmation(self):
        with self.lock:
            self.check()
            rows = self.rows()
            require(len(rows) < len(STAGES) and all(r[3]=='DONE' for r in rows), 'ORDER')
            raw = encode(self.subject(len(rows), secrets.token_hex(16), self.wall,
                                      min(self.wall+900, self.duration)))
            self.confirmed[digest(raw)] = raw
            return raw

    def verify(self, raw, i):
        self.check()
        require(self.confirmed.get(digest(raw)) == raw, 'EXACT_BYTES')
        obj = json.loads(raw)
        require(i < len(STAGES) and raw == encode(self.subject(i, obj['nonce'], obj['issued'],
                                                              obj['expires'])), 'BINDING')
        require(obj['issued'] <= self.wall < obj['expires'] <= obj['issued']+900, 'EXPIRY')
        require(not self.revoked.intersection([obj['decision'], obj['child']]), 'REVOKED')
        require(self.gates[GATES[i]] is True, 'SERVICE_GATE')
        r = obj['review']
        require(r['analyst']=='AI_A' and r['reviewer']=='AI_B' and r['independent_recompute'] is True
                and r['unresolved'] is False and r['provenance']=='OWNER_ATTESTED', 'REVIEW')
        return obj

    def reserve(self, raw):
        with self.lock:
            rows = self.rows()
            require(all(r[3]=='DONE' for r in rows), 'BUSY')
            obj = self.verify(raw, len(rows))
            with self.db:
                self.db.execute("INSERT INTO journal VALUES(?,?,?,'PENDING','')",
                                (len(rows), obj['nonce'], raw))
            self.anchor = self.snapshot()

    def finish(self, raw, *, crash=None):
        with self.lock:
            self.check()
            rows = self.rows()
            require(rows and bytes.fromhex(rows[-1][2]) == raw, 'CHECKPOINT')
            i = len(rows)-1
            marker = digest(b'SIMULATED_EFFECT'+raw)
            if rows[-1][3]=='DONE':
                require(rows[-1][-1]==marker and self.db.execute(
                    'SELECT marker FROM effects WHERE seq=?',(i,)).fetchone()==(marker,), 'READBACK')
                return 'REUSED_READBACK_ONLY'
            with self.db:
                self.verify(raw, i)
                self.db.execute('INSERT INTO effects VALUES(?,?)',(i, marker))
                if crash=='before':
                    raise InterruptedError()
                self.db.execute("UPDATE journal SET state='DONE',receipt=? WHERE seq=?", (marker,i))
            if crash=='after':
                raise InterruptedError()
            self.anchor = self.snapshot()
            return 'TEST_MARKER_ONLY'
