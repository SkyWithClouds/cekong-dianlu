"""Phase 2: questions/slide catalog -> quantitative report -> Markdown -> HTML."""
from model import *
import sys,html,base64,statistics,collections
sys.path.insert(0,str(B/'vendor'))
import markdown
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
NAME='806B测控电路_2018-2026命题趋势与真题合集'
SUP={'example_or_hw':'例题/作业','standard_derivation':'标准推导','no_example_question_only':'仅思考题，无配套推导'}
def link(q,label=None):
    if isinstance(q,str):return f'<a href="#{q}">{label or q[1:].replace("-q","-")}</a>'
    return link(q['id'],label or f"{q['year']}-{q['qno']}")
def badges(q):
    tags=[]
    if q['is_new']:tags.append('★新')
    if any(int(i[1:5])<q['year'] for i in q['related_ids']):tags.append('↻复')
    if q['is_design']:tags.append('🛠设')
    if q['has_errata']:tags.append('⚠勘')
    return ' '.join(tags) or '基线'
def refs(q,short=False):
    def fmt(r):
        fn=r['file'].replace('.pdf','') if short else r['file']
        return fn+' PDF p'+','.join(map(str,r['pages']))
    return '；'.join(fmt(r) for r in q['slide_ref'])
def table(headers,rows):return '\n|'+'|'.join(headers)+'|\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('|'+'|'.join(str(x).replace('\n','<br>') for x in r)+'|' for r in rows)+'\n'
def stats(qs):
    years=[]
    for y in range(2018,2027):
        a=[q for q in qs if q['year']==y]
        years.append(dict(year=y,n=len(a),design=sum(q['is_design'] for q in a),strict=sum(q['is_design_strict'] for q in a),new=sum(q['is_new'] for q in a),errata=sum(q['has_errata'] for q in a),chapters={c:sum(q['chapter_no']==c for q in a) for c in range(1,9)}))
    cycles=[]
    for typ in dict.fromkeys(q['topology'] for q in qs):
        a=[q for q in qs if q['topology']==typ]; yy=sorted(set(q['year'] for q in a)); gaps=[b-a for a,b in zip(yy,yy[1:])]
        cycles.append(dict(key=typ,topic=T[typ][5],ids=[q['id'] for q in a],years=yy,gaps=gaps,median=statistics.median(gaps) if gaps else None,absence=2026-max(yy)))
    gapall=[g for x in cycles for g in x['gaps']]
    return dict(years=years,cycles=cycles,gap_hist=dict(sorted(collections.Counter(gapall).items())),gap_n=len(gapall),gap_median=statistics.median(gapall),support=dict(collections.Counter(q['slide_support'] for q in qs)),chapter_totals={c:sum(q['chapter_no']==c for q in qs) for c in range(1,9)})
def plot(st):
    plt.rcParams['font.family']='Microsoft YaHei';plt.rcParams['axes.unicode_minus']=False
    fig,ax=plt.subplots(figsize=(9,3.3),dpi=180)
    ys=[x['year'] for x in st['years']]
    for key,label,color in [('design','含反求参数 / 指标公差','#006d77'),('strict','严格结构综合口径','#b55c29')]:
        vals=[x[key]/8*100 for x in st['years']];ax.plot(ys,vals,'o-',label=label,color=color,lw=2)
        for x,v in zip(ys,vals):ax.annotate(f'{v:g}%',(x,v),textcoords='offset points',xytext=(0,7 if key=='design' else -15),ha='center',fontsize=8,color=color)
    ax.set_xticks(ys);ax.set_ylim(-7,78);ax.set_ylabel('占当年8道大题比例');ax.grid(axis='y',alpha=.2);ax.legend(loc='upper left',frameon=False);ax.spines[['top','right']].set_visible(False);fig.tight_layout();fig.savefig(B/'images/design_trend.png');plt.close(fig)
def main():
    qs=load('questions.json');ut=load('untapped_topics.json');catalog=load('topic_catalog.json');ledger=load('scan_ledger.json');st=stats(qs);dump('statistics.json',st);plot(st)
    byid={q['id']:q for q in qs};parts=[]
    def add(s):parts.append(s)
    add(r'''<div class="cover">

# 806B 测控电路

## 2018—2026 命题趋势分析<br>与交互式真题合集

<p class="cover-kicker">9 年 · 72 题 · 2026 课程课件逐页溯源</p>

结构化研究版｜2027 备考导航

<p class="cover-note">从高频母题到拓扑迁移，从计算结果到设计约束。<br>按年份检索，按章节回看，按母题跨年对照。</p>

数据截止：2026 年真题；课件基准：工作区所给 2026 版课程文件。<br>编制日期：2026-12-07。预测是样本内复习排序，不是命题概率或官方承诺。

</div>

<a id="overview"></a>
## 一、宏观趋势定量报告与 2027 预测

### 1. 数据口径与版本裁决

本报告从九份年度真题、逐题检索稿、原图及 2025—2026 独立修正版重新建模，未复用旧 2018—2023 报告的结论。共72道大题，每年8题。课件扫描覆盖根目录17份PDF（含第二章补充作业），共354个PDF物理页。**所有课件页码均为从1开始的PDF页码**，不是每页两张幻灯片的页内序号。

2018—2024以整理卷为题面依据；2025—2026以修正版校正题干条件、概念和勘误，原扫描电路图仍保留。修正版属于编辑参考材料，不冒称学校官方答案。原图中旧题条件、错标和手写字不被自动抹除；遇到冲突，优先看本题的“版本与勘误”。本合集不是72题完整解答册，公式保留题干所给内容，分析部分只展开代表性推导。

**章节归属**按题目的主要考核目标单选，用于计数总和=72；跨章知识另保存在topic_keys及课件引用中。信号转换归第7章：虽《信号转换I》封面写“第六章”，本报告遵从绪论课程目录和“第六章信号运算”的组织，避免把转换与运算混在一起。第1、2章无独立主章大题不等于知识未考：如2020-2明确考带宽，2026-2涉及偏置补偿。

**新题**：2018为基线；2019以后样本内首次出现的具体拓扑、专项任务或实质问法标★。仅更换数值不判新。同一母题出现新问法时，★新与↻复可并存。**设计题**：含画图综合、由功能/指标反求元件关系或公差即计入；给定电路求增益、频率、波形不计入。另列严格结构综合口径以展示边界敏感性。题数占比不等于分值占比，资料未提供可统一核验的72题分值，故不推算分值权重。

### 2. 章节考频矩阵
''')
    add(table(['年份']+[f'第{c}章' for c in range(1,9)]+['合计'],[[x['year']]+[x['chapters'][c] for c in range(1,9)]+[8] for x in st['years']]+[['合计']+[st['chapter_totals'][c] for c in range(1,9)]+[72]]))
    chapter_names='；'.join(f"第{c}章 {st['chapter_totals'][c]}题（{st['chapter_totals'][c]/72:.1%}）" for c in range(3,9))
    add(f'''{chapter_names}。频率是本样本描述，不直接外推为2027概率。主骨架集中于放大、调制解调、滤波、运算、转换和细分。滤波每年均有一题；单一核心拓扑更可能通过反求参数、错误条件辨析、拓扑变化延续，而不是只照抄上年参数。

### 3. 设计题占比：长期抬升，并非单调

![2018至2026两种设计题口径曲线](build/images/design_trend.png)
''')
    add(table(['年份','宽口径设计题','占比','严格结构综合','新题/新问法','有勘误或版本疑点'],[[x['year'],f"{x['design']}/8",f"{x['design']/8:.1%}",f"{x['strict']}/8",x['new'],x['errata']] for x in st['years']]))
    add(r'''2018→2026由12.5%上升至62.5%，但2020已有37.5%，2021—2023回落到12.5%；不能画成持续加速。严格结构综合口径2025与2026均为3/8，最新一年增加主要来自CMRR公差反求和自举补偿电阻。宽口径2026五题为第1、2、5、7、8题，严格口径为第5、7、8题。比“设计题增加”更可靠的结论是：**要能把工作条件、性能指标与元件约束互相转换**。

### 4. 重复题与复现间隔

下面按审定的具体拓扑/专项任务计算相邻出现年份之差；“间隔3年”指2021→2024，中间实际空2年。它是复现间隔，不是严格周期。某些母题仅复现一次，不能据此推导固定节律。广义母题互链范围比本表宽，见附录A。
''')
    add(table(['具体拓扑/任务','出现年份','相邻间隔/年','中位间隔'],[[x['topic'],'、'.join(map(str,x['years'])),'、'.join(map(str,x['gaps'])),x['median']] for x in st['cycles'] if x['gaps']]))
    add(f"相邻复现事件合计 **{st['gap_n']}** 次，中位间隔 **{st['gap_median']:g}年**；间隔分布为 "+'、'.join(f'{k}年:{v}次' for k,v in st['gap_hist'].items())+'。这一分布来自小样本且包含题型编码判断，不可当成独立同分布试验。\n')
    add(r'''可核验的近重复包括2018-1↔2021-1（相同基本差动电路及三项增益任务）、2022-7↔2024-1（反相串联及相同失配参数）、2019-8↔2024-8（电阻链二倍频与四细分级联）。2018-8↔2022-2则改变了方波周期和电阻。2019-4↔2024-5沿用高输入阻抗整流拓扑，却新增二极管反向问法。**同拓扑复现、同参数近重复、任务升级**必须分开理解。

### 5. 典型新题深度解剖

#### 5.1 2026-3：思考题转为综合题，但不能误称“课件没有推导”

对应 [2026年第3题](#y2026-q3)。关键证据为《第四章2 信号调制解调电路》PDF p15（页内幻灯片29、30）：上半页红字问“为什么常取参考信号的幅值等于调相信号的幅值？”，下半页已经列出相量合成幅值、等幅条件及输出式。PDF p19又比较鉴相范围与误差。**因此标记standard_derivation，而非no_example_question_only。**“不在常规编号例题里”不等于“没有答案/推导”。原始文本提取对公式字形有丢失，逐页图像核查才发现这一点。

<figure class="evidence"><img src="build/images/phase-evidence.png" alt="第四章2 PDF第15页完整证据"><figcaption>课件原页证据：上半思考题，下半标准推导。此页含必要的反证，随独立PDF一并嵌入。</figcaption></figure>

由变压器极性取 $u_{ad}=u'_c+u_s$、$u_{bd}=u'_c-u_s$，同频相位差为 $\varphi$，则

$$U_{ad,m}=\sqrt{(U'_{cm})^2+U_{sm}^2+2U'_{cm}U_{sm}\cos\varphi},\quad U_{bd,m}=\sqrt{(U'_{cm})^2+U_{sm}^2-2U'_{cm}U_{sm}\cos\varphi}.$$

按课件的等幅工作方式，令 $U'_{cm}=U_{sm}=U$，两整流系数相同且滤波充分时，

$$u_o=2kU\left(\left|\cos\frac{\varphi}{2}\right|-\left|\sin\frac{\varphi}{2}\right|\right).$$

在 $0\leq\varphi\leq\pi$ 内，输出从 $2kU$ 单调降到 $-2kU$，在 $\pi/2$ 过零；因函数偶对称，单路不能区分正负相移。**等幅是课件选用的简化工作条件，不是任意鉴相灵敏度存在的必要条件**：非等幅时，上述根式差仍可随相位变化，只是标度与特性改变。修正版所说“须等幅”应在这个工作方式下理解。

本题的迁移点有四个：识别T2初/次级参考量；由瞬时相加转为相量幅值；从调幅解调的“大参考”假设切换到等幅鉴相；用单调性而非波形外观回答鉴相范围。原回忆答案误抄调幅解调，故只背旧答案会漏掉整道题的核心要求。2027的启示是把课件思考题、图下注问句和比较页都变成可独立推导的题目，不是据此认定所有新题都没有课件支撑。

#### 5.2 2026-1：从CMRR计算到电阻公差

沿 [2020-1](#y2020-q1) → [2025-1](#y2025-q1) → [2026-1](#y2026-q1)，拓扑稳定而约束逐渐工程化。按修正版的 $u_{id}=u_{i2}-u_{i1}$ 定义，有 $K_c=-\delta$、$K_d=(4+3\delta)/2$，电阻为正要求 $\delta>-1$。

$$20\log_{10}\left|\frac{K_d}{K_c}\right|\geq100\ \Longleftrightarrow\ \left|\frac{4+3\delta}{2\delta}\right|\geq10^5.$$

由正、负失配分支得 $-4/200003\leq\delta\leq4/199997$；$\delta=0$ 按理想无穷CMRR处理。近似 $|\delta|\leq2\times10^{-5}$。易错点不是KCL，而是1/2系数、20lg换算、绝对值和双侧公差。复习应练习“给元件算指标”和“给指标反求元件”两个方向。

#### 5.3 2026-7与2025-8：器件数量、输出状态与边界约束

[2026-7](#y2026-q7)继承[2023-8](#y2023-q8)和比较器课件p17的JFET变增益母题，但本年要求单741实现 $+2u_i/-u_i$，不能套用两级运放或对称增益答案。修正版的结构可由反相端KCL得到 $u_o=3v_+-u_i$；切换 $v_+=u_i$ 与 $v_+\approx0$ 即得到两态。还需校核LM339开集电极、JFET栅压/输入幅度以及运放输出摆幅。

[2025-8](#y2025-q8)把课件p16的单灯窗口作业升级为窗口内绿、窗外红；阈值为14.25V与15.75V。设计必须同时覆盖基准供电、分压、输出吸电流、LED限流及共模范围。题目说明书中的器件数量和性能边界属于条件，而非画出功能框图后可忽略的细节。

### 6. 连空至少3年的回补候选与2027优先级

“连空3年”统一定义为2024、2025、2026均未出现该具体任务，即最后出现年份≤2023。下表由题库自动筛选；与整个母题是否近期考过另行判断，避免把“某一拓扑空窗”说成整章空窗。
''')
    add(table(['回补候选','最近出现','连续空窗/年','历史出现次数','回看'],[[x['topic'],x['years'][-1],x['absence'],len(x['ids']),'、'.join(link(i) for i in x['ids'])] for x in st['cycles'] if x['absence']>=3]))
    add(r'''**P0 稳定主干**：差动/CMRR（含容差）、二阶滤波（两类拓扑、低通/高通、反求元件）、比较器综合、V/f与f/V、细分辨向。先保证电路状态、传函和波形能闭卷重建，再练条件变化。

**P1 回补与邻域迁移**：ADC/DAC（SAR上次2023，DAC上次2022）、电桥（上次2023）、微机细分（上次2023）。这些不是“空了就必考”，而是有稳定课程证据且复习收益高。更细的回补候选如电荷平衡V/f、积分复原V/f，须与近年的集成V/f、f/V一起复习，不重复计算整个频压主题的空窗。

**P1 防雷拓扑**：CAZ、压电电荷放大、跨阻、反馈线性电桥、S/H、完整PID、峰值保持、调相电桥、微分/斜率鉴频、XOR/RS鉴相、ROM及平衡补偿细分。优先完成能从现有母题迁移出KCL、两态等效电路或误差条件的题。未考比较器作业只指阈值作业1、门限反求作业3，不能把已经考过的窗口与JFET任务重新包装为盲区。

**可执行训练**：每个主干题族完成一题原题、一题反求、一题错条件修复；随后逐页扫附录B的P1项，写出状态表、关键方程和适用范围。有限时间先完成P0，再做P1，P2按薄弱处补，P3概念快速过。这里的P1/P2是复习优先级，未建立概率模型；9年样本不足以支持精确押题概率。

<a id="toc"></a>
## 二、交互式双视图目录

徽章：★新＝样本内新拓扑/实质新问法；↻复＝此前有同母题；🛠设＝含设计/反求/公差；⚠勘＝有已记录的勘误或版本疑点。★与↻可以并存，2018一律作为基线。点击题号进入题目，题头右侧返回本目录；PDF书签提供五部分、年份、72题及附录细项。

<div class="landscape">

### 表 A：年份 × 章节分布矩阵
''')
    add(table(['年份']+[f'第{c}章' for c in range(1,9)],[[y]+['<br>'.join(link(q,f"Q{q['qno']} {badges(q)}") for q in qs if q['year']==y and q['chapter_no']==c) or '—' for c in range(1,9)] for y in range(2018,2027)]))
    add(r'''
### 表 B：72题明细索引表
''')
    add(table(['年份','题号','章节与考点','课件溯源（PDF页）','例题支撑度','命题标签'],[[q['year'],link(q,f"第{q['qno']}题"),f"{q['chapter']}<br>{q['topic']}",refs(q),SUP[q['slide_support']],badges(q)] for q in qs]))
    add(r'''
</div>

<a id="questions"></a>
## 三、2018—2026 真题主体汇编

下列题干为可检索校订稿；原图直接来自本地真题图像，裁切只去除周围题文/留白，不重画电路。原图的错字、旧题标号和勘误不自动消失，按每题版本栏理解。原件中无图的设计题不补造题图。图像质量受原扫描清晰度限制。
''')
    for q in qs:
        add(f'\n<div class="question" data-qid="{q["id"]}">\n')
        if q['qno']==1:add(f'\n<a id="year-{q["year"]}"></a>\n### {q["year"]} 年真题\n')
        add(f'\n<a id="{q["id"]}"></a>\n<a class="back" href="#toc">↑ 返回总目录</a>\n#### {q["year"]} 年第 {q["qno"]} 题 · {q["topic"]}\n')
        add(f'\n<div class="meta">{q["id"]} ｜ {q["chapter"]} ｜ {badges(q)}<br>支撑：{SUP[q["slide_support"]]} ｜ {refs(q)}<br>题面来源：{q["year"]}年度整理真题 PDF p'+','.join(map(str,q['source']['question_pdf_pages']))+'</div>\n')
        add('\n'+q['stem_md']+'\n')
        if q['images']:
            add('\n<div class="question-images">\n')
            for im in q['images']:
                from PIL import Image
                size=Image.open(OUT/im['path']).size
                width=min(158,max(22,size[0]/300*25.4*1.2))
                if len(q['images'])>=2:width=min(82,width)
                add(f'<figure><img src="{im["path"]}" style="width:{width:.1f}mm" alt="{q["id"]}原图"><figcaption>{im["caption"]}</figcaption></figure>')
            add('\n</div>\n')
        add('\n**版本与勘误**　'+q['errata_note']+'\n')
        add('\n**跨年母题互链**　'+(' · '.join(link(x) for x in q['related_ids']) or '样本内无跨年同母题。')+'\n')
        add('\n<div class="comment">\n\n**命题点评**\n\n'+'\n\n'.join(f'{i+1}. {line}' for i,line in enumerate(q['trend_comment'].splitlines()))+'\n\n</div>\n</div>\n')
    add(r'''
<a id="clusters"></a>
## 四、附录 A：跨年“母题—变式”聚簇跳转表

聚簇按共同分析方法组织，不宣称每一题电路完全相同。箭头表示按年份阅读顺序；各题保留独立拓扑键供复现间隔统计。完整互链为双向图，任何一题都可跳到同簇的其他年份，再返回总目录。
''')
    explanations={
'差动放大与CMRR':'单运放→双运放/三运放；理想增益→电阻失配→运放非理想→指标反求。',
'高输入阻抗与自举':'自举组合、差模/共模输入阻抗和交流自举是不同结构，统一练测试源法与加载误差。',
'稳零放大':'ICL7650与四运放自动调零分列，勿与CAZ混同。',
'电桥放大':'反相电桥与同相电桥：浮置电源、桥臂非线性；反馈型线性电桥仍属盲区。',
'相敏检波':'开关状态→两态传输→参考相位→滤波均值；比较反馈环内外误差。',
'包络与精密整流':'包络RC范围、精密整流与桥式/高阻结构分列；二极管换向会改变输出极性。',
'相加式鉴相':'2026首次直接成为专项；相量合成、等幅简化与单调范围。',
'二阶有源滤波':'VCVS低通高频复现；MFB低通、单位增益高通及参数设计是实质变式。',
'积分微分与PI':'斜率、比例跳变与电容初值；微分积分级联不是压电电荷放大。',
'加减混合运算设计':'叠加系数→可实现拓扑→电阻比；同相通路的噪声增益不能漏掉其他反相输入。',
'D/A转换':'R-2R与加权电阻分列；注意位序、参考极性和反馈电阻。',
'A/D转换':'双积分的时间/电荷平衡与SAR的逐位试探是两类机制。',
'V/f与f/V':'积分复原、电荷平衡、集成结构、通用单稳四子类，不能混淆频率与电压谁是输入。',
'比较器应用设计':'窗口与切换增益两分支；输出上拉、驱动电流、基准和共模范围均属于约束。',
'直传细分辨向':'微机查表、单稳四细分、电阻链倍频三分支；倍频数×边沿细分数得到总计数倍率。'}
    for j,fam in enumerate(dict.fromkeys(q['cluster'] for q in qs),1):
        add(f'\n<a id="cluster-{j}"></a>\n### A{j}. {fam}\n\n'+explanations[fam]+'\n')
        add(table(['题目链','拓扑/专项任务','本题变化'],[[link(q),q['topic'],q['new_reason']] for q in qs if q['cluster']==fam]))
        add('\n[↑ 返回总目录](#toc)\n')
    add(r'''
<a id="blind"></a>
## 五、附录 B：全套课件盲区扫描表（2027高危防雷清单）

### B1. 全套扫描覆盖与证据规则

自动逐页提取标题/正文及“掌握、思考、作业、例、设计”标记，保存slides_index.json与scan_ledger.json；再将人工审核的具体拓扑和任务词表与questions.json的topic_keys做差集。**零考=72题中未见该细项直接成为解题任务**，不等于其基础原理未被使用。缺乏结构化文字的图内信息需结合原页；2026-3就是不能只依赖文本层的实例。

优先级判据：P1＝可迁移到现有高频母题，且课件有专门电路/推导/作业；P2＝有具体课程依据、与主干邻近；P3＝概念或较窄芯片细节。排序不是统计风险概率。已考条目仍保存在完整topic_catalog.json中；零考文件只保存差集及误判排除记录。
''')
    add(table(['课件文件','PDF页数','提取到标记的页数','已映射语义条目数'],[[x['file'],x['pages'],len(x['marked_pages']),len(x['topic_keys'])] for x in ledger]))
    add(f'\n审定词表共{len(catalog)}项，程序差集得到{len(ut["topics"])}项九年未见直接考查的细项，其中P1为{sum(t["priority"]=="P1" for t in ut["topics"])}项。条目粒度影响数量，不能把这当成课件知识覆盖率。第二章补充作业作为CMRR先修证据扫描，未硬拆成新的零考条目。\n')
    add('\n### B2. 按章逐项防雷清单\n')
    for ch in range(1,9):
        topics=[t for t in ut['topics'] if t['chapter']==CH[ch]]
        add(f'\n<a id="blind-ch{ch}"></a>\n#### {CH[ch]}\n')
        add(table(['优先级','未直接考查的具体任务','课件定位','边界与练习要求'],[[t['priority'],t['topic'],refs(t),t['boundary']] for t in topics]))
    add('\n### B3. 必须排除的伪盲区\n')
    add(table(['易误判的主题','直接覆盖题目','裁决依据'],[[x['topic'],' · '.join(link(i) for i in x['ids']),x['reason']] for x in ut['excluded_false_positives']]))
    add(r'''
特别核查：2023-2所附图为单端同相电桥，课件p11明确指出它对桥臂相对变化存在非线性；不能因题干“是否线性”的问句就归入p13的反馈型线性电桥。2019-6的原图是微分器后接积分器，也不能因检索题名出现“电荷”就把压电电荷放大从盲区删除。

### B4. 构建与复核入口

本目录的build中包含extract.py、model.py、prepare_images.py、scan_topics.py、assemble.py、render.py和validate.py，以及questions.json、slides_index.json、topic_catalog.json、untapped_topics.json、statistics.json、source_manifest.json。运行run_pipeline.py可按顺序重建，依赖位于build/vendor，KaTeX位于build/node_modules/katex。最终PDF内已嵌入所有图像与字体，离开build目录仍可阅读和内部跳转；Markdown的相对图片引用需保留build/images。

自动验收报告另存build/validation_report.json与validation_report.txt。验收覆盖题号与字段、图像加载及PDF嵌入、HTML锚点、PDF链接实际目的页、返回与互链、书签、公式源代码泄漏、源文件哈希。自动校验只能证明这些约束，不能证明每个原回忆版条件和参考答案都无争议；逐题来源和勘误已经保留，以便人工追溯。

[↑ 返回总目录](#toc) · [回到宏观报告](#overview)
''')
    parts=[re.sub(r'<div class="(cover|question|comment|landscape)"',r'<div markdown="1" class="\1"',s) for s in parts]
    # Raw prose math must retain literal backslashes (avoid Python's \f/\v escapes).
    text='\n'.join(parts)
    text=text.replace('\x0crac',r'\frac').replace('\x0barphi',r'\varphi').replace('\x07pprox',r'\approx')
    (OUT/(NAME+'.md')).write_text(text,encoding='utf-8')
    # Protect math before Markdown consumes backslashes and underscores.
    math_tokens=[]
    def stash(m):
        src=m.group(); display=src.startswith('$$');formula=src[2:-2] if display else src[1:-1]
        token=f'MATHPLACEHOLDER{len(math_tokens):05d}END';math_tokens.append((token,formula,display));return token
    clean=re.sub(r'\$\$[\s\S]*?\$\$|\$[^\n$]+?\$',stash,text)
    body=markdown.markdown(clean,extensions=['tables','md_in_html','attr_list'])
    for token,formula,display in math_tokens:
        body=body.replace(token,f'<span class="math" data-display="{str(display).lower()}">{html.escape(formula)}</span>')
    # Put destinations on headings themselves: an empty anchor before a forced
    # page break otherwise lands on the preceding PDF page in Chromium.
    from bs4 import BeautifulSoup
    dom=BeautifulSoup(body,'html.parser')
    for anchor in list(dom.select('a[id]')):
        heading=anchor.find_next(['h2','h3','h4'])
        if heading:
            heading['id']=anchor['id']; parent=anchor.parent;anchor.decompose()
            if parent.name=='p' and not parent.get_text(strip=True) and not parent.find('img'):parent.decompose()
    body=str(dom)
    # Inline images. This makes the HTML and printed PDF independent of image paths.
    def imbed(m):
        p=OUT/m[1];return 'src="data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()+'" data-source="'+m[1]+'"'
    body=re.sub(r'src="(build/images/[^\"]+)"',imbed,body)
    katex=(B/'node_modules/katex/dist/katex.min.js').read_text(encoding='utf-8')
    css=(B/'style.css').read_text(encoding='utf-8')
    katexcss=(B/'node_modules/katex/dist/katex.min.css').read_text(encoding='utf-8').replace('url(fonts/','url(node_modules/katex/dist/fonts/')
    script='''window.mathErrors=[];document.querySelectorAll('.math').forEach(el=>{try{katex.render(el.textContent,el,{displayMode:el.dataset.display==='true',throwOnError:true,output:'html'});}catch(e){window.mathErrors.push(e.message);el.classList.add('math-error');}});'''
    (B/'document.html').write_text('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>'+NAME+'</title><style>'+katexcss+'\n'+css+'</style></head><body>'+body+'<script>'+katex+'</script><script>'+script+'</script></body></html>',encoding='utf-8')
    dump('math_inventory.json',[{'formula':f,'display':d} for _,f,d in math_tokens])
    print('Markdown characters',len(text),'math expressions',len(math_tokens),'question records',len(qs))
if __name__=='__main__':main()
