from pathlib import Path
import re,json
import pdfplumber,pypdfium2 as pdfium
from PIL import Image,ImageDraw,ImageChops
W=Path(__file__).resolve().parent
ROOT=W.parents[2]
SRC=ROOT/'1/806B历年真题.pdf'
cn='一二三四五六七八'
starts=[]
with pdfplumber.open(SRC) as doc:
    for i,p in enumerate(doc.pages):
        if 24<=i<28 or i>=62:continue
        year=2018+i//4 if i<24 else next(y for y,a,b in [(2018,28,33),(2019,33,38),(2020,38,43),(2021,43,50),(2022,50,57),(2023,57,62)] if a<=i<b)
        kind='q' if i<24 else 'a'
        for l in p.extract_text_lines():
            m=re.match(r'^([一二三四五六七八])、',l['text'])
            if m:
                starts.append(dict(year=year,kind=kind,q=cn.index(m[1])+1,page=i,top=max(0,l['top']-5)))
    result={}
    for kind,end in [('q',24),('a',62)]:
        rows=[r for r in starts if r['kind']==kind]
        assert len(rows)==48,(kind,len(rows))
        for j,r in enumerate(rows):
            nxt=rows[j+1] if j+1<len(rows) else dict(page=end,top=0)
            segs=[]
            for i in range(r['page'],nxt['page']+1):
                if i>=end:break
                p=doc.pages[i]
                top=r['top'] if i==r['page'] else 15
                bottom=nxt['top']-3 if i==nxt['page'] else p.height-15
                if bottom>top+10:
                    # Exclude next year's header on the page before its first question.
                    if i==nxt['page'] and nxt.get('year')!=r['year']:continue
                    segs.append(dict(page=i+1,box=[35,top,p.width-35,bottom]))
            result.setdefault(f"{r['year']}-{r['q']}",{})[kind]=segs
pdf=pdfium.PdfDocument(str(SRC))
cache={}
for v in result.values():
    for kind,segs in v.items():
        keep=[]
        for seg in segs:
            n=seg['page']; box=seg['box']
            if n not in cache:cache[n]=pdf[n-1].render(scale=2).to_pil().convert('L')
            region=cache[n].crop(tuple(round(x*2) for x in box))
            ink=region.point(lambda x:255 if x<220 else 0).getbbox()
            if ink:
                l,t,r,b=ink
                seg['box']=[max(box[0],box[0]+l/2-3),max(box[1],box[1]+t/2-3),min(box[2],box[0]+r/2+3),min(box[3],box[1]+b/2+3)]
                keep.append(seg)
        v[kind]=keep
(W/'segments.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
for start,end in [(29,39),(39,51),(51,63)]:
    pages=list(range(start,end)); sheet=Image.new('RGB',(4*310,((len(pages)+3)//4)*460),'#ddd');dr=ImageDraw.Draw(sheet)
    for j,n in enumerate(pages):
        im=pdf[n-1].render(scale=1.1).to_pil(); im.save(W/f'source_{n}.png'); im.thumbnail((300,430))
        x=(j%4)*310;y=(j//4)*460;sheet.paste(im,(x,y+23));dr.text((x+8,y+5),f'Original PDF p{n}',fill='black')
    sheet.save(W/f'contact_{start}.jpg')
print('48 question/answer segments', {k:len(v) for k,v in result.items() if len(v)!=2})
print(json.dumps({k:{t:[s['page'] for s in ss] for t,ss in v.items()} for k,v in result.items()},ensure_ascii=False))
