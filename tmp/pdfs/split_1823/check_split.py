import hashlib
import json
import re
import subprocess
from pathlib import Path

import pypdfium2 as pdfium
from PIL import Image, ImageDraw
from pypdf import PdfReader

from build_split import ADDED_NOTES, BUILD, COMBINED, NOTES, REVISED_NOTES


def validate_book(kind, manifest):
    file = BUILD / f'{kind}.pdf'
    render_dir = BUILD / 'review'
    render_dir.mkdir(exist_ok=True)
    reader = PdfReader(file)
    pdf = pdfium.PdfDocument(str(file))
    text = subprocess.check_output(['pdftotext','-layout',str(file),'-'], encoding='utf-8')
    pages = text.rstrip('\f').split('\f')
    assert len(pages) == len(pdf)
    assert all(abs(float(p.mediabox.width)-595.28)<1 and abs(float(p.mediabox.height)-841.89)<1 for p in reader.pages)
    assert len(reader.outline) == 8
    assert all(reader.get_destination_page_number(b) >= 0 for b in reader.outline)
    assert '每小题' not in text and '满分' not in text and '考试时间' not in text
    assert '硕士研究生入学考试初试试题' not in text and '硕士研究生入学考试参考答案' not in text
    assert 'obreak' not in text
    nums = [(int(n),i) for i,page in enumerate(pages,1) for n in re.findall(r'^\s*【\s*(\d+)\s*】', page,re.M)]
    assert [n for n,_ in nums] == list(range(1,49)), (kind, nums)
    assert all(manifest['page_numbers'][kind][str(n)]==i for n,i in nums)
    assert sum('题号与来源索引' in p for p in pages)==2
    assert len(re.findall(r'20(?:18|19|20|21|22|23)-[1-8]\b','\n'.join(pages[-2:])))==48
    for row, key in enumerate(manifest['order'], 1):
        q = manifest['page_numbers']['q'][str(row)]; a=manifest['page_numbers']['a'][str(row)]
        parts = ['、'.join(str(seg['page']) for seg in manifest['source_pages'][key][t]) for t in ('q','a')]
        assert re.search(rf'\b{row}\s+{key}\s+{parts[0]}\s+{parts[1]}\s+{q}\s+{a}\b', '\n'.join(pages[-2:]))
    if kind == 'q':
        assert not any(term in text for term in ['勘误','本次复核','原参考答案','自举组合电路','101110','0.1735'])
    else:
        assert len(re.findall(r'^\s*【\s*\d+\s*】\s*原参考答案。',text,re.M))==48
        assert text.count('校核与勘误') == len(NOTES.keys()-REVISED_NOTES.keys())
        assert text.count('本次复核') == len(REVISED_NOTES)+len(ADDED_NOTES)
        assert re.search(r'400\s*𝑡',text) and '0.005' in text and '0.010' in text
    log = (BUILD/f'{kind}.log').read_text(encoding='utf-8',errors='replace')
    assert not re.search(r'Overfull \\[hv]box|Missing character|undefined references|name\{.*\} has been referenced but does not exist', log)
    for start in range(0,len(pdf),8):
        stop = min(start+8,len(pdf))
        sheet = Image.new('RGB',(4*330, ((stop-start+3)//4)*472),'#e5e5e5')
        draw = ImageDraw.Draw(sheet)
        for i in range(start,stop):
            im=pdf[i].render(scale=1.5).to_pil().convert('RGB')
            im.save(render_dir/f'{kind}-{i+1:02}.png')
            im.thumbnail((318,450))
            x=(i-start)%4*330; y=(i-start)//4*472
            draw.text((x+8,y+3), f'{kind} {i+1:02}',fill='#222222')
            sheet.paste(im,(x+6,y+19))
        sheet.save(render_dir/f'{kind}-contact-{start+1:02}.jpg',quality=92)
    return {'pages':len(pages),'bytes':file.stat().st_size,'sha256':hashlib.sha256(file.read_bytes()).hexdigest()}


if __name__ == '__main__':
    manifest=json.loads((BUILD/'manifest.json').read_text(encoding='utf8'))
    assert hashlib.sha256(COMBINED.read_bytes()).hexdigest() == manifest['original_sha256']
    report={kind:validate_book(kind,manifest) for kind in ('q','a')}
    (BUILD/'review'/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    print(json.dumps(report,indent=2))
