from pathlib import Path
import pymupdf as m
from PIL import Image,ImageDraw
base=Path(__file__).parent
d=m.open('1/806B历年真题.pdf')
for i, pages in enumerate([[2,6,11,16,20,28],[30,41,50,57,65,68]]):
 im=Image.new('RGB',(1440,1400),'#e4e8eb')
 for j,n in enumerate(pages):
  p=d[n-1]; pm=p.get_pixmap(matrix=m.Matrix(.78,.78),alpha=False)
  xy=(j%3*480+8,j//3*700+35)
  im.paste(Image.frombytes('RGB',(pm.width,pm.height),pm.samples),xy)
  draw=ImageDraw.Draw(im)
  draw.text((xy[0],xy[1]-20),str(n),fill='black')
  for t in range(50,800,50):
   y=xy[1]+int(t*.78)
   draw.text((xy[0]+2,y-6),str(t),fill='#4d6c80')
 im.save(base/f'original-{i}.png')
