from pathlib import Path
p=Path(__file__).with_name('assemble.py')
t=p.read_text(encoding='utf-8').replace("add('''","add(r'''")
p.write_text(t,encoding='utf-8')
