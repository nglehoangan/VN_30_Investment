#!/usr/bin/env python3
"""Owner-only macOS enrollment and strict readback of exact local approvals.

The privileged intake is standalone. Install a verified copy outside the
Analyst-writable repository. It loads no repository code.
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
import sys
from uuid import uuid4

STORE = Path("/Library/Application Support/VN30/PersonalOwner")
MODE = "PERSONAL_OWNER_MODE"
ALLOWED = {"ACTIVATE_PERSONAL_OWNER_MODE","ACTIVATE_BANK_WP5_V30",
           "EXECUTE_APPROVED_RESEARCH","PREPARE_COMPANY_ASSESSMENT",
           "ATTEST_CIO_REVIEW","ATTEST_LOCAL_FR_EXECUTION",
           "AUTHORIZE_EXACT_PUBLICATION"}


def require(condition, code):
    if not condition:
        raise ValueError(code)


def now():
    return datetime.now(timezone.utc)


def machine():
    require(sys.platform=="darwin","PERSONAL_OWNER_LOCAL_MAC_REQUIRED")
    data=subprocess.check_output(["/usr/sbin/ioreg","-rd1","-c","IOPlatformExpertDevice"],text=True)
    result=re.search(r'"IOPlatformUUID"\s*=\s*"([^"]+)"',data)
    require(result is not None,"PERSONAL_OWNER_MAC_ID_REQUIRED")
    return sha256(result[1].encode()).hexdigest()


def trusted_path(path, directory):
    require(path.absolute()==path.resolve(),"PERSONAL_OWNER_STORE_ALIAS")
    for ancestor in path.parents:
        meta=ancestor.stat()
        require(meta.st_uid==0 and not meta.st_mode & 0o022,"PERSONAL_OWNER_STORE_CUSTODY")
    meta=path.stat()
    require(meta.st_uid==0 and not meta.st_mode & 0o022 and
            (stat.S_ISDIR(meta.st_mode) if directory else stat.S_ISREG(meta.st_mode)),
            "PERSONAL_OWNER_STORE_CUSTODY")


def load_approval(approval_id, subject_path, operation, *, uid=None, store=STORE):
    require(re.fullmatch(r"[0-9a-f]{32}",approval_id) is not None,"PERSONAL_OWNER_APPROVAL_ID")
    require(store.is_dir(),"PERSONAL_OWNER_STORE_NOT_ENROLLED")
    trusted_path(store,True)
    file=store/(approval_id+".json")
    require(file.is_file(),"PERSONAL_OWNER_EXACT_APPROVAL_REQUIRED")
    trusted_path(file,False)
    revoked=store/(approval_id+".revoked")
    require(not revoked.exists(),"PERSONAL_OWNER_APPROVAL_REVOKED")
    record=json.loads(file.read_bytes())
    stamp=now()
    issued=datetime.fromisoformat(record["approvedAt"])
    expires=datetime.fromisoformat(record["expiresAt"])
    require(record["mode"]==MODE and record["approvalId"]==approval_id
            and record["ownerUid"]==(os.getuid() if uid is None else uid)
            and record["machine"]==machine() and issued<=stamp<expires,
            "PERSONAL_OWNER_HOST_OR_APPROVAL_INACTIVE")
    require(operation in record["operations"],"PERSONAL_OWNER_OPERATION_OUT_OF_SCOPE")
    body=Path(subject_path).read_bytes()
    require(sha256(body).hexdigest()==record["subjectSha256"] and json.loads(body)==record["subject"],
            "PERSONAL_OWNER_SUBJECT_CHANGED")
    return record


def record_approval(path, expected):
    require(os.geteuid()==0,"PERSONAL_OWNER_ADMIN_CONFIRMATION_REQUIRED")
    require(__file__==str(STORE/"vn30_personal_owner.py"),"PERSONAL_OWNER_INSTALL_TRUSTED_INTAKE_REQUIRED")
    trusted_path(STORE,True)
    trusted_path(Path(__file__),False)
    owner=int(os.environ.get("SUDO_UID","0"))
    require(owner>0,"PERSONAL_OWNER_NAMED_LOCAL_ADMIN_REQUIRED")
    host=machine()
    body=Path(path).read_bytes()
    actual=sha256(body).hexdigest()
    require(actual==expected,"PERSONAL_OWNER_SUBJECT_CHANGED")
    subject=json.loads(body)
    ops=subject["operations"]
    require(subject.get("contract")=="vn30-personal-owner-exact-subject-v1"
            and subject.get("mode")==MODE and isinstance(ops,list) and ops and len(set(ops))==len(ops)
            and set(ops)<=ALLOWED and isinstance(subject["scope"],dict)
            and subject.get("investmentActionability") is False and subject.get("historicalPitEligible") is False,
            "PERSONAL_OWNER_SUBJECT_SCOPE")
    expires=datetime.fromisoformat(subject["expiresAt"])
    require(now()<expires,"PERSONAL_OWNER_APPROVAL_INACTIVE")
    with open("/dev/tty","r") as prompt, open("/dev/tty","w") as display:
        display.write(body.decode()+"\nType APPROVE "+actual+" to authorize these exact bytes: ")
        display.flush()
        require(prompt.readline().strip()=="APPROVE "+actual,"PERSONAL_OWNER_CONFIRMATION_DECLINED")
    require(now()<expires,"PERSONAL_OWNER_APPROVAL_INACTIVE")
    approval_id=uuid4().hex
    record={"approvalId":approval_id,"mode":MODE,"ownerUid":owner,"machine":host,
            "approvedAt":now().isoformat(),"expiresAt":subject["expiresAt"],"operations":ops,
            "source":"LOCAL_MAC_ADMIN_INTERACTIVE_TTY","subjectSha256":actual,
            "subject":subject,"revocationStatus":"NOT_REVOKED_AT_ISSUANCE"}
    output=STORE/(approval_id+".json")
    fd=os.open(output,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
    with os.fdopen(fd,"w") as file:
        json.dump(record,file,indent=2)
        file.write("\n")
    return {"status":"PERSONAL_OWNER_APPROVAL_RECORDED","approvalId":approval_id,"subjectSha256":actual}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest="action",required=True)
    approve=subs.add_parser("approve")
    approve.add_argument("--subject",required=True)
    approve.add_argument("--sha256",required=True)
    status=subs.add_parser("verify")
    status.add_argument("--subject",required=True)
    status.add_argument("--approval-id",required=True)
    status.add_argument("--operation",choices=sorted(ALLOWED),required=True)
    args=parser.parse_args()
    try:
        result = (record_approval(args.subject,args.sha256) if args.action=="approve" else
                  load_approval(args.approval_id,args.subject,args.operation))
    except (ValueError,KeyError,OSError) as error:
        print(json.dumps({"status":"BLOCKED","reason":str(error)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
