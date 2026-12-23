from pathlib import Path
import pypdfium2 as pdf,numpy as np,hashlib,json,subprocess
from PIL import Image,ImageFilter
d=Path('outputs/vn30-rollout/acceptance/vcb-2026-11-30/issuer-2bf54755213c765b60a48c48')
tmp=Path('/private/tmp/vcb54check')
def doc(path,h):
 assert hashlib.sha256(path.read_bytes()).hexdigest()==h
 return pdf.PdfDocument(str(path))
a=doc(d/'statement.body','13caf1e063f5f3b551a793646833a9598a99a67aec439ab69c3ed6d2b2b4ba3a')
b=doc(next(d.parent.glob('*CONSOLIDATED*.pdf')),'9c69b62c629e7c4d586535c99277bbc6c4ba785d04ff765371fea07ece5daa08')
assert len(a)==54 and len(b)==66
def im(p):return p.render(scale=2.4).to_pil().convert('L').resize((1400,1980))
def ocr(x,k):
 path=tmp/str(k)
 if not path.with_suffix('.txt').exists():
  x.save(str(path)+'.png')
  subprocess.run(['tesseract',str(path)+'.png',str(path),'--psm','6'],check=True,stderr=subprocess.DEVNULL)
rows=[]
for n in range(54):
 x,y=im(a[n]),im(b[n+12])
 def residual(x,y):return (np.asarray(x)<110)&(np.asarray(y.filter(ImageFilter.MinFilter(5)))>180)
 z=residual(x,y)|residual(y,x)
 count=z.reshape(99,20,70,20).sum(axis=(1,3))
 rows.append(dict(issuer=n+1,mirror=n+13,residualPixels=int(z.sum()),maxBlock=int(count.max()),blocksOver10=int((count>10).sum())))
 if count.max()>10:Image.fromarray(z).save(tmp/f'diff{n+1}.png')
Path(__file__).with_name('page-comparison.json').write_text(json.dumps(rows,indent=2)+'\n')
for n in range(12):ocr(im(b[n]),'m'+str(n+1))
for n in range(54):ocr(im(a[n]),n+1)
