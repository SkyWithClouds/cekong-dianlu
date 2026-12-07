"""Prepare cropped bitmap figures in tmp/pdfs/gemini_2526/fig/."""
from pathlib import Path
from PIL import Image, ImageDraw

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
SRC = ROOT / 'tmp/pdfs/retypeset_2526/source'
REF = ROOT / 'tmp/pdfs/retypeset_2526/ref'
FIG = WORK / 'fig'
FIG.mkdir(exist_ok=True, parents=True)


def crop_window():
    orig = SRC / 'p-29.png'
    ref = SRC / 'p-29.jpg'
    coords = (345, 140, 795, 426)
    erase = ((325, 404, 362, 430),)
    with Image.open(orig) as im, Image.open(ref) as preview:
        sx, sy = im.width / preview.width, im.height / preview.height

        def scale(rect):
            return tuple(round(v * (sx if idx % 2 == 0 else sy)) for idx, v in enumerate(rect))

        rgb = im.convert('RGB')
        painter = ImageDraw.Draw(rgb)
        for rect in erase:
            painter.rectangle(scale(rect), fill='white')
        cropped = rgb.crop(scale(coords)).convert('L')
        enhanced = cropped.point(lambda v: max(0, min(255, (v - 48) * 255 // 162)))
        enhanced.save(FIG / 'window.png', optimize=True)
        enhanced.thumbnail((820, 1000))
        enhanced.save(FIG / 'window.jpg', quality=93)


def crop_fv25():
    orig = REF / 'fv9.png'
    ref = REF / 'fv9.jpg'
    # Include the open output terminal circle at x~633, erase clipped "u_o" text above it
    coords = (294, 786, 637, 962)
    erase = (
        (294, 909, 325, 962),
        (294, 786, 355, 795),
        (622, 874, 637, 892),
    )
    with Image.open(orig) as im, Image.open(ref) as preview:
        sx, sy = im.width / preview.width, im.height / preview.height

        def scale(rect):
            return tuple(round(v * (sx if idx % 2 == 0 else sy)) for idx, v in enumerate(rect))

        rgb = im.convert('RGB')
        painter = ImageDraw.Draw(rgb)
        for rect in erase:
            painter.rectangle(scale(rect), fill='white')
        cropped = rgb.crop(scale(coords)).convert('L')
        enhanced = cropped.point(lambda v: max(0, min(255, (v - 48) * 255 // 162)))
        enhanced.save(FIG / 'fv25.png', optimize=True)
        enhanced.thumbnail((820, 1000))
        enhanced.save(FIG / 'fv25.jpg', quality=93)


if __name__ == '__main__':
    crop_window()
    crop_fv25()
    print('Saved window and fv25')
