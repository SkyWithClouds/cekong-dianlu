import json
from pathlib import Path
from collections import Counter
from PIL import Image,ImageChops
import pymupdf as m

root=Path('tmp/806b_design_compilation')
report=json.loads((root/'rendered_clips.json').read_text(encoding='utf8'))
d=m.open('output/pdf/806B历年设计题按章节汇总.pdf')
proof=m.open('1/806B历年真题.pdf')
src={'old':proof}
for yr in (2025,2026):
 for k,title in (('q','真题'),('a','答案')):
  src[f'{yr}{k}']=m.open(f'output/gemini/测控电路_{yr}年{title}.pdf')
def im(page,rect):
 pix=page.get_pixmap(matrix=m.Matrix(2,2),clip=rect,colorspace=m.csGRAY,annots=False)
 return Image.frombytes('L',(pix.width,pix.height),pix.samples)
def ink(a):
 return 255*a.width*a.height-sum(i*n for i,n in enumerate(a.histogram()))
stats=[]
for i,(target,target_box,key,n,box) in enumerate(report,1):
 before, after=src[key][n-1],d[target-1]
 box,dst=m.Rect(box),m.Rect(target_box)
 left=before.get_text(clip=box).split()
 right=after.get_text(clip=dst).split()
 if left!=right and Counter(left)!=Counter(right):
  print('TEXT DIFF',target,key,n,list((Counter(left)-Counter(right)).items())[:15],list((Counter(right)-Counter(left)).items())[:15])
 a,b=im(before,box),im(after,dst)
 if a.size!=b.size:
  print('DIM DIFF',a.size,b.size);continue
 delta=ImageChops.difference(a,b)
 relative=sum(i*n for i,n in enumerate(delta.histogram()))/max(1,ink(a))
 stats.append((relative,i,target,key,n))
 if relative>.035: print('INK DIFF',target,key,n,round(relative,3))
 for boundary in (box.y0,box.y1):
  crossing=[w for w in before.get_text('words') if w[1]+1<boundary<w[3]-1 and box.x0<w[0]<box.x1]
  if crossing: print('BOUNDARY TEXT',target,key,n,boundary,[w[4] for w in crossing[:8]])
print('checked',len(stats),'excerpt renders')
print('max differences',sorted(stats,reverse=True)[:5])
print('bookmark sample',d.get_toc(simple=False)[:3])
print('first page links',[(x['page']+1) for x in d[0].get_links()])
print('page count',len(d))
