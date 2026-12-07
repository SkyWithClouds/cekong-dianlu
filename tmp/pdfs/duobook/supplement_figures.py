from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import math
P=Path(__file__).resolve().parent/'assets'
ink=HexColor('#193447'); gray=HexColor('#A5ADB2'); teal=HexColor('#176D73')
def base(name,size):
 c=canvas.Canvas(str(P/name),pagesize=size);c.setStrokeColor(ink);c.setFillColor(ink);c.setFont('Helvetica',10);c.setLineWidth(1);return c
def op(c,x,y,label):
 p=c.beginPath();p.moveTo(x,y-28);p.lineTo(x,y+28);p.lineTo(x+56,y);p.close();c.drawPath(p)
 c.drawString(x+5,y+13,'-');c.drawString(x+5,y-20,'+');c.drawCentredString(x+22,y-3,label)
def res(c,x,y,X,Y,label):
 if y==Y:
  m=(x+X)/2;c.line(x,y,m-16,y);c.rect(m-16,y-4,32,8);c.line(m+16,y,X,Y);c.drawCentredString(m,y+10,label)
 else:
  m=(y+Y)/2;c.line(x,y,x,m-12);c.rect(x-4,m-12,8,24);c.line(x,m+12,X,Y);c.drawString(x+7,m-3,label)
def ground(c,x,y):
 c.line(x,y,x,y-7)
 for n,w in enumerate([9,6,3]):c.line(x-w,y-7-4*n,x+w,y-7-4*n)
def cap(c,x,y,Y,label):
 m=(y+Y)/2;c.line(x,y,x,m+3);c.line(x-10,m+3,x+10,m+3);c.line(x-10,m-3,x+10,m-3);c.line(x,m-3,x,Y);c.drawString(x+14,m-3,label)
def dot(c,x,y):c.circle(x,y,2,stroke=0,fill=1)
c=base('hysteresis_ref.pdf',(400,170));op(c,205,90,'N');c.line(205,108,160,108);c.drawString(140,111,'ui');c.line(261,90,370,90);c.drawString(373,86,'uo')
c.line(205,72,170,72);res(c,170,72,170,20,'Rb');c.drawString(157,5,'UR');c.line(170,72,110,72);c.line(110,72,110,145);res(c,110,145,320,145,'Ra');c.line(320,145,320,90);dot(c,170,72);dot(c,320,90);c.save()
c=base('autozero_states.pdf',(510,355))
for offset,label in [(180,'(a) Clock HIGH: calibration'),(0,'(b) Clock LOW: signal amplification')]:
 c.saveState();c.translate(0,offset);c.drawString(10,164,label);op(c,125,95,'N1');res(c,28,113,125,113,'R1');c.line(181,95,235,95);c.line(100,113,100,145);res(c,100,145,215,145,'R2');c.line(215,145,215,95);dot(c,100,113);dot(c,215,95)
 c.line(125,77,100,77);cap(c,100,77,25,'C1');ground(c,100,25)
 if offset:
  ground(c,28,113);op(c,315,95,'N2');c.line(235,95,270,95);c.line(270,95,270,113);c.line(270,113,315,113);c.line(315,77,290,77);ground(c,290,77)
  c.line(371,95,460,95);c.line(460,95,460,40);c.line(460,40,140,40);c.line(140,40,140,60);c.line(140,60,100,60);dot(c,100,60);c.drawString(275,20,'Sa1, Sa2 ON; Sb1, Sb2 OFF')
 else:
  c.drawString(10,117,'Ui');c.drawString(240,91,'Uo');c.drawString(275,84,'C1 holds calibration voltage');c.drawString(275,65,'N2 isolated from C1');c.drawString(275,20,'Sb1, Sb2 ON; Sa1, Sa2 OFF')
 c.restoreState()
c.save()
c=base('rectifier_states.pdf',(510,350))
for offset,high in [(175,True),(0,False)]:
 c.saveState();c.translate(0,offset);c.drawString(10,158,'(a) us > 0: VD1 ON, VD2 OFF' if high else '(b) us < 0: VD2 ON, VD1 OFF')
 op(c,120,80,'N1');op(c,340,80,'N2');res(c,30,98,120,98,'R1');ground(c,30,98)
 c.line(120,62,100,62);c.drawString(80,53,'us');c.line(340,62,320,62);c.drawString(300,53,'us')
 res(c,250,98,340,98,'R3');c.drawString(253,82,'A');c.line(396,80,470,80);c.drawString(474,76,'uo');c.line(320,98,320,133);res(c,320,133,435,133,'R4');c.line(435,133,435,80);dot(c,320,98);dot(c,435,80)
 c.line(100,98,100,135);res(c,100,135,250,135,'R2');c.line(250,135,250,98);dot(c,100,98);dot(c,250,98)
 if high:
  c.line(176,80,195,80);c.line(195,80,195,118);c.line(195,118,100,118);dot(c,100,118)
 else:
  c.line(176,80,250,80);c.line(250,80,250,98)
 c.drawString(90,17,'uo = us' if high else 'uo = [1 - R2 R4 / (R1 R3)] us');c.restoreState()
c.save()
def plot(name,rows,xmax,labels):
 w=510;rh=68;h=rh*len(rows)+35;c=base(name,(w,h));x0=55;x1=480
 for j,(ylabel,fn,limits) in enumerate(rows):
  y0=h-27-rh*j-rh/2;vmin,vmax=limits;scale=48/(vmax-vmin);zero=y0-(vmin+vmax)*scale/2
  c.setStrokeColor(gray);c.setLineWidth(.5);c.line(x0,zero,x1,zero);c.drawString(4,y0+27,ylabel)
  ticks=([0,10] if vmax==12 else [0,5] if vmax==6 else [-.5,0,.5] if vmax==.7 else [v for v in [-1,0,1] if vmin<=v<=vmax])
  c.setFont('Helvetica',8)
  for val in ticks:c.drawRightString(x0-6,zero+val*scale-3,str(val))
  c.setFont('Helvetica',10)
  for xx in labels:
   x=x0+(x1-x0)*xx/xmax;c.setDash(2,3);c.line(x,y0-26,x,y0+26);c.setDash()
   if j==len(rows)-1:c.drawCentredString(x,8,str(xx))
  c.setStrokeColor(ink if j%2==0 else teal);c.setLineWidth(1.3);p=c.beginPath()
  for k in range(1601):
   t=xmax*k/1600;x=x0+(x1-x0)*t/xmax;y=zero+scale*fn(t);(p.moveTo if k==0 else p.lineTo)(x,y)
  c.drawPath(p)
 c.save()
plot('rectifier_wave.pdf',[('us / Um',lambda t:math.sin(2*math.pi*t),(-1.2,1.2)),('uo / Um',lambda t:abs(math.sin(2*math.pi*t)),(-.2,1.2)),('reversed',lambda t:-abs(math.sin(2*math.pi*t)),(-1.2,.2))],2,[0,.5,1,1.5,2])
plot('psd_wave.pdf',[('Uc',lambda t:1 if math.sin(2*math.pi*t)>=0 else 0,(-.2,1.2)),('us / Um',lambda t:-math.sin(2*math.pi*t),(-1.2,1.2)),('uA / Um',lambda t:max(0,math.sin(2*math.pi*t)),(-.2,1.2)),('uo / Um',lambda t:-abs(math.sin(2*math.pi*t)),(-1.2,.2))],2,[0,.5,1,1.5,2])
plot('cascade_wave.pdf',[('ui / V',lambda t:0 if t<5 or t>=35 else (.5*(t-5) if t<15 else (5 if t<25 else .5*(35-t))),(-1,6)),('uo1 / V',lambda t:0 if t<5 or 15<=t<25 or t>=35 else (-.5 if t<15 else .5),(-.7,.7)),('uo / V',lambda t:0 if t<5 or t>=35 else (t-5 if t<15 else (10 if t<25 else 35-t)),(-2,12))],40,[0,5,15,25,35,40])
print('Created six verified vector figures')
