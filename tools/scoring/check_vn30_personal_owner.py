"""Controlled Personal Owner Mode contract regressions. No local enrollment."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from tools.scoring import vn30_personal_owner as owner, vn30_personal_host as host


def failure(code, fn):
    try:
        fn()
    except ValueError as error:
        assert str(error)==code,(code,str(error))
    else:
        raise AssertionError(code)


with TemporaryDirectory() as scratch:
    parent=Path(scratch)
    store=parent/"store"
    path=parent/"subject.json"
    subject={"mode":owner.MODE}
    path.write_text(json.dumps(subject))
    aid="ab"*16
    failure("PERSONAL_OWNER_STORE_NOT_ENROLLED",
            lambda:owner.load_approval(aid,path,"ACTIVATE_PERSONAL_OWNER_MODE",store=store))
    store.mkdir()
    file=store/(aid+".json")
    with patch.object(owner,"trusted_path"),patch.object(owner,"machine",return_value="TEST"),patch.object(
            owner,"now",return_value=datetime(2026,12,15,tzinfo=timezone.utc)):
        check=lambda op="ACTIVATE_PERSONAL_OWNER_MODE",uid=501: owner.load_approval(aid,path,op,uid=uid,store=store)
        failure("PERSONAL_OWNER_EXACT_APPROVAL_REQUIRED",check)
        record={"mode":owner.MODE,"approvalId":aid,"ownerUid":501,"machine":"TEST",
                "approvedAt":"2026-12-14T23:00:00+00:00","expiresAt":"2026-12-16T00:00:00+00:00",
                "operations":["ACTIVATE_PERSONAL_OWNER_MODE","ACTIVATE_BANK_WP5_V30"],
                "subjectSha256":sha256(path.read_bytes()).hexdigest(),"subject":subject}
        file.write_text(json.dumps(record))
        assert check()["ownerUid"]==501
        failure("PERSONAL_OWNER_OPERATION_OUT_OF_SCOPE",lambda:check("AUTHORIZE_EXACT_PUBLICATION"))
        failure("PERSONAL_OWNER_HOST_OR_APPROVAL_INACTIVE",lambda:check(uid=502))
        path.write_text("{}")
        failure("PERSONAL_OWNER_SUBJECT_CHANGED",check)
        path.write_text(json.dumps(subject))
        revoked=store/(aid+".revoked")
        revoked.touch()
        failure("PERSONAL_OWNER_APPROVAL_REVOKED",check)
        revoked.unlink()
        file.write_text(json.dumps(record|{"expiresAt":"2026-12-14T23:01:00+00:00"}))
        failure("PERSONAL_OWNER_HOST_OR_APPROVAL_INACTIVE",check)
    identity=dict(ticker="TST",securityId="FIXTURE",exchange="HOSE",sector="BANK",
                  cutoff="2026-11-30",universe={"version":"FIXTURE"})
    record["subject"]={"scope":{"retrospectiveScopes":[identity]}}
    at=datetime(2026,12,15).date()
    assert host.bank_binding(record,identity|{"purpose":"RETROSPECTIVE_RESEARCH"},at)["mode"]=="BANK_V30_ONLY"
    failure("WP5_HOST_EXACT_RETROSPECTIVE_AUTHORIZATION_REQUIRED",lambda:host.bank_binding(
        record,identity|{"purpose":"RETROSPECTIVE_RESEARCH","ticker":"ALT"},at))
    failure("WP5_HOST_PIT_OR_PURPOSE_UNAUTHORIZED",lambda:host.bank_binding(
        record,identity|{"purpose":"HISTORICAL_PIT"},at))
    assert host.bank_binding(record,identity|{"purpose":"PROSPECTIVE_RESEARCH","sector":"TECHNOLOGY"},at
                             )["mode"]=="EXISTING_SECTOR_DISPATCH"
print("12 controlled Personal Owner Mode checks passed.")
