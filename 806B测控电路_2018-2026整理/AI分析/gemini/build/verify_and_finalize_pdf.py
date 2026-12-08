# -*- coding: utf-8 -*-
"""Normalize hierarchical PDF bookmarks, finalize PDF, run full link/image/LaTeX/layout audit, and render preview PNGs."""
import json
import os
import re
import pymupdf

BASE_DIR = r"d:\存储\课程资料\测控电路\806B测控电路_2018-2026整理\AI分析\gemini"
BUILD_DIR = os.path.join(BASE_DIR, "build")
RAW_PDF = os.path.join(BUILD_DIR, "report_raw.pdf")
FINAL_PDF = os.path.join(BASE_DIR, "806B测控电路_2018-2026命题趋势与真题合集.pdf")
DATA_JSON = os.path.join(BUILD_DIR, "data", "questions_72.json")

with open(DATA_JSON, "r", encoding="utf-8") as f:
    QUESTIONS = json.load(f)

doc = pymupdf.open(RAW_PDF)
total_pages = len(doc)
print(f"Raw PDF pages: {total_pages}")

raw_toc = doc.get_toc()
print(f"Chrome generated outline entries: {len(raw_toc)}")

# Index page texts for exact bookmark page resolution
page_texts = [doc[i].get_text("text") for i in range(total_pages)]


def find_page(pattern: str, start_idx: int = 0) -> int:
    for i in range(start_idx, total_pages):
        if pattern in page_texts[i]:
            return i + 1  # 1-based for PyMuPDF TOC
    raise RuntimeError(f"Could not locate pattern '{pattern}' in PDF pages")


# Resolve key pages
p_top = 1
p_m1 = find_page("模块一：2018–2026 深度命题趋势分析与 2027 预测")
p_m1_1 = find_page("1.1 固定盘面结构与", p_m1 - 1)
p_m1_2 = find_page("1.2 重复/复现周期与", p_m1 - 1)
p_m1_3 = find_page("1.3 “新题开荒”专项解剖", p_m1 - 1)
p_m1_4 = find_page("1.4 2027 命题预测与备考分层", p_m1 - 1)

p_m2 = find_page("模块二：交互式双视图目录")
p_ta = find_page("表 A：2018–2026 年份 × 章节二维分布矩阵", p_m2 - 1)
p_tb = find_page("表 B：2018–2026 逐年逐题明细索引表", p_m2 - 1)

p_m3 = find_page("模块三：2018–2026 全量真题主体")
p_m4 = find_page("模块四：跨年“母题–变式”追踪映射表", p_m3 - 1)
p_m5 = find_page("模块五：2026 课件【掌握】盲区扫描与 2027 防雷清单", p_m4 - 1)
p_m5_1 = find_page("5.1 高危未考盲区总清单", p_m5 - 1)
p_m5_2 = find_page("5.2 2027 考前核验与防雷口诀", p_m5 - 1)

toc = [
    [1, "封面与阅读导航", p_top],
    [1, "模块一：2018–2026 深度命题趋势分析与 2027 预测", p_m1],
    [2, "1.1 固定盘面结构与“连续 3 年缺席”预警", p_m1_1],
    [2, "1.2 重复/复现周期与“同母题逐级加码”脉络", p_m1_2],
    [2, "1.3 “新题开荒”专项解剖（重点：2026-3）", p_m1_3],
    [2, "1.4 2027 命题预测与备考分层", p_m1_4],
    [1, "模块二：交互式双视图目录", p_m2],
    [2, "表 A：年份 × 章节二维分布矩阵", p_ta],
    [2, "表 B：逐年逐题明细索引表（72题）", p_tb],
    [1, "模块三：2018–2026 全量真题主体（72题）", p_m3],
]

q_pages = {}
search_from = p_m3 - 1
for yr in range(2018, 2027):
    p_yr = find_page(f"{yr} 年真题（", search_from)
    toc.append([2, f"{yr} 年真题（第 1–8 题）", p_yr])
    yr_search = p_yr - 1
    for q in [x for x in QUESTIONS if x["year"] == yr]:
        pq = find_page(f"{q['code']}　", yr_search)
        q_pages[q["code"]] = pq
        clean_title = q["short_title"].replace("$", "").replace("\\alpha", "α")
        toc.append([3, f"{q['code']} {clean_title}", pq])
        yr_search = pq - 1
    search_from = p_yr - 1

toc.extend([
    [1, "模块四：跨年“母题–变式”追踪映射表", p_m4],
    [1, "模块五：2026 课件【掌握】盲区扫描与 2027 防雷清单", p_m5],
    [2, "5.1 高危未考盲区总清单", p_m5_1],
    [2, "5.2 2027 考前核验与防雷口诀", p_m5_2],
])

doc.set_toc(toc)
doc.save(FINAL_PDF, garbage=3, deflate=True)
doc.close()

# Re-open finalized PDF for exhaustive audit
fdoc = pymupdf.open(FINAL_PDF)
ftoc = fdoc.get_toc()
assert len(ftoc) >= 90, f"TOC too small: {len(ftoc)}"

# 1. Audit page orientations
portrait_pages = []
landscape_pages = []
for i in range(len(fdoc)):
    rect = fdoc[i].rect
    if rect.width > rect.height:
        landscape_pages.append(i + 1)
    else:
        portrait_pages.append(i + 1)
print(f"Page sizes: {len(portrait_pages)} portrait, {len(landscape_pages)} landscape (pages: {landscape_pages})")
assert len(landscape_pages) >= 3, "Expected landscape pages for Table A, Table B, and Module 4"

# 2. Audit ALL links across ALL pages
total_goto = 0
broken_goto = []
hash_uri_links = []
external_links = []
sample_hops = {}

for i in range(len(fdoc)):
    links = fdoc[i].get_links()
    for lk in links:
        kind = lk.get("kind")
        if kind in (pymupdf.LINK_GOTO, pymupdf.LINK_NAMED):
            total_goto += 1
            dest_page = lk.get("page", -1)
            if dest_page < 0 or dest_page >= len(fdoc):
                broken_goto.append((i + 1, lk))
            # Check key bidirectional samples
            if i + 1 == p_ta and dest_page + 1 == q_pages["2026-3"]:
                sample_hops["TableA->2026-3"] = (i + 1, dest_page + 1)
            if i + 1 == q_pages["2026-3"] and dest_page + 1 == p_m2:
                sample_hops["2026-3->TOC"] = (i + 1, dest_page + 1)
            if i + 1 == q_pages["2025-2"] and dest_page + 1 == q_pages["2021-2"]:
                sample_hops["2025-2->2021-2"] = (i + 1, dest_page + 1)
            if i + 1 == q_pages["2026-1"] and dest_page + 1 == q_pages["2020-1"]:
                sample_hops["2026-1->2020-1"] = (i + 1, dest_page + 1)
        elif kind == pymupdf.LINK_URI:
            uri = lk.get("uri", "")
            if "#" in uri:
                hash_uri_links.append((i + 1, uri))
            else:
                external_links.append((i + 1, uri))

print(f"Internal GOTO links: {total_goto}, broken GOTO: {len(broken_goto)}, hash-URI links: {len(hash_uri_links)}, external URI: {len(external_links)}")
print(f"Sample verified bidirectional hops: {sample_hops}")
assert not broken_goto, f"Broken GOTO links: {broken_goto[:5]}"
assert not hash_uri_links, f"Unresolved hash URI links: {hash_uri_links[:5]}"
assert total_goto >= 700, f"Expected >=700 internal GOTO links, got {total_goto}"
assert len(sample_hops) == 4, f"Missing sample hops: {sample_hops}"

# 3. Audit embedded images across Module 3 (exact placement count)
total_imgs = 0
for i in range(p_m3 - 1, p_m4 - 1):
    imgs = fdoc[i].get_image_info()
    total_imgs += len(imgs)
print(f"Total embedded image placements across Module 3 pages: {total_imgs}")
assert total_imgs == 69, f"Expected 69 images in Module 3, got {total_imgs}"

# 4. Audit leaked LaTeX in final PDF text
leaks = []
leak_re = re.compile(r"\\(?:frac|sqrt|omega|delta|mathrm|begin)\b|\$\$")
for i in range(len(fdoc)):
    txt = fdoc[i].get_text("text")
    m = leak_re.search(txt)
    if m:
        leaks.append((i + 1, m.group(0), txt[max(0, m.start()-20):m.end()+30]))
assert not leaks, f"Leaked LaTeX in PDF: {leaks[:5]}"
print("LaTeX leak audit: 0 leaks")

# 5. Render 6 preview PNGs for visual inspection
preview_pages = [
    ("preview_01_cover_m1.png", 1),
    ("preview_02_tableA_land.png", p_ta),
    ("preview_03_tableB_land.png", p_tb),
    ("preview_04_q2026_3.png", q_pages["2026-3"]),
    ("preview_05_q2025_3.png", q_pages["2025-3"]),
    ("preview_06_mod5.png", p_m5),
]
for fname, pno in preview_pages:
    pix = fdoc[pno - 1].get_pixmap(dpi=150)
    out_p = os.path.join(BUILD_DIR, fname)
    pix.save(out_p)
    print(f"Rendered {fname} (page {pno}, {pix.width}x{pix.height})")

size_mb = os.path.getsize(FINAL_PDF) / (1024 * 1024)
print(f"FINAL PDF READY: {FINAL_PDF} ({len(fdoc)} pages, {size_mb:.2f} MB, TOC={len(ftoc)} entries)")
fdoc.close()
