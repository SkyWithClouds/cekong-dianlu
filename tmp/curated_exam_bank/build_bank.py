"""Build curated 806B exam bank (Markdown + XeLaTeX PDF) from questions_data.py."""
import re
import shutil
import subprocess
from pathlib import Path
import questions_data as qd

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
OUT_DIR = ROOT / "806B测控电路_2018-2026整理" / "精编真题库"
IMG_DIR = OUT_DIR / "images"
MD_PATH = OUT_DIR / "806B测控电路_2018-2026精编真题库.md"
PDF_PATH = OUT_DIR / "806B测控电路_2018-2026精编真题库.pdf"
SYNC_PDF_PATH = ROOT / "output" / "pdf" / "806B测控电路_2018-2026精编真题库.pdf"
TEX_PATH = WORK / "bank.tex"


def validate_data():
    expected = {f"{y}-{i}" for y in range(2018, 2027) for i in range(1, 9)}
    seen = []
    for q in qd.QUESTIONS:
        seen.extend(q["sources"])
        for img in q["images"]:
            p = IMG_DIR / img["file"]
            if not p.exists() or p.stat().st_size == 0:
                raise FileNotFoundError(f"Missing or empty image: {p}")
        if q["table_type"] == "融合":
            for tag, _ in q["questions"]:
                if not tag or not re.search(r"\[\d{4}-\d+\]", tag):
                    raise ValueError(f"Fusion question {q['id']} missing [YYYY-N] tag on subquestion")
        for field in [q["title"], q["stem"], q.get("param_variants") or "", q.get("errata") or ""] + [t for _, t in q["questions"]]:
            s = field.replace("$$", "")
            if s.count("$") % 2 != 0:
                raise ValueError(f"Unbalanced $ in {q['id']}: {field[:80]}")
    if len(seen) != 72 or set(seen) != expected:
        raise AssertionError(
            f"72-question check failed: len={len(seen)}, missing={expected - set(seen)}, extra={set(seen) - expected}"
        )


def slug_anchor(qid: str) -> str:
    return f"q-{qid}"


def render_markdown() -> str:
    counts = {"独立": 0, "去重": 0, "融合": 0}
    for q in qd.QUESTIONS:
        counts[q["table_type"]] += 1

    lines = [
        "# 《806B 测控电路》2018–2026 历年真题精编题库（去重融合打印版）",
        "",
        "> **编制基准**：2018–2024 年以历年整理卷为准；2025–2026 年严格以《天津大学 806B 测控电路 2025–2026 年真题勘误与完整修正版参考答案》为准，剔除原回忆版错字、错标与错误条件。",
        f"> **精编统计**：原始 **72 道**真题（2018–2026 每年 8 题）经规则 A（去重）、规则 B（融合）与规则 C（红线拆分）后，精简为 **{len(qd.QUESTIONS)} 道**精编题——其中**独立真题 {counts['独立']} 道**、**去重精选 {counts['去重']} 道**、**融合母题 {counts['融合']} 道**，100% 覆盖全部 72 道原题。",
        "",
        "---",
        "",
        "## 一、72 题去重映射核对表",
        "",
        "| 精编新题号 | 题目名称 | 合并类型 | 涵盖原真题年份及题号 | 对应课件页码 |",
        "| :--- | :--- | :---: | :--- | :--- |",
    ]

    for q in qd.QUESTIONS:
        srcs = " ".join(f"`{s}`" for s in q["sources"])
        lines.append(
            f"| [{q['id']}](#{slug_anchor(q['id'])}) | {q['title']} | {q['table_type']} | {srcs} | {q['courseware']} |"
        )

    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 二、分章节精编真题正文")
    lines.append("")

    for ch_num, ch_title, ch_desc in qd.CHAPTERS:
        ch_qs = [q for q in qd.QUESTIONS if q["chapter"] == ch_num]
        lines.append(f"## {ch_title}（共 {len(ch_qs)} 题）")
        lines.append("")
        lines.append(f"> {ch_desc}")
        lines.append("")

        for q in ch_qs:
            years_str = " ".join(f"`{s}`" for s in q["sources"])
            lines.append(f"### [{q['id']}] {q['title']} {{#{slug_anchor(q['id'])}}}")
            lines.append(
                f"**出题年份**：{years_str} ｜ **类型**：`{q['merge_type']}` ｜ **课件定位**：{q['courseware']}"
            )
            lines.append("")
            lines.append("**【公共题干】**")
            lines.append(q["stem"])
            if q["images"]:
                lines.append("")
                if q.get("pair_images") and len(q["images"]) == 2:
                    i1, i2 = q["images"]
                    c1 = f"<br><sub>{i1['caption']}</sub>" if i1["caption"] else ""
                    c2 = f"<br><sub>{i2['caption']}</sub>" if i2["caption"] else ""
                    lines.append('<p align="center">')
                    lines.append(
                        f'  <img src="images/{i1["file"]}" alt="[{q["id"]}] {i1["caption"]}" width="{i1["width_md"]}">'
                        f'  <img src="images/{i2["file"]}" alt="[{q["id"]}] {i2["caption"]}" width="{i2["width_md"]}">'
                    )
                    if i1["caption"] or i2["caption"]:
                        lines.append(f"  {c1} &nbsp;&nbsp;&nbsp; {c2}")
                    lines.append("</p>")
                else:
                    for im in q["images"]:
                        lines.append('<p align="center">')
                        lines.append(
                            f'  <img src="images/{im["file"]}" alt="[{q["id"]}] {im["caption"] or q["title"]}" width="{im["width_md"]}">'
                        )
                        if im["caption"]:
                            lines.append(f"  <br><sub>{im['caption']}</sub>")
                        lines.append("</p>")

            lines.append("")
            lines.append("**【问题】**")
            for idx, (tag, txt) in enumerate(q["questions"], start=1):
                prefix = f"`{tag}` " if tag else ""
                txt_fmt = txt.replace("\n", "\n   ")
                lines.append(f"{idx}. {prefix}{txt_fmt}")

            if q.get("param_variants"):
                lines.append("")
                lines.append(f"**【历年参数变式】**{q['param_variants']}")

            if q.get("errata"):
                lines.append("")
                lines.append(f"**【勘误与避坑提醒】**{q['errata']}")

            lines.append("")
            lines.append("---")
            lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def bookmark_plain(text: str) -> str:
    """Convert Markdown/LaTeX title to clean plain text for PDF bookmarks."""
    s = text.replace("$", "")
    s = re.sub(r"\\(?:mathrm|text)\{([^}]*)\}", r"\1", s)
    s = s.replace(r"\to", "→").replace(r"\pm", "±").replace(r"\,", " ")
    s = s.replace(r"\%", "@@PCT@@")
    s = s.replace("_", "").replace("{", "").replace("}", "").replace("\\", "")
    s = s.replace("@@PCT@@", r"\%")
    return s


def md_to_tex(text: str) -> str:
    """Convert inline/display Markdown + LaTeX into safe XeLaTeX without touching math internals."""
    # Protect display math $$...$$ and inline math $...$ and inline code `...`
    tokens = []

    def _stash(m):
        tokens.append(m.group(0))
        return f"@@TOK{len(tokens)-1}@@"

    s = re.sub(r"\$\$.*?\$\$", _stash, text, flags=re.S)
    s = re.sub(r"\$[^$\n]+\$", _stash, s)
    s = re.sub(r"`([^`]+)`", lambda m: _stash(m), s)

    # Escape LaTeX specials in plain prose
    s = s.replace("\\", r"\textbackslash{}")
    for ch, rep in [
        ("&", r"\&"),
        ("%", r"\%"),
        ("#", r"\#"),
        ("_", r"\_"),
        ("{", r"\{"),
        ("}", r"\}"),
        ("~", r"\textasciitilde{}"),
        ("^", r"\textasciicircum{}"),
    ]:
        s = s.replace(ch, rep)

    # Restore tokens
    def _restore(m):
        tok = tokens[int(m.group(1))]
        if tok.startswith("`") and tok.endswith("`"):
            inner = tok[1:-1]
            for ch, rep in [("_", r"\_"), ("&", r"\&"), ("%", r"\%"), ("#", r"\#")]:
                inner = inner.replace(ch, rep)
            return r"\texttt{" + inner + "}"
        if tok.startswith("$$") and tok.endswith("$$"):
            inner = tok[2:-2].strip()
            return r"\[" + inner + r"\]"
        return tok

    s = re.sub(r"@@TOK(\d+)@@", _restore, s)
    return s


def compact_tex_height(raw_h: str, paired: bool = False) -> str:
    """Scale figure max height for compact two-questions-per-page print layout."""
    m = re.match(r"([0-9.]+)\\textheight", raw_h.strip())
    if not m:
        return raw_h
    val = float(m.group(1))
    if paired:
        scaled = min(max(val * 0.72, 0.13), 0.19)
    else:
        scaled = min(max(val * 0.65, 0.14), 0.18)
    return f"{scaled:.2f}\\textheight"


def render_tex() -> str:
    counts = {"独立": 0, "去重": 0, "融合": 0}
    for q in qd.QUESTIONS:
        counts[q["table_type"]] += 1

    img_dir_tex = IMG_DIR.as_posix() + "/"

    preamble = rf"""\documentclass[UTF8,a4paper,fontset=fandol,zihao=5]{{ctexart}}
\usepackage{{geometry}}
\geometry{{top=13mm,bottom=13mm,left=13mm,right=13mm,headheight=12pt,headsep=3.5mm,footskip=6mm}}
\usepackage{{amsmath,amssymb}}
\usepackage{{graphicx}}
\graphicspath{{{{{img_dir_tex}}}}}
\usepackage{{booktabs,longtable,array}}
\usepackage{{enumitem}}
\usepackage{{needspace}}
\usepackage{{xcolor}}
\usepackage[most]{{tcolorbox}}
\usepackage{{fancyhdr}}
\usepackage[colorlinks=true,linkcolor=NavyBlue,urlcolor=NavyBlue,unicode,pdfencoding=auto]{{hyperref}}
\usepackage{{bookmark}}

\definecolor{{NavyBlue}}{{RGB}}{{22,66,118}}
\definecolor{{SoftBg}}{{RGB}}{{245,248,252}}
\definecolor{{BorderGray}}{{RGB}}{{206,216,228}}
\definecolor{{TagBg}}{{RGB}}{{232,240,250}}
\definecolor{{WarnBg}}{{RGB}}{{255,248,236}}
\definecolor{{WarnBorder}}{{RGB}}{{217,130,43}}

\pagestyle{{fancy}}
\fancyhf{{}}
\fancyhead[L]{{\footnotesize\color{{gray}} 天津大学 806B 测控电路（2018–2026）精编真题库}}
\fancyhead[R]{{\footnotesize\color{{gray}} 去重融合双题打印版}}
\fancyfoot[C]{{\footnotesize\thepage}}
\renewcommand{{\headrulewidth}}{{0.4pt}}

\setlist[enumerate]{{leftmargin=1.6em,itemsep=1pt,topsep=1pt,parsep=0pt,partopsep=0pt}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{1.5pt}}
\setlength{{\abovedisplayskip}}{{2.5pt}}
\setlength{{\belowdisplayskip}}{{2.5pt}}
\setlength{{\abovedisplayshortskip}}{{1.5pt}}
\setlength{{\belowdisplayshortskip}}{{1.5pt}}
\raggedbottom

\AtBeginDocument{{\fontsize{{9.5pt}}{{13.0pt}}\selectfont}}

\newtcolorbox{{QuestionBox}}[2]{{
  enhanced,
  breakable=false,
  colback=white,
  colframe=BorderGray,
  colbacktitle=SoftBg,
  coltitle=NavyBlue,
  fonttitle=\small\bfseries\heiti,
  boxrule=0.55pt,
  titlerule=0.45pt,
  arc=1.6mm,
  left=2.5mm,
  right=2.5mm,
  top=1.4mm,
  bottom=1.4mm,
  toptitle=1.1mm,
  bottomtitle=1.1mm,
  before skip=3.5pt,
  after skip=4.5pt,
  title={{\phantomsection\label{{#1}}#2}}
}}

\newcommand{{\ChapterBanner}}[2]{{%
  \Needspace{{0.42\textheight}}%
  \par\addvspace{{4pt}}%
  \noindent\colorbox{{SoftBg}}{{\parbox{{\dimexpr\linewidth-2\fboxsep\relax}}{{%
    \textcolor{{NavyBlue}}{{\rule[-2pt]{{2.5pt}}{{11pt}}\hspace{{5pt}}\textbf{{\heiti\normalsize #1}}}}\hfill{{\footnotesize\color{{gray}} #2}}%
  }}}}\par\nobreak\vspace{{2pt}}%
}}

\newcommand{{\Tag}}[1]{{\colorbox{{TagBg}}{{\scriptsize\texttt{{#1}}}}}}
\newcommand{{\ErrataBox}}[1]{{%
  \par\vspace{{2pt}}%
  \begin{{tcolorbox}}[enhanced,breakable=false,colback=WarnBg,colframe=WarnBorder,
    boxrule=0pt,leftrule=2.2pt,arc=0mm,left=2mm,right=2mm,top=1mm,bottom=1mm,
    before skip=1pt,after skip=0pt]
    \footnotesize\textbf{{【勘误与避坑提醒】}}#1
  \end{{tcolorbox}}
}}

\hypersetup{{
  pdftitle={{《806B 测控电路》2018–2026 历年真题精编题库}},
  pdfauthor={{806B 测控电路课程资料整理}}
}}

\begin{{document}}

\begin{{center}}
  {{\heiti\bfseries\fontsize{{15pt}}{{20pt}}\selectfont 《806B 测控电路》2018–2026 历年真题精编题库\par}}
  \vspace{{1mm}}
  {{\footnotesize\color{{gray}} 去重融合 \,·\, 勘误校准 \,·\, 按章编排 \,·\, 紧凑双题打印版\par}}
\end{{center}}
\vspace{{1mm}}

\begin{{tcolorbox}}[enhanced,colback=SoftBg,colframe=NavyBlue,boxrule=0.55pt,arc=1.2mm,left=3mm,right=3mm,top=1.6mm,bottom=1.6mm,before skip=1pt,after skip=3pt]
\footnotesize
\textbf{{编制基准：}}2018–2024 年以历年整理卷为准；2025–2026 年严格以《2025–2026 年真题勘误与完整修正版参考答案》为准，剔除原回忆版错字、错标与错误条件。\par
\textbf{{精编统计：}}原始 \textbf{{72 道}}真题经去重（规则 A）、融合（规则 B）与红线拆分（规则 C）后，精简为 \textbf{{{len(qd.QUESTIONS)} 道}}精编题（独立真题 \textbf{{{counts['独立']}}} 道、去重精选 \textbf{{{counts['去重']}}} 道、融合母题 \textbf{{{counts['融合']}}} 道），100\% 覆盖全部 72 道原题。
\end{{tcolorbox}}

\pdfbookmark[0]{{一、72 题去重映射核对表}}{{sec:mapping}}
\noindent\textbf{{\heiti\normalsize\color{{NavyBlue}} 一、72 题去重映射核对表}}\par\vspace{{-1mm}}
{{\footnotesize
\renewcommand{{\arraystretch}}{{1.10}}
\begin{{longtable}}{{@{{}}p{{1.25cm}} >{{\raggedright\arraybackslash}}p{{6.0cm}} c >{{\raggedright\arraybackslash}}p{{3.9cm}} >{{\raggedright\arraybackslash}}p{{4.6cm}}@{{}}}}
\toprule
\textbf{{新题号}} & \textbf{{题目名称}} & \textbf{{类型}} & \textbf{{涵盖原真题}} & \textbf{{对应课件页码}} \\
\midrule
\endfirsthead
\toprule
\textbf{{新题号}} & \textbf{{题目名称}} & \textbf{{类型}} & \textbf{{涵盖原真题}} & \textbf{{对应课件页码}} \\
\midrule
\endhead
\midrule
\multicolumn{{5}}{{r}}{{\scriptsize\itshape （续下页）}} \\
\endfoot
\bottomrule
\endlastfoot
"""

    rows = []
    for q in qd.QUESTIONS:
        qid = q["id"]
        title_tex = md_to_tex(q["title"])
        srcs_tex = " ".join(f"\\texttt{{{s}}}" for s in q["sources"])
        cw_tex = md_to_tex(q["courseware"])
        rows.append(
            f"\\hyperref[{slug_anchor(qid)}]{{[{qid}]}} & {title_tex} & {q['table_type']} & {srcs_tex} & {cw_tex} \\\\"
        )

    body_parts = [preamble, "\n".join(rows), r"\end{longtable}", r"}", r"\clearpage"]

    for ch_num, ch_title, ch_desc in qd.CHAPTERS:
        ch_qs = [q for q in qd.QUESTIONS if q["chapter"] == ch_num]
        ch_anchor = f"ch-{ch_num}"
        body_parts.append(
            f"\\pdfbookmark[0]{{{md_to_tex(ch_title)}（共 {len(ch_qs)} 题）}}{{{ch_anchor}}}\n"
            f"\\ChapterBanner{{{md_to_tex(ch_title)}（共 {len(ch_qs)} 题）}}{{{md_to_tex(ch_desc)}}}\n"
        )
        for q in ch_qs:
            qid = q["id"]
            title_tex = md_to_tex(q["title"])
            years_tex = " ".join(f"\\Tag{{{s}}}" for s in q["sources"])
            cw_tex = md_to_tex(q["courseware"])

            q_lines = [
                f"\\pdfbookmark[1]{{[{qid}] {bookmark_plain(q['title'])}}}{{{slug_anchor(qid)}bm}}",
                f"\\begin{{QuestionBox}}{{{slug_anchor(qid)}}}{{[{qid}] {title_tex}}}",
                f"{{\\footnotesize\\textbf{{出题年份：}}{years_tex} \\enspace｜\\enspace \\textbf{{类型：}}\\Tag{{{q['merge_type']}}} \\enspace｜\\enspace \\textbf{{课件定位：}}{cw_tex}}}",
                r"\par\vspace{1.5pt}",
                r"\textbf{【公共题干】}" + md_to_tex(q["stem"]),
            ]

            if q["images"]:
                if q.get("pair_images") and len(q["images"]) == 2:
                    i1, i2 = q["images"]
                    h1 = i1.get("compact_h_tex") or compact_tex_height(i1["max_h_tex"], paired=True)
                    h2 = i2.get("compact_h_tex") or compact_tex_height(i2["max_h_tex"], paired=True)
                    w1 = i1.get("compact_w", "0.485\\linewidth")
                    w2 = i2.get("compact_w", "0.485\\linewidth")
                    c1 = f"\\par{{\\scriptsize {md_to_tex(i1['caption'])}}}" if i1["caption"] else ""
                    c2 = f"\\par{{\\scriptsize {md_to_tex(i2['caption'])}}}" if i2["caption"] else ""
                    q_lines.append(
                        "\\par\\vspace{2pt}\\noindent"
                        f"\\begin{{minipage}}[c]{{{w1}}}\\centering"
                        f"\\includegraphics[width=\\linewidth,height={h1},keepaspectratio]{{{i1['file']}}}{c1}"
                        f"\\end{{minipage}}\\hfill"
                        f"\\begin{{minipage}}[c]{{{w2}}}\\centering"
                        f"\\includegraphics[width=\\linewidth,height={h2},keepaspectratio]{{{i2['file']}}}{c2}"
                        f"\\end{{minipage}}\\par\\vspace{{1pt}}"
                    )
                else:
                    for im in q["images"]:
                        h_single = im.get("compact_h_tex") or compact_tex_height(im["max_h_tex"], paired=False)
                        cap = f"\\par{{\\scriptsize {md_to_tex(im['caption'])}}}" if im["caption"] else ""
                        q_lines.append(
                            "\\par\\vspace{2pt}{\\centering"
                            f"\\includegraphics[width=0.78\\linewidth,height={h_single},keepaspectratio]{{{im['file']}}}{cap}"
                            "\\par}\\vspace{1pt}"
                        )

            q_lines.append(r"\par\vspace{1pt}\textbf{【问题】}")
            q_lines.append(r"\begin{enumerate}")
            for tag, txt in q["questions"]:
                prefix = f"\\Tag{{{tag}}} " if tag else ""
                txt_tex = md_to_tex(txt).replace("\n", "\\\\\n")
                q_lines.append(f"  \\item {prefix}{txt_tex}")
            q_lines.append(r"\end{enumerate}")

            if q.get("param_variants"):
                q_lines.append(f"\\par\\vspace{{1.5pt}}\\textbf{{【历年参数变式】}}{md_to_tex(q['param_variants'])}")

            if q.get("errata"):
                q_lines.append(f"\\ErrataBox{{{md_to_tex(q['errata'])}}}")

            q_lines.append(r"\end{QuestionBox}")
            body_parts.append("\n".join(q_lines))

    body_parts.append(r"\end{document}")
    return "\n\n".join(body_parts) + "\n"


def main():
    validate_data()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SYNC_PDF_PATH.parent.mkdir(parents=True, exist_ok=True)

    md_text = render_markdown()
    MD_PATH.write_text(md_text, encoding="utf-8")
    print(f"Wrote Markdown: {MD_PATH} ({len(md_text)} chars)")

    tex_text = render_tex()
    TEX_PATH.write_text(tex_text, encoding="utf-8")
    print(f"Wrote TeX: {TEX_PATH}")

    for pass_no in (1, 2):
        res = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", "bank.tex"],
            cwd=WORK,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            print(res.stdout[-3000:])
            raise RuntimeError(f"xelatex pass {pass_no} failed")
        print(f"xelatex pass {pass_no} OK")

    built_pdf = WORK / "bank.pdf"
    shutil.copy2(built_pdf, PDF_PATH)
    shutil.copy2(built_pdf, SYNC_PDF_PATH)
    print(f"Copied PDF to:\n  {PDF_PATH}\n  {SYNC_PDF_PATH}")


if __name__ == "__main__":
    main()
