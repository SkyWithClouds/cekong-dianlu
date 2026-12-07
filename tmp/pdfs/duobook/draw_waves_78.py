from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

OUT=Path(__file__).resolve().parent/'assets'
INK=HexColor('#18334B')
def axes(c,labels,width,height,x0,x1,ticks):
    c.setStrokeColor(HexColor('#B5C4CE')); c.setLineWidth(.4)
    for x,lab in ticks:
        c.setDash(2,3); c.line(x,30,x,height-12);c.setDash()
        c.setFillColor(INK);c.setFont('Helvetica',8);c.drawCentredString(x,17,lab)
    c.setStrokeColor(INK);c.setFillColor(INK)
    for j,name in enumerate(labels):
        y=height-35-j*33
        c.setFont('Helvetica',10);c.drawString(6,y+3,name)
        c.setStrokeColor(HexColor('#CFD8DF'));c.line(x0,y,x1,y)
    c.setStrokeColor(INK);c.setLineWidth(1.3)

def wave(c,vals,times,y,x0,x1,total):
    pts=[(x0+times[0]/total*(x1-x0),y+vals[0]*17)]
    for k in range(len(vals)):
        x=x0+times[k+1]/total*(x1-x0)
        pts.append((x,y+vals[k]*17))
        if k+1<len(vals):pts.append((x,y+vals[k+1]*17))
    p=c.beginPath();p.moveTo(*pts[0])
    for x,z in pts[1:]:p.lineTo(x,z)
    c.drawPath(p)

c=canvas.Canvas(str(OUT/'quad_wave_78.pdf'),pagesize=(520,310))
labels=['A','B','e A+','e B+','e A-','e B-','u o1','u o2']
x0,x1=58,504
axes(c,labels,520,310,x0,x1,[(x0+i/5*(x1-x0),'t'+str(i)) for i in range(1,5)])
wave(c,[0,1,0],[0,1,3,5],275,x0,x1,5)
wave(c,[0,1,0],[0,2,4,5],242,x0,x1,5)
for j,t in enumerate([1,2,3,4]):wave(c,[0,1,0],[0,t,t+.13,5],209-j*33,x0,x1,5)
times=[0];vals=[]
for t in [1,2,3,4]:
    times.extend([t,t+.13]);vals.extend([1,0])
times.append(5);vals.append(1)
wave(c,vals,times,77,x0,x1,5)
wave(c,[1],[0,5],44,x0,x1,5)
c.save()

c=canvas.Canvas(str(OUT/'chain_wave_78.pdf'),pagesize=(520,245))
labels=['1','2','3','4','A','B'];x0,x1=40,505
axes(c,labels,520,245,x0,x1,[(x0+i/8*(x1-x0),str(i*45)) for i in range(9)])
states=['000000','000101','001111','011110','111100','111001','110011','100010']
for j in range(6):wave(c,[int(row[j]) for row in states],list(range(9)),210-j*33,x0,x1,8)
c.save()
print('Created two derived timing figures')
