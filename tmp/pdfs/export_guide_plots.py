from pathlib import Path
from reportlab.pdfgen import canvas
import build_guide
from build_guide import plot
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont('PlotMath','C:/Windows/Fonts/timesi.ttf'))

original_label=build_guide.label
def math_label(c,x,y,t,size=9,color=build_guide.NAVY,font='Song'):
    def variable(xx,base,index):
        c.setFillColor(color)
        c.setFont('PlotMath',size)
        c.drawString(xx,y,base)
        dx=pdfmetrics.stringWidth(base,'PlotMath',size)
        c.setFont('PlotMath',size*0.7)
        c.drawString(xx+dx,y-2,index)
        return xx+dx+pdfmetrics.stringWidth(index,'PlotMath',size*0.7)
    if t in ['ui','uo','uC']:
        variable(x,t[0],t[1]);return
    if t=='回充持续 t₀；输入电流在整个周期 T 内始终存在。':
        prefix='回充持续 '
        original_label(c,x,y,prefix,size,color,font)
        xx=x+pdfmetrics.stringWidth(prefix,font,size)
        xx=variable(xx,'t','0')
        original_label(c,xx,y,'；输入电流在整个周期 T 内始终存在。',size,color,font)
        return
    if t=='f / f0（对数坐标）':
        original_label(c,x,y,'f / ',size,color,'PlotMath')
        xx=x+pdfmetrics.stringWidth('f / ','PlotMath',size)
        xx=variable(xx,'f','0')
        original_label(c,xx,y,'（对数坐标）',size,color,font)
        return
    original_label(c,x,y,t,size,color,font)
build_guide.label=math_label

target=Path(__file__).parent/'latex'
for name,height in [('chain',70),('quadrature',145),('pi',125),('hysteresis',130),('filter',135),('charge',105)]:
    c=canvas.Canvas(str(target/(name+'.pdf')),pagesize=(507,height))
    plot(c,name,0,0,507,height)
    c.save()
print('Exported six vector figures.')
