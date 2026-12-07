
from collections import Counter
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
import json
import os
import pymupdf as pdf
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

scratch = Path(__file__).parent
plan = json.loads((scratch / "plan.json").read_text(encoding="utf-8-sig"))
rows, chapters = plan["rows"], plan["chapters"]
nums = "一二三四五六七八九十"
titles = [f"第{nums[i]}章  {title}" for i, title in enumerate(chapters)]
subtitles = {
    3: "课件第三章第一、二部分  /  自举、差动放大、斩波稳零",
    4: "课件第四章第一、二部分  /  包络检波与相敏鉴相",
    5: "课件第五章  /  压控电压源型滤波器与巴特沃斯逼近",
    6: "课件第六章  /  加减混合运算与比例积分",
    7: "课件《信号转换 I、II》  /  模拟开关、电压比较与窗口检测",
    8: "课件第八章第一部分  /  微机细分与电阻链细分",
}
source_dir = Path("output/gemini")
sources = {"old": pdf.open("1/806B历年真题.pdf")}
for year in (2025, 2026):
    for key, label in (("q", "真题"), ("a", "答案")):
        sources[f"{year}{key}"] = pdf.open(source_dir / f"测控电路_{year}年{label}.pdf")

W, H = 595.28, 841.89
LEFT, RIGHT, BOTTOM = 49, 546, 792
INK = colors.HexColor("#17242E")
MUTED = colors.HexColor("#445561")
ACCENT = colors.HexColor("#205369")
RULE = colors.HexColor("#D8E1E5")
PALE = colors.HexColor("#EEF3F5")
fontdir = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
pdfmetrics.registerFont(TTFont("CN", str(fontdir / "Deng.ttf")))
pdfmetrics.registerFont(TTFont("CNBold", str(fontdir / "Dengb.ttf")))
buf = BytesIO()
c = canvas.Canvas(buf, pagesize=(W,H), pageCompression=1)

def write(x, y, text, size=11, face="CN", shade=INK, right=False):
    c.setFillColor(shade)
    c.setFont(face, size)
    renderer = c.drawRightString if right else c.drawString
    renderer(x, H-y, text)

def line(y, x1=LEFT, x2=RIGHT, shade=RULE):
    c.setStrokeColor(shade)
    c.setLineWidth(0.55)
    c.line(x1,H-y,x2,H-y)

def fill(x, top, width, height, shade=PALE):
    c.setFillColor(shade)
    c.rect(x,H-top-height,width,height,stroke=0,fill=1)

def wrap(text, width, size):
    current, lines = "", []
    for char in text:
        candidate = current + char
        if current and pdfmetrics.stringWidth(candidate, "CN", size) > width:
            lines.append(current)
            current = char
        else:
            current = candidate
    return lines + [current]

@dataclass
class Page:
    chapter: int
    actions: list = field(default_factory=list)
    next_y: float = 72

pages = [Page(0)]
outlines = [[1,"目录",1]]
toc_heads = {}
links = []
clips = []

def pwrite(page, *args):
    page.actions.append((write,args))

def pline(page, *args):
    page.actions.append((line,args))

def pfill(page, *args):
    page.actions.append((fill,args))

def start_page(chapter, first=False):
    page = Page(chapter)
    pages.append(page)
    if first:
        toc_heads[chapter] = len(pages)
        outlines.append([1,titles[chapter-1],len(pages)])
        pwrite(page,LEFT,87,titles[chapter-1],23,"CNBold")
        pwrite(page,LEFT,108,subtitles[chapter],10,"CN",MUTED)
        pline(page,121)
        page.next_y=136
    return page

@dataclass(frozen=True)
class Clip:
    doc: str
    page: int
    top: float
    bottom: float

    @property
    def height(self):
        return self.bottom-self.top

    @property
    def box(self):
        x0,x1 = (67,555) if self.doc=="old" else (53,548)
        return pdf.Rect(x0,self.top,x1,self.bottom)

def source_clips(year, kind, parts):
    source = "old" if year<=2024 else f"{year}{kind}"
    return [Clip(source,i-1,a,b) for i,a,b in parts]

def add_clip(page, clip):
    y = page.next_y
    b = clip.box
    if y+clip.height > BOTTOM+0.5:
        raise ValueError(f"Clip cannot fit {clip} at {y}")
    clips.append((len(pages)-1,pdf.Rect(LEFT,y,LEFT+b.width,y+clip.height),clip))
    page.next_y += clip.height

def clip_pages(parts):
    return "、".join(map(str,dict.fromkeys(i[0] for i in parts)))

def add_section_label(page,label):
    pwrite(page,LEFT,page.next_y+10,label,10,"CNBold",ACCENT)
    pline(page,page.next_y+7,LEFT+74,RIGHT)
    page.next_y+=17

def continued(chapter, heading, label="参考答案（续）"):
    p = start_page(chapter)
    pwrite(p,LEFT,69,heading,13,"CNBold")
    p.next_y=77
    add_section_label(p,label)
    return p

counts = Counter(r[0] for r in rows)
current_chapter = None
for chapter, year, n, name, scope, related, q, a, *notes in rows:
    is_old = year <= 2024
    heading = f"{year} 年第{nums[n-1] if is_old else n}题  {name}"
    q_clips = source_clips(year,"q",q)
    a_clips = source_clips(year,"a",a)
    if chapter != current_chapter:
        page = start_page(chapter,True)
        current_chapter = chapter
    meta_h = 49 if related else 35
    question_h = meta_h + 17 + sum(k.height for k in q_clips)
    answer_h = 20 + sum(k.height for k in a_clips) + 3*max(len(a_clips)-1,0)
    short_item = question_h + answer_h + (27 if notes else 0)
    first_answer = 20 + a_clips[0].height if a_clips else 20
    limit = BOTTOM-page.next_y
    if page.next_y > 136 and (question_h > limit or (
        short_item > limit and question_h+first_answer > limit and question_h+first_answer <= BOTTOM-72
    ) or (short_item > limit and page.next_y > 475)):
        page = start_page(chapter)
    y = page.next_y
    outlines.append([2,heading,len(pages),y])
    pwrite(page,LEFT,y+12,heading,14,"CNBold")
    src = "合订本" if is_old else "分年本"
    year_note = " · 回忆版" if year == 2026 else ""
    details = f"{scope}{year_note}  |  {src}真题第 {clip_pages(q)} 页  ·  答案第 {clip_pages(a)} 页"
    pwrite(page,LEFT,y+28,details,9.6,"CN",MUTED)
    if related:
        pwrite(page,LEFT,y+42,"关联  " + related,9.6,"CN",MUTED)
    page.next_y += meta_h
    add_section_label(page,"原题")
    for clip in q_clips:
        add_clip(page,clip)
    page.next_y += 3
    if a_clips and page.next_y+17+a_clips[0].height > BOTTOM:
        page = continued(chapter,heading,"参考答案")
    else:
        add_section_label(page,"参考答案")
    if not a_clips:
        pwrite(page,LEFT,page.next_y+10,"暂无参考答案",10,"CN",MUTED)
        page.next_y += 20
    for clip in a_clips:
        if page.next_y+clip.height > BOTTOM:
            page = continued(chapter,heading)
        add_clip(page,clip)
        page.next_y += 3
    if notes:
        lines = wrap("复习提示  " + notes[0],RIGHT-LEFT-23,9.5)
        box_h = 12*len(lines)+10
        if page.next_y+box_h+4>BOTTOM:
            page = continued(chapter,heading)
        pfill(page,LEFT,page.next_y+4,RIGHT-LEFT,box_h)
        for i, part in enumerate(lines):
            pwrite(page,LEFT+10,page.next_y+17+12*i,part,9.5,"CN",MUTED)
        page.next_y += box_h+6
    page.next_y += 20

def cover():
    write(LEFT,66,"天津大学  /  806B 测控电路",12,"CNBold",ACCENT)
    write(LEFT,111,"历年设计题按章节汇总",30,"CNBold")
    write(LEFT,145,f"2018—2026 年  ·  逐题核对 9 套试卷  ·  收录 {len(rows)} 道，均附参考答案",13,"CN",MUTED)
    line(164,shade=ACCENT)
    write(LEFT,195,"目录",18,"CNBold")
    write(471,194,"题数",10,"CNBold",MUTED,True)
    write(RIGHT,194,"起始页",10,"CNBold",MUTED,True)
    for number, title in enumerate(titles,1):
        y=216+26*(number-1)
        count=counts[number]
        if number % 2:
            fill(LEFT,y-14,RIGHT-LEFT,25)
        write(LEFT+9,y+2,title,11,"CNBold" if count else "CN",INK if count else MUTED)
        write(471,y+2,f"{count}",10,"CN",MUTED,True)
        write(RIGHT-7,y+2,str(toc_heads[number]) if count else "—",11,"CNBold" if count else "CN",ACCENT,True)
        if count:
            links.append((pdf.Rect(LEFT,y-14,RIGHT,y+10),toc_heads[number]-1))
    write(LEFT,499,"收录口径",13,"CNBold")
    description = (
        "收录按功能或指标设计电路、选取参数或器件、确定匹配条件、改接电路，以及构造细分方案的题。含设计要求的综合题保留全部小问，并标明设计小问。2026 年为回忆版。",
        "目录依据根目录课件的 PDF 导出版。第二章以独立课件为准。按绪论课件第 21 页总纲，信号转换列第七章，其分册首页标作第六章。第九、十章见总纲，本次未检出对应设计题。",
    )
    y=521
    for para in description:
        for part in wrap(para,RIGHT-LEFT,10.6):
            write(LEFT,y,part,10.6,"CN",MUTED)
            y+=16
        y+=8
    write(LEFT,y+2,"题源与页码",13,"CNBold")
    y+=24
    for part in (
        "2018—2024 年  /  1/806B历年真题.pdf（试题第 1—28 页，答案第 29—68 页）",
        "2025—2026 年  /  output/gemini 中分年真题、答案，保留其复核与勘误",
        "题源与答案页码均指原 PDF 物理页码。题干、公式和题图按原件摘排。",
    ):
        write(LEFT,y,part,10.5,"CN",MUTED)
        y+=17
    year_counts=Counter(r[1] for r in rows)
    write(LEFT,y+16,"各年入选题数",11,"CNBold")
    fill(LEFT,y+26,RIGHT-LEFT,37)
    for n in range(9):
        x=LEFT+9+n*(RIGHT-LEFT)/9
        write(x,y+40,str(2018+n),9.2,"CN",MUTED)
        write(x,y+55,str(year_counts[2018+n]),10,"CNBold",ACCENT)
    assert y+63<790

def header(page, number):
    if page.chapter:
        write(LEFT,43,"806B 测控电路  /  历年设计题",9,"CN",MUTED)
        write(RIGHT,43,titles[page.chapter-1],9,"CN",MUTED,True)
        line(52)
    line(806)
    write(LEFT,821,"2018—2026  /  真题与参考答案",9,"CN",MUTED)
    write(RIGHT,821,f"{number} / {len(pages)}",9,"CNBold",MUTED,True)

for n,page in enumerate(pages,1):
    header(page,n)
    if page.chapter==0:
        cover()
    else:
        for action,args in page.actions:
            action(*args)
    c.showPage()
c.save()

out=pdf.open("pdf",buf.getvalue())
for dst_p, loc, item in clips:
    out[dst_p].show_pdf_page(loc,sources[item.doc],item.page,clip=item.box,keep_proportion=True)
for rect,target in links:
    out[0].insert_link({"kind":pdf.LINK_GOTO,"from":rect,"page":target,"to":pdf.Point(0,0)})
out.set_toc(outlines)
out.set_metadata({"title":"806B历年设计题按章节汇总","subject":"天津大学806B测控电路 2018—2026年真题与参考答案","keywords":"806B,测控电路,设计题,天津大学"})
outdir=Path("output/pdf")
outdir.mkdir(parents=True,exist_ok=True)
final=outdir/"806B历年设计题按章节汇总.pdf"
out.save(final,garbage=4,deflate=True)
check=pdf.open(final)
assert len(check.get_toc()) == 1+len(counts)+len(rows)
assert len(check[0].get_links())==len(counts)
assert len(check)==len(pages)
assert all("参考答案" in page.get_text() for page in check)
assert len(set((r[1],r[2]) for r in rows))==len(rows)
for p in check:
    p.get_pixmap(matrix=pdf.Matrix(.68,.68),alpha=False).save(scratch / f"final-{p.number+1:02}.png")
report=[(i+1, list(r), k.doc, k.page+1, list(k.box)) for i,r,k in clips]
(scratch/"rendered_clips.json").write_text(json.dumps(report,ensure_ascii=False),encoding="utf8")
print(f"{final.resolve()} | {len(check)} pages, {len(rows)} questions, {len(clips)} original excerpts")
print(toc_heads)

