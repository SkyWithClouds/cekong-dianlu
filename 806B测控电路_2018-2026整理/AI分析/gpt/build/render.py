"""Phase 3a: offline KaTeX, Chromium PDF, explicit Outline and destination audit."""
from model import *
import sys,asyncio
sys.path.insert(0,str(B/'vendor'))
from playwright.async_api import async_playwright
NAME='806B测控电路_2018-2026命题趋势与真题合集'
async def main():
    async with async_playwright() as p:
        browser=await p.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True,args=['--allow-file-access-from-files'])
        page=await browser.new_page(viewport={'width':1100,'height':1200},device_scale_factor=1)
        await page.goto((B/'document.html').as_uri(),wait_until='load');await page.emulate_media(media='print')
        await page.evaluate('document.fonts.ready');await page.wait_for_function('Array.from(document.images).every(i=>i.complete)')
        errors=await page.evaluate('window.mathErrors');assert not errors,errors
        # Fit long display formulae to their text column, without clipping.
        await page.evaluate('''() => document.querySelectorAll('.katex-display').forEach(el=>{let inner=el.querySelector('.katex-html');let width=inner.getBoundingClientRect().width;let available=el.parentElement.getBoundingClientRect().width;if(width>available){el.style.fontSize=(available/width*.98)+'em';}})''')
        # Fit each entire question to one A4 page. Keep text readable; scale only its figure block.
        fits=await page.evaluate('''() => {let r=[];document.querySelectorAll('.question').forEach(q=>{let before=q.getBoundingClientRect().height;let imgs=[...q.querySelectorAll('.question-images img')];let attempts=0;while(q.getBoundingClientRect().height>984 && imgs.length && attempts<30){imgs.forEach(im=>{let b=im.getBoundingClientRect();im.style.width=(b.width*.965)+'px';im.style.height=(b.height*.965)+'px';});attempts++;}r.push({id:q.dataset.qid,before,after:q.getBoundingClientRect().height,attempts});});return r;}''')
        dump('layout_fit.json',fits)
        assert all(x['after']<1000 for x in fits),[x for x in fits if x['after']>=1000]
        audit=await page.evaluate('''() => ({images:[...document.images].map(i=>({source:i.dataset.source,ok:i.complete&&i.naturalWidth>0,width:i.naturalWidth,height:i.naturalHeight,renderWidth:i.getBoundingClientRect().width,renderHeight:i.getBoundingClientRect().height})),mathErrors:window.mathErrors,mathCount:document.querySelectorAll('.math').length,questions:[...document.querySelectorAll('.question')].map(q=>q.dataset.qid),anchors:[...document.querySelectorAll('[id]')].map(a=>a.id),links:[...document.querySelectorAll('a[href^="#"]')].map(a=>({target:a.getAttribute('href').slice(1),label:a.textContent,source:a.closest('.question')?.dataset.qid||null})),headings:[...document.querySelectorAll('h2,h3,h4')].map(h=>({tag:h.tagName,text:h.textContent}))})''')
        dump('browser_audit.json',audit)
        assert all(i['ok'] for i in audit['images'])
        await page.pdf(path=str(B/'browser.pdf'),print_background=True,prefer_css_page_size=True,display_header_footer=True,header_template='<span></span>',footer_template='<div style="font:8px Microsoft YaHei;width:100%;text-align:center;color:#657880">806B 测控电路 · 2018–2026　|　<span class="pageNumber"></span> / <span class="totalPages"></span></div>',outline=True,tagged=True)
        # Save actual fitted document for reproducibility / review.
        (B/'rendered.html').write_text(await page.content(),encoding='utf-8')
        await browser.close()
    doc=fitz.open(B/'browser.pdf');qs=load('questions.json');qidpages={}
    for q in qs:
        hits=[]
        for i,pg in enumerate(doc):
            if pg.search_for(q['id']):hits.append(i)
        assert len(hits)==1,(q['id'],hits);qidpages[q['id']]=hits[0]
    def locate(s,start=0):
        for i in range(start,len(doc)):
            if s in doc[i].get_text():return i+1
        raise AssertionError('Missing heading '+s)
    toc=[]
    for section,phrase in [('一、宏观趋势定量报告与 2027 预测','一、宏观趋势'),('二、交互式双视图目录','二、交互式'),('三、2018—2026 真题主体汇编','真题主体汇编')]:
        toc.append([1,section,locate(phrase)])
        if section.startswith('一'):
            for s in ['1. 数据口径','2. 章节考频','3. 设计题占比','4. 重复题','5. 典型新题','6. 连空至少']:
                toc.append([2,s,locate(s)])
        if section.startswith('二'):
            for s in ['表 A：','表 B：']:toc.append([2,s+'目录',locate(s)])
        if section.startswith('三'):
            for y in range(2018,2027):
                toc.append([2,f'{y} 年真题',qidpages[f'y{y}-q1']+1])
                for q in qs:
                    if q['year']==y:toc.append([3,f"第{q['qno']}题 {q['topic']}",qidpages[q['id']]+1])
    for section,phrase in [('四、附录 A：母题—变式聚簇','四、附录 A'),('五、附录 B：全套课件盲区扫描','五、附录 B')]:
        pg=locate(phrase);toc.append([1,section,pg])
        if section.startswith('四'):
            for j,fam in enumerate(dict.fromkeys(q['cluster'] for q in qs),1):toc.append([2,f'A{j}. {fam}',locate(f'A{j}.',pg-1)])
        else:
            for s in ['B1. 全套','B2. 按章','B3. 必须','B4. 构建']:toc.append([2,s,locate(s,pg-1)])
    # Resolve every browser named destination to an explicit, portable GoTo.
    targetmap={qid:(pg,max(35,doc[pg].search_for(qid)[0].y0-36)) for qid,pg in qidpages.items()}
    targetmap['toc']=(locate('二、交互式')-1,40)
    targetmap['overview']=(locate('一、宏观趋势')-1,40)
    converted=0
    for pg in doc:
        for l in pg.get_links():
            if l['kind']==fitz.LINK_NAMED:
                name=l.get('nameddest');assert name in targetmap,(name,l)
                number,y=targetmap[name]
                pg.update_link({'kind':fitz.LINK_GOTO,'xref':l['xref'],'from':l['from'],'page':number,'to':fitz.Point(40,y),'zoom':0})
                converted+=1
    dump('link_conversion.json',{'resolved_links':converted,'targets':targetmap})
    doc.set_toc(toc);doc.set_metadata({'title':NAME,'author':'806B课程资料研究整理','subject':'72道真题、2026课件溯源、双向目录与2027复习排序','keywords':'806B,测控电路,2018-2026,命题趋势'})
    final=OUT/(NAME+'.pdf');doc.save(final,garbage=4,deflate=True);doc.close()
    dump('pdf_destinations.json',dict(questions=qidpages,toc_page=locate_from_file(final,'二、交互式')-1,outline_count=len(toc)))
    print('PDF written:',final,'pages:',len(fitz.open(final)),'bookmarks:',len(toc))
def locate_from_file(p,s):
    d=fitz.open(p)
    return next(i+1 for i,x in enumerate(d) if s in x.get_text())
if __name__=='__main__':asyncio.run(main())
