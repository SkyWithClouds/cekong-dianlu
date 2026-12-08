from model import *
from PIL import Image,ImageDraw,ImageOps
NAME='806B测控电路_2018-2026命题趋势与真题合集'
doc=fitz.open(OUT/(NAME+'.pdf'));qa=B/'qa';qa.mkdir(exist_ok=True)
for start in range(0,len(doc),12):
    canvas=Image.new('RGB',(1200,1600),'#d7dee0');draw=ImageDraw.Draw(canvas)
    for k in range(start,min(start+12,len(doc))):
        pix=doc[k].get_pixmap(matrix=fitz.Matrix(.55,.55));im=Image.frombytes('RGB',[pix.width,pix.height],pix.samples);im=ImageOps.contain(im,(390,370))
        i=k-start;x=i%3*400;y=i//3*400;canvas.paste(im,(x+(400-im.width)//2,y+25));draw.text((x+8,y+5),f'PDF p{k+1}',fill='black')
    canvas.save(qa/f'sheet-{start//12+1}.jpg')
dst=load('pdf_destinations.json')
selected=[0,1,2,4,6,8,9,10,11,dst['questions']['y2018-q7'],dst['questions']['y2025-q3'],dst['questions']['y2026-q3'],dst['questions']['y2026-q8'],len(doc)-2]
for k in selected:doc[k].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(qa/f'page-{k+1}.png')
print('Review sheets',len(list(qa.glob('sheet*.jpg'))),'selected pages',len(selected))
