from pathlib import Path
import json,math,re
from PIL import Image,ImageDraw,ImageChops,ImageStat
import pypdfium2 as pdfium
from pypdf import PdfReader
from content import Q,TOP,NOTES,FILES
W=Path(__file__).resolve().parent;ROOT=W.parents[2];OUT=ROOT/'output/pdf';QA=W/'qa';QA.mkdir(exist_ok=True)
meta=json.loads((W/'book_manifest.json').read_text(encoding='utf8'));seg=json.loads((W/'segments.json').read_text(encoding='utf8'))
assert len(Q)==48 and set(seg)==set(Q)
assert all(sum(q['year']==y for q in Q.values())==8 for y in range(2018,2024))
assert all(set(s)=={'q','a'} and s['q'] and s['a'] for s in seg.values())
assert all(1<=s['page']<=24 for v in seg.values() for s in v['q'])
assert all(29<=s['page']<=62 for v in seg.values() for s in v['a'])
assert set(k for rows in TOP.values() for row in rows for k in row['qs'])==set(Q)
assert round(200*math.atan(.57)/(2*math.pi))==16
assert round(400*(math.atan2(-2.65,-1.33)%(2*math.pi))/(2*math.pi))==270
assert int('101110',2)*.05==2.3000000000000003 or math.isclose(int('101110',2)*.05,2.3)
eps=.01;assert math.isclose(400*eps/((1-eps)**2*(1+eps)),4.040808121216162)
report={}
for kind,name in [('guide','测控电路_2018—2023分章考点与课件对照.pdf'),('exam','测控电路_2018—2023分章真题与答案.pdf')]:
    path=OUT/name;doc=pdfium.PdfDocument(str(path));reader=PdfReader(path)
    sheets=[]
    for start in range(0,len(doc),16):
        ids=list(range(start,min(start+16,len(doc))));sheet=Image.new('RGB',(4*300,math.ceil(len(ids)/4)*438),'#dde4e8');draw=ImageDraw.Draw(sheet)
        for j,i in enumerate(ids):
            im=doc[i].render(scale=1.25).to_pil();im.save(QA/f'{kind}_{i+1:03d}.png');im.thumbnail((290,410))
            x=j%4*300;y=j//4*438;sheet.paste(im,(x+5,y+22));draw.text((x+10,y+5),f'{kind} {i+1}',fill='black')
        sheet.save(QA/f'{kind}_contact_{start+1:03d}.jpg');sheets.append(str(QA/f'{kind}_contact_{start+1:03d}.jpg'))
    report[kind]={'pages':len(doc),'bytes':path.stat().st_size,'outline_count':len(reader.outline),'contact_sheets':sheets}
    assert all(abs(float(p.mediabox.width)-595.276)<1 and abs(float(p.mediabox.height)-841.89)<1 for p in reader.pages)
    assert reader.outline
report['question_count']=len(Q);report['notes_count']=len(NOTES);report['source_segments']=sum(len(s) for v in seg.values() for s in v.values())
(QA/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(report,ensure_ascii=False))
