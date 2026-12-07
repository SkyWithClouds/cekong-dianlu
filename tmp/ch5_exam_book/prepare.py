import io
import math
from pathlib import Path
import pymupdf
from PIL import Image

ROOT = Path(r"d:\存储\课程资料\测控电路")
PDF_PATH = ROOT / "1" / "806B历年真题.pdf"
WORK_DIR = ROOT / "tmp" / "ch5_exam_book"
ASSETS_DIR = WORK_DIR / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

XREF_MAP = {
    37: "xref37_vcvs_lpf.png",
    91: "xref91_y_network.png",
    92: "xref92_lpf_curve.png",
    133: "xref133_mfb_lpf.png",
}

def extract_clean_png(doc, xref: int, out_path: Path):
    info = doc.extract_image(xref)
    img_bytes = info["image"]
    img = Image.open(io.BytesIO(img_bytes))
    # Composite onto white background if alpha/transparency exists
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        rgba = img.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        bg.paste(rgba, mask=rgba.split()[3])
        rgb = bg.convert("RGB")
    else:
        rgb = img.convert("RGB")
    rgb.save(out_path, format="PNG")
    print(f"Saved {out_path.name}: size={rgb.size}, orig_ext={info['ext']}, orig_cs={info.get('cs-name')}")

def verify_numbers():
    print("\n=== 2022-3 Numerical Verification ===")
    R1 = R2 = 15.9e3
    R = 10e3
    R0 = 5.9e3
    C1 = C2 = 1e-6
    Kp = 1 + R0 / R
    w0 = 1.0 / (R1 * C1)
    f0 = w0 / (2 * math.pi)
    alpha = 3.0 - Kp
    Q = 1.0 / alpha
    a2 = R1 * R2 * C1 * C2
    a1 = (3.0 - Kp) * R1 * C1
    print(f"Kp = {Kp:.6f}")
    print(f"w0 = {w0:.6f} rad/s, f0 = {f0:.6f} Hz")
    print(f"alpha = {alpha:.6f}, Q = {Q:.6f}")
    print(f"w0^2 = {w0**2:.6f}, alpha*w0 = {alpha*w0:.6f}, Kp*w0^2 = {Kp*w0**2:.6f}")
    print(f"R1*R2*C1*C2 = {a2:.8e} s^2, (3-Kp)*R1*C1 = {a1:.8e} s")

    print("\n=== 2024-3 Numerical Verification ===")
    f0_24 = 500.0
    Q_24 = 0.707
    R_24 = 50e3
    w0_24 = 2 * math.pi * f0_24
    Cf = 1.0 / (w0_24 * R_24)
    print(f"w0 = {w0_24:.6f} rad/s, w0^2 = {w0_24**2:.6f}, w0/Q = {w0_24/Q_24:.6f}")
    print(f"Cf = {Cf*1e9:.6f} nF")

    # Option 1: Unity-gain VCVS (Kp=1, R1=R2=50k)
    C1_o1 = 2 * Q_24 * Cf
    C2_o1 = Cf / (2 * Q_24)
    f0_chk1 = 1.0 / (2 * math.pi * R_24 * math.sqrt(C1_o1 * C2_o1))
    Q_chk1 = 0.5 * math.sqrt(C1_o1 / C2_o1)
    print(f"[Opt1 VCVS K=1] C1 = {C1_o1*1e9:.6f} nF, C2 = {C2_o1*1e9:.6f} nF -> f0={f0_chk1:.3f} Hz, Q={Q_chk1:.6f}")
    f0_r1 = 1.0 / (2 * math.pi * R_24 * math.sqrt(9.00e-9 * 4.50e-9))
    Q_r1 = 0.5 * math.sqrt(9.00 / 4.50)
    print(f"  Rounded (9.00 nF, 4.50 nF) -> f0={f0_r1:.3f} Hz, Q={Q_r1:.6f}")

    # Option 2: Equal-R MFB (Kp=-1, R1=R2=R3=R=50k)
    C1_o2 = 3 * Q_24 * Cf
    C2_o2 = Cf / (3 * Q_24)
    f0_chk2 = 1.0 / (2 * math.pi * R_24 * math.sqrt(C1_o2 * C2_o2))
    Q_chk2 = (1.0 / 3.0) * math.sqrt(C1_o2 / C2_o2)
    print(f"[Opt2 MFB K=-1] C1 = {C1_o2*1e9:.6f} nF, C2 = {C2_o2*1e9:.6f} nF -> f0={f0_chk2:.3f} Hz, Q={Q_chk2:.6f}")
    f0_r2 = 1.0 / (2 * math.pi * R_24 * math.sqrt(13.50e-9 * 3.00e-9))
    Q_r2 = (1.0 / 3.0) * math.sqrt(13.50 / 3.00)
    print(f"  Rounded (13.50 nF, 3.00 nF) -> f0={f0_r2:.3f} Hz, Q={Q_r2:.6f}")

    # Option 3: 4-R VCVS (R1=R2=R=R0=50k, Kp=2)
    # 2*k^2 - 1/Q*k - 1? Wait: for VCVS R1=R2=R, Kp=2:
    # b = 2/(R*C1) + (1-Kp)/(R*C1) ??? Wait: let's check exact VCVS formula!
    # Denominator of VCVS: 1 + s*[C2*(R1+R2) + (1-K)*R1*C1] + s^2*R1*R2*C1*C2
    # With R1=R2=Rf, K=2: s^2 * Rf^2 * C1 * C2 + s * Rf * (2*C2 - C1) + 1
    # Divide by Rf^2*C1*C2: s^2 + (2*C2 - C1)/(Rf*C1*C2)*s + 1/(Rf^2*C1*C2)
    # Let C1 = k*Cf, C2 = Cf/k => sqrt(C1*C2) = Cf.
    # w0/Q = (2*(Cf/k) - k*Cf) / (Rf*Cf^2) = w0 * (2/k - k)
    # So 1/Q = 2/k - k => k^2 + (1/Q)*k - 2 = 0
    b_coef = 1.0 / Q_24
    k = (-b_coef + math.sqrt(b_coef**2 + 8.0)) / 2.0
    C1_o3 = k * Cf
    C2_o3 = Cf / k
    f0_chk3 = 1.0 / (2 * math.pi * R_24 * math.sqrt(C1_o3 * C2_o3))
    Q_chk3 = 1.0 / (2 * math.sqrt(C1_o3 / C2_o3) - math.sqrt(C1_o3 / C2_o3)**(-1))
    # wait: sqrt(C1/C2) = k, so 2/k - k = 1/Q
    Q_chk3 = 1.0 / (2.0 / k - k)
    print(f"[Opt3 VCVS K=2] k = {k:.6f}, C1 = {C1_o3*1e9:.6f} nF, C2 = {C2_o3*1e9:.6f} nF -> f0={f0_chk3:.3f} Hz, Q={Q_chk3:.6f}")
    k_r3 = math.sqrt(5.56 / 7.28)
    f0_r3 = 1.0 / (2 * math.pi * R_24 * math.sqrt(5.56e-9 * 7.28e-9))
    Q_r3 = 1.0 / (2.0 / k_r3 - k_r3)
    print(f"  Rounded (5.56 nF, 7.28 nF) -> f0={f0_r3:.3f} Hz, Q={Q_r3:.6f}")

if __name__ == "__main__":
    doc = pymupdf.open(PDF_PATH)
    for xref, fname in XREF_MAP.items():
        extract_clean_png(doc, xref, ASSETS_DIR / fname)
    verify_numbers()
