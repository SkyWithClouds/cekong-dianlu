"""Controlled-vocabulary scan, evidence excerpts, then exact semantic set difference."""
from model import *
# key | label | chapter | file key | pages | priority | target / boundary
UNTESTED='''
measurement_chain|测控链路、静态/动态指标与误差传递|1|intro|1,2,3,4,5,6|P3|基础概念作为先修多次使用，未见独立大题；不因零独立题频判定为高概率。
finite_gain|有限开环增益与加载效应精确误差|2|basic|3,4,7,8,9,11,12|P2|由闭环误差指标反求开环增益；理想虚短计算不算覆盖本项。
psrr|PSRR、电源变化与总输入失调预算|2|static|20,21,22,23|P2|有数值例题，可与CMRR/失调复合出题；已考CMRR不等于考过PSRR。
guard|保护环与漏电流抑制|2|static|15,16,17|P3|说明同电位护环如何降低漏电；偏置电阻平衡不覆盖护环。
slew|转换速率SR、全功率带宽与建立时间|2|dynamic|9,10,11,12|P2|区分小信号增益带宽和大信号斜率限制；2020-2只覆盖前者。
offset_trim|内外调零与输入误差补偿设计|2|static|24,25,26,27,28|P2|静态补偿电阻设计与动态稳零拓扑分开；积分器失调饱和时间也可设问。
caz|CAZ轮换自动校零（交换电容极性）|3|amp2|5,6|P1|不能把ICL7650双通道斩波或四运放自动调零当成CAZ已考。
chargeamp|压电传感器电荷放大与电缆电容影响|3|amp2|26,27|P1|2019-6是微分—积分级联，不是传感器电荷放大器；V/f电荷平衡也不算。
tia|I/V跨阻与T网络高灵敏度设计|3|amp2|29,30|P1|反相电流输入、跨阻增益及T网络反求；普通电压反相器不算覆盖。
isolation|隔离放大、IMRR与双光耦补偿|3|amp2|14,15,16,17,18,19,20,22|P2|浮置供电、隔离共模与非线性补偿；CMRR高并不等于电气隔离。
shield|有源屏蔽驱动|3|amp1|18,19|P2|从共模驱动解释屏蔽电缆电容效应，适合跟随器/仪表放大迁移。
noise|热噪声、散弹与1/f噪声定量|3|amp2|23,24,25|P2|噪声均方叠加及带宽权衡；抗干扰定性问法不能等同噪声预算。
howland|V/I跨导、Howland电流泵|3|amp2|21,30,31|P2|有证明作业，电阻匹配使输出电阻趋大；与自举输入电阻区分。
linear_bridge|反馈型线性电桥与误差约束|3|amp2|13,21|P1|2023-2图为同相电桥，输出对δ非线性；不能因题干询问线性便误认线性电桥已考。
am_spectrum|乘法器调幅频谱与边频计算|4|mod1|4,5,6,9,32,33|P2|检波题已大量出现，但调制频谱构造和具体边频运算未见。
fm_diff|微分/斜率鉴频|4|mod2|4,6|P1|先频率转幅值再包络；不同于已考单稳定宽f/V。
fm_counter|测频/测周期式数字鉴频|4|mod2|7|P2|比较闸门时间、计数误差和适用频段。
pm_bridge|变压器及运放调相电桥|4|mod2|12,13|P1|由复阻抗求幅值/相位并说明传感器如何调相；普通电阻电桥不算。
xor_phase|异或门相位—脉宽鉴相|4|mod2|16,19|P1|占空比条件、均值与0到π范围；电阻链XOR合成倍频不算鉴相。
rs_phase|RS触发器鉴相|4|mod2|17,19|P1|线性度、近2π范围与输入占空比要求，需与相加式鉴相比对。
sample_phase|脉冲采样式鉴相|4|mod2|18,19|P2|锯齿采样、保持、均值及锯齿线性误差。
pwm|脉宽调制、差动脉宽与解调|4|mod2|20,21,22,23,24|P2|调制量—占空比关系；不是单稳定宽频率电压转换。
bpf_notch|VCVS/MFB带通及VCVS带阻设计|5|filter|28,29,30,33,34,39|P1|零点、Q与中心频率、反馈稳定性及级联级数；低通高通不算覆盖。
filter_order|衰耗约束反求阶数、切比雪夫/贝塞尔|5|filter|20,21,22,23,24,35,39,40|P2|从通阻带指标确定阶数，不能只背二阶巴特沃斯。
filter_cascade|级联截止频率与Q的变化|5|filter|35,38,39|P2|作业5-6、5-14；两个同参数单元级联的−3dB点会移动。
allpass|全通滤波与相移|5|filter|16|P3|幅度不变但相位改变，可由传函零极点判断。
pid|完整PID并联控制电路|6|math|14,15|P1|已有PI与实用微分是先修，未见完整PID参数推导大题。
peak|峰值保持、跟踪/保持两态及防饱和|6|math|17,18,19|P1|二极管反馈换路、容性负载与恢复时间；精密整流不等同峰值存储。
deboo|Deboo同相积分器|6|math|8|P2|Howland电流源驱动电容；与已考反相积分分开。
samplehold|S/H采样保持及误差补偿|7|sh|3,4,5,6,7,22,23,24,25,26,27|P1|采样跟随与保持两态、漏电/偏置/介质吸附，带补偿电容结构。
switchspec|BJT/MOS/CMOS开关性能与电荷注入|7|sh|8,9,10,18,19,20,21,22|P2|已考JFET开关应用不代表CMOS导通电阻互补、动态注入已覆盖。
threshold_hw|LM311双极性输出阈值检测作业1|7|cmp|16|P1|作业1A/1B：阈值1V/5V与输出0/5V、−15/0V；不同于窗口/JFET综合。
hysteresis_design|单电源滞回门限反求电阻作业3|7|cmp|10,11,12,16|P1|2022-5只求给定电路门限；此项要求由门限和偏置补偿反求电阻。
flash_adc|并行比较ADC编码与规模|7|ad|14|P2|比较器数量、阈值及编码；双积分和SAR不能覆盖。
adc_specs|ADC/DAC位数、量化误差与转换精度辨析|7|ad|2,5,6,15|P2|分辨率与精度的区别、最少位数作业；SAR已用分辨率但没有完整指标设计。
rom|ROM只读存储器256细分与地址编码|8|sub1|13,14,15,17|P1|作业8-4 A000单元；微机查正切表不等同双ADC拼接ROM地址。
balance_sub|平衡补偿/相位跟踪细分|8|sub2|1,2,3,4,5,6,7|P1|分频反馈、移相脉冲门、方向判别；区别于直传单稳及电阻链。
hctl|集成HCTL四细分的滤波与级联|8|sub1|6,7|P3|基本四细分已考；具体芯片数字滤波和锁存/级联时序未独立考。
'''
def main():
    qs=load('questions.json'); slides=load('slides_index.json'); index={(x['file'],x['page']):x for x in slides}
    catalog=[]
    for key,(ch,fam,sk,pp,sup,title) in T.items():
        catalog.append(dict(key=key,topic=title,chapter=CH[ch],slide_ref=[{'file':FILES[sk],'pages':pp}],priority='已考',boundary='按具体拓扑统计；跨章先修不重复计为独立大题。'))
    catalog.append(dict(key='bandwidth',topic='小信号增益带宽',chapter=CH[2],slide_ref=[{'file':FILES['dynamic'],'pages':[6,7,8]}],priority='已考',boundary='2020-2为跨章小问覆盖，主章仍归信号放大。'))
    catalog.append(dict(key='butterworth',topic='巴特沃斯平坦逼近',chapter=CH[5],slide_ref=[{'file':FILES['filter'],'pages':[18,19]}],priority='已考',boundary='2026-4直接概念提问；2024-3给定Q体现同类背景。'))
    for row in UNTESTED.strip().splitlines():
        key,title,ch,sk,ps,priority,boundary=row.split('|')
        catalog.append(dict(key=key,topic=title,chapter=CH[int(ch)],slide_ref=[{'file':FILES[sk],'pages':list(map(int,ps.split(',')))}],priority=priority,boundary=boundary))
    for t in catalog:
        t['question_ids']=[q['id'] for q in qs if t['key'] in q['topic_keys']]
        t['count']=len(t['question_ids']);t['untapped']=t['count']==0
        t['status']='九年未见直接考查（限本样本及本粒度）' if t['untapped'] else '已覆盖，不能列入零考清单'
        t['evidence']=[{'file':r['file'],'page':p,'excerpt':re.sub(r'\s+',' ',index[r['file'],p]['text'])[:450]} for r in t['slide_ref'] for p in r['pages']]
    # Deliberately preserve the disconfirming cases as auditable exclusion records.
    exclusions=[
      {'topic':'相加式等幅鉴相','ids':['y2026-q3'],'reason':'第四章2 PDF p15上半是思考题，下半有幅值与输出推导；不属无例题且无推导。'},
      {'topic':'窄脉冲鉴频','ids':['y2026-q6'],'reason':'第四章2 p5与信号转换IV p8的定宽、定幅、低通原理相同，语义合并后不是零考。'},
      {'topic':'ICL7650斩波稳零、通用自动调零','ids':['y2021-q2','y2024-q2','y2025-q2'],'reason':'与未考CAZ轮换式分开。'},
      {'topic':'比较器窗口与JFET设计作业','ids':['y2023-q8','y2024-q7','y2025-q8','y2026-q7'],'reason':'只把作业1及作业3反求电阻列为未覆盖；作业2窗口、p17切换增益母题已覆盖。'},
      {'topic':'电荷/积分字样','ids':['y2019-q6','y2019-q7'],'reason':'2019-6原图为微分后积分，2019-7为V/f电荷平衡，均不能误判压电电荷放大已考。'}]
    dump('topic_catalog.json',catalog)
    dump('untapped_topics.json',{'method':'人工审定语义词表+逐页证据，程序按topic_keys做精确差集；不是单纯字符串搜索。','scope':'17份课件/作业、354个PDF物理页、72道题；零考指题干直接任务，非先修概念从未出现。','topics':[t for t in catalog if t['untapped']],'excluded_false_positives':exclusions})
    ledger=[]
    for sk,file in FILES.items():
        pages=[s for s in slides if s['file']==file]
        markers=[{'page':p['page'],'markers':p['markers'],'excerpt':re.sub(r'\s+',' ',p['text'])[:700]} for p in pages if p['markers']]
        mapped=sorted({p for t in catalog for r in t['slide_ref'] if r['file']==file for p in r['pages']})
        ledger.append(dict(file=file,pages=len(pages),text_pages=sum(bool(p['text'].strip()) for p in pages),marked_pages=markers,topic_keys=[t['key'] for t in catalog if any(r['file']==file for r in t['slide_ref'])],mapped_pages=mapped))
    dump('scan_ledger.json',ledger)
    print('Catalog',len(catalog),'untapped',sum(t['untapped'] for t in catalog),'P1',sum(t['untapped'] and t['priority']=='P1' for t in catalog))
if __name__=='__main__':main()
