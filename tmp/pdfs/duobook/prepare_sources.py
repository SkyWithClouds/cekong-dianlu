from pathlib import Path
import json
from pypdf import PdfReader
import pypdfium2 as pdfium
from PIL import Image, ImageOps, ImageDraw
ROOT=Path(__file__).resolve().parents[3]
WORK=Path(__file__).resolve().parent
AS=WORK/'assets'
AS.mkdir(exist_ok=True)
r=PdfReader(ROOT/'1/806B历年真题.pdf')
d=pdfium.PdfDocument(str(ROOT/'1/806B历年真题.pdf'))
manifest={}
for n,p in enumerate(r.pages[:28],1):
    entries=[]
    for j,im in enumerate(p.images,1):
        out=AS/f'exam_p{n:02d}_i{j}.png'
        im.image.convert('RGB').save(out)
        entries.append({'file':out.name,'size':im.image.size})
    manifest[str(n)]=entries
    d[n-1].render(scale=1.3).to_pil().save(AS/f'exam_page_{n:02d}.png')
(WORK/'images.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
for start in [1,8,15,22]:
    pages=list(range(start,min(start+7,29)))
    sheet=Image.new('RGB',(7*260,390),'#dddddd')
    dr=ImageDraw.Draw(sheet)
    for k,n in enumerate(pages):
        im=Image.open(AS/f'exam_page_{n:02d}.png'); im.thumbnail((252,355))
        sheet.paste(im,(k*260,25));dr.text((k*260+8,7),f'PDF page {n}',fill='black')
    sheet.save(AS/f'exam_contact_{start}.jpg')
print('Prepared 28 source pages and',sum(map(len,manifest.values())),'original images')
