"""Verify curated 806B exam bank Markdown, TeX log, PDF bookmarks, and 72-question coverage."""
import re
from pathlib import Path
import pymupdf
from PIL import Image
import questions_data as qd

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
OUT_DIR = ROOT / "806B测控电路_2018-2026整理" / "精编真题库"
IMG_DIR = OUT_DIR / "images"
MD_PATH = OUT_DIR / "806B测控电路_2018-2026精编真题库.md"
PDF_PATH = OUT_DIR / "806B测控电路_2018-2026精编真题库.pdf"
LOG_PATH = WORK / "bank.log"
QA_DIR = WORK / "qa_pages"


def check_72(label: str, text: str):
    expected = {f"{y}-{i}" for y in range(2018, 2027) for i in range(1, 9)}
    found = set(re.findall(r"\b(20(?:1[89]|2[0-6])-[1-8])\b", text))
    missing = sorted(expected - found)
    extra = sorted(found - expected)
    print(f"[{label}] covered={len(found)}/72 missing={missing} extra={extra}")
    assert not missing and not extra, f"{label} coverage failed: missing={missing}, extra={extra}"


def main():
    md_text = MD_PATH.read_text(encoding="utf-8")
    sec1, sec2 = md_text.split("## 二、分章节精编真题正文", 1)
    check_72("MD 映射表", sec1)
    check_72("MD 正文", sec2)

    # Check all MD images exist and open cleanly
    img_refs = re.findall(r'src="(images/[^"]+)"', md_text)
    print(f"[MD 图片] 引用总数={len(img_refs)}, 去重={len(set(img_refs))}")
    for rel in img_refs:
        p = OUT_DIR / rel
        assert p.exists(), f"Missing MD image {p}"
        w, h = Image.open(p).size
        assert w > 50 and h > 50, f"Invalid size for {p}: {(w, h)}"

    # Check LaTeX log
    log_text = LOG_PATH.read_text(encoding="utf-8", errors="replace")
    fatal = [ln for ln in log_text.splitlines() if ln.startswith("! ") or "Undefined control sequence" in ln]
    missing_chars = [ln for ln in log_text.splitlines() if "Missing character:" in ln]
    overfull_v = [ln for ln in log_text.splitlines() if "Overfull \\vbox" in ln]
    overfull_h = [ln for ln in log_text.splitlines() if "Overfull \\hbox" in ln]
    print(
        f"[LaTeX 日志] fatal={len(fatal)} missing_chars={len(missing_chars)} "
        f"overfull_vbox={len(overfull_v)} overfull_hbox={len(overfull_h)}"
    )
    for ln in fatal + overfull_v[:10]:
        print("  LOG:", ln)
    for ln in overfull_h[:10]:
        print("  HBOX:", ln)

    # Check PDF
    doc = pymupdf.open(PDF_PATH)
    toc = doc.get_toc()
    pdf_text = "\n".join(page.get_text() for page in doc)
    check_72("PDF 文本", pdf_text)
    print(f"[PDF 结构] 总页数={len(doc)}, 书签数={len(toc)}")
    assert len(toc) >= 53, f"Expected >=53 bookmarks, got {len(toc)}"

    # Per-page question density breakdown
    body_pages = 0
    single_pages = []
    q_total_found = 0
    for i, page in enumerate(doc):
        txt = page.get_text()
        if "出题年份：" not in txt:
            print(f"  P{i+1:02d}: 映射表/目录页")
            continue
        body_pages += 1
        qids = re.findall(r"\[([3-8]-\d+)\][^\n]*\n出题年份：", txt)
        if not qids:
            # Fallback: lines containing [ch-idx] before 出题年份
            qids = re.findall(r"\[([3-8]-\d+)\]", txt)
            seen = []
            for q in qids:
                if q not in seen:
                    seen.append(q)
            qids = seen
        boxes = sorted({round(d["rect"].height, 1) for d in page.get_drawings() if d["rect"].width > 400 and d["rect"].height > 60})
        q_total_found += len(qids)
        if len(qids) == 1:
            single_pages.append((i + 1, qids[0], boxes))
        print(f"  P{i+1:02d}: {len(qids)} 题 {qids}  框高={boxes}")
    print(f"[页均密度] 正文页={body_pages}, 正文识别题数={q_total_found}, 页均={q_total_found/max(1,body_pages):.2f} 题/页, 单题页={single_pages}")

    # Locate key questions in PDF pages & export PNGs for visual QA
    QA_DIR.mkdir(parents=True, exist_ok=True)
    for old in QA_DIR.glob("*.png"):
        old.unlink()

    targets = ["[3-1]", "[3-7]", "[4-6]", "[4-9]", "[5-1]", "[6-4]", "[7-5]", "[8-2]", "[8-3]"]
    pages_to_render = {0, 1}  # Cover+mapping & page 2
    for t in targets:
        for i, page in enumerate(doc):
            txt = page.get_text()
            if "出题年份：" in txt and t in txt:
                pages_to_render.add(i)
                print(f"  Target {t} -> PDF page {i+1}")
                break

    for pno in sorted(pages_to_render):
        pix = doc[pno].get_pixmap(dpi=160, alpha=False)
        out = QA_DIR / f"page_{pno+1:02d}.png"
        pix.save(out)
    print(f"[视觉抽检] 已导出 {len(pages_to_render)} 张渲染页至 {QA_DIR}")


if __name__ == "__main__":
    main()
