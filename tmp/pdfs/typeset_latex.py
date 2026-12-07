from pathlib import Path
import re, json, shutil, html

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / 'tmp' / 'pdfs'
BUILD = WORK / 'latex'
BUILD.mkdir(exist_ok=True)

# The authored text stays intact; only the mathematical notation and layout change.
def parse():
    data = '\n\n---PAGE---\n\n'.join(p.read_text(encoding='utf-8') for p in sorted(WORK.glob('guide_*.md')))
    pages = []
    for sec in data.split('---PAGE---'):
        lines = [x.rstrip() for x in sec.strip().splitlines()]
        if not lines: continue
        title = lines.pop(0).removeprefix('# ')
        chapter = lines.pop(0).removeprefix('@chapter ')
        source = lines.pop(0)[8:] if lines and lines[0].startswith('@source ') else ''
        blocks, buf = [], []
        def flush():
            if buf: blocks.append(('p', ' '.join(buf))); buf.clear()
        i = 0
        while i < len(lines):
            s = lines[i]; i += 1
            if not s.strip(): flush(); continue
            if s.startswith('|'):
                flush(); rows = []
                while True:
                    if not re.match(r'^\|[ :|-]+\|$', s):
                        rows.append([x.strip() for x in s.strip('|').split('|')])
                    if i >= len(lines) or not lines[i].startswith('|'): break
                    s = lines[i]; i += 1
                blocks.append(('table', rows)); continue
            if s.startswith('## '): flush(); blocks.append(('h', s[3:])); continue
            if s.startswith('@'):
                flush(); cmd, _, val = s.partition(' '); blocks.append((cmd[1:], val)); continue
            if s.startswith('- '): flush(); blocks.append(('p', '• '+s[2:])); continue
            buf.append(s)
        flush(); pages.append(dict(title=title, chapter=chapter, source=source, blocks=blocks))
    return pages

def escape(s):
    trans={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    trans.update({c:r'{\circledfont '+c+'}' for c in '①②③④⑤⑥⑦⑧⑨⑩'})
    return ''.join(trans.get(c,c) for c in s)

GREEK = {c:'\\'+n+' ' for c,n in zip('αβγδεζηθλμπρστφψωΔΩΣ', ['alpha','beta','gamma','delta','epsilon','zeta','eta','theta','lambda','mu','pi','rho','sigma','tau','varphi','psi','omega','Delta','Omega','sum'])}
OPS = {'≈':r'\approx ','≤':r'\le ','≥':r'\ge ','≪':r'\ll ','≫':r'\gg ','→':r'\to ','∞':r'\infty ','×':r'\times ','·':r'\cdot ','±':r'\pm ','∓':r'\mp ','∥':r'\parallel ','∧':r'\land ','¬':r'\neg ','⊕':r'\oplus ','↑':r'\uparrow ','↓':r'\downarrow ','°':r'^{\circ}','%':r'\%'}
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ⁻⁺ᵗ','0123456789n-+t')
SUB = str.maketrans('₀₁₂₃₄₅₆₇₈₉','0123456789')
NAMES = {}
for base, subs in {'R':['f','i','g','p','b','s','t','in','on','G','A','B','L'],
                   'C':['f','t','H','L'], 'u':['o','i','s','c','d','p','x','a','b','t','A','C','Ct'],
                   'U':['o','i','s','m','c','R','H','L','OH','OL','T','ab','os1','os2','o1','C1','C2'],
                   'v':['p','m','x','I','rms'], 'i':['in'], 'I':['s','B','OS','leak','reset'],
                   'V':['OS','BE','span','in'], 'K':['d','c','p','i'],
                   'f':['0','c','m','s','t','b','B','L','p','clk','max'],
                   't':['r','acq'], 'T':['r','w','H','conv'],
                   'Q':['inj'], 'e':['n','A','B'], 'x':['q','F','o','i'], 'Z':['f','i','in']}.items():
    for sub in subs:
        NAMES[base+sub] = base+'_{'+(sub if sub.isdigit() else r'\mathrm{'+sub+'}')+'}'
NAMES.update({'CMRRdB':r'\mathrm{CMRR}_{\mathrm{dB}}','NG':r'\mathrm{NG}','SR':r'\mathrm{SR}',
              'CMRR':r'\mathrm{CMRR}','PSRR':r'\mathrm{PSRR}', 'GBP':r'\mathrm{GBP}',
              'LPF':r'\operatorname{LPF}', 'UT+':r'U_{T+}', 'UT-':r'U_{T-}',
              'UT±':r'U_{T\pm}', 'Vin-':r'V_{\mathrm{in}-}', 'Vin+':r'V_{\mathrm{in}+}'})
NAMES.update({'Ac':r'A_c','kf':r'k_f','kp':r'k_p','Eo':r'E_o','fSR':r'f_{\mathrm{SR}}','uo1':r'u_{o1}',
              'Rj':r'R_j','Rk':r'R_k','uj':r'u_j','uk':r'u_k',
              'V/s':r'\,\mathrm{V\,s^{-1}}', 'V/μs':r'\,\mathrm{V}\,(\symup{\mu}\mathrm{s})^{-1}',
              'rad/s':r'\,\mathrm{rad\,s^{-1}}'})
for base in 'RCUKuvYNGATtg':
    for n in range(10): NAMES[base+str(n)] = base+'_{'+str(n)+'}'
for g in 'ωΩ':
    for sub in ['0','c','i','b','max']: NAMES[g+sub]=GREEK[g].strip()+'_{'+(sub if sub.isdigit() else r'\mathrm{'+sub+'}')+'}'
for name in ['Sa1','Sa2','Sb1','Sb2','VD1','VD2']:
    NAMES[name] = name[0]+'_{\\mathrm{'+name[1:]+'}}'
UNITS = ['kΩ','MΩ','Ω','μs','μF','μV','μm','μA','MHz','kHz','Hz','mV','nA','mA','pC','nC','pF','nF','ms','dB','rad','V','A','F']
for u in UNITS:
    unit = u.replace('Ω',r'\Omega ').replace('μ',r'\mu ')
    NAMES[u] = r'\,\mathrm{'+unit+'}'
SORTNAMES = sorted(NAMES, key=len, reverse=True)
FUNCS = {'atan2':r'\operatorname{atan2}', 'arctan':r'\arctan ', 'sin':r'\sin ', 'cos':r'\cos ', 'tan':r'\tan ', 'lg':r'\lg ', 'ln':r'\ln ', 'sgn':r'\operatorname{sgn}', 'abs':'ABS'}

class Node:
    def __init__(self, value, raw=None, kind='atom'):
        self.value=value; self.raw=raw if raw is not None else value; self.kind=kind

def tokenize(s):
    s=s.strip()
    out=[]; i=0
    while i<len(s):
        c=s[i]
        if c.isspace(): i+=1; continue
        if c=='s' and i>0 and s[i-1].isspace() and re.search(r'\d\s+$',s[:i]):
            out.append(Node(r'\,\mathrm{s}'));i+=1;continue
        if c in '([{':
            start=i; close={'(':')','[':']','{':'}'}[c]; stack=[close]; i+=1
            while i<len(s) and stack:
                if s[i] in '([{': stack.append({'(':')','[':']','{':'}'}[s[i]])
                elif s[i] in ')]}': stack.pop()
                i+=1
            inner=s[start+1:i-1] if not stack else s[start+1:i]
            val=mathtex(inner)
            left, right = ('\\{','\\}') if c=='{' else (c,close)
            out.append(Node(r'\left'+left+val+r'\right'+right,val,'group')); continue
        if c=='|':
            end=s.find('|',i+1)
            if end>=0:
                val=mathtex(s[i+1:end]); out.append(Node(r'\left|'+val+r'\right|')); i=end+1; continue
        if c=='√':
            rest=tokenize(s[i+1:])
            if rest:
                n=rest.pop(0); out.append(Node(r'\sqrt{'+n.raw+'}'));out.extend(rest)
            else: out.append(Node(r'\sqrt{\vphantom{1}}'))
            return out
        if c in '⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ⁻⁺ᵗ':
            m=re.match('[⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ⁻⁺ᵗ]+',s[i:]); v=m.group().translate(SUP)
            if out: out[-1].value+='^{'+v+'}';out[-1].raw=out[-1].value
            i+=len(m.group());continue
        if c in '₀₁₂₃₄₅₆₇₈₉':
            m=re.match('[₀₁₂₃₄₅₆₇₈₉]+',s[i:]); v=m.group().translate(SUB)
            if out:out[-1].value+='_{'+v+'}';out[-1].raw=out[-1].value
            i+=len(m.group());continue
        if c=='^':
            m=re.match(r'\^\{([^}]*)\}',s[i:])
            if m and out:out[-1].value+='^{'+mathtex(m[1])+'}';out[-1].raw=out[-1].value;i+=len(m[0]);continue
        if c.isdigit() or c=='.' and i+1<len(s) and s[i+1].isdigit():
            m=re.match(r'(?:\d+(?:\.\d+)?|\.\d+)',s[i:]);out.append(Node(m[0]));i+=len(m[0]);continue
        matched=False
        for f,v in FUNCS.items():
            if s.startswith(f,i):
                if f=='abs' and i+len(f)<len(s) and s[i+len(f)]=='(':
                    st=i+len(f)+1;j=st;depth=1
                    while j<len(s) and depth:
                        if s[j]=='(':depth+=1
                        elif s[j]==')':depth-=1
                        j+=1
                    out.append(Node(r'\left|'+mathtex(s[st:j-1])+r'\right|'));i=j
                else:out.append(Node(v));i+=len(f)
                matched=True;break
        if matched:continue
        for name in SORTNAMES:
            if s.startswith(name,i):
                # A, V and F are units only after a number or a closed expression.
                if name in ['A','V','F','Ω'] and not (i>0 and s[i-1].isspace()): continue
                out.append(Node(NAMES[name]));i+=len(name);matched=True;break
        if matched:continue
        if c in '=<>≈≤≥≪≫→':out.append(Node(OPS.get(c,c),kind='rel'))
        elif c in '+-±∓':out.append(Node(OPS.get(c,c),kind='sum'))
        elif c=='/':out.append(Node('/',kind='div'))
        elif c in ',;':out.append(Node(',' if c==',' else r'\,;\,',kind='sep'))
        elif c in GREEK:out.append(Node(GREEK[c]))
        elif c=='∥':out.append(Node(OPS[c],kind='parallel'))
        elif c in OPS:out.append(Node(OPS[c]))
        elif c=='′':
            if out:out[-1].value+="'";out[-1].raw=out[-1].value
        elif '\u4e00'<=c<='\u9fff':out.append(Node(r'\text{'+c+'}'))
        elif c in ')]}':out.append(Node(c))
        else:out.append(Node(c))
        i+=1
    return out

def render_nodes(ns):
    if not ns:return ''
    if ns[0].kind in ['rel','sep']:
        return ns[0].value+render_nodes(ns[1:])
    for kinds in [('sep',),('rel',),('sum',),('parallel',)]:
        cuts=[i for i,n in enumerate(ns) if n.kind in kinds and i>0 and (n.kind!='sum' or ns[i-1].kind not in ('rel','div','sum','sep'))]
        if cuts:
            result='';start=0
            for i in cuts:
                result+=render_nodes(ns[start:i])+ns[i].value
                if ns[i].kind=='rel':result+=r'\allowbreak '
                start=i+1
            return result+render_nodes(ns[start:])
    cuts=[i for i,n in enumerate(ns) if n.kind=='div']
    if cuts:
        i=cuts[-1];left=ns[:i];right=ns[i+1:]
        def inner(x):return x[0].raw if len(x)==1 and x[0].kind=='group' else render_nodes(x)
        sign=''
        if left and left[0].kind=='sum':
            sign=left[0].value;left=left[1:]
        return sign+r'\frac{'+inner(left)+'}{'+inner(right)+'}'
    return ''.join(n.value for n in ns)

def mathtex(s):
    return render_nodes(tokenize(s))

# Explicit LaTeX is used for every standalone derivation. This also removes
# ambiguities inherent in the original slash notation.
DISPLAY = []
def eq(s): DISPLAY.append(s)
eq(r'i_C=C\frac{\mathrm{d}u_C}{\mathrm{d}t},\qquad Z_C=\frac{1}{sC},\qquad s=\mathrm{j}\omega,\quad\omega=2\pi f')
eq(r'K_{\text{反相}}=-\frac{R_f/R_i}{1+(1+R_f/R_i)/A},\qquad K_{\text{同相}}=\frac{\mathrm{NG}}{1+\mathrm{NG}/A}')
eq(r'|E_o|\le\mathrm{NG}|V_{\mathrm{OS}}|+R_f|I_{\mathrm{OS}}|,\qquad\mathrm{NG}=1+\frac{R_f}{R_i}\quad\text{（保守估计）}')
eq(r'f_B\approx\beta f_t=\frac{f_t}{\mathrm{NG}},\\\mathrm{NG}_{\text{反相}}=1+\frac{R_f}{R_i},\qquad\mathrm{NG}_{\text{同相}}=1+\frac{R_f}{R_g}')
eq(r'u_o=U_m\sin(2\pi ft),\qquad 2\pi fU_m\le\mathrm{SR}\quad\Longrightarrow\quad f\le\frac{\mathrm{SR}}{2\pi U_m}')
eq(r'\frac{0-u_i}{R}+\frac{0-u_o}{R_f}+sC(0-u_o)=0')
eq(r'H(s)=-\frac{R_f/R}{1+sR_fC}=-\frac{10}{1+0.001s}')
eq(r'u_o=-au_1+bu_2,\qquad u_1=u_c-\frac{u_d}{2},\qquad u_2=u_c+\frac{u_d}{2}')
eq(r'K_d=\frac{a+b}{2},\qquad K_c=b-a,\\\mathrm{CMRR}=\left|\frac{K_d}{K_c}\right|,\qquad\mathrm{CMRR}_{\mathrm{dB}}=20\lg(\mathrm{CMRR})')
eq(r'u_o=au_1-bu_2,\qquad K_d=\frac{a+b}{2},\qquad K_c=a-b')
eq(r'\frac{v_m}{R_1}+\frac{v_m-v_x}{R_2}+\frac{v_m-v_p}{R_G}=0')
eq(r'\frac{v_p-v_x}{R_3}+\frac{v_p-u_o}{R_4}+\frac{v_p-v_m}{R_G}=0')
eq(r'\begin{aligned} A&=1+\frac{R_4}{R_3}+\frac{R_4}{R_G}+\frac{R_2R_4}{R_3R_G},\\ B&=\frac{R_4}{R_G}+\frac{R_4}{R_3}+\frac{R_2R_4}{R_1R_3}+\frac{R_2R_4}{R_3R_G}.\end{aligned}')
eq(r'G_1=1+\frac{2R}{R_G},\qquad G_{\mathrm{c},1}=1,\qquad K_d=k\left(1+\frac{2R}{R_G}\right)')
eq(r'K_d=G_1G_2,\qquad K_c\approx G_2g_1+g_2,\\\frac{1}{\mathrm{CMRR}_{\text{总}}}\approx\frac{1}{\mathrm{CMRR}_1}+\frac{1}{G_1\mathrm{CMRR}_2}\quad\text{（带符号近似）}')
eq(r'H(s)=\frac{sR_1C_1}{1+sR_1C_1}\left(1+\frac{R_3}{R_4}\right),\\Z_{\mathrm{in}}=\frac{1}{sC_1}+R_1,\qquad R_{\mathrm{in},\text{中频}}\approx R_1,\qquad f_L=\frac{1}{2\pi R_1C_1}')
eq(r'U_{C1}=\frac{K_1K_2U_{\mathrm{os}1}-K_2U_{\mathrm{os}2}}{1+K_1K_2}')
eq(r'U_o=-\frac{R_2}{R_1}U_i+K_1\left(U_{C1}-U_{\mathrm{os}1}\right)')
eq(r'U_{ab}=\frac{U}{2}-\frac{U}{2+\delta}=\frac{U\delta}{2(2+\delta)}\approx\frac{U\delta}{4},\qquad |\delta|\ll1')
eq(r'u_o=\frac{u(R_3-R_2)}{R_1+R_3}=-\frac{uR\delta}{R_1+R}')
eq(r'e_{\mathrm{n,rms}}=\sqrt{4kTRB},\qquad v_{\mathrm{rms}}\approx e_n\sqrt{B}\\\text{前式为电阻热噪声有效值，后式的 }e_n\text{ 为白噪声密度。}')
eq(r'\frac{1}{\omega_c}\ll\tau=R_LC\ll\frac{1}{\Omega_{\max}}\qquad\text{（频率分离的粗略要求）}')
eq(r'\frac{u_s-u_A}{R_3}+\frac{u_s-u_o}{R_4}=0,\\u_o=\left(1+\frac{R_4}{R_3}\right)u_s-\frac{R_4}{R_3}u_A=3u_s-4u_s=-u_s')
eq(r'u_o(t)=\operatorname{LPF}\!\left\{q(t)u_s(t)\right\},\qquad H_{\mathrm{LPF}}(s)=\frac{1}{1+sR_4C}')
eq(r'\frac{u_x-u_i}{R_1}+\frac{u_x-u_p}{R_2}+sC_1(u_x-u_o)=0,\\\frac{u_p-u_x}{R_2}+sC_2u_p=0')
eq(r'H(s)=\frac{K}{1+s\bigl[C_2(R_1+R_2)+(1-K)R_1C_1\bigr]+s^2R_1R_2C_1C_2}')
eq(r'H(s)=\frac{Ks^2}{s^2+bs+\omega_0^2},\\\omega_0^2=\frac{1}{R_1R_2C_1C_2},\qquad b=\frac{1}{R_2}\left(\frac{1}{C_1}+\frac{1}{C_2}\right)+\frac{1-K}{R_1C_1}')
eq(r'H(s)\approx\frac{6289.3}{s^2+88.679s+3955.54}')
eq(r'H(s)=\frac{K_p\omega_0^2}{s^2+bs+\omega_0^2},\qquad K_p=-\frac{R_3}{R_1},\\\omega_0^2=\frac{1}{R_2R_3C_1C_2},\qquad b=\frac{1}{C_1}\left(\frac{1}{R_1}+\frac{1}{R_2}+\frac{1}{R_3}\right)')
eq(r'C_1=3QC_f\approx13.50\,\mathrm{nF},\qquad C_2=\frac{C_f}{3Q}\approx3.001\,\mathrm{nF}')
eq(r'H(s)=-\frac{Y_1Y_2}{(Y_1+Y_2+Y_3+Y_5)Y_4+Y_2Y_3}')
eq(r'n\ge\frac{\lg\!\left[\dfrac{10^3-1}{10^{0.1}-1}\right]}{2\lg3}\approx3.76,\qquad\text{取 }n=4')
eq(r'u_o=\left(1+R_f\sum_j\frac{1}{R_j}\right)v_p-R_f\sum_j\frac{u_j}{R_j}')
eq(r'u_o(t)=-\frac{R_2}{R_1}u_i(t)+v_I(0)-\frac{1}{R_1C}\int_0^t u_i(\tau)\,\mathrm{d}\tau')
eq(r'H(s)=-\frac{R_fCs}{1+sR_1C}')
eq(r'H(s)=-\frac{R_fCs}{(1+sR_1C)(1+sR_fC_f)}')
eq(r'\begin{aligned}U_{T+}&=\frac{U_RR_1+U_{\mathrm{OH}}R_2}{R_1+R_2},\\U_{T-}&=\frac{U_RR_1+U_{\mathrm{OL}}R_2}{R_1+R_2},\\\Delta U_T&=U_{T+}-U_{T-}=\frac{(U_{\mathrm{OH}}-U_{\mathrm{OL}})R_2}{R_1+R_2}.\end{aligned}')
eq(r'u_o=\left(1+\frac{R_f}{R_i}+\frac{R_f}{R_g}\right)v_p-\frac{R_f}{R_i}u_i=4v_p-2u_i')
eq(r'q=\frac{gU_R}{2^n},\qquad D_{\max}=2^n-1,\qquad |u_o|_{\max}=gU_R\left(1-2^{-n}\right)')
eq(r'\begin{aligned}u_o&=-R_fU_R\left(\frac{1}{R}+\frac{0}{2R}+\frac{1}{4R}+\frac{0}{8R}\right)\\&=-10\,\mathrm{k\Omega}\times5\,\mathrm{V}\left(\frac{1}{5\,\mathrm{k\Omega}}+\frac{1}{20\,\mathrm{k\Omega}}\right)=-12.5\,\mathrm{V}.\end{aligned}')
eq(r'\frac{U_iT_1}{RC}=\frac{U_RT_2}{RC},\qquad U_i=U_R\frac{T_2}{T_1}=U_R\frac{N}{N_0}')
eq(r'T_1=\frac{RC\Delta U}{U_i},\qquad T=T_1+T_r,\\f=\frac{1}{RC\Delta U/U_i+T_r}\approx\frac{U_i}{RC\Delta U},\qquad T_r\ll T_1')
eq(r'iT=I_st_0,\qquad f=\frac{1}{T}=\frac{U_i}{RI_st_0}')
eq(r'I_s=\frac{1.9\,\mathrm{V}}{R_s},\qquad t_0=R_tC_t\ln3\approx1.1R_tC_t')
eq(r'\mathrm{V/F}:\qquad f\approx\frac{U_i}{R_LI_st_0}\approx\frac{R_sU_i}{2.09R_LR_tC_t}')
eq(r'\mathrm{F/V}:\qquad U_o\approx R_LI_st_0f\approx2.09\frac{R_L}{R_s}R_tC_tf')
eq(r'x=W\left(N+\frac{\theta}{2\pi}\right),\qquad x_q=W\left(N+\frac{k}{M}\right)')
eq(r'\frac{v_p-u_1}{20\,\mathrm{k\Omega}}+\frac{v_p-u_2}{40\,\mathrm{k\Omega}}+\frac{v_p-u_o}{20\,\mathrm{k\Omega}}=0')

# Selected inline expressions need explicit grouping, calculus notation, or
# textual subscripts beyond the general expression reader.
SPECIAL = {
 'Σ(v节点-v相邻)/Z=0':r'\sum_k\frac{v_{\text{节点}}-v_{\text{相邻},k}}{Z_k}=0',
 'u+=u-':r'u_+=u_-',
 'uC(0+)=uC(0-)':r'u_C(0^+)=u_C(0^-)',
 '1/√[1+(f/fB)²]':r'\frac{1}{\sqrt{1+(f/f_B)^2}}',
 'τ≤√(1-m²)/(mΩ)':r'\tau\le\frac{\sqrt{1-m^2}}{m\Omega}',
 'ωct+kf∫x(t)dt':r'\omega_ct+k_f\int x(t)\,\mathrm{d}t',
 'kp·dx/dt':r'k_p\frac{\mathrm{d}x}{\mathrm{d}t}',
 'uo=-RfC·dui/dt':r'u_o=-R_fC\frac{\mathrm{d}u_i}{\mathrm{d}t}',
 'duC/dt':r'\frac{\mathrm{d}u_C}{\mathrm{d}t}',
 'abs(du/dt)':r'\left|\frac{\mathrm{d}u}{\mathrm{d}t}\right|',
 'uo=-Σ(Rf/Rj)uj':r'u_o=-\sum_j\frac{R_f}{R_j}u_j',
 'vp=Σ(uk/Rk)/Σ(1/Rk)':r'v_p=\frac{\sum_k u_k/R_k}{\sum_k1/R_k}',
 'R等效=Rb/(1-k)':r'R_{\text{等效}}=\frac{R_b}{1-k}',
 'uo=NG·vp-RfΣ(uj/Rj)':r'u_o=\mathrm{NG}\,v_p-R_f\sum_j\frac{u_j}{R_j}',
 'NG=1+RfΣ(1/Rj)':r'\mathrm{NG}=1+R_f\sum_j\frac{1}{R_j}',
 'uo=uo(0)-∫ui dt/(RC)':r'u_o(t)=u_o(0)-\frac{1}{RC}\int_0^t u_i(\tau)\,\mathrm{d}\tau',
 'UT±=(URR1+UOH/OL·R2)/(R1+R2)':r'U_{T\pm}=\frac{U_RR_1+U_{\mathrm{OH/OL}}R_2}{R_1+R_2}',
 'Tconv,max':r'T_{\mathrm{conv,max}}',
 'Tr=CΔU/Ireset,avg':r'T_r=\frac{C\Delta U}{I_{\mathrm{reset,avg}}}',
 't=5 ms- / 5 ms+':r't=5\,\mathrm{ms}^-\;\text{ / }\;5\,\mathrm{ms}^+',
 't=10 ms- / 10 ms+':r't=10\,\mathrm{ms}^-\;\text{ / }\;10\,\mathrm{ms}^+',
 '-4 V / 0 V':r'-4\,\mathrm{V}\;\text{ / }\;0\,\mathrm{V}',
 '+2 V / -2 V':r'+2\,\mathrm{V}\;\text{ / }\;-2\,\mathrm{V}',
 '[0,2π)':r'[0,2\pi)', '[0,360°)':r'[0,360^{\circ})',
 'LPF{kUcos(ωt+φ)·Vcosωt}=kUVcosφ/2':r'\operatorname{LPF}\{kU\cos(\omega t+\varphi)\,V\cos\omega t\}=\frac{kUV\cos\varphi}{2}',
 'LPF{Ucos(ωt+φ)·sgn(cosωt)}=2Ucosφ/π':r'\operatorname{LPF}\{U\cos(\omega t+\varphi)\operatorname{sgn}(\cos\omega t)\}=\frac{2U\cos\varphi}{\pi}',
 '3/π mV':r'\frac{3}{\pi}\,\mathrm{mV}',
 '-6/π mV':r'-\frac{6}{\pi}\,\mathrm{mV}',
 't=0+':r't=0^+',
 't=2 ms-':r't=(2\,\mathrm{ms})^-',
 't=2 ms+':r't=(2\,\mathrm{ms})^+',
 't=4 ms-':r't=(4\,\mathrm{ms})^-',
}

MATH_LOG=[]
# All remaining Latin/Greek mathematical runs are converted, including in the
# exercise questions, solutions, figure captions, and formula tables.
RUN = re.compile(r'[A-Za-z0-9α-ωΑ-Ω⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ⁻⁺ᵗ₀₁₂₃₄₅₆₇₈₉+−\-*/=<>≈≤≥≪≫→∞×·±∓∥∧¬⊕↑↓°%√∫′.,:;()\[\]{}|^ \t]+')
ACRONYMS = {'AM','FM','PM','PWM','XOR','ROM','ADC','DAC','SAR','CMRR','PSRR','SR','GBP','KCL','PID','PI','CMOS','JFET','LED','MSB','LSB','PDF','Markdown','Sallen-Key','DSB-SC','SK','MFB','LP','HP','BP','BS','AB','RC','A/D','D/A','V/F','F/V','ADC/DAC','R-2R','NG','LM131','A000H'}

def inline(s, math=True):
    s=html.unescape(s)
    s=re.sub(r'<sup>(.*?)</sup>',r'^{\1}',s)
    # Only standalone equations had <sub>; retain support for body notation.
    s=re.sub(r'<sub>(.*?)</sub>',r'\1',s)
    s=s.replace('<br/>','；')
    if not math:return escape(s)
    pieces=re.split(r'(\*\*.*?\*\*)',s)
    if len(pieces)>1:
        return ''.join(r'\textbf{'+inline(p[2:-2])+'}' if p.startswith('**') else inline(p) for p in pieces)
    stash={}
    for key,val in sorted(SPECIAL.items(),key=lambda x:len(x[0]),reverse=True):
        if key in s:
            token=chr(0xE000+len(stash));stash[token]=r'\('+val+r'\)';s=s.replace(key,token)
    def match(m):
        raw=m[0]; lead=raw[:len(raw)-len(raw.lstrip())]; tail=raw[len(raw.rstrip()):]; x=raw.strip()
        if not x:return raw
        if x in ['/', '.md', '.pdf'] or all(y.strip() in ACRONYMS for y in x.split('/')):return escape(raw)
        if x in ACRONYMS or re.fullmatch(r'S\d+(?:-S?\d+)?',x) or re.fullmatch(r'\d{4}(?:-\d{2,4})?',x):return escape(raw)
        if re.fullmatch(r'[A-Za-z]+(?:-[A-Za-z]+)*',x) and len(x)>1 and x not in NAMES and x not in FUNCS:
            # Retain known products, including pure RC products.
            if not re.search(r'(?:[RCKUuvtfi][0-9]|[uURC][a-z]|[α-ω])',x) and x not in ['s','sRC','RC','iT','kUV']:
                return escape(raw)
        if not re.search(r'[A-Za-zα-ωΑ-Ω=<>≈≤≥≪≫→∞×·±∓∥∧¬⊕↑↓°%√∫⁰¹²³⁴⁵⁶⁷⁸⁹ⁿ₀₁₂₃₄₅₆₇₈₉/]',x):return escape(raw)
        # Plain prose abbreviations at the margins are not part of an expression.
        for a in sorted(ACRONYMS,key=len,reverse=True):
            if x.startswith(a+' ') and a not in ['CMRR','NG','SR','RC']:
                return escape(lead+a+' ')+inline(x[len(a)+1:])+escape(tail)
            if x.endswith(' '+a) and a not in ['CMRR','NG','SR','RC']:
                return escape(lead)+inline(x[:-len(a)-1])+escape(' '+a+tail)
        # Commas in the source normally delimit function arguments only. Keep
        # semicolons and terminal sentence punctuation out of math.
        suffix=''
        while x and x[-1] in '.;:/':suffix=x[-1]+suffix;x=x[:-1]
        if not x:return escape(raw)
        tex=mathtex(x)
        MATH_LOG.append({'source':x,'latex':tex})
        return escape(lead)+r'\('+tex+r'\)'+escape(suffix+tail)
    result=[];last=0
    for m in RUN.finditer(s):
        result.append(escape(s[last:m.start()]));result.append(match(m));last=m.end()
    result.append(escape(s[last:]));result=''.join(result)
    for token,val in stash.items():result=result.replace(token,val)
    return result

PREAMBLE = r'''\documentclass[UTF8,a4paper,zihao=5,fontset=windows]{ctexart}
\usepackage[margin=17mm,top=17mm,bottom=17mm,headheight=14pt,headsep=7mm,footskip=8mm]{geometry}
\usepackage{amsmath,amssymb,unicode-math}
\setmainfont{Latin Modern Roman}
\setmathfont{Latin Modern Math}
\newfontfamily\circledfont[BoldFont=SimHei]{SimSun}
\usepackage[table]{xcolor}
\usepackage{graphicx,longtable,array,booktabs,multicol,fancyhdr,needspace,enumitem}
\usepackage[most]{tcolorbox}
\usepackage[unicode,colorlinks=true,linkcolor=teal!70!black,urlcolor=teal!70!black]{hyperref}
\definecolor{navy}{HTML}{18334B}
\definecolor{teal}{HTML}{007E87}
\definecolor{light}{HTML}{EDF4F7}
\definecolor{muted}{HTML}{50616E}
\hypersetup{pdftitle={测控电路考研复习辅导讲义｜LaTeX公式版},pdfauthor={学习辅导},pdfsubject={知识点、例题、练习与解析}}
\pagestyle{fancy}\fancyhf{}
\fancyhead[L]{\small\sffamily\color{muted}测控电路 · 考研复习辅导}
\fancyhead[R]{\small\sffamily\color{muted}LaTeX 公式版}
\fancyfoot[C]{\small\thepage}
\renewcommand{\headrulewidth}{0.3pt}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt plus 1pt minus 1pt}
\linespread{1.18}
\setlength{\emergencystretch}{2em}
\tolerance=2000
\allowdisplaybreaks
\setlength{\abovedisplayskip}{6pt}\setlength{\belowdisplayskip}{6pt}
\newcolumntype{L}[1]{>{\raggedright\arraybackslash}p{#1}}
\newcommand{\topic}[2]{\clearpage\phantomsection\label{topic:#1}\pdfbookmark[1]{#2}{bm:#1}{\LARGE\bfseries\sffamily\color{navy}#2\par}\vspace{2pt}}
\newcommand{\subtopic}[1]{\par\Needspace{4\baselineskip}{\large\bfseries\sffamily\color{teal}#1\par}\nobreak\vspace{1pt}}
\newenvironment{formulabox}{\begin{tcolorbox}[colback=light,colframe=light,boxrule=0pt,arc=2pt,left=5pt,right=5pt,top=3pt,bottom=3pt,before skip=5pt,after skip=7pt]\centering\(\displaystyle\begin{gathered}}{\end{gathered}\)\end{tcolorbox}}
\newcommand{\notebox}[1]{\begin{tcolorbox}[breakable,colback=light,colframe=teal,boxrule=0pt,borderline west={2pt}{0pt}{teal},arc=0pt,left=8pt,right=8pt,top=5pt,bottom=5pt,before skip=7pt,after skip=5pt]\small #1\end{tcolorbox}}
\begin{document}
\color{navy}
'''

def build():
    pages=parse();out=[PREAMBLE];eq_index=0
    for num,p in enumerate(pages,1):
        out.append('% SOURCE TOPIC '+str(num)+' '+p['title'])
        out.append(r'\topic{'+str(num)+'}{'+inline(p['title'])+'}')
        out.append(r'{\small\sffamily\color{teal}'+escape(p['chapter'])+r'\par}')
        if p['source']:out.append(r'{\footnotesize\color{muted}资料依据：'+escape(p['source'])+r'\par}')
        for kind,val in p['blocks']:
            if kind=='p':out.append(inline(val)+r'\par')
            elif kind=='h':out.append(r'\subtopic{'+inline(val)+'}')
            elif kind=='note':
                if '本页 abs(x)' in val:
                    val='绝对值统一用数学竖线表示。普通 AM 的包络检波还需 m≤1 与合适的 RC；DSB-SC 不应据此直接作包络恢复。'
                out.append(r'\notebox{'+inline(val)+'}')
            elif kind=='eq':
                assert eq_index<len(DISPLAY),(num,val)
                out.append(r'\begin{formulabox}'+DISPLAY[eq_index]+r'\end{formulabox}')
                eq_index+=1
            elif kind=='table':
                n=len(val[0]);widths=([0.24,0.76] if num in [65,66] else [0.29,0.71]) if n==2 else [0.29,0.355,0.355]
                if num in [68,69]:widths=[0.17,0.83]
                spec='@{}'+r'@{\hspace{9pt}}'.join('L{'+f'{w:.3f}\\dimexpr\\linewidth-{9*(n-1)}pt\\relax'+'}' for w in widths)+'@{}'
                out.append(r'\begingroup\fontsize{9.8pt}{14pt}\selectfont\everymath{\displaystyle}\renewcommand{\arraystretch}{1.28}\setlength{\tabcolsep}{0pt}')
                out.append(r'\begin{longtable}{'+spec+'}')
                out.append(r'\rowcolor{light}'+ ' & '.join(r'\textbf{'+inline(x)+'}' for x in val[0])+r'\\\toprule\endhead')
                for row in val[1:]:
                    assert len(row)==n,(num,row)
                    out.append(r'\noalign{\vskip 3pt}'+' & '.join(inline(x,math=num not in [68,69]) for x in row)+r'\\[5pt]\hline')
                out.append(r'\end{longtable}\endgroup')
            elif kind in ['fig','plot']:
                parts=val.split('|');asset=parts[0]
                if kind=='fig':
                    width,height=float(parts[1]),float(parts[2]);cap=parts[3]
                    path=(WORK/'book_assets'/f'{asset}.png').as_posix()
                else:
                    width,height=507.0,float(parts[1]);cap=parts[2]
                    path=(BUILD/f'{asset}.pdf').as_posix()
                out.append(r'\par\begin{center}\includegraphics[width='+str(min(width,495))+r'pt,height='+str(height)+r'pt,keepaspectratio]{'+path+'}'+r'\par\vspace{3pt}{\footnotesize\color{muted}'+inline(cap)+r'}\end{center}')
            elif kind=='toc':
                out.append(r'{\small\setlength{\columnsep}{18pt}\begin{multicols}{2}\setlength{\parskip}{2pt}')
                for j,x in enumerate(pages[2:],3):
                    title=x['title']
                    out.append(r'\noindent\hyperref[topic:'+str(j)+']{'+escape(title)+r'\nobreak\dotfill\pageref*{topic:'+str(j)+r'}}\par')
                out.append(r'\end{multicols}}')
    assert eq_index==len(DISPLAY),(eq_index,len(DISPLAY))
    out.append(r'\end{document}')
    tex='\n\n'.join(out)
    # Greek unit symbols must use the math font, not the Latin text font.
    tex=re.sub(r'\\mathrm\{([kM]?)\\Omega\s*\}',lambda m:(r'\mathrm{'+m[1]+'}' if m[1] else '')+r'\symup{\Omega}',tex)
    tex=re.sub(r'\\mathrm\{\\mu\s*([A-Za-z]+)\}',lambda m:r'\symup{\mu}\mathrm{'+m[1]+'}',tex)
    (BUILD/'guide.tex').write_text(tex,encoding='utf-8')
    (BUILD/'math_conversion.json').write_text(json.dumps(MATH_LOG,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'topics':len(pages),'display_equations':eq_index,'inline_occurrences':len(MATH_LOG),'tex':str(BUILD/'guide.tex')},ensure_ascii=False))

if __name__=='__main__':build()
