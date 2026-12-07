from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
import math
P=Path(__file__).parent/'assets'
navy=HexColor('#18334B'); teal=HexColor('#087D86')

def pi_wave():
 c=canvas.Canvas(str(P/'pi_wave_56.pdf'),pagesize=(490,205));c.setFont('Helvetica',9)
 x0=48; dx=19; y1=153; y2=64
 c.setStrokeColor(HexColor('#A0AAB0'));c.setLineWidth(.6)
 for yy in [y1,y2]: c.line(x0-8,yy,455,yy)
 for t in [0,5,10,15,20]:
  x=x0+dx*t;c.line(x,15,x,190);c.drawCentredString(x,3,str(t))
 c.setFillColor(navy);c.drawString(8,184,'ui / V');c.drawString(8,104,'uo / V');c.drawString(451,3,'t / ms')
 c.setStrokeColor(navy);c.setLineWidth(1.5)
 p=c.beginPath();p.moveTo(x0,y1+24)
 for t in [5,10,15,20]:
  sign=1 if (t//5)%2 else -1;p.lineTo(x0+dx*t,y1+24*sign)
  if t<20:p.lineTo(x0+dx*t,y1-24*sign)
 c.drawPath(p)
 c.setStrokeColor(teal);p=c.beginPath();p.moveTo(x0,y2-20)
 for a,b,v1,v2 in [(0,5,-2,-4),(5,10,0,2),(10,15,-2,-4),(15,20,0,2)]:
  p.lineTo(x0+dx*a,y2+10*v1);p.lineTo(x0+dx*b,y2+10*v2)
 c.drawPath(p)
 c.setFillColor(navy)
 for val in [-4,-2,0,2]:c.drawRightString(40,y2+10*val-3,str(val))
 for val in [-2,2]:c.drawRightString(40,y1+12*val-3,str(val))
 c.save()

def filter_plot():
 c=canvas.Canvas(str(P/'q_curves_56.pdf'),pagesize=(480,185));c.setFont('Helvetica',9)
 x0=45;y0=33;w=385;h=120
 c.setStrokeColor(HexColor('#D5DDE1'));c.setLineWidth(.4)
 for r in [0,.5,1,1.5,2]:
  x=x0+w*r/2;c.line(x,y0,x,y0+h);c.drawCentredString(x,y0-14,str(r))
 for a in [0,.5,1,1.5]:
  y=y0+h*a/1.5;c.line(x0,y,x0+w,y);c.drawRightString(x0-8,y-3,str(a))
 c.setFillColor(navy);c.drawString(7,170,'|H| / |Kp|');c.drawString(430,15,'f / f0')
 for Q,color,dash in [(.5,HexColor('#717C83'),[]),(1/math.sqrt(2),navy,[4,2]),(1,teal,[])]:
  c.setStrokeColor(color);c.setLineWidth(1.5);c.setDash(dash)
  path=c.beginPath()
  for k in range(401):
   r=k/200;a=1/math.sqrt((1-r*r)**2+(r/Q)**2);x=x0+w*r/2;y=y0+h*a/1.5
   (path.moveTo if k==0 else path.lineTo)(x,y)
  c.drawPath(path)
 c.setDash();c.setFillColor(navy);c.drawString(170,170,'Q = 0.5 (gray)    Q = 0.707 (dashed)    Q = 1 (teal)')
 c.save()

def sum_circuit():
 c=canvas.Canvas(str(P/'sum_design_56.pdf'),pagesize=(470,235));c.setStrokeColor(navy);c.setFillColor(navy);c.setLineWidth(1);c.setFont('Helvetica',10)
 def line(x,y,X,Y):c.line(x,y,X,Y)
 def res(x,y,w,label):
  line(x,y,x+12,y);c.rect(x+12,y-5,w-24,10,stroke=1,fill=0);line(x+w-12,y,x+w,y);c.drawCentredString(x+w/2,y+11,label)
 def ground(x,y):
  line(x,y,x,y-10);line(x-10,y-10,x+10,y-10);line(x-6,y-14,x+6,y-14);line(x-2,y-18,x+2,y-18)
 # Summing amplifier with positive reference attenuator.
 path=c.beginPath();path.moveTo(270,75);path.lineTo(270,155);path.lineTo(350,115);path.close();c.drawPath(path)
 c.drawString(277,132,'-');c.drawString(277,90,'+')
 res(40,135,105,'R1 = 10 kOhm');c.drawString(12,131,'u1');line(145,135,270,135)
 res(40,195,105,'R2 = 60 kOhm');c.drawString(12,191,'u2');line(145,195,205,195);line(205,195,205,135)
 line(240,135,240,217);res(240,217,150,'Rf = 30 kOhm');line(390,217,390,115);line(350,115,440,115);c.drawString(443,111,'uo')
 res(40,95,105,'Ra = 10 kOhm');c.drawString(12,91,'u3');line(145,95,270,95)
 line(205,95,205,70);c.rect(200,35,10,35,stroke=1,fill=0);c.drawString(218,48,'Rb = 80 kOhm');ground(205,35)
 for x,y in [(205,135),(240,135),(205,95),(390,115)]:c.circle(x,y,2,stroke=0,fill=1)
 c.save()

pi_wave();filter_plot();sum_circuit()
print('Created 3 vector diagrams for chapters 5 and 6')
