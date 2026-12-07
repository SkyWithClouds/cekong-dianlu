from pathlib import Path
import json, re
from PIL import Image, ImageDraw, ImageFont
import pdfplumber
from pypdf import PdfReader
from typeset_latex import parse

work=Path(__file__).parent/'latex'
src=work/'guide.pdf'
pages=parse()
reader=PdfReader(str(src))
report={'page_count':len(reader.pages),'expected_topics':len(pages),'headings':[],'out_of_page':[]}
norm=lambda s:re.sub(r'\s+','',s)
with pdfplumber.open(src) as pdf:
    for i,(p,topic) in enumerate(zip(pdf.pages,pages),1):
        text=p.extract_text() or ''
        title=topic['title']
        ok=norm(title) in norm(text)
        report['headings'].append({'page':i,'title':title,'found':ok})
        for ch in p.chars:
            if ch['x0'] < 0 or ch['x1']>p.width+0.5 or ch['top']<0 or ch['bottom']>p.height+0.5:
                report['out_of_page'].append({'page':i,'text':ch['text'],'box':[ch['x0'],ch['top'],ch['x1'],ch['bottom']]})
report['toc_links']=len(reader.pages[1]['/Annots'].get_object())
report['named_destinations']=len(reader.named_destinations)
report['toc_destination_pages']=[reader.get_destination_page_number(reader.named_destinations[a.get_object()['/A']['/D']])+1 for a in reader.pages[1]['/Annots'].get_object()]
report['math_font_embedded']=False
for p in reader.pages:
    for font in p['/Resources'].get('/Font',{}).get_object().values():
        f=font.get_object()
        if 'LatinModernMath' in str(f.get('/BaseFont')):
            d=f['/DescendantFonts'][0].get_object()['/FontDescriptor'].get_object()
            report['math_font_embedded']=any(k in d for k in ['/FontFile','/FontFile2','/FontFile3'])
report['warnings']=re.findall(r'^.*(?:Missing character|Overfull|LaTeX Warning|LaTeX Font Warning).*$',(work/'guide.log').read_text(encoding='utf-8'),re.M)
assert report['page_count']==69
assert all(x['found'] for x in report['headings']),[x for x in report['headings'] if not x['found']]
assert not report['out_of_page']
assert report['toc_links']==67
assert report['toc_destination_pages']==list(range(3,70))
assert report['math_font_embedded']
assert not report['warnings'],report['warnings']
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
images=sorted(work.glob('qa-*.png'))
assert len(images)==69,len(images)
for start in range(0,len(images),12):
    sheet=Image.new('RGB',(1640,1770),'#dce5eb')
    draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(images[start:start+12]):
        im=Image.open(path).convert('RGB');im.thumbnail((390,550))
        x=15+(j%4)*410;y=30+(j//4)*590
        sheet.paste(im,(x,y))
        draw.text((x,y-24),f'{start+j+1:02}',font=font,fill='#18334b')
    sheet.save(work/f'contact_{start//12+1}.jpg',quality=90)
(work/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in report.items() if k!='headings'},ensure_ascii=False))
