from pathlib import Path
import re
base=Path(__file__).parent
for id in (0,2,4):
 print('\n===== FILE',id)
 s=(base/f'{id}.txt').read_text(encoding='utf8').split('===== PAGE ')
 for chunk in s[1:]:
  if id==0 and int(chunk.split()[0])>28:continue
  print('PAGE',chunk.split()[0])
  for line in chunk.splitlines()[1:]:
   if re.search(r'[\u4e00-\u9fff]{2}|^[一二三四五六七八九]、',line): print(line)
