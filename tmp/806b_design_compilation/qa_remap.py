import json
from pathlib import Path
import pymupdf as m
from PIL import Image, ImageDraw
from collections import defaultdict
s=Path('tmp/806b_design_compilation')
d=m.open('output/pdf/806B历年设计题按章节汇总.pdf')
regions=defaultdict(list)
for n,box,src,p,clip in json.loads((s/'rendered_clips.json').read_text(encoding='utf8')):
 regions[n].append(f'{src}:{p}@{box[1]:.0f}-{box[3]:.0f}')
for i,p in enumerate(d,1):
 print(i,' '.join(p.get_text().splitlines()[4:7]),' | ', ' '.join(regions[i]))
for i,start in enumerate(range(1,len(d)+1,12)):
 group=range(start,min(start+12,len(d)+1))
 sheet=Image.new('RGB',(1040,1128),'#dfe6e8')
 for j,n in enumerate(group):
  pm=Image.open(s/f'final-{n:02}.png')
  pm.thumbnail((245,348))
  x,y=j%4*260+8,j//4*376+23
  sheet.paste(pm,(x,y))
  ImageDraw.Draw(sheet).text((x,y-17),str(n),fill='black')
 sheet.save(s/f'montage-{i}.png')
