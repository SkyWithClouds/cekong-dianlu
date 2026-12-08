"""Machine acceptance. Fails with nonzero exit status on any required invariant."""
from model import *
from collections import Counter
from PIL import Image
from bs4 import BeautifulSoup
import sys
NAME='806B测控电路_2018-2026命题趋势与真题合集'
def main():
    qs=load('questions.json');audit=load('browser_audit.json');dest=load('pdf_destinations.json');doc=fitz.open(OUT/(NAME+'.pdf'))
    errors=[];report={}
    def check(name,ok,details):
        report[name]={'pass':bool(ok),'details':details}
        if not ok:errors.append(name)
    ids=[f'y{y}-q{n}' for y in range(2018,2027) for n in range(1,9)]
    mandatory={'id','year','qno','chapter','topic','is_new','is_design','has_errata','slide_ref','slide_support','related_ids','stem_md','images','trend_comment'}
    check('72题完整性',sorted(q['id'] for q in qs)==sorted(ids) and len(qs)==72 and sorted(audit['questions'])==sorted(ids),{'json_questions':len(qs),'html_questions':len(audit['questions']),'per_year':dict(Counter(q['year'] for q in qs))})
    badfields=[q['id'] for q in qs if not mandatory.issubset(q) or not q['stem_md'].strip() or not 3<=len(q['trend_comment'].splitlines())<=5]
    check('字段和题干',not badfields,{'invalid_records':badfields})
    check('2018基线',all(not q['is_new'] for q in qs if q['year']==2018),'2018 is_new全部为false')
    slidepages={(x['file'],x['page']) for x in load('slides_index.json')};badrefs=[q['id'] for q in qs for r in q['slide_ref'] for p in r['pages'] if (r['file'],p) not in slidepages]
    check('课件溯源页有效',not badrefs,{'invalid':badrefs,'indexed_pages':len(slidepages)})
    soup=BeautifulSoup((B/'rendered.html').read_text(encoding='utf-8'),'html.parser')
    htmlids=[x['id'] for x in soup.select('[id]')];dead=[x for x in audit['links'] if x['target'] not in htmlids]
    check('HTML内部锚点',not dead and len(htmlids)==len(set(htmlids)),{'internal_links':len(audit['links']),'dead':dead,'duplicate_ids':len(htmlids)-len(set(htmlids))})
    tables=soup.select('.landscape table');tabcheck=[]
    for tb in tables:
        tabcheck.append(Counter(a['href'][1:] for a in tb.select('a[href]')))
    check('双视图目录覆盖',len(tables)==2 and all(all(c[k]==1 for k in ids) for c in tabcheck),{'tables':len(tables),'question_links_each':[sum(c.values()) for c in tabcheck]})
    alltext='\n'.join(p.get_text() for p in doc)
    missingq=[qid for qid in ids if alltext.count(qid)!=1]
    check('PDF题目落点',not missingq,{'question_destinations':len(dest['questions']),'non_unique_ids':missingq})
    widepages=[p for p in doc if p.rect.width>p.rect.height]
    widetext='\n'.join(p.get_text() for p in widepages)
    headers=['第8章','命题标签','例题支撑度']
    check('横向目录末列可见',all(h in widetext for h in headers),{'landscape_pages':len(widepages),'required_headers':headers,'missing':[h for h in headers if h not in widetext]})
    norm=lambda s:re.sub(r'\s+','',s)
    lostcomments=[q['id'] for q in qs if any(norm(line) not in norm(doc[dest['questions'][q['id']]].get_text()) for line in q['trend_comment'].splitlines())]
    check('逐题点评未跨页或遗漏',not lostcomments,{'invalid':lostcomments})
    links=[];bad=[];byedge=Counter()
    qpages=set(dest['questions'].values())
    for i,p in enumerate(doc):
        for l in p.get_links():
            links.append((i,l))
            if l['kind']!=fitz.LINK_GOTO:
                bad.append({'source':i+1,'reason':'not internal goto','kind':l['kind']});continue
            target=l.get('page',-1);point=l.get('to')
            if not 0<=target<len(doc):bad.append({'source':i+1,'reason':'out of range','target':target});continue
            if point and not (doc[target].rect+(-2,-2,2,2)).contains(point):bad.append({'source':i+1,'reason':'destination coordinate outside page','target':target+1,'point':list(point)})
            byedge[(i,target)]+=1
    check('PDF内部链接有效性',not bad,{'link_annotation_total':len(links),'valid_internal_goto':sum(l['kind']==fitz.LINK_GOTO for _,l in links),'invalid':bad})
    missing_edges=[];expected=Counter()
    for l in audit['links']:
        target=dest['questions'].get(l['target'],dest['toc_page'] if l['target']=='toc' else None)
        if target is None:continue
        if l['source']:
            source=dest['questions'][l['source']];expected[(source,target)]+=1
    for edge,count in expected.items():
        if byedge[edge]<count:missing_edges.append({'source_page':edge[0]+1,'target_page':edge[1]+1,'expected':count,'actual':byedge[edge]})
    check('逐题返回与跨年互链',not missing_edges,{'expected_anchors':sum(expected.values()),'missing_edges':missing_edges,'backlinks_expected':72,'backlinks_actual':sum(byedge[p,dest['toc_page']] for p in qpages)})
    # Non-question sections must provide both directory entries for every question.
    incoming={qid:sum(n for (a,b),n in byedge.items() if b==p and a not in qpages) for qid,p in dest['questions'].items()}
    check('PDF目录到72题',all(n>=2 for n in incoming.values()),{'minimum_nonquestion_incoming':min(incoming.values()),'missing':[q for q,n in incoming.items() if n<2]})
    # Match uncompressed RGB pixel bytes, not only existence of image XObjects.
    pageimages={i:p.get_image_info(hashes=True) for i,p in enumerate(doc)}
    digests={x['digest'].hex() for a in pageimages.values() for x in a}
    image_records=[]
    for im in audit['images']:
        path=OUT/im['source'];pix=Image.open(path).convert('RGB');digest=hashlib.md5(pix.tobytes()).hexdigest()
        image_records.append({'source':im['source'],'browser_loaded':im['ok'],'pdf_pixels_match':digest in digests,'pixel_md5':digest})
    check('图片零裂图与PDF嵌入',all(x['browser_loaded'] and x['pdf_pixels_match'] for x in image_records),{'references':len(image_records),'browser_loaded':sum(x['browser_loaded'] for x in image_records),'pdf_pixel_matches':sum(x['pdf_pixels_match'] for x in image_records),'missing':[x for x in image_records if not x['pdf_pixels_match']]})
    misplaced=[]
    for q in qs:
        pp=dest['questions'][q['id']];pd={i['digest'].hex() for i in pageimages[pp]}
        for im in q['images']:
            digest=hashlib.md5(Image.open(OUT/im['path']).convert('RGB').tobytes()).hexdigest()
            if digest not in pd:misplaced.append({'id':q['id'],'path':im['path']})
    check('题干电路图同页',not misplaced,{'question_image_references':sum(len(q['images']) for q in qs),'wrong_page':misplaced})
    leaks=re.findall(r'\\(?:d?frac|sqrt|begin|end|mathrm|mathit|text|left|right|varphi|varepsilon|delta|omega|times|log|sin|cos)\b|MATHPLACEHOLDER\d+END|\$\$',alltext)
    check('LaTeX源码泄漏',not leaks and not audit['mathErrors'],{'rendered_math_expressions':audit['mathCount'],'katex_errors':audit['mathErrors'],'pdf_source_leaks':leaks})
    toc=doc.get_toc();check('PDF Outline书签',len(toc)>=90 and all(1<=x[2]<=len(doc) for x in toc),{'bookmark_count':len(toc),'invalid_pages':[x for x in toc if not 1<=x[2]<=len(doc)]})
    changed=[x['path'] for x in load('source_manifest.json') if hashlib.sha256(Path(x['path']).read_bytes()).hexdigest()!=x['sha256']]
    check('源文件只读哈希',not changed,{'files_checked':len(load('source_manifest.json')),'changed':changed})
    untapped=load('untapped_topics.json')['topics'];tested={k for q in qs for k in q['topic_keys']}
    check('盲区语义差集',all(t['key'] not in tested and t['count']==0 for t in untapped),{'untapped_count':len(untapped),'P1_count':sum(t['priority']=='P1' for t in untapped)})
    check('2026-3反证裁决',next(q for q in qs if q['id']=='y2026-q3')['slide_support']=='standard_derivation','PDF p15包含思考题及标准推导，未误标无推导')
    summary={'passed':not errors,'pdf_pages':len(doc),'pdf_size_bytes':(OUT/(NAME+'.pdf')).stat().st_size,'checks':report,'failures':errors}
    dump('validation_report.json',summary);dump('image_embedding_audit.json',image_records)
    lines=[f'806B自动验收：{"PASS" if not errors else "FAIL"}','PDF页数：'+str(len(doc))]
    for name,result in report.items():lines+=['\n## '+name,('PASS' if result['pass'] else 'FAIL')+' '+json.dumps(result['details'],ensure_ascii=False)]
    (B/'validation_report.txt').write_text('\n'.join(lines),encoding='utf-8');print('\n'.join(lines))
    return 0 if not errors else 1
if __name__=='__main__':sys.exit(main())
