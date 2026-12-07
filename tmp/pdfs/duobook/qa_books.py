from pathlib import Path
import re,json,sys
from pypdf import PdfReader
import pdfplumber
import pypdfium2 as pdfium
from PIL import Image,ImageDraw
W=Path(__file__).resolve().parent
def inspect(kind):
 p=W/f'{kind}.pdf';d=pdfium.PdfDocument(str(p));r=PdfReader(p)
 out=W/'qa'/kind;out.mkdir(exist_ok=True,parents=True)
 data={'pages':len(r.pages),'links':0,'outline_entries':len(r.outline),'topics':{},'sparse':[],'out_of_page':[]}
 for n,q in enumerate(r.pages,1):
  txt=q.extract_text() or ''
  for a in q.get('/Annots',[]):
   if a.get_object().get('/Subtype')=='/Link':data['links']+=1
  ids=re.findall(r'\b0[1-8]-0[1-9]\b',txt)
  for i in ids:data['topics'].setdefault(i,[]).append(n)
  if len(txt)<80:data['sparse'].append({'page':n,'text':txt[:80]})
  d[n-1].render(scale=1.2).to_pil().save(out/f'page_{n:03d}.png')
 with pdfplumber.open(p) as dd:
  for n,q in enumerate(dd.pages,1):
   bad=[c for c in q.chars if c['x0']<15 or c['x1']>q.width-15 or c['top']<8 or c['bottom']>q.height-8]
   if bad:data['out_of_page'].append({'page':n,'characters':''.join(c['text'] for c in bad)})
 for s in range(1,len(r.pages)+1,8):
  sh=Image.new('RGB',(4*310,2*455),'#e0e5e8');draw=ImageDraw.Draw(sh)
  for j,n in enumerate(range(s,min(s+8,len(r.pages)+1))):
   im=Image.open(out/f'page_{n:03d}.png');im.thumbnail((300,426))
   x=(j%4)*310;y=(j//4)*455
   sh.paste(im,(x+5,y+22));draw.text((x+10,y+5),f'{kind} p{n}',fill='black')
  sh.save(out/f'contact_{s:03d}.jpg')
 (W/'qa'/f'{kind}_report.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
 print(kind,json.dumps(data,ensure_ascii=False))
for kind in sys.argv[1:] or ['quick','advanced']:inspect(kind)
