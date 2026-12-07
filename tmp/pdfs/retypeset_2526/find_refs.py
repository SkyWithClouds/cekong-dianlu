from pathlib import Path
r=Path('tmp/pdfs/retypeset_2526/ref')
terms=['五倍频','二倍频','单稳态','自举','图6-23','频率-电压','电流开关','斩波稳零','精密整流型','并联型差动','比例积分']
for f in r.glob('*.txt'):
    if '2026真题' in f.name: continue
    for i,p in enumerate(f.read_text('utf-8',errors='replace').split('\f'),1):
        hits=[term for term in terms if term in p.replace(' ','')]
        if hits: print(f.stem,i,','.join(hits))
