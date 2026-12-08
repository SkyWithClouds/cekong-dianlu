"""Crop document regions only; preserve archival source bytes and crop coordinates."""
from model import *
from PIL import Image
CROPS={
'y2025-q1':[(.35,.14,.69,.78)],'y2025-q2':[(.35,.18,.69,.78)],
'y2025-q3':[(.32,.10,.71,.475),(.32,.49,.71,.895)],
'y2025-q4':[(.34,.23,.73,.82)],'y2025-q5':[(.34,.20,.70,.82)],
'y2026-q1':[(.24,.15,.76,.82)],'y2026-q2':[(.11,.15,.88,.72)],
'y2026-q3':[(.16,.10,.88,.86)],'y2026-q4':[(.15,.12,.88,.86)],
'y2026-q5':[(.22,.105,.77,.51),(.22,.52,.77,.92)],
'y2026-q6':[(.075,.18,.91,.82)],'y2026-q8':[(.115,.115,.885,.89)]}
def main():
    qs=load('questions.json')
    for q in qs:
        if q['id'] not in CROPS:continue
        old=q['images'][0]; source=OUT/old['path']; im=Image.open(source)
        pics=[]
        for i,box in enumerate(CROPS[q['id']]):
            px=tuple(round(v*(im.width if j%2==0 else im.height)) for j,v in enumerate(box));out=B/'images'/f"{q['id']}-crop{i+1}.png"
            im.crop(px).save(out)
            pics.append(dict(path=out.relative_to(OUT).as_posix(),source=old['source'],archival_path=old['path'],crop_px=px,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),caption='原题电路/波形裁图，保留图内原有标注；题意按修正版文字'))
        q['images']=pics
    dump('questions.json',qs)
    # Extra source evidence for the central attribution case.
    doc=fitz.open(ROOT/FILES['mod2']);doc[14].get_pixmap(matrix=fitz.Matrix(2,2)).save(B/'images'/'phase-evidence.png')
    print('Question image references:',sum(len(q['images']) for q in qs))
if __name__=='__main__':main()
