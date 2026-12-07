import pymupdf as m
from pathlib import Path
for i,f in enumerate([Path('1/806B历年真题.pdf'),*sorted(Path('output/gemini').glob('*.pdf'))]):
 d=m.open(f)
 md=''
 for p in d:
  s=p.get_text(sort=True)
  md+=f'\n===== PAGE {p.number+1} =====\n{s}\n'
 Path(__file__).with_name(f'{i}.txt').write_text(md,encoding='utf-8')
