from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
W=Path(__file__).resolve().parent/'assets'
def op(c,x,y):
 p=c.beginPath();p.moveTo(x,y-32);p.lineTo(x,y+32);p.lineTo(x+65,y);p.close();c.drawPath(p)
 c.drawString(x+6,y+13,'-');c.drawString(x+6,y-20,'+')
def resistor(c,x1,y1,x2,y2,t):
 if y1==y2:
  m=(x1+x2)/2;c.line(x1,y1,m-16,y1);c.rect(m-16,y1-4,32,8);c.line(m+16,y1,x2,y2);c.drawCentredString(m,y1+9,t)
 else:
  m=(y1+y2)/2;c.line(x1,y1,x1,m-12);c.rect(x1-4,m-12,8,24);c.line(x1,m+12,x2,y2);c.drawString(x1+9,m-3,t)
def ground(c,x,y):
 c.line(x,y,x,y-8);c.line(x-9,y-8,x+9,y-8);c.line(x-6,y-12,x+6,y-12);c.line(x-3,y-16,x+3,y-16)
c=canvas.Canvas(str(W/'basic_opamps.pdf'),pagesize=(480,185))
c.setStrokeColor(HexColor('#193447'));c.setFillColor(HexColor('#193447'));c.setFont('Helvetica',10);c.setLineWidth(1)
op(c,98,88);resistor(c,18,106,98,106,'Ri');c.line(163,88,218,88);c.drawString(201,73,'uo');c.drawString(5,114,'ui')
c.line(76,106,76,150);resistor(c,76,150,185,150,'Rf');c.line(185,150,185,88);c.line(98,70,78,70);ground(c,78,70)
c.drawCentredString(120,12,'(a) Inverting: H = -Rf / Ri')
op(c,337,88);c.line(337,70,275,70);c.drawString(258,70,'ui');c.line(402,88,464,88);c.drawString(448,72,'uo')
c.line(337,106,315,106);c.line(315,106,315,150);resistor(c,315,150,430,150,'Rf');c.line(430,150,430,88);resistor(c,258,106,315,106,'Rg');ground(c,258,106)
c.drawCentredString(365,12,'(b) Non-inverting: H = 1 + Rf / Rg')
c.save()
print('Vector basics diagram ready')
