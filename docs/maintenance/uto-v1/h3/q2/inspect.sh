#!/bin/sh
set -eu
/usr/bin/env -i PATH=/usr/bin:/bin LC_ALL=C /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 -IBS -c 'import hashlib,pathlib,sys
p=pathlib.Path("tools/scoring/h3/q2_audit.py")
b=p.read_bytes()
if p.resolve()!=p.absolute() or hashlib.sha256(b).hexdigest()!="232f4efa9a2aeb7c0881ff2ef3be6e7807ec2d828327a098bfdcef16cb3a9d3d":sys.exit("INSPECTOR_DRIFT")
exec(compile(b,str(p),"exec"),{"__file__":str(p),"__name__":"__main__"})' 86d4485f7736113280bf8b4e1e319bbcc7364983da45a89187889821284cf8d0
