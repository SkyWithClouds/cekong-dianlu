from pathlib import Path
import json, re, hashlib
import pymupdf as fitz
B=Path(__file__).resolve().parent
ROOT=B.parents[3]
SRC=ROOT/'806B测控电路_2018-2026整理'
AI=SRC/'3.为了方便AI读取而生成的文件'
def dump(name,obj): (B/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
slides=[]; manifest=[]
files=[p for p in ROOT.glob('*.pdf') if p.name.startswith(('第','信号转换'))]
files+=list((SRC/'2.整理好的真题').glob('*.pdf'))
files+=list((SRC/'1.原始文件').glob('*修正版*.pdf'))
for p in files:
    doc=fitz.open(p)
    manifest.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),pages=len(doc)))
    pages=[]
    for i,page in enumerate(doc):
        t=page.get_text(sort=True)
        pages.append(f'\n===== PDF页 {i+1} =====\n'+t)
        if p.parent==ROOT:
            slides.append(dict(file=p.name,page=i+1,text=t,title=' | '.join(t.strip().splitlines()[:3]),markers=[x for x in ['掌握','思考','作业','例','设计'] if x in t]))
    (B/(p.stem+'.txt')).write_text(''.join(pages),encoding='utf-8')
dump('slides_index.json',slides);dump('source_manifest.json',manifest)
allq=[]
for y in range(2018,2027):
    t=(AI/str(y)/'真题'/'按题读取.md').read_text(encoding='utf-8')
    for block in re.split(r'(?=^## 第 \d+ 题)',t,flags=re.M)[1:]:
        m=re.match(r'## 第 (\d+) 题\s*(.*)',block)
        if '**同仓库排录版的检索文本与 LaTeX**' in block:
            stem=block.split('**同仓库排录版的检索文本与 LaTeX**')[1].split('\n\n',1)[1].split('**所在页插图**')[0].strip()
        elif '**扫描题面转录**' in block:
            stem=block.split('**扫描题面转录**')[1].split('\n\n',1)[1].split('**所在页插图**')[0].strip()
        else:
            ms=re.search(r'~~~text\s*([\s\S]*?)~~~',block);stem=ms.group(1).strip() if ms else block
        allq.append(dict(id=f'y{y}-q{m[1]}',year=y,qno=int(m[1]),topic=m[2],stem_md=stem,raw_block=block))
dump('extracted_questions.json',allq)
(B/'all_stems.txt').write_text('\n\n'.join(f"{q['id']} {q['topic']}\n{q['stem_md']}" for q in allq),encoding='utf-8')
print(f'{len(allq)} questions; {len(slides)} slide pages; {len(files)} source PDFs')
