from pathlib import Path
import pymupdf as m
fs=[Path('1/806B历年真题.pdf'),*sorted(Path('output/gemini').glob('*.pdf'))]
pages={0:[6,16,24,26,28,30,34,39,41,43,50,57,62,65,68],2:[1,3],3:[1,2,5,6,7,8],4:[1,2,3,4],5:[1,2,3,4,6,7,8]}
for k,s in pages.items():
 d=m.open(fs[k])
 for j in s:
  p=d[j-1]
  print(f'\n{k} / {j}')
  for b in sorted(p.get_text('blocks'),key=lambda z:z[1]):
   if b[6]!=0: continue
   l=' '.join(b[4].split())
   print(f'{b[1]:.0f}-{b[3]:.0f} {l[:90]}')
  g=p.get_drawings()
  if g:
   print('graphics y bounds', sorted(set(int(t['rect'].y0) for t in g))[-12:], max(z['rect'].y1 for z in g))
