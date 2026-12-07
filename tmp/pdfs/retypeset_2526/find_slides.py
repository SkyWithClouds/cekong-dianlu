import json,re
from pathlib import Path
d=json.loads(Path('tmp/pdfs/chapter_1823/slides.json').read_text('utf-8'))
terms=['五倍频','二倍频','单稳态','自举','频率.电压','电流开关','斩波稳零','精密整流型','并联型差动','比例积分','变压器耦合']
for f,ps in d.items():
    for i,p in enumerate(ps,1):
        hits=[term for term in terms if re.search(term,re.sub(r'\s+','',p))]
        if hits: print(f,i,','.join(hits))
