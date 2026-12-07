from pathlib import Path
import subprocess,sys,json,shutil,re
W=Path(__file__).resolve().parent
ROOT=W.parents[2]
cover=r'''
\begin{titlepage}
\thispagestyle{empty}
\vspace*{12mm}
{\large\color{Accent}806 考研\quad /\quad 按章节与题型复习\par}
\vspace{17mm}
{\fontsize{40}{49}\selectfont\bfseries\color{Ink}测控电路\par}
\vspace{5mm}
{\fontsize{26}{36}\selectfont\bfseries\color{Ink}TITLE\par}
\vspace{8mm}
{\large\color{Muted}TAGLINE\par}
\vspace{17mm}
\begin{tcolorbox}[colback=Pale,colframe=Pale,arc=0pt,boxrule=0pt,left=13pt,right=13pt,top=14pt,bottom=14pt]
PURPOSE
\end{tcolorbox}
\vspace{12mm}
\begin{tabularx}{\linewidth}{@{}l X@{}}
\textbf{学习起点} & 已完成课程学习，快速恢复基础并推进考研解题。\\[6pt]
\textbf{特别加强} & 滤波器参数识读、频率辨析与元件设计。\\[6pt]
\textbf{资料依据} & 本地收录的 2015--2024 历年题/回忆题与课程课件。\\[6pt]
\textbf{配套使用} & COMPANION；两册沿用同一章号和题型号。\\
\end{tabularx}
\vfill
{\small\color{Muted}2026 年 10 月 30 日整理\quad\textbullet\quad 保留原图，题干与解答重新排版\par}
\end{titlepage}
\setcounter{page}{2}
\renewcommand{\contentsname}{目录与阅读导航}
\tableofcontents
\vspace{5mm}
\note{\textbf{查阅方法：}目录跳转到章节，PDF 书签可展开具体题型。题型号例如 05-05，表示第5章中的设计题型；在另一册查找同一编号即可衔接。全部来源页码均为原 PDF 的物理页码。}
'''
def build(kind):
    quick=kind=='quick'
    title='基础速查' if quick else '典型真题与解题方法'
    c=cover.replace('TITLE',title).replace('TAGLINE','恢复记忆，抓住公式的使用条件。' if quick else '读懂题图，找到切入点，完成关键推导。')
    c=c.replace('PURPOSE','这一本用于快速复习。每个单元保留必要概念、公式条件、解题步骤和易错点；完整题目与分步解答见配套进阶册。' if quick else '这一本用于独立解题。先读题前知识，再遮住解析尝试原题；解题后用章末小测检验迁移，集中答案在全书末尾。')
    c=c.replace('COMPANION','《典型真题与解题方法》' if quick else '《基础速查》')
    text='\\input{preamble.tex}\n\\newcommand{\\bookname}{'+title+'}\n\\hypersetup{pdftitle={测控电路·'+title+'}}\n\\begin{document}\n'+c
    missing=[]
    for part in ['12','34','56','78']:
        p=W/f'{kind}_{part}.tex'
        if p.exists():text+=f'\n\\input{{{p.name}}}\n'
        else:missing.append(p.name)
    if not quick:
        text+=r'\sourceappendix{章末小测集中解析}\renewcommand{\currentchapter}{小测集中解析}'+'\n'
        for part in ['12','34','56','78']:
            p=W/f'answers_{part}.tex'
            if p.exists():text+=f'\\input{{{p.name}}}\n'
            else:missing.append(p.name)
    if (W/'source_summary.tex').exists():text+='\\input{source_summary.tex}\n'
    if not quick and (W/'source_matrix.tex').exists():text+='\\input{source_matrix.tex}\n'
    text+='\\end{document}\n'
    (W/f'{kind}.tex').write_text(text,encoding='utf8')
    for run in range(2):
        r=subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error',f'{kind}.tex'],cwd=W,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (W/f'{kind}_compile.txt').write_bytes(r.stdout)
        if r.returncode:
            print(r.stdout.decode('utf8','replace')[-4500:]);raise SystemExit(r.returncode)
    print(kind,'compiled; missing:',missing)
    if '--deliver' in sys.argv:
        if missing:raise RuntimeError('Missing authored files')
        out=ROOT/'output/pdf';out.mkdir(parents=True,exist_ok=True)
        target=out/('测控电路_基础速查.pdf' if quick else '测控电路_典型真题与解题方法.pdf')
        shutil.copy2(W/f'{kind}.pdf',target)
        print('Delivered',target)
if __name__=='__main__':
    kinds=[x for x in sys.argv[1:] if x in ('quick','advanced')] or ['quick','advanced']
    for kind in kinds:build(kind)
