"""Extract only diagram bounds from the identified source pages."""
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np

WORK = Path(__file__).resolve().parent
FIG = WORK / 'fig'

def crop(name, original, coords, *, ink=None, erase=(), contrast=False):
    original = WORK / original
    with Image.open(original) as im, Image.open(original.with_suffix('.jpg')) as preview:
        sx, sy = im.width / preview.width, im.height / preview.height
        def scale(rect):
            return tuple(round(value * (sx if index % 2 == 0 else sy))
                         for index, value in enumerate(rect))
        bounds = scale(coords)
        rgb = im.convert('RGB')
        painter = ImageDraw.Draw(rgb)
        for rect in erase:
            painter.rectangle(scale(rect), fill='white')
        rgb = rgb.crop(bounds)
        if ink is None:
            result = rgb.convert('L')
        else:
            pixels = np.asarray(rgb, dtype=np.int16)
            if ink == 'dark':
                result = Image.fromarray(np.max(pixels, axis=2).astype('uint8'))
            if ink == 'no-red':
                result = Image.fromarray(np.maximum(
                    np.asarray(rgb.convert('L'), dtype=np.int16), pixels[:, :, 0]
                ).astype('uint8'))
        if contrast:
            result = result.point(lambda value: max(0, min(255, (value - 48) * 255 // 162)))
        result.save(FIG / f'{name}.png', optimize=True)
        result.thumbnail((820, 1000))
        result.save(FIG / f'{name}.jpg', quality=93)

crop('phase26', 'ref/ps24.png', (158,273,348,485))
crop('psa', 'source/p-22.png', (371,341,699,521), contrast=True)
crop('psc', 'ref/ps25.png', (176,794,509,959))
crop('fv25', 'ref/fv9.png', (294,786,639,962), erase=((294,909,325,962),(294,786,335,791)), contrast=True)
crop('logic', 'ref/logic5.png', (285,156,639,515), ink='no-red',
     erase=((285,157,432,186),(285,288,313,337),(285,389,291,404),(601,498,633,514)), contrast=True)
crop('five', 'ref/fiveextra.png', (287,157,636,516), ink='dark',
     erase=((293,250,316,275),(294,310,316,332),(293,365,316,388),
            (293,395,316,422),(287,456,389,516),(568,160,628,185),(287,157,392,225),(604,494,628,508)), contrast=True)
crop('two', 'ref/old24.png', (205,544,548,756), erase=((514,594,537,622),), contrast=True)
crop('fv-reference', 'ref/fv8.png', (158,780,640,958))
crop('fv-scan', 'source/p-08.png', (62,438,731,824))
crop('window', 'source/p-29.png', (416,144,792,409), contrast=True)
crop('q7original', 'source/p-19.png', (142,128,568,361), contrast=True)

discard = [1,2,11,12,*range(30,45)]
sheet = Image.new('RGB', (1200, 1250), 'white')
draw = ImageDraw.Draw(sheet)
for idx, page in enumerate(discard):
    with Image.open(WORK / 'source' / f'p-{page:02d}.png') as img:
        img.thumbnail((225,286))
        x,y=idx%5*240,idx//5*312
        sheet.paste(img, (x,y+17))
        draw.text((x+6,y+2), f'PDF {page}', fill='black')
sheet.save(WORK / 'qa' / 'source_excluded.jpg', quality=91)

