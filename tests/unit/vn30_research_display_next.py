import os,sys,shutil,tempfile,subprocess,sqlite3,time,http.client,json
from pathlib import Path
from unittest.mock import patch
root=Path.cwd()
sys.path.insert(0,str(root))
from tools.scoring import vn30_lifecycle as f
d=Path(tempfile.mkdtemp(prefix='vcb-qa-',dir='/private/tmp'))
print(d,flush=True)
for file in ['src/ui/company-assessment.tsx','config/vn30-workflow.json','app/server/company-assessment.ts','app/api/company-assessment/VCB/research/route.ts','app/company-assessment/VCB/research/page.tsx','src/infrastructure/config/database.ts','src/shared/errors/index.ts']:
 (d/file).parent.mkdir(parents=True,exist_ok=True)
 shutil.copy(root/file,d/file)
(d/'node_modules').symlink_to('/private/tmp/snapshotdeps.v5JmwrOJ/node_modules')
(d/'package.json').write_text('{"private":true}')
(d/'tsconfig.json').write_text(json.dumps(dict(compilerOptions=dict(types=['node','react','next'],target='ES2022',module='esnext',moduleResolution='bundler',allowImportingTsExtensions=True,esModuleInterop=True,jsx='react-jsx',strict=True,skipLibCheck=True,resolveJsonModule=True,noEmit=True,paths={'@/*':['./src/*']}))))
(d/'app/layout.tsx').write_text('export default function Layout({children}:{children:React.ReactNode}){return <html><body>{children}</body></html>}')
(d/'data').mkdir()
db=d/'data/vn30.sqlite'
doc=f.run(None)
with sqlite3.connect(db) as conn,patch.object(f,'verify_owner',return_value='isolated'):
 f.persist(conn,doc,'isolated')
conn.close()
# Substitute only the signed verification boundary and destination inside the disposable copy.
(d/'tools/scoring').mkdir(parents=True)
(d/'tools/scoring/vn30_lifecycle.py').write_text(f"""
import sys
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,{str(root)!r})
import tools.scoring
tools.__path__.append({str(root/'tools')!r})
tools.scoring.__path__.append({str(root/'tools/scoring')!r})
import importlib.util
spec=importlib.util.spec_from_file_location('isolated', {f.__file__!r})
f=importlib.util.module_from_spec(spec)
spec.loader.exec_module(f)
def read_display():
 with patch.object(f,'PRODUCTION',Path({str(db)!r})),patch.object(f,'verify_owner',return_value='isolated'):
  return f.read_display()
""")
os.environ.update(NEXT_TELEMETRY_DISABLED='1',PATH='/private/tmp/vcb-node.sZd1LI/node-v22.23.2-darwin-arm64/bin:'+os.environ['PATH'])
os.environ.pop('DATABASE_URL',None)
subprocess.run(['node_modules/.bin/tsc','--noEmit'],cwd=d,check=True)
with (d/'log').open('w') as log:
 p=subprocess.Popen(['node_modules/.bin/next','dev','--webpack','--hostname','127.0.0.1','--port','31873'],cwd=d,stdout=log,stderr=log)
 try:
  for _ in range(60):
   if p.poll()!=None:raise RuntimeError((d/'log').read_text()[-500:])
   if 'Ready' in (d/'log').read_text():break
   time.sleep(.2)
  with patch.object(f,'HTTPConnection',lambda h,port,timeout:http.client.HTTPConnection(h,31873,timeout=timeout)):
   f.website(doc)
  print('PASS Next API and page')
 finally:
  p.terminate();p.wait(timeout=12)
