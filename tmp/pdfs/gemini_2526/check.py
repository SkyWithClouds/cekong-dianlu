"""Check final booklet geometry, question destinations, text, compilation, and publish to output/gemini."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import unicodedata

from PIL import Image, ImageDraw
import pypdfium2 as pdfium

from build import BOOKS, OUT, WORK

FORBIDDEN = ('淘宝', '求实', '393166023', '上岸', '店铺', '公众号')
ANSWER_ONLY = ('参考答案', '复核与勘误', '原解', '解答', '答：', '解：')
LOG_ERRORS = re.compile(
    r'Overfull \\[hv]box|Missing character|undefined (?:references|citations)|'
    r'(?:Citation|Reference).*undefined|! LaTeX Error|destination with the same identifier',
    re.IGNORECASE,
)
QUESTION = re.compile(r'^第([1-8])题$', re.M)


def normalize(body):
    return re.sub(r'[ \t\r\u3000]', '', unicodedata.normalize('NFKC', body))


def verify(key, path):
    year, _, _, expected_kind = BOOKS[key]
    log = (WORK / 'build' / key / f'{key}.log').read_text(encoding='utf-8', errors='replace')
    errors = LOG_ERRORS.findall(log)
    assert not errors, f'{key}: {errors}'
    engine = subprocess.run(
        ['pdftotext', '-layout', '-enc', 'UTF-8', str(path), '-'],
        capture_output=True, check=True,
    )
    pages = engine.stdout.decode('utf-8').rstrip('\f\n').split('\f')
    toc = []
    mapping = []
    with pdfium.PdfDocument(path) as document:
        assert len(document) == len(pages)
        for idx, text in enumerate(pages, 1):
            page = document[idx - 1]
            width, height = page.get_size()
            assert abs(width - 595.2756) < .08, (key, idx, width)
            assert abs(height - 841.8898) < .08, (key, idx, height)
            lines = [x.strip() for x in text.splitlines() if x.strip()]
            assert lines[-1] == str(idx), (key, idx, lines[-1])
            header = normalize(lines[0])
            assert '天津大学806B测控电路' in header, (key, idx, lines[0])
            assert year in header and expected_kind in header, (key, idx, header)
            mapping.extend((int(number), idx) for number in QUESTION.findall(normalize(text)))
            page.close()
        for item in document.get_toc():
            dest = item.get_dest()
            assert item.level == 0 and dest is not None
            title = item.get_title()
            assert QUESTION.fullmatch(title), (key, title)
            assert 0 <= dest.get_index() < len(pages), (key, title, dest.get_index())
            _, coords = dest.get_view()
            assert len(coords) >= 2 and 0 < coords[1] < 842, (key, title, coords)
            toc.append((int(title[1:-1]), dest.get_index() + 1))
    assert [number for number, _ in toc] == list(range(1, 9)), (key, toc)
    assert mapping == toc, (key, mapping, toc)
    body = normalize(''.join(pages)).replace('\n', '')
    terms = FORBIDDEN + (ANSWER_ONLY if key.startswith('q') else ())
    assert not any(t in body for t in terms), (key, [t for t in terms if t in body])
    review_count = body.count('【复核与勘误】')
    assert review_count == (8 if key.startswith('a') else 0), (key, review_count)
    return {
        'filename': f'测控电路_{year}年{expected_kind}.pdf',
        'pages': len(pages),
        'paper': 'A4 (210 × 297 mm)',
        'question_pages': dict(toc),
        'review_sections': review_count,
        'forbidden_terms': [],
        'log_errors': [],
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def render(key, path, page_count):
    folder = WORK / 'qa' / key
    folder.mkdir(exist_ok=True, parents=True)
    subprocess.run(['pdftoppm', '-r', '155', '-png', str(path), str(folder / 'p')], check=True)
    files = [folder / f'p-{i:0{len(str(page_count))}d}.png' for i in range(1, page_count + 1)]
    for file in files:
        assert file.is_file(), file
    for stale in set(folder.glob('p-*.png')) - set(files):
        stale.unlink()
    for stale in folder.glob('review-*.jpg'):
        stale.unlink()
    for offset in range(0, page_count, 2):
        pair = files[offset:offset + 2]
        canvas = Image.new('RGB', (790 * len(pair), 1143), '#ddd')
        draw = ImageDraw.Draw(canvas)
        for col, file in enumerate(pair):
            with Image.open(file) as page:
                page.thumbnail((774, 1096))
                canvas.paste(page.convert('RGB'), (col * 790 + 8, 28))
            draw.text((col * 790 + 10, 8), f'{key} {file.stem}', fill='black')
        canvas.save(folder / f'review-{offset//2+1}.jpg', quality=91)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--render', action='store_true')
    parser.add_argument('--publish', action='store_true')
    args = parser.parse_args()
    results = {}
    for key in BOOKS:
        path = WORK / 'build' / key / f'{key}.pdf'
        results[key] = verify(key, path)
        if args.render:
            render(key, path, results[key]['pages'])
        print(key, results[key]['pages'], results[key]['question_pages'])
    if args.publish:
        OUT.mkdir(exist_ok=True, parents=True)
        for key, result in results.items():
            path = OUT / result['filename']
            shutil.copyfile(WORK / 'build' / key / f'{key}.pdf', path)
            assert verify(key, path) == result
    (WORK / 'qa' / 'validation.json').write_text(
        json.dumps(results, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    sys.stdout.flush()
    os._exit(0)


if __name__ == '__main__':
    main()
