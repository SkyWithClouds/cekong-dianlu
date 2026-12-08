"""Prepare self-contained circuit diagram PNGs for the 46-question curated 806B exam bank."""
from pathlib import Path
import shutil
import pymupdf
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
SRC_EXTRACT = ROOT / "806B测控电路_2018-2026整理" / "3.为了方便AI读取而生成的文件"
PDF_2025 = ROOT / "806B测控电路_2018-2026整理" / "1.原始文件" / "测控电路_2025年真题.pdf"
PDF_2026 = ROOT / "806B测控电路_2018-2026整理" / "1.原始文件" / "测控电路_2026年真题.pdf"
PDF_CH8 = ROOT / "第八章第一部分2026学生.pdf"
OUT_IMG_DIR = ROOT / "806B测控电路_2018-2026整理" / "精编真题库" / "images"

# Direct copies: target_filename -> source_path
DIRECT_COPIES = {
    # Chapter 3
    "3-1.png": SRC_EXTRACT / "2020/真题/插图/p01-01.png",
    "3-2.png": SRC_EXTRACT / "2021/真题/插图/p01-01.png",
    "3-3.png": SRC_EXTRACT / "2024/真题/插图/p01-01.png",
    "3-4.png": SRC_EXTRACT / "2023/真题/插图/p01-01.png",
    "3-5.png": SRC_EXTRACT / "2018/真题/插图/p01-02.png",
    "3-6.png": SRC_EXTRACT / "2021/真题/插图/p01-02.png",
    "3-8.png": SRC_EXTRACT / "2020/真题/插图/p01-02.png",
    "3-9.png": SRC_EXTRACT / "2024/真题/插图/p01-02.png",
    "3-10.png": SRC_EXTRACT / "2022/真题/插图/p01-01.png",
    "3-11.png": SRC_EXTRACT / "2023/真题/插图/p01-02.png",
    # Chapter 4
    "4-1-1.png": SRC_EXTRACT / "2024/真题/插图/p03-01.png",
    "4-1-2.png": SRC_EXTRACT / "2019/真题/插图/p02-03.png",
    "4-2-1.png": SRC_EXTRACT / "2018/真题/插图/p02-01.png",
    "4-2-2.png": SRC_EXTRACT / "2018/真题/插图/p02-02.png",
    "4-3.png": SRC_EXTRACT / "2022/真题/插图/p02-02.png",
    "4-4-1.png": SRC_EXTRACT / "2023/真题/插图/p03-01.png",
    "4-4-2.png": SRC_EXTRACT / "2023/真题/插图/p03-02.png",
    "4-5-1.png": SRC_EXTRACT / "2020/真题/插图/p02-01.png",
    "4-5-2.png": SRC_EXTRACT / "2020/真题/插图/p02-02.png",
    "4-7.png": SRC_EXTRACT / "2021/真题/插图/p02-01.png",
    "4-8.png": SRC_EXTRACT / "2018/真题/插图/p02-03.png",
    # Chapter 5
    "5-1.png": SRC_EXTRACT / "2018/真题/插图/p03-01.png",
    "5-2-1.png": SRC_EXTRACT / "2020/真题/插图/p02-03.png",
    "5-2-2.png": SRC_EXTRACT / "2020/真题/插图/p02-04.png",
    "5-5.png": SRC_EXTRACT / "2023/真题/插图/p02-01.png",
    # Chapter 6
    "6-2-1.png": SRC_EXTRACT / "2022/真题/插图/p01-02.png",
    "6-2-2.png": SRC_EXTRACT / "2022/真题/插图/p01-03.png",
    "6-3-1.png": SRC_EXTRACT / "2024/真题/插图/p02-01.png",
    "6-3-2.png": SRC_EXTRACT / "2024/真题/插图/p02-02.png",
    "6-5.png": SRC_EXTRACT / "2023/真题/插图/p02-02.png",
    "6-6.png": SRC_EXTRACT / "2019/真题/插图/p03-02.png",
    # Chapter 7
    "7-1.png": SRC_EXTRACT / "2022/真题/插图/p03-01.png",
    "7-2.png": SRC_EXTRACT / "2021/真题/插图/p03-01.png",
    "7-3.png": SRC_EXTRACT / "2020/真题/插图/p04-01.png",
    "7-4.png": SRC_EXTRACT / "2024/真题/插图/p03-02.png",
    "7-9.png": SRC_EXTRACT / "2019/真题/插图/p01-02.png",
    "7-10.png": SRC_EXTRACT / "2022/真题/插图/p03-02.png",
    "7-11.png": SRC_EXTRACT / "2020/真题/插图/p03-01.png",
    "7-12.png": SRC_EXTRACT / "2023/真题/插图/p04-01.png",
    # Chapter 8
    "8-1.png": SRC_EXTRACT / "2020/真题/插图/p04-02.png",
    "8-2-1.png": SRC_EXTRACT / "2024/真题/插图/p04-01.png",
}

# Vector PDF crops: (target_filename, pdf_path, page_idx_0, clip_rect_tuple)
# Padded by ~4pt in PDF coords, then auto-trimmed to non-white + 10px margin at 300 DPI.
VECTOR_CROPS = [
    ("3-7.png", PDF_2026, 0, (88, 606, 508, 748)),
    ("4-6-1.png", PDF_2025, 1, (98, 208, 278, 406)),
    ("4-6-2.png", PDF_2025, 1, (288, 208, 515, 406)),
    ("4-9.png", PDF_2026, 1, (178, 190, 417, 403)),
    ("6-4.png", PDF_2026, 2, (89, 170, 507, 277)),
    ("7-5.png", PDF_2026, 2, (88, 418, 507, 592)),
    ("8-3.png", PDF_2025, 2, (140, 186, 456, 440)),
]


def crop_vector_png(pdf_path: Path, page_idx: int, rect_tuple: tuple, out_path: Path, dpi: int = 300):
    doc = pymupdf.open(pdf_path)
    page = doc[page_idx]
    clip = pymupdf.Rect(*rect_tuple)
    pix = page.get_pixmap(dpi=dpi, clip=clip, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    # Trim excess white border and add uniform 10px white padding
    inv = ImageOps.invert(img.convert("L"))
    bbox = inv.getbbox()
    if bbox:
        img = img.crop(bbox)
    padded = ImageOps.expand(img, border=10, fill="white")
    padded.save(out_path)
    return padded.size


def crop_five_divider(out_path: Path, dpi: int = 400):
    doc = pymupdf.open(PDF_CH8)
    page = doc[8]
    # Redact top-left title/intro, bottom-left caption box, "异或门" label, and slide number "17"
    for r in [
        pymupdf.Rect(118, 110, 285, 167),
        pymupdf.Rect(118, 338, 290, 386),
        pymupdf.Rect(423, 122, 453, 135),
        pymupdf.Rect(448, 369, 460, 380),
    ]:
        page.add_redact_annot(r, fill=(1, 1, 1))
    page.apply_redactions()
    # Clip inside the slide border (x0=213.8 excludes clipped blue boxes; y0=116.8/y1=384.8 excludes frame lines)
    clip = pymupdf.Rect(213.8, 116.8, 470.5, 384.8)
    pix = page.get_pixmap(dpi=dpi, clip=clip, alpha=False)
    img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    inv = ImageOps.invert(img.convert("L"))
    bbox = inv.getbbox()
    if bbox:
        img = img.crop(bbox)
    # Remove any 1-3px residual horizontal slide frame lines at the very top/bottom edge
    import numpy as np
    arr = np.array(img)
    gray = arr.mean(axis=2)
    h, w = gray.shape
    for y in list(range(min(6, h))) + list(range(max(0, h - 6), h)):
        if (gray[y] < 160).mean() > 0.30:
            arr[y, :, :] = 255
    img = Image.fromarray(arr)
    inv2 = ImageOps.invert(img.convert("L"))
    bbox2 = inv2.getbbox()
    if bbox2:
        img = img.crop(bbox2)
    padded = ImageOps.expand(img, border=12, fill="white")
    padded.save(out_path)
    return padded.size


def enhance_contrast(img_path: Path):
    """Sharpen faded gray scan lines (e.g., 3-1.png) to crisp dark-on-white."""
    img = Image.open(img_path).convert("L")
    img = ImageOps.autocontrast(img, cutoff=0.5)
    # Gently darken mid-gray schematic lines while keeping pure white clean
    lut = [255 if i > 235 else max(0, int((i - 40) * 0.65)) for i in range(256)]
    img = img.point(lut).convert("RGB")
    img.save(img_path)


def main():
    OUT_IMG_DIR.mkdir(parents=True, exist_ok=True)
    # Clean stale PNGs in OUT_IMG_DIR
    for old in OUT_IMG_DIR.glob("*.png"):
        old.unlink()

    for name, src in DIRECT_COPIES.items():
        if not src.exists():
            raise FileNotFoundError(f"Missing source image: {src}")
        dst = OUT_IMG_DIR / name
        shutil.copy2(src, dst)

    for name, pdf_path, pno, rect in VECTOR_CROPS:
        dst = OUT_IMG_DIR / name
        sz = crop_vector_png(pdf_path, pno, rect, dst)
        print(f"Cropped {name}: {sz}")

    sz_five = crop_five_divider(OUT_IMG_DIR / "8-2-2.png")
    print(f"Cropped 8-2-2.png: {sz_five}")

    enhance_contrast(OUT_IMG_DIR / "3-1.png")
    print("Enhanced contrast for 3-1.png")

    total = len(list(OUT_IMG_DIR.glob("*.png")))
    print(f"Prepared {total} images in {OUT_IMG_DIR}")


if __name__ == "__main__":
    main()
