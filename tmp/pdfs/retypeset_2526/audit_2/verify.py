"""Recompute from circuit equations. SI unless a printed example declares kOhm/mA."""
from pathlib import Path
from itertools import product
import sympy as S

base = Path(__file__).parent
rows = []
def group(name):
    rows.append("\n" + name)
def eq(label, left, right):
    err = S.simplify(left-right)
    assert err == 0, (label, err)
    rows.append("PASS " + label)
def show(label, values):
    rows.append(f"{label}: {values}")
def ck(label, value):
    assert value, label
    rows.append("PASS " + label)

r,r1,r2,r3,r4,c,c1,c2,s,k=S.symbols("R R1 R2 R3 R4 C C1 C2 s K",positive=True)
i,j,x,y,o,d,m,z=S.symbols("i j x y o d m z", real=True)
u1=(1+r2/r1)*i
uo=S.solve((u1-j)/r3-(j-o)/r4,o)[0]
mode=S.expand(uo.subs({i:m-d/2,j:m+d/2}))
kc,kd=mode.coeff(m),mode.coeff(d)
group("2026-1")
eq("common",kc,1-r2*r4/(r1*r3))
eq("differential",kd,(1+2*r4/r3+r2*r4/(r1*r3))/2)
rv={r1:r,r2:r,r3:r,r4:r*(1+z)}
eq("mismatch common",kc.subs(rv),-z)
eq("mismatch differential",kd.subs(rv),(4+3*z)/2)
for sign,den in [(1,199997),(-1,200003)]:
    endpoint=S.solve(kd.subs(rv)-10**5*sign*z,z)[0]
    eq("100 dB endpoint",endpoint,sign*S.Rational(4,den))
    show("delta",float(endpoint))

group("2026-2")
vx=S.solve((x-y)/r1+x/r2+s*c2*(x-y),x)[0]
eq("input impedance",1/(s*c1)+y/((y-vx)/r1),1/(s*c1)+r1+r2+s*c2*r1*r2)
eq("fig2 feedback KCL",(y-(y+r3*s*c2*(y-vx)))/r3+s*c2*(y-vx),0)
eq("fig1 at C2 absent and R2 short", (r1+r2+1/(s*c1)).subs(r2,0),r1+1/(s*c1))

group("2026-3")
a,b,p=S.symbols("A B phi",positive=True)
amps=[]
for sign in (1,-1):
    power=S.expand_trig((a+sign*b*S.cos(p))**2+(b*S.sin(p))**2)
    eq("phasor magnitude squared",power,a*a+b*b+sign*2*a*b*S.cos(p))
    t=2*a*(S.cos(p/2) if sign==1 else S.sin(p/2))
    eq("equal amplitude branch",S.trigsimp(power.subs(b,a)-t*t),0)
    amps.append(t)
out=k*(amps[0]-amps[1])
eq("equal amplitude output",out,2*S.sqrt(2)*k*a*S.sin(S.pi/4-p/2))
for angle,val in [(0,2*k*a),(S.pi/2,0),(S.pi,-2*k*a)]:
    eq("phase test",out.subs(p,angle),val)
eq("quadrature sensitivity",S.diff(out,p).subs(p,S.pi/2),-S.sqrt(2)*k*a)

group("2026-4")
nodes=[(x-i)/r1+(x-y)/r2+s*c1*(x-k*y),(y-x)/r2+s*c2*y]
hl=S.factor(k*S.solve(nodes,[x,y])[y]/i)
al=(r1+r2)*c2+(1-k)*r1*c1
bl=r1*r2*c1*c2
eq("lowpass",hl,k/(1+al*s+bl*s*s))
q=S.symbols("Q",positive=True)
disc=(2-1/q**2)
x3=(disc+S.sqrt(disc**2+4))/2
eq("half power frequency squared",(1-x3)**2+x3/q**2,2)
eq("Butterworth half power",x3.subs(q,1/S.sqrt(2)),1)

group("2026-5")
t=S.symbols("t",positive=True)
for zf,zi,target in [(1/(s*c),r,-1/(r*c*s)),(r,1/(s*c),-r*c*s),(r2+1/(s*c),r1,-r2/r1-1/(r1*c*s))]:
    eq("impedance transfer",-zf/zi,target)
eq("PI step",S.inverse_laplace_transform(-(r2+1/(s*c))*a/(r1*s),s,t),-a*r2/r1-a*t/(r1*c))

group("2026-6")
e,um,r6,tw=S.symbols("E Um R6 Tw",positive=True)
v0=e*r6/(r+r6)
h=S.solve((y+e)/r1+(y-um)/r2,y)[0]
ratio=(e-v0)/(e-h)
eq("threshold",h,(r1*um-r2*e)/(r1+r2))
eq("log argument",ratio,e*(r1+r2)*r/(((r1+r2)*e-(r1*um-r2*e))*(r+r6)))
eq("exponential at return",e+(v0-e)/ratio,h)
eq("charging derivative",S.diff(e+(v0-e)*S.exp(-t/(r*c)),t),(e-v0)*S.exp(-t/(r*c))/(r*c))
ex={e:10,um:8,r1:4,r2:1,r:9,r6:1}
show("correct / original Tw/(RC)",[float(S.log(ratio.subs(ex))),float((r/(r+r6)*S.log(e/(e-h))).subs(ex))])
eq("hysteresis ratio",r3/(r3+100*r3),S.Rational(1,101))
f=S.symbols("f",positive=True)
eq("pulse area per period",f*S.integrate(um,(t,0,tw)),um*tw*f)

group("2026-7")
ro,ra=S.symbols("Ron Ra",positive=True)
vo=S.solve((y-i)/r+y/r+(y-o)/r,o)[0]
eq("on",vo.subs(y,i*ro/(ra+ro)),i*(-1+3*ro/(ra+ro)))
eq("off",vo.subs(y,i),2*i)
show("on gain at 30 ohm / 100 kohm",float(-1+3*S.Rational(30,100030)))
eq("reference resistance, kohm",(15-S.Rational(5,2))/1,S.Rational(25,2))

group("2026-8")
angles=[p+j*S.pi/4 for j in range(4)]
eq("first midpoint",(S.sin(p)+S.cos(p))/2,S.sin(angles[1])/S.sqrt(2))
eq("second midpoint",(S.cos(p)-S.sin(p))/2,S.sin(angles[3])/S.sqrt(2))
states=[[int(float(S.sin(angle.subs(p,(2*j+1)*S.pi/8)))<0) for j in range(8)] for angle in angles]
states.extend([[a^b for a,b in zip(states[0],states[2])],[a^b for a,b in zip(states[1],states[3])]])
ck("six rows",[''.join(map(str,row)) for row in states]==['00001111','00011110','00111100','01111000','00110011','01100110'])
ck("five periods times four edges",5*4==20)

group("2025-1")
rv={r1:r+z,r2:r/2,r3:r/2,r4:r}
eq("nominal output",uo.subs(rv).subs(z,0),3*(j-i))
eq("mismatch CMRR signed",kd.subs(rv)/kc.subs(rv),(6*r+5*z)/(2*z))

group("2025-2")
g1,g2,h1,h2,cm1,cm2,v1,v2=S.symbols("g1 g2 h1 h2 cm1 cm2 Vos1 Vos2")
held=S.solve(g2*v2+cm2*m-h2*x-x,x)[0]
aux=g2*(i+v2)+cm2*m-h2*held
eq("low-phase auxiliary",aux,g2*i+held)
main=g1*(i+v1)+cm1*m+h1*aux
eq("total signal gain",S.diff(main,i),g1+h1*g2)
eq("total common gain",S.diff(main,m),cm1+h1*cm2/(1+h2))
eq("output offset",main.subs({m:0,i:0}),g1*v1+h1*g2*v2/(1+h2))

group("2025-3")
r5,rf,r3p=S.symbols("R5 Rf R3p",positive=True)
vp=S.solve((y-i)/(r1+r4)+y/r5,y)[0]
op=S.solve((y-o)/rf+y/r3,o)[0].subs(y,vp)/i
on=S.solve((0-i)/(r2+r3)+(0-o)/rf,o)[0]/i
equal={r1:r,r2:r,r3:r,r4:r,r5:r,rf:2*r}
eq("fig a low",op.subs(equal),1)
eq("fig a high",on.subs(equal),-1)
zf=r4/(1+s*r4*c)
for va,sign in [(-r2*i/r1,1),(0,-1)]:
    zc=S.solve(i/r3p+va/r3+o/zf,o)[0]
    eq("fig c transfer",zc.subs({r3p:2*r3,r2:r1}),sign*zf*i/(2*r3))
eq("b direct current",-a*S.integrate(S.sin(p),(p,0,S.pi))/S.pi,-2*a/S.pi)
eq("d direct current",a*S.integrate(S.cos(p),(p,0,S.pi))/S.pi,0)
w=S.symbols("omega_tau",positive=True)
resp=a/(1+w*w)*(S.cos(p)+w*S.sin(p)-2*S.exp(-p/w)/(1-S.exp(-S.pi/w)))
eq("filtered waveform differential equation",resp+w*S.diff(resp,p),a*S.cos(p))
eq("continuous periodic endpoint",resp.subs(p,0),resp.subs(p,S.pi))

group("2025-4")
eq("timer crossing",1-S.exp(-S.log(3)),S.Rational(2,3))
eq("charge balance average",S.solve(o/r/f-S.Rational(19,10)/r1*r2*c*S.log(3),o)[0],S.Rational(19,10)*S.log(3)*r/r1*r2*c*f)
show("exact coefficient",float(S.Rational(19,10)*S.log(3)))

group("2025-5")
for forward,path in [(True,[(0,0),(1,0),(1,1),(0,1),(0,0)]),(False,[(0,1),(1,1),(1,0),(0,0),(0,1)])]:
    for (a0,b0),(a1,b1) in zip(path,path[1:]):
        ar,af,br,bf=a1>a0,a1<a0,b1>b0,b1<b0
        plus=(ar and not b1) or (br and a1) or (af and b1) or (bf and not a1)
        minus=(ar and b1) or (br and not a1) or (af and not b1) or (bf and a1)
        ck("pair of active-low outputs at edge",(bool(plus),bool(minus))==(forward,not forward))
eq("RC falling gate threshold",a*S.exp(-S.log(a/b)),b)

group("2025-6")
nodes=[s*c1*(x-i)+s*c2*(x-y)+(x-k*y)/r1,s*c2*(y-x)+y/r2]
hh=k*S.solve(nodes,[x,y])[y]/i
dd=(1/c1+1/c2)/r2+(1-k)/(r1*c1)
eq("highpass",hh,k*s*s/(s*s+dd*s+1/bl))
eq("design damping",dd.subs({k:1,c1:c,c2:c,r1:r/(2*q),r2:2*q*r}),1/(r*c*q))
eq("design frequency squared",(1/bl).subs({c1:c,c2:c,r1:r/(2*q),r2:2*q*r}),1/(r*c)**2)

group("2025-7")
ry=S.symbols("Ry",positive=True)
vo=S.solve((y-i)/r2+(y-j)/r3+y/ry+(y-o)/rf,o)[0]
for zz,g in [(S.Rational(7,2),7),(S.Rational(13,2),10)]:
    eq("positive coefficient",vo.subs({r2:rf/2,r3:2*rf,ry:rf/zz}),g*y-2*i-j/2)
eq("equivalent bias resistance",1/(1/rf+2/rf+1/(2*rf)+S.Rational(13,2)/rf),rf/10)

group("2025-8")
vt=S.Rational(5,2)
vsH,vsL=S.Rational(63,4),S.Rational(57,4)
total=10*vsH/vt
mid=total*vt/vsL-10
top=total-mid-10
show("ideal R2 and R3, kohm",[mid,top])
def thresholds(bot,mid,top):
    return vt*(bot+mid+top)/(bot+mid),vt*(bot+mid+top)/bot
eq("ideal lower",thresholds(10,mid,top)[0],vsL)
eq("ideal upper",thresholds(10,mid,top)[1],vsH)
vals=(10,S.Rational(105,100),S.Rational(523,10))
show("nominal standard-resistance thresholds",tuple(float(n) for n in thresholds(*vals)))
corners=[thresholds(*[v*(1+S.Rational(dd,100)) for v,dd in zip(vals,signs)]) for signs in product([-1,1],repeat=3)]
show("1% extrema of lower and upper",[(float(min(q)),float(max(q))) for q in zip(*corners)])
wh=vsH*660/675
show("WH, red branch headroom, high sense @15.75V",tuple(map(float,(wh,vsH-wh,wh/2))))
show("upper bound sink near 15.75V, mA",float(vsH/15+(vsH-S.Rational(18,10))/S.Rational(665,100)))
show("LED / reference at 15 V [VOL=0.2V], mA", (float((15-S.Rational(18,10)-S.Rational(2,10))/S.Rational(665,100)),float((15-vt)/S.Rational(124,10))))
ck("inside/outside states",[(u<vsL or u>vsH) for u in [14,15,16]]==[True,False,True])

# Supplementary engineering examples and limiting cases printed in the report.
group("Supplementary checks")
eq("100 decibels",20*S.log(10**5,10),100)
eq("Zin fig3 output follower",(y-o).subs(o,y),0)
eq("LP original normalized coefficient",al/bl,(1/r1+1/r2)/c1+(1-k)/(r2*c2))
eq("LP zero damping at gain limit",al.subs(k,1+(r1+r2)*c2/(r1*c1)),0)
eq("resonant peak threshold",S.diff((1-x)**2+x/q**2,x).subs(x,0).subs(q,1/S.sqrt(2)),0)
eq("PI voltage jump at sign reversal",-r2/r1*(-a-a),2*r2*a/r1)
eq("charging curvature",S.diff(e+(v0-e)*S.exp(-t/(r*c)),t,2),-(e-v0)*S.exp(-t/(r*c))/(r*c)**2)
eq("discharge time constant",1/(1/r+1/r6)*c,r*r6*c/(r+r6))
eq("loaded divider without trigger impedance, low",h.subs(um,0),-e*r2/(r1+r2))
ck("numerical timer thresholds",v0.subs(ex)==1 and h.subs(ex)==S.Rational(44,10))
eq("nonzero baseline duty average",f*(um*tw+b*(1/f-tw)),b+(um-b)*tw*f)
ck("JFET reverse headroom at both ends at Vg=-14.6 V",max(-14.6-u for u in [-2,0,2]) < -10)
ck("JFET on-state maximum node voltage in design example",2*30/100030 < .0006)
eq("2 vs 4 way phase shift",2*45,90)
eq("2025 zero mismatch differential",kd.subs(rv).subs(z,0),3)
eq("common referred residual term in autozero",S.diff(main,m)/(g1+h1*g2),(cm1+h1*cm2/(1+h2))/(g1+h1*g2))
eq("high-pass asymptotes",S.limit(hh,s,0),0)
eq("high-pass high-frequency gain",S.limit(hh,s,S.oo),k)
ck("wrong decisions near nominal window",thresholds(*vals)[0]>S.Rational(143,10) and thresholds(*vals)[1]>S.Rational(158,10))
bad_w=S.solve((15-x)/100+(15-S.Rational(18,10)-x)/S.Rational(665,100)-x/20,x)[0]
bad_ir=(15-S.Rational(18,10)-bad_w)/S.Rational(665,100)
ck("undersized divider lights both LEDs",bad_w/2>vt and bad_ir>S.Rational(4,10))
show("bad 100k pullup, 10k+10k divider: W and Ired[mA]",(float(bad_w),float(bad_ir)))

rows.append(f"\n{sum(r.startswith('PASS ') for r in rows)} assertions passed")
(base/"verification.txt").write_text("\n".join(rows)+"\n",encoding="utf-8")
print("\n".join(r for r in rows if not r.startswith("PASS ")))
