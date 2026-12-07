"""Build the four monochrome 806B booklets with XeLaTeX into tmp/pdfs/gemini_2526/build."""
import argparse
from pathlib import Path
import shutil
import subprocess

WORK = Path(__file__).resolve().parent
TEMPLATE = WORK.parent / 'split_1823/build/exam2024.sty'
OUT = WORK.parents[2] / 'output/gemini'
BOOKS = {
    'q26': ('2026', '806B 测控电路', '真题（回忆版）', '真题'),
    'a26': ('2026', '806B 测控电路', '参考答案', '答案'),
    'q25': ('2025', '806 测控技术基础（B 模块·测控电路）', '真题', '真题'),
    'a25': ('2025', '806 测控技术基础（B 模块·测控电路）', '参考答案', '答案'),
}


def build(key):
    year, subject, title, _ = BOOKS[key]
    dest = WORK / 'build' / key
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(TEMPLATE, dest / 'exam2024.sty')
    for name in ('book', 'figures', 'waves', 'complex', 'logic', 'psa', key):
        shutil.copyfile(WORK / f'{name}.tex', dest.parent / f'{name}.tex')
    for file in (WORK / 'fig').glob('*.png'):
        target = dest.parent / 'fig' / file.name
        if not target.exists() or target.stat().st_mtime < file.stat().st_mtime:
            shutil.copy2(file, target)
    metadata = ''
    if key == 'q26':
        metadata = '所有试题均须答在答题纸上。考试形式为笔试，考试时间为 3 小时，满分 150 分。'
    if key.startswith('a'):
        metadata = r'各题先依原参考答案排录，横线后的复核区给出独立推导、适用条件或勘误。'
    (dest / 'run.tex').write_text(
        rf'\BookTitle{{{year}}}{{{subject}}}{{{title}}}' + '\n' + metadata + '\n' +
        rf'\input{{../{key}.tex}}' + '\n', encoding='utf-8')
    shutil.copyfile(WORK / 'book.tex', dest / 'book.tex')
    with (dest / 'compile.txt').open('wb') as log:
        for _ in range(2):
            subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error',
                            '-file-line-error', f'-jobname={key}', 'book.tex'],
                           cwd=dest, stdout=log, stderr=subprocess.STDOUT, check=True)
    return dest / f'{key}.pdf'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('keys', choices=BOOKS, nargs='*')
    args = parser.parse_args()
    (WORK / 'build/fig').mkdir(exist_ok=True, parents=True)
    keys = args.keys or list(BOOKS)
    for key in keys:
        try:
            pdf = build(key)
            print(pdf.relative_to(WORK))
        except subprocess.CalledProcessError:
            print((WORK / 'build' / key / 'compile.txt').relative_to(WORK))
            raise


if __name__ == '__main__':
    main()
