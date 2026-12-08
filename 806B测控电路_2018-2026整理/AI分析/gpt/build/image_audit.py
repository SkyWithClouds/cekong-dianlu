from model import *
from PIL import Image,ImageOps,ImageDraw
def main():
    fs=list((B/'images').glob('*.png'))
    for k in range(0,len(fs),12):
        canvas=Image.new('RGB',(1200,1600),'#eeeeee'); d=ImageDraw.Draw(canvas)
        for i,p in enumerate(fs[k:k+12]):
            im=Image.open(p).convert('RGB');thumb=ImageOps.contain(im,(390,360));x=(i%3)*400;y=(i//3)*400
            d.text((x+5,y+4),p.stem,fill='black');canvas.paste(thumb,(x+(400-thumb.width)//2,y+28))
        canvas.save(B/f'contact-{k//12}.jpg')
    print([(p.name,Image.open(p).size) for p in fs if '2025' in p.name or '2026' in p.name])
if __name__=='__main__':main()
