from pathlib import Path
import pymupdf as m
import re
rx=re.compile('开关式.*检波|混合运算|比例积分|窗口比较器|双限|电压比较电路|自举|运算放大器.*限制|运算放大器.*基础|二倍频|微型计算机细分|微机细分|巴特沃|塞林|课程的性质|第九、十章|场效应管|测量放大电路|参考相位|包络检波')
for f in sorted(Path('.').glob('*.pdf')):
 if '天津' in f.name: continue
 doc=m.open(f)
 print(f.name,len(doc))
 for p in doc:
  txt=p.get_text().splitlines()
  matches=[x for x in txt if rx.search(x)]
  if matches:print(f'{p.number+1}: '+ ' | '.join(matches[:5]))
