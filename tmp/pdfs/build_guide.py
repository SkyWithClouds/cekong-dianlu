from pathlib import Path
import re, math, json, html
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
WORK=ROOT/'tmp'/'pdfs'
OUT=ROOT/'gpt学习辅导'/'测控电路考研复习辅导讲义.pdf'
pdfmetrics.registerFont(TTFont('Song','C:/Windows/Fonts/simsun.ttc'))
pdfmetrics.registerFont(TTFont('Hei','C:/Windows/Fonts/simhei.ttf'))
pdfmetrics.registerFont(TTFont('Math','C:/Windows/Fonts/cambria.ttc'))
pdfmetrics.registerFontFamily('Song',normal='Song',bold='Hei',italic='Song',boldItalic='Hei')
NAVY=colors.HexColor('#18334B'); TEAL=colors.HexColor('#007E87'); GREY=colors.HexColor('#50616E')
LIGHT=colors.HexColor('#EDF4F7'); LINE=colors.HexColor('#CCDAE2')
W,H=595.276,841.89; M=44; CW=W-2*M

def fmt(s):
    s=re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',s)
    s=s.replace('&','&amp;')
    # Raw <sub>, <sup>, <b>, <br/> tags are intentional.
    s=re.sub(r'<(?!/?(?:sub|sup|b|br)\b)', '&lt;', s)
    missing=set(c for c in s if ord(c)>32 and ord(c) not in pdfmetrics.getFont('Song').face.charWidths)
    for ch in missing:
        if ord(ch) not in pdfmetrics.getFont('Math').face.charWidths:
            raise ValueError(f'No font glyph for {ch!r}')
        s=s.replace(ch,'<font name="Math">'+ch+'</font>')
    return s

def style(size=10.5,leading=None,**kw):
    opts=dict(fontName='Song',fontSize=size,leading=leading or size*1.52,
        textColor=NAVY,wordWrap='CJK',spaceAfter=0)
    opts.update(kw)
    return ParagraphStyle('p',**opts)

def label(c,x,y,t,size=9,color=NAVY,font='Song'):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,t)

def line(c,x1,y1,x2,y2,color=NAVY,width=1):
    c.setStrokeColor(color);c.setLineWidth(width);c.line(x1,y1,x2,y2)

def plot(c,kind,x,y,w,h):
    c.saveState(); c.translate(x,y)
    if kind=='chain':
        names=['传感器','放大 / 稳零','检波 / 滤波','采样 / 转换','数字处理']
        bw=(w-4*12)/5
        for i,n in enumerate(names):
            xx=i*(bw+12);c.setFillColor(LIGHT);c.roundRect(xx,18,bw,34,4,fill=1,stroke=0)
            label(c,xx+5,31,n,9)
            if i<4:line(c,xx+bw+1,35,xx+bw+11,35,TEAL)
    elif kind=='quadrature':
        values=[[0,1,1,0,0,1,1,0,0],[0,0,1,1,0,0,1,1,0]]
        start=60;dx=(w-start-15)/8
        for j,vals in enumerate(values):
            yy=h-32-j*43;label(c,0,yy+5,['A','B'][j],10)
            for i in range(8):
                a=yy+vals[i]*22;b=yy+vals[i+1]*22
                line(c,start+i*dx,a,start+(i+1)*dx,a,TEAL,1.4)
                line(c,start+(i+1)*dx,a,start+(i+1)*dx,b,TEAL,1.4)
        label(c,0,18,'计数边沿',9)
        for i in range(1,9):
            xx=start+i*dx;line(c,xx,13,xx,29,TEAL,1.4)
        label(c,60,0,'00 → 10 → 11 → 01 → 00，每个原始周期计 4 次',9)
    elif kind=='pi':
        start=55;dx=(w-start-20)/4
        label(c,0,h-25,'ui',10);label(c,0,45,'uo',10)
        yy=h-40
        for i in range(4):
            a=yy+(12 if i%2==0 else -12);line(c,start+i*dx,a,start+(i+1)*dx,a,TEAL,1.4)
            if i<3:line(c,start+(i+1)*dx,a,start+(i+1)*dx,yy-a+yy,TEAL,1.4)
        vals=[(-2,-4),(0,2),(-2,-4),(0,2)]
        for i,(a,b) in enumerate(vals):
            ya=50+a*7;yb=50+b*7;line(c,start+i*dx,ya,start+(i+1)*dx,yb,TEAL,1.5)
            if i<3:line(c,start+(i+1)*dx,yb,start+(i+1)*dx,50+vals[i+1][0]*7,TEAL,1.5)
            label(c,start+i*dx,0,str(i*5)+' ms',8)
        label(c,start+4*dx-18,0,'20 ms',8)
    elif kind=='hysteresis':
        ox=150;oy=h/2;scale=(w-150)/12
        line(c,30,oy,w-30,oy,GREY,.6);line(c,ox,10,ox,h-10,GREY,.6)
        # x thresholds -2 and 6, output y +-12, relative x origin at 140
        origin=150; xl=origin-2*scale;xh=origin+6*scale;lo=25;hi=h-25
        line(c,25,hi,xh,hi,TEAL,1.7);line(c,xh,hi,xh,lo,TEAL,1.7)
        line(c,xl,lo,w-25,lo,TEAL,1.7);line(c,xl,lo,xl,hi,TEAL,1.7)
        label(c,xl-10,oy+5,'-2 V',9);label(c,xh-8,oy+5,'6 V',9)
        label(c,25,hi+5,'+12 V',9);label(c,w-65,lo-14,'-12 V',9)
        label(c,160,hi-16,'输入上升 →',9);label(c,200,lo+10,'← 输入下降',9)
    elif kind=='filter':
        left=45;bottom=25;pw=w-60;ph=h-50
        line(c,left,bottom,w-10,bottom,GREY,.6);line(c,left,bottom,left,h-10,GREY,.6)
        for idx,(q,col) in enumerate([(0.5,GREY),(1/math.sqrt(2),TEAL),(2,colors.HexColor('#B26D20'))]):
            pts=[]
            for i in range(180):
                z=-1.3+2.6*i/179;r=10**z
                gain=20*math.log10(1/math.sqrt((1-r*r)**2+(r/q)**2))
                pts.append((left+(z+1.3)/2.6*pw,bottom+(gain+50)/60*ph))
            for a,b in zip(pts,pts[1:]):line(c,*a,*b,col,1.1)
            label(c,60+idx*130,h-12,f'Q = {q:.3g}',9,col)
        label(c,left-33,bottom,'-50 dB',8);label(c,left-22,bottom+50/60*ph,'0 dB',8)
        label(c,w/2-20,3,'f / f0（对数坐标）',8)
    elif kind=='charge':
        start=55;dx=(w-80)/3
        label(c,0,h-25,'uC',9); label(c,0,28,'脉冲',9)
        for i in range(3):
            xx=start+i*dx;yy=62
            line(c,xx,yy,xx+.22*dx,h-18,TEAL,1.4);line(c,xx+.22*dx,h-18,xx+dx,yy,TEAL,1.4)
            line(c,xx,20,xx,40,TEAL,1.4);line(c,xx,40,xx+.22*dx,40,TEAL,1.4)
            line(c,xx+.22*dx,40,xx+.22*dx,20,TEAL,1.4);line(c,xx+.22*dx,20,xx+dx,20,TEAL,1.4)
        label(c,62,2,'回充持续 t₀；输入电流在整个周期 T 内始终存在。',9)
    c.restoreState()

def parse():
    data='\n\n---PAGE---\n\n'.join(p.read_text(encoding='utf-8') for p in sorted(WORK.glob('guide_*.md')))
    pages=[]
    for sec in data.split('---PAGE---'):
        lines=[x.rstrip() for x in sec.strip().splitlines()]
        if not lines:continue
        title=lines.pop(0).removeprefix('# ')
        chap=lines.pop(0).removeprefix('@chapter ')
        source=''
        if lines and lines[0].startswith('@source '):source=lines.pop(0)[8:]
        blocks=[];buf=[]
        def flush():
            if buf:blocks.append(('p',' '.join(buf)));buf.clear()
        i=0
        while i<len(lines):
            s=lines[i];i+=1
            if not s.strip():flush();continue
            if s.startswith('|'):
                flush();rows=[]
                while True:
                    if not re.match(r'^\|[ :|-]+\|$',s):rows.append([x.strip() for x in s.strip('|').split('|')])
                    if i>=len(lines) or not lines[i].startswith('|'):break
                    s=lines[i];i+=1
                blocks.append(('table',rows));continue
            if s.startswith('## '):flush();blocks.append(('h',s[3:]));continue
            if s.startswith('@'):
                flush();cmd,_,val=s.partition(' ');blocks.append((cmd[1:],val));continue
            if s.startswith('- '):flush();blocks.append(('p','• '+s[2:]));continue
            buf.append(s)
        flush();pages.append(dict(title=title,chapter=chap,source=source,blocks=blocks))
    return pages

def draw_block(c,kind,val,y,size=10.5,dry=False):
    if kind=='h':
        p=Paragraph(fmt(val),style(12,18,fontName='Hei',textColor=TEAL));_,hh=p.wrap(CW,1000)
        if not dry:p.drawOn(c,M,y-hh-5)
        return y-hh-10
    if kind in ('p','eq','note'):
        sz=size if kind=='p' else size-.1
        pad=8 if kind!='p' else 0
        p=Paragraph(fmt(val),style(sz,leftIndent=0));_,hh=p.wrap(CW-pad*2,1000)
        if not dry:
            if pad:c.setFillColor(LIGHT);c.roundRect(M,y-hh-pad*2,CW,hh+pad*2,3,fill=1,stroke=0)
            p.drawOn(c,M+pad,y-hh-pad)
        return y-hh-pad*2-(8 if kind=='p' else 9)
    if kind=='table':
        n=len(val[0]); widths=[CW/n]*n
        if n==2:widths=[CW*.28,CW*.72]
        if n==3:widths=[CW*.23,CW*.39,CW*.38]
        cells=[[Paragraph(fmt(t),style(size-.8,(size-.8)*1.38,fontName='Hei' if ri==0 else 'Song',textColor=colors.white if ri==0 else NAVY)) for t in row] for ri,row in enumerate(val)]
        tb=Table(cells,colWidths=widths)
        tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,LIGHT]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,-1),.3,LINE)]))
        _,hh=tb.wrap(CW,1000)
        if not dry:tb.drawOn(c,M,y-hh)
        return y-hh-10
    if kind=='fig':
        name,ws,hs,caption=val.split('|');im=WORK/'book_assets'/(name+'.png')
        iw,ih=Image.open(im).size;ww=min(float(ws),CW);hh=min(float(hs),ih/iw*ww);ww=hh*iw/ih
        if not dry:c.drawImage(str(im),M+(CW-ww)/2,y-hh,width=ww,height=hh,mask='auto')
        y-=hh+5;p=Paragraph(fmt(caption),style(8.3,11,textColor=GREY,alignment=1));_,h2=p.wrap(CW,500)
        if not dry:p.drawOn(c,M,y-h2)
        return y-h2-10
    if kind=='plot':
        name,hs,caption=val.split('|');hh=float(hs)
        if not dry:plot(c,name,M,y-hh,CW,hh)
        y-=hh+6
        p=Paragraph(fmt(caption),style(8.3,11,textColor=GREY));_,h2=p.wrap(CW,500)
        if not dry:p.drawOn(c,M,y-h2)
        return y-h2-10
    if kind=='toc':return y
    raise ValueError(kind)

def main():
    pages=parse();c=canvas.Canvas(str(OUT),pagesize=(W,H));c.setTitle('测控电路考研复习辅导讲义');c.setAuthor('学习辅导 · 依据用户提供课件与试题编写')
    report=[]
    for i,p in enumerate(pages,1):
        c.bookmarkPage(f'p{i}');c.addOutlineEntry(p['title'],f'p{i}',0,False)
        if i==1:
            c.setFillColor(NAVY);c.rect(0,H-330,W,330,fill=1,stroke=0)
            label(c,M,H-72,'COURSE REVIEW  /  806B',12,colors.HexColor('#8BD6DA'),'Hei')
            label(c,M,H-140,'测控电路',35,colors.white,'Hei');label(c,M,H-195,'考研复习辅导讲义',27,colors.white,'Hei')
            label(c,M,H-247,'基础恢复 · 知识梳理 · 真题例题 · 分层练习',12,colors.white)
            y=H-365
        else:
            label(c,M,H-32,'测控电路  /  '+p['chapter'],9,TEAL,'Hei')
            line(c,M,H-40,W-M,H-40,LINE,.7)
            title=Paragraph(fmt(p['title']),style(19,25,fontName='Hei'));_,th=title.wrap(CW,150);title.drawOn(c,M,H-57-th);y=H-65-th
            if p['source']:
                q=Paragraph(fmt('依据：'+p['source']),style(8.2,11,textColor=GREY));_,qh=q.wrap(CW,100);q.drawOn(c,M,y-qh);y-=qh+12
        initial=y
        if any(k=='toc' for k,v in p['blocks']):
            # Two compact columns, all page titles point to exact physical PDF pages.
            subset=list(enumerate(pages,1))[2:]
            half=math.ceil(len(subset)/2)
            for j,(pi,pag) in enumerate(subset):
                col=j//half;row=j%half;xx=M+col*(CW/2+7);yy=initial-row*18
                tit=pag['title'];q=Paragraph(fmt(tit),style(8.5,10));_,qh=q.wrap(CW/2-34,20);q.drawOn(c,xx,yy-qh)
                label(c,xx+CW/2-23,yy-9,str(pi),8.5,TEAL)
                c.linkRect('',f'p{pi}',(xx,yy-15,xx+CW/2-5,yy+1),relative=0,thickness=0)
            y=initial-half*18
        else:
            selected=10.5
            for sz in [10.5,10.2,9.9,9.6]:
                trial=initial
                for k,v in p['blocks']:trial=draw_block(c,k,v,trial,sz,True)
                if trial>=51:selected=sz;break
            if trial<51:raise RuntimeError(f'Page {i} {p["title"]} overflows: bottom={trial:.1f}')
            for k,v in p['blocks']:y=draw_block(c,k,v,y,selected)
        line(c,M,40,W-M,40,LINE,.6);label(c,M,25,'资料内页码均指 PDF 物理页；例题解答为重新推导。',7.5,GREY)
        c.setFont('Song',8);c.setFillColor(GREY);c.drawRightString(W-M,25,f'{i} / {len(pages)}')
        report.append({'page':i,'title':p['title'],'bottom_y':round(y,1),'font_size':locals().get('selected',10.5)})
        c.showPage()
    c.save();(WORK/'layout_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(OUT),'pages':len(pages),'min_bottom':min(x['bottom_y'] for x in report)},ensure_ascii=False))

if __name__=='__main__':main()
