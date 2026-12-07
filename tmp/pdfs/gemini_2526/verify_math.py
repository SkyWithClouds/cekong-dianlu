"""Independent SymPy verification of all equations and numerical checks for 2025-2026 806B."""
import math
import sympy as S

s = S.symbols('s')
R1, R2, R3, R4, R, C1, C2, Kf, k = S.symbols('R1 R2 R3 R4 R C1 C2 Kf k', positive=True)
d = S.symbols('delta', real=True)
ui1, ui2, uic, uid = S.symbols('ui1 ui2 uic uid', real=True)


def equal(a, b):
    assert S.factor(S.together(a - b)) == 0, (a, b)


# 1. 2026 Q1 & 2025 Q1: instrumentation-style dual op-amp differential amplifier
uo1 = (1 + R2 / R1) * ui1
uo = S.solve((uo1 - ui2) / R3 - (ui2 - S.Symbol('uo')) / R4, S.Symbol('uo'))[0]
uo_cm_dm = S.expand(uo.subs({ui1: uic - uid / 2, ui2: uic + uid / 2}))
Kc = S.simplify(uo_cm_dm.coeff(uic))
Kd = S.simplify(uo_cm_dm.coeff(uid))
equal(Kc, 1 - R2 * R4 / (R1 * R3))
equal(Kd, S.Rational(1, 2) * (1 + 2 * R4 / R3 + R2 * R4 / (R1 * R3)))

# 2026 Q1(3)
equal(Kc.subs({R1: R, R2: R, R3: R, R4: R * (1 + d)}), -d)
equal(Kd.subs({R1: R, R2: R, R3: R, R4: R * (1 + d)}), (4 + 3 * d) / 2)
for bound in (S.Rational(-4, 200003), S.Rational(4, 199997)):
    assert S.simplify((4 + 3 * bound) / (2 * abs(bound))) == 10**5

# 2025 Q1
equal(uo.subs({R1: 40, R2: 20, R3: 20, R4: 40}), 3 * ui2 - 3 * ui1)
equal(Kd.subs({R1: R + d, R2: R / 2, R3: R / 2, R4: R}) /
      Kc.subs({R1: R + d, R2: R / 2, R3: R / 2, R4: R}),
      (6 * R + 5 * d) / (2 * d))
equal((6 * 40 + 5 * d) / (2 * d), (240 + 5 * d) / (2 * d))

# 2. 2026 Q2: bootstrap input impedance
vp, vx = S.symbols('vp vx')
vx_sol = S.solve((vx - vp) / R1 + vx / R2 + s * C2 * (vx - vp), vx)[0]
Zin = 1 / (s * C1) + vp / ((vp - vx_sol) / R1)
equal(Zin, 1 / (s * C1) + R1 + R2 + s * C2 * R1 * R2)

# 3. 2026 Q3: additive phase-sensitive detector for phase measurement (Ucm = Usm)
Ucm, phi = S.symbols('Ucm phi', positive=True)
for deg in (0, 30, 45, 60, 90, 120, 150, 180):
    r = math.radians(deg)
    u1m = math.sqrt((1 + math.cos(r))**2 + math.sin(r)**2)
    u2m = math.sqrt((1 - math.cos(r))**2 + math.sin(r)**2)
    assert abs(u1m - 2 * abs(math.cos(r / 2))) < 1e-12
    assert abs(u2m - 2 * abs(math.sin(r / 2))) < 1e-12
    assert abs((u1m - u2m) - 2 * math.sqrt(2) * math.sin(math.pi / 4 - r / 2)) < 1e-12

# 4. 2026 Q4: Sallen-Key LPF
ve, v1, vo, vi = S.symbols('ve v1 vo vi')
low = S.solve([(ve - vi) / R1 + (ve - v1) / R2 + s * C1 * (ve - vo),
               (v1 - ve) / R2 + s * C2 * v1, vo - Kf * v1], (ve, v1, vo))[vo]
equal(low / vi, Kf / (1 + s * ((R1 + R2) * C2 + (1 - Kf) * R1 * C1) + s**2 * R1 * R2 * C1 * C2))
Kf_crit = S.solve((R1 + R2) * C2 + (1 - Kf) * R1 * C1, Kf)[0]
equal(Kf_crit, 1 + (C2 / C1) * (1 + R2 / R1))

# 5. 2026 Q6: f/V timing ratio
E, Um, R6 = S.symbols('E Um R6', positive=True)
UH = (R1 * Um - R2 * E) / (R1 + R2)
uP0 = E * R6 / (R + R6)
equal((E - uP0) / (E - UH),
      ((R1 + R2) * E / ((R1 + R2) * E - (R1 * Um - R2 * E))) * (R / (R + R6)))

# 6. 2026 Q7: single-741 gain switching
Ri, Rg, Rf, v_plus = S.symbols('Ri Rg Rf v_plus', positive=True)
vo_741 = S.solve((vi - v_plus) / Ri - v_plus / Rg + (S.Symbol('vo') - v_plus) / Rf, S.Symbol('vo'))[0]
equal(vo_741.subs({Ri: R, Rg: R, Rf: R}), 3 * v_plus - vi)
assert S.simplify(vo_741.subs({Ri: R, Rg: R, Rf: R, v_plus: vi})) == 2 * vi
assert S.simplify(vo_741.subs({Ri: R, Rg: R, Rf: R, v_plus: 0})) == -vi

# 7. 2026 Q8: 2x resistor chain Thevenin resistance
assert 18 * 18 / (18 + 18) == 9

# 8. 2025 Q2: ICL7650 auto-zeroing
K1, Kp1, K2, Kp2, Uos1, Uos2, Kc1, Kc2, Uc = S.symbols('K1 Kp1 K2 Kp2 Uos1 Uos2 Kc1 Kc2 Uc')
UC2 = S.solve(K2 * Uos2 + Kc2 * Uc - Kp2 * S.Symbol('UC2') - S.Symbol('UC2'), S.Symbol('UC2'))[0]
Uo2_low = K2 * (vi + Uos2) + Kc2 * Uc - Kp2 * UC2
equal(Uo2_low, K2 * vi + UC2)
Gd = K1 + Kp1 * K2
aux_offset = Kp1 * K2 * Uos2 / (1 + Kp2)
equal(S.limit(aux_offset / Gd, K2, S.oo), Uos2 / (1 + Kp2))

# 9. 2025 Q4: LM331 charging time
assert abs(1.9 * math.log(3) - 2.0873633484694083) < 1e-12

# 10. 2025 Q6: Sallen-Key HPF
high = S.solve([s * C1 * (ve - vi) + s * C2 * (ve - v1) + (ve - vo) / R1,
                s * C2 * (v1 - ve) + v1 / R2, vo - Kf * v1], (ve, v1, vo))[vo]
equal(high / vi,
      Kf * s**2 / (s**2 + s * ((1 / C1 + 1 / C2) / R2 + (1 - Kf) / (R1 * C1)) + 1 / (R1 * R2 * C1 * C2)))
high_unity = high.subs(Kf, 1)
equal(high_unity / vi, s**2 / (s**2 + s * (1 / C1 + 1 / C2) / R2 + 1 / (R1 * R2 * C1 * C2)))

# 11. 2025 Q7: subtractor-adder
RY, ui3 = S.symbols('RY ui3', positive=True)
vo_sub = S.solve(
    (ui1 - ui3) / R2 + (ui2 - ui3) / R3 + (0 - ui3) / RY + (S.Symbol('vo') - ui3) / R4,
    S.Symbol('vo')
)[0]
equal(vo_sub.subs({R4: 10, R2: 10 / S.Rational(2), R3: 10 / S.Rational(1, 2), RY: 10 / S.Rational(13, 2)}),
      10 * ui3 - S.Rational(1, 2) * ui2 - 2 * ui1)

# 12. 2025 Q8: window comparator + bypass/divider
Rm, Ru = S.symbols('Rm Ru')
win = S.solve([10 * S.Rational(63, 4) - S.Rational(5, 2) * (10 + Rm + Ru),
               (10 + Rm) * S.Rational(57, 4) - S.Rational(5, 2) * (10 + Rm + Ru)], (Rm, Ru))
assert win[Rm] == S.Rational(20, 19)
assert win[Ru] == S.Rational(987, 19)
assert abs(2.5 * 63.35 / 10 - 15.8375) < 1e-12
assert abs(2.5 * 63.35 / 11.05 - 14.3325791855) < 1e-9
# Off-state LED model of the corrected drawing, resistances in kOhm.
R4_drawn = 5.96
for supply in (14.25, 15.0, 15.75):
    divider_current_mA = supply / (R4_drawn + 10 + 200)
    assert divider_current_mA * 10 < 1.8
    assert 2.5 < divider_current_mA * 100 < supply - 1.5
divider_current_mA = 15 / (R4_drawn + 10 + 200)
assert round(1000 * divider_current_mA, 2) == 69.46
assert round(10 * divider_current_mA, 3) == 0.695
assert round(100 * divider_current_mA, 3) == 6.946
assert round((15 - 2) / R4_drawn - 0.18, 3) == 2.001
assert round((15 - 2) / 6.65, 3) == 1.955

# 13. 2026 Q7 worst-case pinch-off with V_OL_max = 0.4V:
# If V_EE = -15V, V_OL_max = 0.4V above negative rail -> V_G <= -14.6V.
# To guarantee V_GD <= -10V, require ui > -4.6V (symmetric bound |ui| < 5 - V_OL_max = 4.6V).
assert -14.6 - (-4.6) <= -10.0

# 14. 2025 Q3 filtered orthogonal steady-state (a = 1):
a_tau = 1.0
def uo_filt(x):
    return (math.cos(x) + a_tau * math.sin(x) - 2 * math.exp(-x / a_tau) / (1 - math.exp(-math.pi / a_tau))) / (1 + a_tau**2)
assert abs(uo_filt(0.0) - uo_filt(math.pi)) < 1e-12
# Mean over [0, pi] via Simpson/midpoint:
N_pts = 2000
mean_val = sum(uo_filt((i + 0.5) * math.pi / N_pts) for i in range(N_pts)) / N_pts
assert abs(mean_val) < 1e-7

# 15. 2025 Q8 bright-state current & resistor sizing (V_OL = 0.2V, V_LED = 1.8V, V = 15V):
I_red = (15 - 0.2 - 1.8) / 6.65 - 1.8 / 10.0
assert abs(I_red - 1.77488721805) < 1e-6
R4_2mA = (15 - 0.2 - 1.8) / (2.0 + 1.8 / 10.0)
assert abs(R4_2mA - 5.96330275229) < 1e-6

print('ALL SYMPY VERIFICATION CHECKS PASSED!')
