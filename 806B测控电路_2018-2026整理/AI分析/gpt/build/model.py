"""Phase 1. Audited semantic coding + deterministic extraction / set difference.
No input file is ever opened for writing. Page references are 1-based PDF pages.
"""
from pathlib import Path
import json,re,shutil,hashlib
import pymupdf as fitz
from PIL import Image
B=Path(__file__).resolve().parent; OUT=B.parent; ROOT=B.parents[3]
SRC=ROOT/'806B测控电路_2018-2026整理'; AI=SRC/'3.为了方便AI读取而生成的文件'
def load(n): return json.loads((B/n).read_text(encoding='utf-8'))
def dump(n,v): (B/n).write_text(json.dumps(v,ensure_ascii=False,indent=2),encoding='utf-8')
FILES={
'intro':'第一章  绪论课件.pdf','basic':'第二章1 运算放大器基础.pdf','static':'第二章2 运算放大器静态限制.pdf','dynamic':'第二章运放动态限制3学生.pdf','supp':'第二章补充作业2.pdf',
'amp1':'第三章  信号放大电路-第一部分学生.pdf','amp2':'第三章  信号放大电路-第二部分学生.pdf','mod1':'第四章1  信号调制解调电路.pdf','mod2':'第四章2  信号调制解调电路.pdf',
'filter':'第五章 信号分离电路学生2026.pdf','math':'第六章  信号运算电路 -学生.pdf','sh':'信号转换I 模拟开关 采样保持电路学生 2026(1).pdf','cmp':'信号转换II 电压比较电路2026学生.pdf','ad':'信号转换III 模数转换电路2026 - 学生(1).pdf','fv':'信号转换IV-频率电压转换电路 2026学生.pdf','sub1':'第八章第一部分2026学生.pdf','sub2':'第八章第二部分2026.pdf'}
CH={1:'第1章 绪论',2:'第2章 运放基础与限制',3:'第3章 信号放大',4:'第4章 调制解调',5:'第5章 信号分离',6:'第6章 信号运算',7:'第7章 信号转换',8:'第8章 细分辨向'}
# key: chapter, family, slide key, PDF pages, support, named topic
T={
'diff':(3,'差动放大与CMRR','amp1',[8,9,12],'standard_derivation','单运放差模/共模增益'),
'boot':(3,'高输入阻抗与自举','amp1',[7],'standard_derivation','自举组合电路'),
'acboot':(3,'高输入阻抗与自举','amp1',[6,21],'example_or_hw','交流自举与偏置电阻'),
'triple':(3,'差动放大与CMRR','amp1',[14,15,16,17,20],'example_or_hw','三运放仪表放大器'),
'dual':(3,'差动放大与CMRR','amp1',[14],'standard_derivation','同相串联双运放'),
'dualinv':(3,'差动放大与CMRR','amp1',[13],'standard_derivation','反相串联失配CMRR'),
'nonideal':(3,'差动放大与CMRR','amp1',[16,17,20],'example_or_hw','三运放级联非理想CMRR'),
'imp':(3,'高输入阻抗与自举','amp1',[11,12],'standard_derivation','差动放大输入阻抗与带宽'),
'chop':(3,'稳零放大','amp2',[7,8],'standard_derivation','ICL7650斩波稳零'),
'autozero':(3,'稳零放大','amp2',[3,4,5],'standard_derivation','通用四运放自动调零'),
'bridge':(3,'电桥放大','amp2',[10,11],'standard_derivation','反相电桥'),
'linbridge':(3,'电桥放大','amp2',[10,11],'standard_derivation','同相电桥（输出对δ非线性）'),
'switchpsd':(4,'相敏检波','mod1',[23,34],'example_or_hw','开关式全波相敏检波'),
'precisionpsd':(4,'相敏检波','mod1',[25,26,27],'standard_derivation','精密整流型相敏检波'),
'envelope':(4,'包络与精密整流','mod1',[13,33],'example_or_hw','二极管包络检波时间常数'),
'rect':(4,'包络与精密整流','mod1',[14,15],'standard_derivation','精密全波线性整流'),
'rectbridge':(4,'包络与精密整流','mod1',[16],'standard_derivation','桥式线性全波整流'),
'recthigh':(4,'包络与精密整流','mod1',[17],'standard_derivation','高输入阻抗线性整流'),
'phaseadd':(4,'相加式鉴相','mod2',[15,19],'standard_derivation','相加式等幅鉴相'),
'lpf':(5,'二阶有源滤波','filter',[25,26],'standard_derivation','VCVS二阶低通'),
'mfb':(5,'二阶有源滤波','filter',[31,32],'standard_derivation','MFB二阶低通'),
'hpf':(5,'二阶有源滤波','filter',[27],'standard_derivation','VCVS二阶高通'),
'pi':(6,'积分微分与PI','math',[8],'standard_derivation','比例积分PI'),
'di':(6,'积分微分与PI','math',[10,11,21],'example_or_hw','微分积分级联'),
'deriv':(6,'积分微分与PI','math',[10,11,12,13],'standard_derivation','理想与实用微分'),
'integ':(6,'积分微分与PI','math',[7,8,9],'standard_derivation','基本与实用积分'),
'sum':(6,'加减混合运算设计','math',[3,5,6,19,20],'example_or_hw','加减混合运算设计'),
'dac':(7,'D/A转换','ad',[4,16],'example_or_hw','R-2R DAC'),
'weightdac':(7,'D/A转换','ad',[3],'standard_derivation','加权电阻DAC'),
'dualslope':(7,'A/D转换','ad',[7,8],'example_or_hw','双积分ADC'),
'sar':(7,'A/D转换','ad',[9,10,11,12,13,16],'example_or_hw','逐次逼近ADC'),
'vfreset':(7,'V/f与f/V','fv',[1,2,3],'standard_derivation','积分复原式V/f'),
'vfbalance':(7,'V/f与f/V','fv',[3,4,5],'example_or_hw','电荷平衡式V/f'),
'vfic':(7,'V/f与f/V','fv',[6,7],'standard_derivation','集成LM131 V/f'),
'fvic':(7,'V/f与f/V','fv',[9],'standard_derivation','集成f/V'),
'fvdiscrete':(7,'V/f与f/V','fv',[8,9],'standard_derivation','通用运放单稳f/V'),
'jfet':(7,'比较器应用设计','cmp',[17],'example_or_hw','比较器与JFET切换增益'),
'window':(7,'比较器应用设计','cmp',[14,15,16],'example_or_hw','窗口比较器与LED'),
'micro':(8,'直传细分辨向','sub1',[11,12,16,17],'example_or_hw','微机量化细分'),
'chain':(8,'直传细分辨向','sub1',[8,9,16],'example_or_hw','电阻链二倍频细分'),
'mono':(8,'直传细分辨向','sub1',[4,5],'standard_derivation','单稳四细分辨向')}
ROWS={
2018:'diff boot switchpsd envelope lpf micro vfreset pi',
2019:'boot dac triple recthigh lpf di vfbalance chain',
2020:'dual imp precisionpsd lpf sum dualslope fvic micro',
2021:'diff chop rectbridge lpf vfbalance mono dac sum',
2022:'bridge pi lpf switchpsd vfreset weightdac dualinv sum',
2023:'nonideal linbridge mfb deriv precisionpsd sar micro jfet',
2024:'dualinv autozero lpf integ recthigh vfic window chain',
2025:'dual chop switchpsd fvic mono hpf sum window',
2026:'dual acboot phaseadd lpf pi fvdiscrete jfet chain'}
# Explicit adjudications, not keyword matches. Routine gain/waveform calculation is not design.
DESIGN={
'2018-4':'由载波与调制频率反求检波电容范围。','2019-1':'反求实现自举功能的电阻匹配条件。','2020-1':'反求零共模增益所需电阻关系。','2020-4':'由幅频特性配置Y1至Y5的R/C元件。','2020-5':'限定电阻规格的减法器综合。',
'2021-8':'由目标加权式选拓扑和电阻比。','2022-8':'由目标加权式选拓扑和电阻比。','2023-8':'受器件数量约束的JFET切换增益综合。','2024-3':'由Q、f0和固定电阻反求电容并画图。','2024-7':'窗口检测与LED驱动综合。','2025-6':'单位增益高通拓扑和元件关系设计。','2025-7':'加权减法器电阻比设计。','2025-8':'电源公差窗口、基准与LED驱动设计。','2026-1':'由CMRR≥100 dB反求电阻公差。','2026-2':'反求偏置电流补偿电阻R3。','2026-5':'为提高响应速度引入比例环节并画出PI结构。','2026-7':'单741实现非对称+2/-1切换增益。','2026-8':'由五倍频拓扑改为二倍频，反求移相电阻。'}
STRICT_DESIGN={'2020-4','2020-5','2021-8','2022-8','2023-8','2024-3','2024-7','2025-6','2025-7','2025-8','2026-5','2026-7','2026-8'}
NEW_EXTRA={
'2020-4':'由现成电路分析转为按幅频特性配置导纳元件。','2021-8':'单一减法升级为多输入加权综合。','2024-3':'首次以Q与频率指标反求二阶低通元件。','2025-1':'同相串联结构首次明确引入单电阻失配CMRR。','2025-8':'窗口检测升级为15V±5%及红绿双灯状态设计。','2026-1':'把既有CMRR正向计算升级为100 dB公差反求。','2026-5':'将积分与微分识别合并，并要求改造成PI以改善响应。','2026-7':'既有对称±2增益升级为单运放非对称+2/-1设计。','2026-8':'既有二倍频分析升级为由五倍频图改绘及电阻设计。'}
ERR={
'2021-6':'原题第(2)、(3)问均写正向波形，保留原文并提示重复；不能擅自断言第(3)问必为反向。',
'2022-7':'原题ε=0.01；原答近似值与该参数代入结果有出入。','2023-5':'原题末两问均标(3)，本文顺序编号为(3)、(4)。','2023-6':'原答逐次比较记录存在数码与比较判据疑点，按逐位试探规则复核。','2024-1':'原题ε=0.01；原答近似值与公式代入不一致。','2024-7':'题面指定LM339，原答图出现311标号，器件不能直接混称。',
'2025-1':'修正版p1–3：输出应为3v2−3v1，CMRR须取绝对值。','2025-2':'修正版p1、4–5：Uo1与Uo3是同一主输出代入前后的表达式；保留辅助级残余项。','2025-3':'修正版p1、5–6：补齐两组电阻匹配条件；修正裁切输出、重复R3及滤波解释。','2025-4':'修正版p1、6–7：统一CL与Ct，阈值为2U/3；QS是恒流源对输出并联节点的供电荷量。','2025-5':'修正版p2、7：修正题号及DG3标号，补齐下降沿和反向运动分析。','2025-6':'修正版p2、8：单位增益后一次项须重新化简；ω0中电容乘积为C1C2。','2025-7':'修正版p2、9：辅助系数Z=10−2.5−1=6.5，不是3.5。','2025-8':'修正版p2、9–10：精确窗口分压、LED旁路及第三比较器共模范围需同时校核。',
'2026-1':'修正版p1–2、11：名称为同相串联；差模式系数1/2；100 dB换算为10^5，公差须双侧求解。','2026-2':'修正版p1、11–12：R3平衡输入偏置电流压降，不能消除固有Uos及Ios；图1为去掉R2、C2。','2026-3':'修正版p1–2、12–13：原答误套调幅解调；应写次级参考幅值、整流系数、等幅鉴相及单调范围。','2026-4':'修正版p1、13：未给等电容/逼近条件时，先求ω0；不得直接把它等同−3 dB频率。','2026-5':'修正版p1、13–14：原图微分/积分顺序与问序相反；PI波形须计初值及比例跳变。','2026-6':'修正版p2、14–15：补充滞回抗噪作用，定时式的电阻比须位于对数括号内。','2026-7':'修正版p2、15：按本年+2ui/−ui和单741要求；旧附图±ui及原答±2ui均不可代替。','2026-8':'修正版p2、16：二倍频相位0/45/90/135°；18kΩ两电阻中点等效9kΩ，级联五倍频为20细分。'}
FIX={
'2024-1':r'''图示为双运放反相串联型高共模抑制比放大电路。$u_{i1}=u_{ic}+0.5u_{id}$，$u_{i2}=u_{ic}-0.5u_{id}$。$R_1=(1-\varepsilon)\,\mathrm{k}\Omega$，$R_2=10(1+\varepsilon)\,\mathrm{k}\Omega$，$R_4=10(1-\varepsilon)\,\mathrm{k}\Omega$，$R_5=(1+\varepsilon)\,\mathrm{k}\Omega$，$R_6=100\,\mathrm{k}\Omega$。输入失调电流与偏置电流为零，$u_{ic}=1\,\mathrm V$。

（1）$\varepsilon=0$、$\mathrm{CMRR}=\infty$，求差模增益。

（2）$\varepsilon=0.01$，求共模输出电压、共模增益与共模抑制比。''',
'2024-2':r'''图示为自动调零运算放大器。

（1）说明四个运算放大器的作用。

（2）画出 $N_3$ 输出高电平时的等效电路，求电容 $C_1$ 的电压 $U_{C1}$。

（3）画出 $N_3$ 输出低电平时的等效电路，求 $U_o$。''',
'2024-3':r'''设计一个二阶低通滤波器，品质因数 $Q=0.707$，固有频率 $f_c=f_0=500\,\mathrm{Hz}$。

（1）写出二阶低通滤波器一般形式的传递函数。

（2）画出电路图。

（3）电路中的电阻都为 $50\,\mathrm{k}\Omega$，求电容大小。''',
'2024-4':r'''图示为积分电路。（1）求两个电路的传递函数。（2）求两个电路 $U_o$ 的表达式。（3）说明电阻 $R_2$ 的作用。''',
'2024-5':r'''图示为高输入阻抗全波线性整流电路。（1）$u_s>0$ 时，判断 $VD_1,VD_2$ 的状态并画等效电路。（2）$u_s<0$ 时，判断二极管状态并画等效电路。（3）分别求两种情况下的 $U_o$。（4）将二极管方向全部反转，求 $U_o$。''',
'2024-6':r'''图示为集成 V/F 转换电路。（1）$u_i>u_6$ 时，说明输入比较器、单稳态触发器、电容 $C_L,C_t$、晶体管 $V$ 的状态，并求 $u_o$。（2）$u_{Ct}$ 上升到何值时单稳态输出翻转？说明此时各部件状态及 $u_o$。（3）充电时间为 $t_0$，求 $C_L$ 的充电电荷 $Q_s$；工作周期为 $T$，求流过 $R_L$ 的总电荷。（4）求输出频率 $f_0$。''',
'2024-7':r'''用一个741运放、一个LM339（内置四个独立比较器）、一个晶体管（题面给定电流 $1\,\mathrm{mA}$）、若干电阻及 $+15\,\mathrm V$ 稳压电源设计电路。输入信号为 $u_i$，固定信号为 $u_t$。要求 $-u_t<u_i<u_t$ 时驱动一个LED（$I=10\,\mathrm{mA}$、$u=1.5\,\mathrm V$）。''',
'2024-8':r'''图示为电阻链二倍频细分电路。（1）说明滞回比较电路的优点。（2）$N_1,N_2,N_3,N_4$ 为过零比较器，画出端1、2、3、4波形。（3）将A、B接入单稳四细分辨向电路，可实现多少细分？''',
'2026-1':r'''图示为同相串联结构型差动放大电路，输入为 $u_{i1},u_{i2}$。（1）求 $u_o$。（2）求共模放大倍数与差模放大倍数。（3）$R_1=R_2=R_3=R$，$R_4=R(1+\delta)$，求CMRR，并求使其不低于 $100\,\mathrm{dB}$ 的 $\delta$ 范围。''',
'2026-2':r'''图示为自举式高输入阻抗电路。图1为图3去掉 $R_2,C_2$ 后的电路。（1）求图1的输入阻抗。（2）说明图2、图3提升输入阻抗的原理。（3）为平衡两输入端直流电阻、抵消输入偏置电流造成的附加压降，$R_3$ 应满足什么关系？该措施能否消除运放固有的输入失调电压 $U_{os}$ 与失调电流 $I_{os}$？''',
'2026-3':r'''图示为相加式相敏检波鉴相电路，$u_{s1}=u_{s2}=u_s$。以 $T_2$ **次级**参考电压 $u'_c$ 为准，其幅值为 $U'_{cm}$，$u_s$ 的幅值为 $U_{sm}$；若给定初级幅值，先按匝比折算。

（1）求 $u_{ad},u_{bd}$ 关于 $u_s,u'_c$ 的瞬时表达式及幅值表达式。

（2）按课件等幅鉴相工作方式，$U'_{cm},U_{sm}$ 应满足什么条件？若两整流器的整流系数为 $k$，推导 $u_o$，给出无歧义的单调鉴相范围。''',
'2026-4':r'''图示为压控电压源低通滤波电路。（1）通带幅频特性最平坦应选何种逼近？（2）电路增益有何特点，增益过大会怎样？（3）属于压控电压源型还是无限增益多路反馈型？（4）求特征角频率 $\omega_0$，并说明何时它等于 $-3\,\mathrm{dB}$ 转折角频率。未注明的等电容或巴特沃斯条件须单列，不能默认为已知。''',
'2026-7':r'''采用一个LM339比较器、一个LM385基准二极管（$2.5\,\mathrm V$，$I_R\simeq1\,\mathrm{mA}$）、一个2N4391 n沟道JFET、**一个741运放**及若干电阻，设计一个电路。输入为模拟信号 $u_i$ 和控制信号 $u_c$，电源为 $\pm15\,\mathrm V$。要求 $u_c>2.5\,\mathrm V$ 时 $u_o=2u_i$，$u_c<2.5\,\mathrm V$ 时 $u_o=-u_i$。相等边界原题未规定。'''}
NEW_EXTRA['2022-4']='加入单开关半波与双开关全波相敏检波对比。'
NEW_EXTRA['2024-5']='沿用2019高输入阻抗整流拓扑，新增全体二极管反向后的输出判断。'
FIX['2025-2']=r'''（1）时钟高电平时电路是什么状态？求 $U_{o2}$。（2）时钟低电平时求主输出代入 $U_{o2}$ 前的表达式 $U_{o1}$，以及代入后的总表达式 $U_{o3}$（两者为同一主运放输出的不同写法）。（3）如何提高增益？（4）如何降低失调漂移并提高共模抑制比？'''
FIX['2025-3']=r'''图(a)取 $R_1=R_2=R_3=R_4=R_5=R_6/2$；图(c)取 $R_1=R_2$、$R'_3=2R_3$。（1）求图(a)的 $u_o$，根据图(b)画输出波形。（2）求图(c)的 $u_o$，根据图(d)画输出波形。（3）与图(c)相比图(a)有何缺点？（4）相敏检波相对包络检波有何优点？图(c)底线重复的 $R_3$ 忽略，输出记为 $u_o$。'''
FIX['2025-4']=r'''图示为集成f/V转换电路。输出滤波电容统一记作 $C_L$，定时电容为 $C_t$，定时比较器参考电平为 $2U/3$。（1）无负脉冲输入时电路如何变化？（2）有负脉冲输入时电路如何变化？（3）求恒流源向 $C_L\parallel R_L$ 输出节点提供的总电荷 $Q_S$。（4）求 $R_L$ 在一个周期内消耗的电量和平均输出电压。'''

def main():
    qs=load('extracted_questions.json'); qi=json.loads((AI/'题号索引.json').read_text(encoding='utf-8')); ix={(x['year'],x['question']):x for x in qi}
    pics=json.loads((AI/'插图索引.json').read_text(encoding='utf-8'))
    (B/'images').mkdir(exist_ok=True)
    seen=set(); manifest=load('source_manifest.json'); consumed=set()
    for q in qs:
        y,n=q['year'],q['qno']; short=f'{y}-{n}'; typ=ROWS[y].split()[n-1]; c,fam,fkey,pp,support,title=T[typ]
        q.update(chapter=CH[c],chapter_no=c,topic=title,topic_keys=[typ],cluster=fam,topology=typ,slide_ref=[dict(file=FILES[fkey],pages=pp)],slide_support=support)
        if short=='2020-3': q['topic_keys']+=['rect']; q['slide_ref'].append(dict(file=FILES['mod1'],pages=[14,15]))
        if short=='2019-6': q['topic_keys']+=['integ']
        if short=='2024-4': q['topic_keys']+=['pi'];q['topic']='基本积分与比例积分对比'
        if short=='2025-3': q['topic_keys']+=['precisionpsd'];q['slide_ref'].append(dict(file=FILES['mod1'],pages=[25,26]))
        if short=='2020-2': q['topic_keys']+=['bandwidth'];q['slide_ref'].append(dict(file=FILES['dynamic'],pages=[6,7,8]))
        if short=='2026-5': q['topic_keys']+=['integ','deriv'];q['slide_ref'].append(dict(file=FILES['math'],pages=[7,10]))
        if short=='2026-4': q['topic_keys']+=['butterworth'];q['slide_ref'].append(dict(file=FILES['filter'],pages=[18,19]))
        if short=='2024-3': q['slide_ref'].append(dict(file=FILES['filter'],pages=[38]));q['slide_support']='example_or_hw'
        q['is_new']= y>2018 and (typ not in seen or short in NEW_EXTRA)
        q['new_reason']=('2018基线，不判新。' if y==2018 else NEW_EXTRA.get(short,('样本内首次出现该拓扑/专项考点。' if typ not in seen else '沿用既有拓扑；数值变化不单独判新。')))
        seen.update(q['topic_keys'])
        q['is_design']=short in DESIGN;q['is_design_strict']=short in STRICT_DESIGN
        q['design_reason']=DESIGN.get(short,'给定电路的功能、参数或波形分析，不以求一个输出数值判为设计。')
        q['has_errata']=short in ERR;q['errata_note']=ERR.get(short,'所用版本未记录专项勘误；不等于已独立证明参考答案完全正确。')
        q['stem_md']=FIX.get(short,q['stem_md']).replace('〔图示见本题所列原页〕','').strip()
        q['source']=ix[y,n];q['version_policy']='2018–2024整理卷题面' if y<2025 else '扫描原图保留；题干条件/概念按独立修正版p1–2及对应题正文校订'
        if y>=2025:q['errata_source']={'file':'天津大学806B测控电路2025-2026年真题勘误与完整修正版参考答案.pdf','pages':{'2025-1':[1,2,3],'2025-2':[1,2,4,5],'2025-3':[1,2,5,6],'2025-4':[1,2,6,7],'2025-5':[2,7],'2025-6':[2,8],'2025-7':[2,9],'2025-8':[2,9,10],'2026-1':[1,2,11],'2026-2':[1,11,12],'2026-3':[1,2,12,13],'2026-4':[1,13],'2026-5':[1,13,14],'2026-6':[2,14,15],'2026-7':[2,15],'2026-8':[2,16]}[short]}
        images=[];sourcepdf=SRC/ix[y,n]['question_pdf'];consumed.add(AI/str(y)/'真题'/'按题读取.md')
        doc=fitz.open(sourcepdf)
        for pno in ix[y,n]['question_pdf_pages']:
            page=doc[pno-1]; starts=[]
            for block in page.get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    txt=''.join(s['text'] for s in line['spans']).strip(); m=re.match(r'^([一二三四五六七八])、',txt)
                    if m: starts.append(('一二三四五六七八'.index(m[1])+1,line['bbox'][1]))
            lo=next((z-3 for nn,z in starts if nn==n),0);hi=next((z-3 for nn,z in starts if nn==n+1),page.rect.height)
            for pic in pics:
                if pic['type']!='q' or pic['year']!=y or pic['page']!=pno:continue
                include=(pic.get('question')==n) if y>=2025 else lo<=sum(pic['bbox_pt'][1::2])/2<hi
                if not include:continue
                srcimg=AI/pic['path']; dest=B/'images'/f"{q['id']}-{len(images)+1}.png";shutil.copy2(srcimg,dest);consumed.add(srcimg)
                images.append(dict(path=dest.relative_to(OUT).as_posix(),source=str(srcimg.relative_to(SRC)),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),caption='原题图/波形（扫描或原页裁图；勘误以本题文字为准）'))
        # Complete archival question regions: a separate build asset for content audit, not repeated in printed text.
        q['source_region_pages']=ix[y,n]['question_pdf_pages'];q['images']=images
        if short=='2019-6': q['topic']='微分—积分级联波形（非压电电荷放大器）'
        q.pop('raw_block',None)
    for q in qs:
        q['related_ids']=[p['id'] for p in qs if p['cluster']==q['cluster'] and p['year']!=q['year']]
        q['same_topology_ids']=[p['id'] for p in qs if p['topology']==q['topology'] and p['year']!=q['year']]
        earlier=[p for p in qs if p['id'] in q['related_ids'] and p['year']<q['year']]
        prior=f"最近同母题：{earlier[-1]['year']}年第{earlier[-1]['qno']}题；拓扑和任务差异应分别辨认。" if earlier else '本样本中尚无更早同母题；2018之前未纳入判断。'
        q['trend_comment']='\n'.join([q['new_reason'],prior,q['design_reason'],q['errata_note']])
    dump('questions.json',qs)
    for path in consumed:
        manifest.append(dict(path=str(path),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    for key in ['题号索引.json','插图索引.json','版本、缺件及核验说明.md']:
        p=AI/key;manifest.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
    dump('source_manifest.json',list({x['path']:x for x in manifest}.values()))
    print('Questions:',len(qs),'Images:',sum(len(q['images']) for q in qs))
    for y in ROWS:
        a=[q for q in qs if q['year']==y];print(y,'new',sum(q['is_new'] for q in a),'design',sum(q['is_design'] for q in a),'strict',sum(q['is_design_strict'] for q in a))
if __name__=='__main__':main()
