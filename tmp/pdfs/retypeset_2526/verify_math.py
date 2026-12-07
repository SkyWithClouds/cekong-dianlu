"""Independent symbolic checks of the algebra and representative numerical values."""
import sympy as S

s = S.symbols('s')
r1, r2, r3, r4, c1, c2, k = S.symbols('R1 R2 R3 R4 C1 C2 K', positive=True)
ve, v1, vo, vi = S.symbols('ve v1 vo vi')
d = S.symbols('delta', real=True)

def equal(a, b):
    assert S.factor(a - b) == 0, (a, b)

kd = (1 + 2*r4/r3 + r2*r4/(r1*r3))/2
kc = 1-r2*r4/(r1*r3)
equal(kd.subs({r1: 1, r2: 1, r3: 1, r4:1+d}), (4+3*d)/2)
equal(kc.subs({r1: 1, r2: 1, r3: 1, r4:1+d}), -d)
equal((kd/kc).subs({r1:40+d,r2:20,r3:20,r4:40}), (240+5*d)/(2*d))
for bound in [S.Rational(-4,200003),S.Rational(4,199997)]:
    equal((4+3*bound)/(2*abs(bound)),10**5)

low = S.solve([(ve-vi)/r1+(ve-v1)/r2+s*c1*(ve-vo),
               (v1-ve)/r2+s*c2*v1, vo-k*v1], (ve,v1,vo))[vo]
high = S.solve([s*c1*(ve-vi)+s*c2*(ve-v1)+(ve-vo)/r1,
                s*c2*(v1-ve)+v1/r2, vo-v1], (ve,v1,vo))[vo]
equal(low/vi, k/(1+s*((r1+r2)*c2+(1-k)*r1*c1)+s**2*r1*r2*c1*c2))
equal(high/vi, s**2/(s**2+s*(1/c1+1/c2)/r2+1/(r1*r2*c1*c2)))
equal(1+2+S.Rational(1,2)+S.Rational(13,2), 10)
equal(1+2+S.Rational(1,2)+S.Rational(7,2), 7)

r_upper, r_middle = S.symbols('r_upper r_middle')
window = S.solve([10*S.Rational(63,4)-S.Rational(5,2)*(10+r_middle+r_upper),
                   (10+r_middle)*S.Rational(57,4)-S.Rational(5,2)*(10+r_middle+r_upper)],
                  (r_middle,r_upper))
assert window[r_middle] == S.Rational(20,19)
assert window[r_upper] == S.Rational(987,19)
print('Differential gains, CMRR bounds, active filter transfers, subtractor and window values passed.')
print('Window (kΩ):', window)
print('Rounded window (V):', 2.5*63.35/11.05, 2.5*63.35/10)
