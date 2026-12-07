"""Build the two booklets from the checked transcriptions and original figures."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import pdfplumber
import pypdfium2 as pdfium
from pypdf import PdfReader

WORK = Path(__file__).resolve().parent
ROOT = WORK.parents[2]
OLD = WORK.parent / "chapter_1823"
OUT = ROOT / "output/pdf"
SOURCE = ROOT / "1/806B历年真题.pdf"
COMBINED = OUT / "测控电路_2018—2023分章真题与答案.pdf"
TEMPLATE = ROOT.parent / "math/output/试卷生成工作流/排版模板/exam2024.sty"
BUILD = WORK / "build"
sys.path.insert(0, str(OLD))
from content import CH, NOTES, Q  # noqa: E402

REVISED_NOTES = {
    '2018-3': [r'原PDF第30页第二个状态印有 $\overline U_c$ 的反相横线，故两种控制状态分别为 $U_c=1$ 和 $U_c=0$。第二状态的输出表达式在系数后补乘 $u_s$。同相参考得到负全波。'],
    '2018-7': ['复核说明：原PDF第33页的平均放电电流与复位时间都印有绝对值，计算时取正值。旧合订本此处关于符号的勘误不适用。'],
    '2022-5': [r'复核说明：原PDF第55页的放电电流与复位时间印有绝对值。计算周期时取 $T_2=C(U_1-U_2)/|I|$，快速复位近似为 $f\approx u_i/[R_1C(U_1-U_2)]$。'],
    '2022-2': [r'更正旧合订本的数值说明。原题周期为 $10\,\mathrm{ms}$，$R_1=R_2=5\,\mathrm{k}\Omega$，故 $R_1C=5\,\mathrm{ms}$。',
               r'按原图以 $+2\,\mathrm V$ 开始，令 $t$ 以秒计，第一周期有'
               r'\[u_o(t)=\begin{cases}-2-400t,&0\le t<0.005,\\400t-2,&0.005\le t<0.010.\end{cases}\]'
               r'输出在 $5\,\mathrm{ms}$ 处从 $-4$ 跳至 $0\,\mathrm V$，在 $10\,\mathrm{ms}$ 处从 $+2$ 跳回 $-2\,\mathrm V$。原解的波形幅度正确，横轴按本题周期标注。'],
}

ADDED_NOTES = {
    '2021-3': ['原解仅画 $u_s$ 和 $u_o$。题图未标出 $u_1$、$u_2$ 两个测点，对应波形需先约定测点及二极管模型。'],
    '2021-6': ['原题第（2）、（3）问均印作“正向移动”。原解第49页分别画了两个方向的波形，因此第（3）问可按反向移动练习。'],
    '2021-8': ['原解给出 $R_p=R_F/7$。若使用其所列的 $R_1=2R_F$、$R_2=R_F/4$，三者的并联值应为 $2R_F/11$。'],
    '2023-3': ['原解首行把 $C_1$ 支路电压写作 $u_i$。图中电容接于节点 1 与地之间，该支路电流应为 $sC_1u_1$。'],
    '2023-5': ['原题末问重复编号（3），本册依原解顺序排作（4）。第（3）问原解未画 $u_A$，可据第（2）问分段关系补画：当 $V_2$ 导通时 $u_A=-(R_2/R_1)u_s$，当 $V_1$ 导通时 $u_A=0$。'],
}

TYPESET_NOTES = {
    '2022-7': [r'题给 $\varepsilon=0.01$。原解的 $0.4\,\mathrm V$、$0.4$ 和 $250$ 相当于代入 $\varepsilon\approx0.001$。按题给值计算得',
               r'\[\begin{aligned}K_c&=\frac{400\varepsilon}{(1-\varepsilon)^2(1+\varepsilon)}=4.040808,\\'
               r'u_{o,\mathrm{cm}}&=K_cu_{ic}=4.040808\,\mathrm V,\qquad K_d=101.030305,\\'
               r'\mathrm{CMRR}&=\frac{1+\varepsilon^2}{4\varepsilon}=25.0025\quad (27.96\,\mathrm{dB}).\end{aligned}\]'
               r'$\varepsilon=0$ 时 $K_d=100$。'],
    '2022-3': [r'原解的节点式漏乘 $U_o$，应为 $U_P=U_N=U_o R/(R+R_0)$。代入题给参数，有',
               r'\[\begin{gathered}K_p=1.59,\quad RC=0.0159\,\mathrm s,\quad Q=0.709220,\\'
               r'\omega_0=62.8931\,\mathrm{rad/s},\quad f_0=10.0097\,\mathrm{Hz},\\'
               r'H(s)=\frac{1.59}{0.00025281s^2+0.022419s+1}.\end{gathered}\]'
               r'$f_0$ 为固有频率，精确的 $-3\,\mathrm{dB}$ 截止频率须按幅频特性计算。'],
}

LATEX_BASE = r'''
\documentclass[UTF8,a4paper,fontset=fandol]{ctexart}
\usepackage{exam2024}
\usepackage{graphicx}
\usepackage[hidelinks,unicode,pdfencoding=auto]{hyperref}
\usepackage{bookmark}
\hypersetup{pdftitle={TITLE},pdfauthor={测控电路课程资料}}
\graphicspath{{figures/}}
\input{answer_macros.tex}
\setlength{\abovedisplayskip}{6pt}
\setlength{\belowdisplayskip}{6pt}
\setlength{\abovedisplayshortskip}{4pt}
\setlength{\belowdisplayshortskip}{4pt}
\raggedbottom
\ExplSyntaxOn
% Retain the template's item layout. Replace its scored section caption.
\cs_set_protected:Npn \exam_section_heading:nnn #1#2#3 { #3\par\nobreak\vspace{3mm} }
\ExplSyntaxOff
\newcommand{\ChapterMark}[2]{%
  \par\noindent\pdfbookmark[0]{第#1章\quad #2}{chapter.#1}%
  {\heiti\bfseries 第#1章\quad #2}\par\nobreak}
\newcommand{\BandwidthCross}[1]{%
  \ChapterMark{2}{运算放大器}\noindent 带宽考查见第三章\hyperref[item.#1]{【#1】}第（3）问。\par\nobreak\vspace{4mm}}
\newcommand{\Sub}[2]{\ExamSubquestion{#1}{#2}}
\newcommand{\SetItem}[2]{\def\ItemAsset{#1}\phantomsection\label{item.#2}\ignorespaces}
\newcommand{\Fig}[2]{%
  \par\nobreak\smallskip\noindent\hbox to \linewidth{\hfil
  \includegraphics[width=#2\linewidth,height=.50\textheight,keepaspectratio]{\ItemAsset-#1.png}\hfil}\par\smallskip}
\newcommand{\Pair}[4]{%
  \par\nobreak\smallskip\noindent\hbox to \linewidth{\hfil
  \includegraphics[width=#2\linewidth]{\ItemAsset-#1.png}\hskip.025\linewidth
  \includegraphics[width=#4\linewidth]{\ItemAsset-#3.png}\hfil}\par\smallskip}
\newcommand{\CheckHead}[1]{%
  \par\smallskip\noindent\rule{\linewidth}{0.35pt}\par\nobreak
  {\heiti #1}\par\nobreak}
\newcommand{\CheckText}[1]{\par{\small #1\par}}
\newcommand{\IndexHead}[1]{%
  \thispagestyle{fancy}\noindent{\heiti\bfseries\large #1}\par\vspace{3mm}}
'''


def load_entries(path):
    pairs = re.split(r'^@@(20\d{2}-[1-8])\s*\n', path.read_text(encoding='utf8'), flags=re.M)[1:]
    entries = {key: body.strip() for key, body in zip(pairs[::2], pairs[1::2])}
    assert len(entries) * 2 == len(pairs), 'Duplicate item in ' + str(path)
    return entries


def image_boxes(page, bounds):
    return [tuple(image[n] for n in ('x0', 'top', 'x1', 'bottom')) for image in page.images
            if bounds[1] <= (image['top'] + image['bottom']) / 2 <= bounds[3]]


def union_boxes(boxes):
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def make_figures(segments):
    figure_dir = BUILD / 'figures'
    figure_dir.mkdir(exist_ok=True)
    graphics = pdfium.PdfDocument(str(SOURCE))
    scale = 5

    @lru_cache(maxsize=6)
    def raster_page(number):
        return graphics[number-1].render(scale=scale).to_pil().convert('L')
    used = defaultdict(dict)
    with pdfplumber.open(SOURCE) as pdf:
        for key, pair in segments.items():
            for kind, ranges in pair.items():
                for segment in ranges:
                    page = segment['page']
                    boxes = image_boxes(pdf.pages[page-1], segment['box'])
                    if kind == 'q':
                        if key in ('2018-2', '2019-1'):
                            x0, y0, x1, y1 = boxes[0]
                            boxes = [(x0, y0, x1, y1-17)]  # Caption gives the name asked in 2019-1.
                    else:
                        if key in ('2018-4', '2023-5'):
                            boxes = [union_boxes(boxes)]
                        elif key == '2023-2':
                            boxes = [boxes[1]]  # First embedded object is a math fragment.
                        elif key in ('2022-8', '2023-8'):
                            boxes = [boxes[-1]]  # Last image is the original circuit drawing.
                        elif key not in {'2018-3','2018-8','2019-4','2019-6','2019-8','2020-5',
                                        '2021-3','2021-5','2021-6','2022-2','2022-4'}:
                            boxes = []  # Inline equations have been transcribed.
                    for position, rect in enumerate(boxes, 1):
                        # Physical crop keeps out underlying text and other figures on the source page.
                        name = f'{kind}-{key}-{position}.png'
                        raster_page(page).crop(tuple(round(value*scale) for value in rect)).save(figure_dir/name)
                        used[kind, key][position] = (page, rect)
    return used


SYMBOLS = {
    '≈': r'\ensuremath{\approx}', '≪':r'\ensuremath{\ll}', '≤':r'\ensuremath{\le}',
    '≥':r'\ensuremath{\ge}', 'ω':r'\ensuremath{\omega}', 'Ω':r'\ensuremath{\Omega}',
    'β':r'\ensuremath{\beta}', 'ε':r'\ensuremath{\varepsilon}', 'δ':r'\ensuremath{\delta}',
    'θ':r'\ensuremath{\theta}', 'Δ':r'\ensuremath{\Delta}', 'π':r'\ensuremath{\pi}',
    '°':r'\ensuremath{{}^\circ}', '×':r'\ensuremath{\times}', '√':r'\ensuremath{\sqrt{\vphantom x}}',
    'μ':r'\ensuremath{\mu}', '₂':r'\ensuremath{{}_2}', '→':r'\ensuremath{\to}',
    '^':r'\textasciicircum{}', '_':r'\_', '%':r'\%', '&':r'\&', '#':r'\#',
    '<':r'\ensuremath{<}', '>':r'\ensuremath{>}', '±':r'\ensuremath{\pm}',
}


def note_tex(s):
    # Preserve the former notes' wording. Typeset exponents before escaping prose.
    parts = re.split(r'([\d.]+\^-?\d+)', s)
    for i, part in enumerate(parts):
        if i % 2:
            base, exponent = part.split('^')
            parts[i] = f'${base}^{{{exponent}}}$'
        else:
            parts[i] = ''.join(SYMBOLS.get(char, char) for char in part)
    return ''.join(parts)


def sources(ranges):
    return '、'.join(str(s['page']) for s in ranges)


def index_tex(order, segments, pages):
    lines = []
    for offset in (0, 24):
        lines.append(r'\clearpage')
        if offset == 0:
            lines.append(r'\pdfbookmark[0]{题号与来源索引}{index}')
        name = '题号与来源索引' if offset == 0 else '题号与来源索引（续）'
        lines.append(r'\IndexHead{' + name + '}')
        lines.append(r'{\small 原题及原解页码按《806B历年真题.pdf》的实际页码计算。\par}\smallskip')
        lines.append(r'\noindent\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}rrrrrr@{}}')
        lines.append(r'\hline 题号 & 原题（年-号） & 原题页 & 原解页 & 真题册 & 答案册 \\ \hline')
        for number, key in enumerate(order[offset:offset+24], offset+1):
            match = segments[key]
            lines.append(f'\\hyperref[item.{number}]{{{number}}} & {key} & {sources(match["q"])} & '
                         f'{sources(match["a"])} & {pages["q"].get(number,"--")} & '
                         f'{pages["a"].get(number,"--")} ' + r'\\')
        lines.append(r'\hline\end{tabular*}')
    return '\n'.join(lines)


def generate_tex(kind, entries, order, segments, pages):
    name = '真题' if kind == 'q' else '答案'
    title = f'测控电路 806B 分章{name}'
    start = LATEX_BASE.replace('TITLE', title)
    lines = [start, r'\begin{document}',
             f'\\begin{{Exam}}[title={{{title}}},subtitle={{2018--2023 年}},'
             f'header={{天津大学 806B 测控电路 · 分章{name}}},show-summary=false,color=mono]']
    for ch in range(3, 9):
        heading = f'\\ChapterMark{{{ch}}}{{{CH[ch]}}}'
        if ch == 3:
            lookup = order.index('2020-2') + 1
            heading = f'\\BandwidthCross{{{lookup}}}' + heading
        lines.append(r'\begin{ExamSection}[points=0,gap=6mm]{}{'+heading+'}')
        for number, key in enumerate(order, 1):
            if Q[key]['chapter'] != ch:
                continue
            label = f'\\SetItem{{{kind}-{key}}}{{{number}}}'
            if kind == 'a':
                label += r'原参考答案。\par\nobreak' + '\n'
            body = entries[key]
            if kind == 'a':
                if key in REVISED_NOTES:
                    body += '\n' + r'\CheckHead{本次复核}' + '\n'
                    body += '\n'.join(r'\CheckText{'+s+'}' for s in REVISED_NOTES[key])
                elif key in NOTES:
                    body += '\n' + r'\CheckHead{校核与勘误（据原合订本）}' + '\n'
                    notes = TYPESET_NOTES.get(key) or [note_tex(s) for s in NOTES[key]]
                    body += '\n'.join(r'\CheckText{'+s+'}' for s in notes)
                if key in ADDED_NOTES:
                    body += '\n' + r'\CheckHead{本次复核}' + '\n'
                    body += '\n'.join(r'\CheckText{'+s+'}' for s in ADDED_NOTES[key])
            lines.append(r'\ExamQuestion{'+label+'\n'+body+'\n}')
        lines.append(r'\end{ExamSection}')
    lines.append(r'\end{Exam}')
    lines.append(f'\\fancyhead[L]{{\\heiti\\fontsize{{9pt}}{{11pt}}\\selectfont 天津大学 806B 测控电路 · 分章{name}}}')
    lines.append(r'\fontsize{10.55pt}{17.5pt}\selectfont')
    lines.append(index_tex(order, segments, pages))
    lines.append(r'\end{document}')
    (BUILD / f'{kind}.tex').write_text('\n'.join(lines), encoding='utf8')


def compile_tex(kind):
    proc = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', f'{kind}.tex'],
                          cwd=BUILD, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if proc.returncode:
        raise RuntimeError(proc.stdout.decode('utf8','replace')[-6500:])
    return {int(n): int(p) for n, p in re.findall(r'\\newlabel\{item\.(\d+)\}\{\{[^}]*\}\{(\d+)\}',
            (BUILD/f'{kind}.aux').read_text(encoding='utf8'))}


def main():
    BUILD.mkdir(exist_ok=True)
    shutil.copy2(TEMPLATE, BUILD / TEMPLATE.name)
    shutil.copy2(WORK / 'answer_macros.tex', BUILD / 'answer_macros.tex')
    segments = json.loads((OLD/'segments.json').read_text(encoding='utf8'))
    old_map = json.loads((OLD/'book_manifest.json').read_text(encoding='utf8'))
    assert len(PdfReader(COMBINED).pages) == old_map['pages'] == 118
    assert all(set(old_map['locations'][key]) == {'q','a'} for key in Q)
    original_hash = hashlib.sha256(COMBINED.read_bytes()).hexdigest()
    order = sorted(Q, key=lambda key: (Q[key]['chapter'], Q[key]['year'], Q[key]['num']))
    assert len(order) == 48 and set(order) == set(segments) == set(old_map['locations'])
    entries = {kind: load_entries(WORK/f'{file}.texdata') for kind,file in [('q','questions'),('a','answers')]}
    figures = make_figures(segments)
    for kind, items in entries.items():
        assert set(items) == set(order), (kind, set(order)^set(items))
        for k, body in items.items():
            references = set(map(int,re.findall(r'\\(?:Fig|Pair)\{(\d+)\}',body)))
            references.update(map(int,re.findall(r'\\Pair\{\d+\}\{[^{}]+\}\{(\d+)\}',body)))
            assert references <= set(figures[kind,k]), (kind,k,references,figures[kind,k])
            if kind=='q':
                assert set(figures[kind,k])-references == ({1} if k=='2018-7' else set()), (k,figures[kind,k],references)
    first_pages = {'q':{}, 'a':{}}
    for kind in first_pages:
        generate_tex(kind, entries[kind], order, segments, first_pages)
        first_pages[kind] = compile_tex(kind)
        assert len(first_pages[kind]) == 48, (kind, first_pages[kind])
    for kind in first_pages:
        generate_tex(kind, entries[kind], order, segments, first_pages)
        second_pages = compile_tex(kind)
        assert first_pages[kind] == second_pages, (kind, first_pages[kind], second_pages)
    (BUILD/'manifest.json').write_text(json.dumps({'order':order, 'page_numbers': first_pages,
        'original_sha256':original_hash, 'source_pages':segments}, ensure_ascii=False,indent=2),encoding='utf8')
    for kind in first_pages:
        print(kind, 'pages:', len(PdfReader(BUILD/f'{kind}.pdf').pages), 'numbered items:', len(first_pages[kind]))


if __name__=='__main__':
    main()
