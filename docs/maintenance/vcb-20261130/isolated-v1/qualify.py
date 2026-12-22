"""Run from the isolated directory. No live dispatch or authority lookup."""
import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

here = Path(__file__).resolve().parent
root = here.parents[3]
sys.path[:0] = [str(root), str(root/'tools/scoring'), str(root/'skills/vn30-rollout-orchestrator/scripts')]
from tools.scoring import vn30_sg01_release as sg, vn30_company_assessment_release as ca
from tools.scoring import vn30_personal_owner_user as user, vn30_personal_owner as owner


def fingerprint(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def run():
    production = root/'data/vn30.sqlite'
    before = fingerprint(production)
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)/'baseline.sqlite'
        shutil.copyfile(production, copy)
        if fingerprint(copy) != before:
            raise RuntimeError('Snapshot changed')
        with patch.dict(sg.os.environ, {}, clear=True):
            if sg.registered({'version':'ISOLATED_ONLY_V1'}):
                raise RuntimeError('Legacy SG accepted')
        for allowed in (owner.ALLOWED, user.OPERATIONS):
            if {'SG01_PREFLIGHT_ONLY','RESEARCH_EVALUATE_ISOLATED'} & allowed:
                raise RuntimeError('Legacy operation overlap')
        try:
            ca.release_approval({}, {})
        except Exception as exc:
            if 'COMPANY_EXACT_PUBLICATION_APPROVAL_REQUIRED' not in str(exc):
                raise
        else:
            raise RuntimeError('Missing publication authority accepted')
        result = subprocess.run([sys.executable,'-B','-m','unittest','-v','test_model'],
                                cwd=here, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        if fingerprint(production) != before or fingerprint(copy) != before:
            raise RuntimeError('Preservation check failed')
    return dict(status='ISOLATED_MODEL_PASS_ONLY', activation=False, independentAcceptance=False,
                utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                unchangedMainFileAndUnusedCopy=before, tests=result.stderr.splitlines(),
                legacy=['SG absent store denied in empty environment','both operation lists exclude model names',
                        'Company publication missing approval denied'],
                pins={p:fingerprint(here/p) for p in ['model.py','test_model.py','qualify.py','OWNER_DECISION.json']})


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
