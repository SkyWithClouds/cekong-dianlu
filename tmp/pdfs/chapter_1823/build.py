from pathlib import Path
import copy,io,json,re,math,hashlib
from collections import Counter
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle,KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
from pypdf import PdfReader,PdfWriter,Transformation
from pypdf.generic import RectangleObject
from pypdf.annotations import Link
from content import CH,FILES,TOP,Q,NOTES
W=Path(__file__).resolve().parent; ROOT=W.parents[2]; OUT=ROOT/'output/pdf';OUT.mkdir(exist_ok=True,parents=True)
pdfmetrics.registerFont(TTFont('Song','C:/Windows/Fonts/simsun.ttc'));pdfmetrics.registerFont(TTFont('Hei','C:/Windows/Fonts/simhei.ttf'))
pdfmetrics.registerFont(TTFont('Math','C:/Windows/Fonts/cambria.ttc'))
pdfmetrics.registerFontFamily('Song',normal='Song',bold='Hei',italic='Song',boldItalic='Hei')
INK=colors.HexColor('#17364B');ACC=colors.HexColor('#007F82');MUT=colors.HexColor('#526574');PALE=colors.HexColor('#EEF5F6');LINE=colors.HexColor('#C8D7DD')
PW,PH=595.276,841.89;M=43;CW=PW-2*M
def style(size=10.5,color=INK,leading=None,**kw):return ParagraphStyle('p',fontName='Song',fontSize=size,leading=leading or size*1.55,textColor=color,wordWrap='CJK',spaceAfter=7,**kw)
def para(t,size=10.5,color=INK):
    text=escape(t).replace('\n','<br/>')
    for ch in set(t):
        if ord(ch)>32 and ord(ch) not in pdfmetrics.getFont('Song').face.charWidths:
            assert ord(ch) in pdfmetrics.getFont('Math').face.charWidths,repr(ch)
            text=text.replace(ch,'<font name="Math">'+ch+'</font>')
    return Paragraph(text,style(size,color))
def drawp(c,t,x,y,w=CW,size=10.5,color=INK):
    p=para(t,size,color);_,h=p.wrap(w,PH);p.drawOn(c,x,y-h);return y-h-7
def reftext(spec):
    out=[]
    for part in spec.split(';'):
        a,rs=part.split(':'); pp=[]
        for r in rs.split(','):
            z=list(map(int,r.split('-')));pp.extend(range(z[0],z[-1]+1))
        # Only report slide numbers actually visible as standalone numerals.
        visible=[]; single=a in ['5A','8B']
        if not single:
            for p in pp:
                text=SLIDES[FILES[a]][p-1]
                nums={int(s.strip()) for s in text.splitlines() if s.strip().isascii() and s.strip().isdigit()}
                visible.extend(n for n in [2*p-1,2*p] if n in nums and n!=p)
        s=f'{a} PDF第{rs}页'
        if visible:
            # Explicit visible endpoints, not a claim that every intermediate page is numbered.
            s+=f'（可见幻灯片号{min(visible)}'+(f'～{max(visible)}' if len(set(visible))>1 else '')+'）'
        out.append(s)
    return '；'.join(out)
SLIDES=json.loads((W/'slides.json').read_text(encoding='utf8'))
SEG=json.loads((W/'segments.json').read_text(encoding='utf8'))
def topicrefs(key):
    c=Q[key]['chapter'];return list(dict.fromkeys(r['refs'] for r in TOP[c] if key in r['qs']))
def footer(c,page,title):
    c.setStrokeColor(LINE);c.line(M,40,PW-M,40);c.setFont('Song',8);c.setFillColor(MUT);c.drawString(M,26,title+' | 2018—2023');c.drawRightString(PW-M,26,str(page))
def banner(c,small,title,page,book):
    c.setFont('Hei',10);c.setFillColor(ACC);c.drawString(M,PH-39,small)
    drawp(c,title,M,PH-55,size=16 if len(title)>23 else 20);footer(c,page,book)

def build_exam():
    pages=[dict(type='cover'),dict(type='toc'),dict(type='index',keys=list(Q)[:24]),dict(type='index',keys=list(Q)[24:])]
    locations={}; chapters={}; sections={}; note_pages={}
    for ch,name in CH.items():
        chapters[ch]=len(pages)+1;pages.append(dict(type='chapter',ch=ch))
        keys=[k for k,q in Q.items() if q['chapter']==ch]
        for kind in ['q','a']:
            if keys:sections[ch,kind]=len(pages)+1
            for key in keys:
                locations[key,kind]=len(pages)+1
                current=None
                for seg in SEG[key][kind]:
                    l,t,r,b=seg['box'];scale=min(1.08,CW/(r-l),610/(b-t));h=(b-t)*scale
                    if current is None or current['remaining']<h+18:
                        current=dict(type='source',key=key,kind=kind,clips=[],remaining=610);pages.append(current)
                    current['clips'].append(dict(**seg,scale=scale,height=h));current['remaining']-=h+18
                if kind=='a' and key in NOTES:
                    nh=sum(para(s).wrap(CW,PH)[1]+7 for s in NOTES[key])+42
                    if nh<current['remaining']:
                        current['notes']=NOTES[key];note_pages[key]=len(pages)
                    else:
                        pages.append(dict(type='note',key=key,notes=NOTES[key]));note_pages[key]=len(pages)
    data=io.BytesIO();c=canvas.Canvas(data,pagesize=(PW,PH));c.setTitle('测控电路 2018—2023 分章真题与答案')
    for n,p in enumerate(pages,1):
        typ=p['type']
        if typ=='cover':
            c.setFillColor(INK);c.rect(0,PH-13,PW,13,fill=1,stroke=0)
            drawp(c,'806B / 测控电路',M,PH-85,size=14,color=ACC)
            drawp(c,'2018—2023\n分章真题与答案',M,PH-155,size=32)
            drawp(c,'48道原题 · 七章归类 · 原稿保留 · 勘误另注',M,PH-270,size=13)
            y=PH-345
            for s in ['按第二至第八章顺序编排，每章先做题，再核对答案。题目与答案均保留原年份、原题号及原文件页码。','原始来源：1/806B历年真题.pdf。收录题目原PDF第1～24页、参考答案第29～62页；不收录2024年。','原图和公式采用原PDF裁切嵌入，保留原稿中的手写标记。原答案不作静默修改，另用“校核与勘误”说明错误、缺失条件及必要补充。','跨章题仅完整收录一次。第二章的直接考查出现在2020年第2题的带宽小问，整题置于第三章。','先查第2页章节目录；第3～4页提供48题的题目/答案页码。目录、书签及题答互查均可点击。']:
                y=drawp(c,s,M,y,size=11)-8
            footer(c,n,'分章真题与答案')
        elif typ=='toc':
            banner(c,'阅读导航','章节目录',n,'分章真题与答案');y=PH-115
            for ch,name in CH.items():
                ct=sum(q['chapter']==ch for q in Q.values());title=f'第{ch}章  {name}'
                y=drawp(c,title,M,y,size=15);line=f'完整收录 {ct} 题  ·  章首页 {chapters[ch]}'
                if ct:line+=f'  ·  题目 {sections[ch,"q"]}  ·  答案 {sections[ch,"a"]}'
                y=drawp(c,line,M,y,size=10,color=MUT)-19
            drawp(c,'页码均为本册连续页码。答案中的“原稿”与“校核与勘误”请结合阅读；未加勘误不等于原答案已被认定为官方标准答案。',M,y,size=10,color=MUT)
        elif typ=='index':
            banner(c,'逐题检索','年份、章节与题答页码',n,'分章真题与答案')
            rows=[[para('年份-题号',9),para('题目 / 主要考点',9),para('章',9),para('题',9),para('答',9)]]
            for k in p['keys']:
                q=Q[k];rows.append([para(k,9),para(q['title'],9),para(str(q['chapter']),9),para(str(locations[k,'q']),9),para(str(locations[k,'a']),9)])
            t=Table(rows,colWidths=[69,324,28,44,44]);t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),PALE),('LINEBELOW',(0,0),(-1,0),.6,LINE),('LINEBELOW',(0,1),(-1,-1),.25,LINE),('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),3)]));_,h=t.wrap(CW,700);assert h<700;t.drawOn(c,M,PH-108-h);footer(c,n,'分章真题与答案')
        elif typ=='chapter':
            ch=p['ch'];banner(c,f'CHAPTER {ch:02d}',f'第{ch}章  {CH[ch]}',n,'分章真题与答案');y=PH-120
            keys=[k for k,q in Q.items() if q['chapter']==ch]
            y=drawp(c,f'本章完整收录 {len(keys)} 道题。'+('先题目，后答案，均按年份及原题号排序。' if keys else '本章考查内容嵌入第三章电桥综合题。'),M,y,size=12)-15
            related=sorted({k for r in TOP[ch] for k in r['qs'] if Q[k]['chapter']!=ch})
            if related:
                y=drawp(c,'跨章题索引',M,y,size=14,color=ACC)
                for k in related:
                    q=Q[k];y=drawp(c,f'{k}  {q["title"]}：完整题在第{q["chapter"]}章，题目第{locations[k,"q"]}页，答案第{locations[k,"a"]}页。',M,y,size=10.5)
                y-=15
            y=drawp(c,'本章考查方向',M,y,size=14,color=ACC)
            for r in TOP[ch]:
                if r['status']=='已考':y=drawp(c,'· '+r['title'],M,y,size=11)
            y-=15;y=drawp(c,'课件依据（简称与全名）',M,y,size=14,color=ACC)
            for a,f in FILES.items():
                if int(a[0])==ch:y=drawp(c,f'{a}  {f}',M,y,size=10,color=MUT)
        elif typ in ['source','note']:
            k=p['key'];q=Q[k];kind=p.get('kind','a');label='真题' if kind=='q' else '参考答案'
            banner(c,f'第{q["chapter"]}章 · {CH[q["chapter"]]}',f'{k}  {q["title"]}',n,'分章真题与答案')
            counterpart=locations[k,'a' if kind=='q' else 'q'];other='答案' if kind=='q' else '题目'
            y=drawp(c,f'{label}  |  {other}见本册第{counterpart}页'+(f'  |  校核说明第{note_pages[k]}页' if kind=='a' and k in note_pages else ''),M,PH-92,size=9,color=ACC)
            if typ=='source':
                nums='、'.join(str(s['page']) for s in p['clips']);y=drawp(c,f'原文件：806B历年真题.pdf 第{nums}页',M,y,size=8.5,color=MUT)
                y=PH-145
                for clip in p['clips']:
                    clip['dest']=[M,y-clip['height'],M+(clip['box'][2]-clip['box'][0])*clip['scale'],y]
                    y-=clip['height']+18
                if 'notes' in p:
                    y-=5;y=drawp(c,'校核与勘误（整理者补充）',M,y,size=12,color=ACC)
                    for s in p['notes']:y=drawp(c,s,M,y)
                    assert y>=46,(k,y)
            else:
                y=PH-135;y=drawp(c,'校核与勘误（整理者补充）',M,y,size=14,color=ACC)-6
                for s in p['notes']:y=drawp(c,s,M,y,size=11)-6
                y-=12
                for ref in topicrefs(k):y=drawp(c,'课件定位：'+reftext(ref),M,y,size=9,color=MUT)
                assert y>=48,(k,y)
        c.showPage()
    c.save();over=PdfReader(data);source=PdfReader(ROOT/'1/806B历年真题.pdf');writer=PdfWriter()
    for i,p in enumerate(pages):
        dest=over.pages[i]
        for s in p.get('clips',[]):
            src=copy.copy(source.pages[s['page']-1]);l,t,r,b=s['box'];sh=float(src.mediabox.height)
            src.cropbox=RectangleObject([l,sh-b,r,sh-t]);src.trimbox=src.cropbox
            x,y,_,_=s['dest'];scale=s['scale'];tr=Transformation().scale(scale).translate(x-l*scale,y-(sh-b)*scale)
            dest.merge_transformed_page(src,tr,over=True,expand=False)
        writer.add_page(dest)
    for ch,num in chapters.items():
        parent=writer.add_outline_item(f'第{ch}章 {CH[ch]}',num-1)
        for kind,label in [('q','真题'),('a','参考答案')]:
            if (ch,kind) not in sections:continue
            sub=writer.add_outline_item(label,sections[ch,kind]-1,parent=parent)
            for k,q in Q.items():
                if q['chapter']==ch:writer.add_outline_item(f'{k} {q["title"]}',locations[k,kind]-1,parent=sub)
    for i,p in enumerate(pages):
        if p['type'] in ['source','note']:
            k=p['key'];kind=p.get('kind','a');target=locations[k,'a' if kind=='q' else 'q']-1
            writer.add_annotation(i,Link(rect=(M,PH-111,PW-M,PH-87),target_page_index=target))
    # Clickable chapter directory rows.
    for j,(ch,num) in enumerate(chapters.items()):writer.add_annotation(1,Link(rect=(M,PH-170-j*73,PW-M,PH-112-j*73),target_page_index=num-1))
    writer.add_metadata({'/Title':'测控电路 2018—2023 分章真题与答案','/Author':'课程资料整理','/Subject':'48道原题；按章节重排；保留原参考答案并附勘误'})
    path=OUT/'测控电路_2018—2023分章真题与答案.pdf'
    with path.open('wb') as f:writer.write(f)
    meta={'pages':len(pages),'chapters':chapters,'locations':{k:{kind:locations[k,kind] for kind in ['q','a']} for k in Q},'notes':note_pages,'plan':pages}
    (W/'book_manifest.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf8')
    return meta

class GuideDoc(SimpleDocTemplate):
    def afterFlowable(self,f):
        if hasattr(f,'toclabel'):
            key='topic-'+hashlib.md5(f.toclabel.encode()).hexdigest();self.canv.bookmarkPage(key);self.canv.addOutlineEntry(f.toclabel,key,0,False);self.notify('TOCEntry',(0,f.toclabel,self.page,key))
def build_guide(meta):
    path=OUT/'测控电路_2018—2023分章考点与课件对照.pdf'
    doc=GuideDoc(str(path),pagesize=(PW,PH),leftMargin=M,rightMargin=M,topMargin=53,bottomMargin=53,title='测控电路 2018—2023 分章考点与课件对照',author='课程资料整理')
    story=[]
    def p(t,size=10.5,color=INK):story.append(para(t,size,color))
    def h(t):
        x=para(t,22);x.toclabel=t;story.append(x);story.append(Spacer(1,14))
    story.extend([Spacer(1,55),para('806B / 课程复习地图',14,ACC),Spacer(1,32),para('2018—2023\n分章考点与课件对照',30),Spacer(1,25)])
    p('已考内容 / 解题基础 / 六年未考内容',14,ACC)
    p('依据48道真题，逐章对应15份教学课件。以你指定的第二至第八章名称为准；部分课件封面旧章号不作为本册分类依据。',12)
    story.append(Spacer(1,20))
    for t in ['“已考”指六年原题中明确设问，含综合题的小问；“基础”指解题要用到、但未必单独设问的内容；“未考”只指本样本未见直接考查，不代表以后不考。','频次按不同年份计数，同一年多个题只计一个年份。跨章知识允许在各章对照，但全册唯一题目仍是48道，不把各知识点频次相加作为题数。','同一课件页可能同时出现已考与未考内容，分类对象是知识点。优先按已考题练方法，再补解题基础；未考内容仍应结合教学要求复习。','课件简称如3A在各章给出完整文件名。PDF页码为从1开始的文件页码；另列实际可见的幻灯片号辅助定位，缺少编号时以PDF页码为准。','配套《分章真题与答案》保留原题、原参考答案，并附具体勘误。本册题答页码指配套题册，不是本册页码。']:
        p(t,11);story.append(Spacer(1,7))
    story.append(PageBreak());h('目录与使用索引');toc=TableOfContents();toc.levelStyles=[style(11,leading=25)];story.append(toc)
    story.append(Spacer(1,30));p('资料范围',15,ACC);p('真题与答案：1/806B历年真题.pdf，题目第1～24页，参考答案第29～62页。课件使用工作目录现有版本；不采用其他年份题目或旧辅导讲义中的频次结论。')
    p('先按章节找知识点；再用年份-题号回到题册练习。对原答案有疑问时，优先查看对应“校核与勘误”。')
    for ch,name in CH.items():
        story.append(PageBreak());h(f'第{ch}章  {name}')
        keys=[k for k,q in Q.items() if q['chapter']==ch];related=sorted({k for r in TOP[ch] for k in r['qs']})
        p(f'主归类题数：{len(keys)}。本章关联考查年份：'+('、'.join(map(str,sorted({Q[k]['year'] for k in related}))) or '无')+'。',11,ACC)
        if ch==2:p('本章没有单独完整归类的大题，但2020-2第(3)问直接考查闭环带宽，不能据此判断运放基础“不考”。完整电桥题放在第三章。')
        for a,f in FILES.items():
            if int(a[0])==ch:p(f'{a}  {f}',9,MUT)
        story.append(Spacer(1,9))
        for status,label in [('已考','A  已考内容'),('基础','B  解题基础'),('未考','C  六年未考内容')]:
            section_head=[Spacer(1,8),para(label,15,ACC),para('未见直接考查不等于未来不考。' if status=='未考' else ('这些知识点是练题前应具备的工具。' if status=='基础' else '出现年份与题号均以原题实际设问为依据。'),9,MUT)]
            for r in TOP[ch]:
                if r['status']!=status:continue
                block=[para(r['title'],12),para('课件定位：'+reftext(r['refs']),9,MUT)]
                if r['qs']:
                    years=sorted({Q[k]['year'] for k in r['qs']});block.append(para(f'考查 {len(years)}/6 年：'+'；'.join(r['qs']),10,ACC))
                block.append(para(r['body']))
                if r['qs']:
                    pointers=[]
                    for k in r['qs']:
                        loc=meta['locations'][k];pointers.append(f'{k} 题{loc["q"]}/答{loc["a"]}')
                    block.append(para('题册页码：'+'；'.join(pointers),9,MUT))
                block.append(Spacer(1,8));story.append(KeepTogether(section_head+block));section_head=[]
    story.append(PageBreak());h('附录：复习与勘误索引')
    p('按章节使用两册',15,ACC)
    for ch in CH:
        count=sum(q['chapter']==ch for q in Q.values());p(f'第{ch}章 {CH[ch]}：主归类{count}题，题册章首页第{meta["chapters"][ch]}页。',11)
    story.append(Spacer(1,12));p('需要特别核对的原答案',15,ACC)
    important=['2018-4','2018-6','2020-2','2020-5','2021-7','2021-8','2022-7','2023-1','2023-4','2023-6','2023-7','2023-8']
    for k in important:p(f'{k} {Q[k]["title"]}：校核见题册第{meta["notes"][k]}页。',10.5)
    p('整理口径：只依据2018—2023真题出现情况，不作下一年命题概率预测；答案修正属于整理者校核，不冒充学校官方答案。',10,MUT)
    doc.multiBuild(story,onFirstPage=lambda c,d:footer(c,d.page,'分章考点与课件对照'),onLaterPages=lambda c,d:footer(c,d.page,'分章考点与课件对照'))
    return path
if __name__=='__main__':
    meta=build_exam();gp=build_guide(meta)
    print('EXAM',meta['pages'],'GUIDE',len(PdfReader(gp).pages),'QUESTIONS',len(Q),'COUNTS',dict(Counter(q['chapter'] for q in Q.values())))
