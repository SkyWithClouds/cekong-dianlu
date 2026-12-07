from pathlib import Path
import pymupdf as m
import re
fs=[Path('1/806B历年真题.pdf'),*sorted(Path('output/gemini').glob('*.pdf'))]
wanted={0:[2,5,9,10,11,12,16,20,24,26,28,30,34,39,41,43,50,57,62,65,68],2:[1,3],3:[1,2,3,5,6,7,8],4:[1,2,3,4],5:[1,2,3,4,5,6,7,8]}
for i in wanted:
 d=m.open(fs[i])
 for pg in wanted[i]:
  p=d[pg-1]; print(f'FILE {i} PAGE {pg} {p.rect}')
  for b in p.get_text('dict',flags=m.TEXTFLAGS_TEXT)['blocks']:
   for l in b['lines']:
    s=''.join(sp['text'] for sp in l['spans']).strip()
    if re.search(r'^([一二三四五六七八九]、|第\s*[1-8]\s*题|【复核|[（(][1-4][）)]|参考书|第八章)',s):
      print(f'{l["bbox"][1]:.1f}–{l["bbox"][3]:.1f}',s[:110])
  imgs=[' '.join(str(round(v,1)) for v in n['bbox']) for n in p.get_image_info()]
  print('IMAGES',imgs)
