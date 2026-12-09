"""Structured dataset of all 46 curated questions (covering 100% of 2018-2026 72 questions) for 806B 测控电路."""

CHAPTERS = [
    (3, "第 3 章　信号放大电路", "含第 2 章运放静态/动态限制交叉考点"),
    (4, "第 4 章　信号调制解调电路", "含相敏检波、精密整流、包络检波与鉴相电路"),
    (5, "第 5 章　信号分离电路", "含 VCVS / MFB 二阶有源低通与高通滤波器"),
    (6, "第 6 章　信号运算电路", "含加减法设计、积分、微分与比例积分（PI）电路"),
    (7, "第 7 章　信号转换电路", "含 V/f 与 f/V 转换、电压比较器硬件设计、DAC 与 ADC"),
    (8, "第 8 章　细分与辨向电路", "含微机量化细分、电阻链倍频与单稳态四细分辨向"),
]

# Image spec: (filename, caption_or_empty, width_md, max_h_tex, pair_group_optional)
# Questions list: list of (tag_or_none, text)

QUESTIONS = [
    # =========================================================================
    # 第 3 章  信号放大电路（18 题 -> 11 题）
    # =========================================================================
    {
        "id": "3-1",
        "chapter": 3,
        "title": "双运放同相串联型差动放大电路",
        "sources": ["2020-1", "2025-1", "2026-1"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第三章-第一部分》P14",
        "stem": (
            "如图所示为双运放同相串联结构型差动放大电路（运放 $N_1$、$N_2$ 为理想运放，"
            "输入端分别为 $u_{i1}$、$u_{i2}$，电阻链自下而上依次为 $R_1, R_2, R_3, R_4$，总输出为 $u_o$）。"
        ),
        "images": [
            {"file": "3-1.png", "caption": "", "width_md": "56%", "max_h_tex": "0.26\\textheight"},
        ],
        "questions": [
            (
                "[2020-1]",
                "推导总输出电压 $u_o$（原题图中记作 $u_{o1}$）与输入电压 $u_{i1}$、$u_{i2}$ 之间的关系；"
                "设共模输入电压 $u_{ic}=(u_{i1}+u_{i2})/2$，为获得零共模增益，$R_1$、$R_2$、$R_3$、$R_4$ 应满足什么关系？",
            ),
            (
                "[2025-1]",
                "若取 $R_1=R_4=40\\,\\text{k}\\Omega$，$R_2=R_3=20\\,\\text{k}\\Omega$"
                "（原题中 $v_1$ 接 $A_1$ 同相端对应 $u_{i1}$，$v_2$ 接 $A_2$ 同相端对应 $u_{i2}$，总输出记作 $v_o$）："
                "（a）求输出电压 $v_o$ 的表达式；（b）求差模增益和共模增益；（c）若 $R_1$ 存在电阻失配量 $\\delta R$，求此时的 $\\mathrm{CMRR}$。",
            ),
            (
                "[2026-1]",
                "设差模输入 $u_{id}=u_{i2}-u_{i1}$、共模输入 $u_{ic}=(u_{i1}+u_{i2})/2$，"
                "求一般表达式下的共模放大倍数和差模放大倍数；若设 $R_1=R_2=R_3=R$，$R_4=R(1+\\delta)$"
                "（原题中记作 $r_1\\sim r_4$），求共模抑制比 $\\mathrm{CMRR}$，并求使其不低于 $100\\,\\text{dB}$ 的 $\\delta$ 范围。",
            ),
        ],
        "param_variants": None,
        "errata": (
            "2026 原回忆版误称“同向并联型”且末问漏印“的 $\\delta$”（已补正）；"
            "2025 原扫描答案将输出极性写反（依图应为 $v_o=3v_2-3v_1$）且 $\\mathrm{CMRR}$ 漏绝对值；"
            "2026 原答案分子系数误写为 $12$（应为 $1/2$）且未取双侧绝对值界。"
        ),
    },
    {
        "id": "3-2",
        "chapter": 3,
        "title": "基本差动放大电路（$K_d$、$K_c$ 与 $\\mathrm{CMRR}$）",
        "sources": ["2018-1", "2021-1"],
        "merge_type": "去重精选",
        "table_type": "去重",
        "courseware": "《第三章-第一部分》P8–9",
        "stem": "如图所示为基本差动放大电路（假定运放为理想运放）。",
        "images": [
            {"file": "3-2.png", "caption": "", "width_md": "58%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            (None, "求图示电路的差模增益 $K_d$、共模增益 $K_c$ 和共模抑制比 $\\mathrm{CMRR}$。"),
        ],
        "param_variants": None,
        "errata": "共模抑制比 $\\mathrm{CMRR}=|K_d/K_c|$ 需加绝对值以兼容电阻任意方向失配。",
    },
    {
        "id": "3-3",
        "chapter": 3,
        "title": "双运放反相串联型差动放大电路（电阻失配与 $\\mathrm{CMRR}$）",
        "sources": ["2022-7", "2024-1"],
        "merge_type": "去重精选",
        "table_type": "去重",
        "courseware": "《第三章-第一部分》P13–14",
        "stem": (
            "如图所示为双运放反相串联型高共模抑制比放大电路。两输入端满足\n"
            "$$u_{i1}=u_{ic}+0.5u_{id},\\qquad u_{i2}=u_{ic}-0.5u_{id}$$\n"
            "给定 $R_1=(1-\\varepsilon)\\,\\text{k}\\Omega$，$R_2=10(1+\\varepsilon)\\,\\text{k}\\Omega$，"
            "$R_4=10(1-\\varepsilon)\\,\\text{k}\\Omega$，$R_5=(1+\\varepsilon)\\,\\text{k}\\Omega$，$R_6=100\\,\\text{k}\\Omega$。"
            "假设运放输入失调电流和输入偏置电流均为 $0$，且电路的两个输入端接共模电压 $u_{ic}=1\\,\\text{V}$。"
        ),
        "images": [
            {"file": "3-3.png", "caption": "", "width_md": "68%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "当 $\\varepsilon=0$，且运放自身 $\\mathrm{CMRR}=\\infty$ 时，求电路的差模增益。"),
            (None, "当 $\\varepsilon=0.01$ 时，求共模输出电压、共模增益与共模抑制比。"),
        ],
        "param_variants": None,
        "errata": (
            "原汇编参考答案直接按截断近似给出 $K_c\\approx 0.4$、$\\mathrm{CMRR}\\approx 250$；"
            "将 $\\varepsilon=0.01$ 严格代入精确式 $K_c=\\frac{400\\varepsilon}{(1-\\varepsilon)^2(1+\\varepsilon)}$ 得 $K_c\\approx 0.4040$、$K_d\\approx 100.02$、$\\mathrm{CMRR}\\approx 247.6$。"
        ),
    },
    {
        "id": "3-4",
        "chapter": 3,
        "title": "三运放仪用放大电路（两级增益与非理想 $\\mathrm{CMRR}$）",
        "sources": ["2019-3", "2023-1"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第三章-第一部分》P15–17, P20",
        "stem": (
            "如图所示为三运放高共模抑制比仪用放大电路，$N_1$、$N_2$ 构成输入级（第一级），"
            "$N_3$ 构成输出级（第二级）。"
        ),
        "images": [
            {"file": "3-4.png", "caption": "", "width_md": "70%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (
                "[2019-3]",
                "输入级和输出级各有什么作用？对输入级运放 $N_1$、$N_2$ 有什么要求？",
            ),
            (
                "[2019-3]",
                "在理想条件下（$R_3=R_4$，$R_5=R_6$），求 $u_{o1}$、$u_{o2}$ 与 $u_{i1}$、$u_{i2}$ 的关系，"
                "进一步求 $u_o$ 与 $u_{i1}$、$u_{i2}$ 的关系及整个电路的差模增益。",
            ),
            (
                "[2023-1]",
                "电阻 $R_1$、$R_2$ 对第一级共模抑制比有无影响？第一级的共模抑制比由什么决定？",
            ),
            (
                "[2023-1]",
                "求仅由电阻失配造成的第二级共模抑制比，以及电阻不匹配且运放不理想情况下的第二级共模抑制比。",
            ),
            (
                "[2023-1]",
                "求电阻不匹配且运放不理想情况下电路的总共模抑制比，并说明它与第一级共模抑制比、电阻失配是否有关。",
            ),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "3-5",
        "chapter": 3,
        "title": "自举组合高输入阻抗电路",
        "sources": ["2018-2", "2019-1"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第三章-第一部分》P7",
        "stem": "分析如图所示自举组合电路。",
        "images": [
            {"file": "3-5.png", "caption": "", "width_md": "58%", "max_h_tex": "0.26\\textheight"},
        ],
        "questions": [
            ("[2019-1]", "写出该电路的名称，并分析电路的高输入阻抗功能是如何实现的（$R_1$、$R_2$ 应满足什么条件）？"),
            ("[2018-2]", "推导出输入电阻 $R_i$ 的表达式。"),
            ("[2018-2]", "当 $R_1=R_2$ 时，求输入电阻 $R_i$。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "3-6",
        "chapter": 3,
        "title": "ICL7650 斩波稳零集成运放电路",
        "sources": ["2021-2", "2025-2"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第三章-第二部分》P7–8",
        "stem": "如图所示为 ICL7650 斩波稳零集成运算放大器原理图。",
        "images": [
            {"file": "3-6.png", "caption": "", "width_md": "74%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            ("[2021-2][2025-2]", "时钟为高电平时，电路处于什么状态？求出此时的 $U_{o2}$。"),
            (
                "[2021-2][2025-2]",
                "时钟为低电平时，电路处于什么状态？求出此时的 $U_{o1}$、$U_{o2}$ 及总输出 $U_{o3}$"
                "（注：`2025-2` 原题记为 $U_{o1}, U_{o3}$，其中 $U_{o1}$ 指未代入 $U_{o2}$ 前的主运放输出表达，$U_{o3}$ 指代入 $U_{o2}\\approx K_2 U_i$ 后的总输出表达）。",
            ),
            ("[2025-2]", "怎样提高该电路的开环增益？"),
            ("[2021-2][2025-2]", "分析该电路如何降低放大器输入失调电压造成的漂移，并提高输入共模抑制比？"),
        ],
        "param_variants": None,
        "errata": (
            "2025 原扫描答案在第 1 问未移项解出 $U_{o2}=U_{C2}=\\frac{K_2U_{os2}+K_{c2}U_c}{1+K'_2}$，"
            "且第 4 问折算共模误差时漏写分母 $K_2$ 并遗漏辅助级残余项。"
        ),
    },
    {
        "id": "3-7",
        "chapter": 3,
        "title": "交流自举高输入阻抗三图对比与偏置电阻（交叉第 2 章静态限制）",
        "sources": ["2026-2"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第三章-第一部分》P6, P21 +《第二章2 静态限制》P9–10",
        "stem": "如图所示为三种自举式高输入阻抗交流放大电路（跨章节交叉考查第 2 章运放输入偏置电流静态限制）。",
        "images": [
            {"file": "3-7.png", "caption": "", "width_md": "82%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            (None, "求图 1 的输入阻抗。"),
            (None, "说明图 2、图 3 提高输入阻抗的原理（可结合复频域阻抗表达式说明）。"),
            (None, "若要消除（抵消）直流失调的影响，对平衡电阻 $R_3$ 有什么要求？"),
        ],
        "param_variants": None,
        "errata": (
            "原回忆版缺失图 1（已依修正版补全）；第 3 问原题问“消除失调电压的影响”存在概念偏差，"
            "实质上 $R_3$（图 1 取 $R_1$，图 2/3 取 $R_1+R_2$）仅能平衡两输入端直流电阻以抵消输入偏置电流 $I_B$ 造成的附加压降，不能消除运放固有的输入失调电压 $U_{os}$ 与失调电流 $I_{os}$。"
        ),
    },
    {
        "id": "3-8",
        "chapter": 3,
        "title": "差动放大输入阻抗与闭环带宽 $f_t$（交叉第 2 章动态限制）",
        "sources": ["2020-2"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第三章-第一部分》P11–12 +《第二章运放动态限制3》P6–8",
        "stem": "如图所示电路（图中 $R_2=R(1+\\delta)$，跨章节交叉考查第 2 章运放闭环带宽）。",
        "images": [
            {"file": "3-8.png", "caption": "", "width_md": "56%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "求电路的共模输入阻抗和差模输入阻抗。"),
            (None, "当 $R_1=R_3$、$R_3=R$（按图示 $R_2=R(1+\\delta)$）时，求 $U_o$ 和 $U_o/\\delta$。"),
            (None, "放大器的单位增益频率为 $f_t$，在（2）的条件下，求该电路的实际带宽。"),
        ],
        "param_variants": None,
        "errata": (
            "老答案第 3 问按信号增益 $A=|U_o/u|$ 套用 $f_t/A$ 存在概念错误；"
            "闭环带宽由噪声增益（反馈系数倒数 $1/\\beta$）决定，正确应为 $f_B=\\beta f_t=\\frac{R_1}{R_1+R_2}f_t=\\frac{1}{2+\\delta}f_t$。"
        ),
    },
    {
        "id": "3-9",
        "chapter": 3,
        "title": "通用四运放自动调零放大电路",
        "sources": ["2024-2"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第三章-第二部分》P3–5",
        "stem": "如图所示为自动调零运算放大器原理电路。",
        "images": [
            {"file": "3-9.png", "caption": "", "width_md": "62%", "max_h_tex": "0.26\\textheight"},
        ],
        "questions": [
            (None, "说明四个运算放大器（$N_1\\sim N_4$）各自的作用。"),
            (None, "画出当 $N_3$ 输出高电平时的等效电路图，并求电容 $C_1$ 的电压 $U_{c1}$。"),
            (None, "画出当 $N_3$ 输出低电平时的等效电路图，并求总输出电压 $U_o$。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "3-10",
        "chapter": 3,
        "title": "反相电桥放大电路（浮置电源单端输入）",
        "sources": ["2022-1"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第三章-第二部分》P10–11",
        "stem": "如图所示为反相电桥放大电路（电源 $u$ 浮置）。",
        "images": [
            {"file": "3-10.png", "caption": "", "width_md": "64%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "求电桥的开路输出电压 $u_{ab}$。"),
            (None, "当 $Z_1=Z_2=Z_4=R$、$Z_3=R(1+\\delta)$ 时，求电路输出电压 $u_o$。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "3-11",
        "chapter": 3,
        "title": "同相电桥放大电路（非线性特性分析）",
        "sources": ["2023-2"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第三章-第二部分》P10–12",
        "stem": "如图所示为同相输入电桥放大电路。",
        "images": [
            {"file": "3-11.png", "caption": "", "width_md": "64%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "求输出电压 $u_o$ 的表达式。"),
            (None, "分析 $u_o$ 与桥臂电阻是否有关？$R$ 对电路增益是否有影响？"),
            (None, "若设 $\\Delta R=\\delta R$，判断 $u_o$ 与 $\\delta$ 是否呈线性关系。"),
        ],
        "param_variants": None,
        "errata": None,
    },

    # =========================================================================
    # 第 4 章  信号调制解调电路（10 题 -> 9 题）
    # =========================================================================
    {
        "id": "4-1",
        "chapter": 4,
        "title": "高输入阻抗全波线性整流电路（含二极管反向变式）",
        "sources": ["2019-4", "2024-5"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第四章1》P16–17",
        "stem": "如图所示为高输入阻抗线性整流电路。",
        "images": [
            {"file": "4-1-1.png", "caption": "电路原理图", "width_md": "56%", "max_h_tex": "0.17\\textheight"},
            {"file": "4-1-2.png", "caption": "输入信号 $u_s$ 波形（供第 3 问）", "width_md": "38%", "max_h_tex": "0.14\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            ("[2019-4]", "写出电路名称与电路功能，并简要说明电路功能是如何实现的。"),
            ("[2019-4][2024-5]", "分别在 $u_s>0$ 与 $u_s<0$ 时，判断二极管 $\\mathrm{VD}_1$、$\\mathrm{VD}_2$ 的导通与截止状态，画出等效电路图，并求输出 $U_o$ 的表达式。"),
            ("[2019-4]", "输入信号 $u_s$ 的波形如图所示，试画出输出 $U_o$ 的波形。"),
            ("[2024-5]", "若将电路中两个二极管 $\\mathrm{VD}_1$、$\\mathrm{VD}_2$ 的方向同时改为相反方向，求此时电路的输出 $U_o$。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "4-2",
        "chapter": 4,
        "title": "开关式全波相敏检波电路（双开关基本型）",
        "sources": ["2018-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P22–23, P34",
        "stem": "如图所示电路中，电阻满足 $R_1=R_2=R_3=R_4=R_5=R_6/2$。",
        "images": [
            {"file": "4-2-1.png", "caption": "电路图", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
            {"file": "4-2-2.png", "caption": "输入与参考波形", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "已知 $u_s$ 和 $U_c$ 波形如图所示，求 $u_o$ 的表达式并画出波形。"),
            (None, "说出该电路的名称和功能。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "4-3",
        "chapter": 4,
        "title": "单开关与双开关全波相敏检波对比",
        "sources": ["2022-4"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P22–23, P34",
        "stem": "如图所示两个电路，其中图 b 满足 $R_1=R_2=R_3=R_4=R_5=R_6/2$。",
        "images": [
            {"file": "4-3.png", "caption": "", "width_md": "74%", "max_h_tex": "0.31\\textheight"},
        ],
        "questions": [
            (None, "判断图 a 和图 b 分别为包络检波还是相敏检波，半波检波还是全波检波。"),
            (None, "分别求出两个电路的 $u_o$ 表达式。"),
            (None, "根据所给波形，分别画出两个电路对应的 $u_o$ 波形。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "4-4",
        "chapter": 4,
        "title": "精密整流型相敏检波电路（含电容滤波与二极管替代）",
        "sources": ["2023-5"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P25–27",
        "stem": "分析如图所示检波电路。",
        "images": [
            {"file": "4-4-1.png", "caption": "电路图", "width_md": "58%", "max_h_tex": "0.23\\textheight"},
            {"file": "4-4-2.png", "caption": "输入与参考波形", "width_md": "32%", "max_h_tex": "0.23\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "写出该电路的名称。"),
            (None, "不考虑电容 $C$ 时，求输出电压 $u_o$ 的表达式。"),
            (None, "$U_c$ 与 $u_s$ 波形如图所示，画出此时 $u_A$ 的波形，以及不考虑电容 $C$、考虑电容 $C$ 时的 $u_o$ 波形。"),
            (None, "将 $V_1$、$V_2$ 替换成二极管后是什么电路？分析这种电路相对于原电路的局限性。"),
        ],
        "param_variants": None,
        "errata": "原汇编卷末两小问均印作“（3）”且“相对于”误印为“相当于”，此处已修正编号与措辞。",
    },
    {
        "id": "4-5",
        "chapter": 4,
        "title": "精密检波与精密整流型相敏检波双图对比",
        "sources": ["2020-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P14–15, P25–27",
        "stem": "分析如图所示两个检波电路。",
        "images": [
            {"file": "4-5-1.png", "caption": "电路一", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
            {"file": "4-5-2.png", "caption": "电路二", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "写出两个电路各自的名称和功能。"),
            (None, "求两个电路的输出 $u_o$ 表达式。"),
            (None, "哪个电路的抗干扰能力更强？简要解释原因。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "4-6",
        "chapter": 4,
        "title": "开关式与精密整流型相敏检波综合对比",
        "sources": ["2025-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P22–27, P34",
        "stem": (
            "如图所示两套相敏检波电路及对应波形。标准匹配条件：图（a）取 $R_1=R_2=R_3=R_4=R_5=R_6/2$；"
            "图（c）取 $R_1=R_2$、$R'_3=2R_3$。"
        ),
        "images": [
            {"file": "4-6-1.png", "caption": "", "width_md": "42%", "max_h_tex": "0.28\\textheight"},
            {"file": "4-6-2.png", "caption": "", "width_md": "53%", "max_h_tex": "0.28\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "求图（a）的 $u_o$，并根据图（b）画出 $u_o$ 的波形图。"),
            (None, "求图（c）的 $u_o$，并根据图（d）画出 $u_o$ 的波形图。"),
            (None, "与图（c）相比，图（a）有什么缺点？"),
            (None, "相敏检波电路与包络检波电路相比有什么好处？"),
        ],
        "param_variants": None,
        "errata": (
            "原扫描卷漏写两组电阻匹配条件且图（c）底线多印一处 $R_3$、右端 $u_o$ 轻微裁切（已按修正版补全）；"
            "作答图（d）时须注意 $u_s$ 与 $u_c$ 相位正交且需计入电容 $C$ 的一阶低通滤波作用，均值为 $0$。"
        ),
    },
    {
        "id": "4-7",
        "chapter": 4,
        "title": "桥式全波线性精密整流电路",
        "sources": ["2021-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P16",
        "stem": "分析如图所示检波电路。",
        "images": [
            {"file": "4-7.png", "caption": "", "width_md": "48%", "max_h_tex": "0.26\\textheight"},
        ],
        "questions": [
            (None, "如图所示为相敏检波电路还是包络检波电路？（或写出该电路名称）"),
            (None, "$u_s>0$ 和 $u_s<0$ 时，四个二极管导通和截止情况分别为什么？$u_o$ 是多少？"),
            (None, "$N_1$、$N_2$ 分别构成什么电路？"),
            (None, "若 $u_s$ 为正弦波，画出 $u_1$、$u_2$、$u_o$ 的波形。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "4-8",
        "chapter": 4,
        "title": "二极管包络检波电路时间常数设计",
        "sources": ["2018-4"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章1》P13, P33",
        "stem": "如图所示为二极管包络检波电路，载波频率为 $100\\,\\text{kHz}$，调制频率为 $1\\,\\text{kHz}$。",
        "images": [
            {"file": "4-8.png", "caption": "", "width_md": "68%", "max_h_tex": "0.23\\textheight"},
        ],
        "questions": [
            (None, "求滤波电容 $C_2$ 的大小范围。"),
        ],
        "param_variants": None,
        "errata": "原题“载波”误印作“截波”；时间常数需同时满足滤除载波与防止惰性失真（对角切割失真）：$\\frac{1}{\\omega_c}\\ll R_L C_2\\ll\\frac{1}{\\Omega}$。",
    },
    {
        "id": "4-9",
        "chapter": 4,
        "title": "相加式等幅鉴相电路",
        "sources": ["2026-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第四章2》P15, P19",
        "stem": (
            "如图所示为鉴相电路，$u_{s1}=u_{s2}=u_s$，$T_2$ 次级参考电压 $u'_c$ 与输入信号 $u_s$ 的幅值分别为 $U'_{cm}$、$U_{sm}$。"
        ),
        "images": [
            {"file": "4-9.png", "caption": "", "width_md": "52%", "max_h_tex": "0.27\\textheight"},
        ],
        "questions": [
            (None, "求 $u_{ad}$、$u_{bd}$ 关于 $u_s$、$u'_c$ 的瞬时表达式，并求各自的幅值表达式。"),
            (None, "要实现鉴相，$U'_{cm}$、$U_{sm}$ 应满足什么条件？若整流器的整流系数为 $k$，推导 $u_o$ 的表达式，并给出可鉴别的相位范围。"),
        ],
        "param_variants": None,
        "errata": (
            "原回忆版误将“整流器的整流系数”印作“分流器的电流系数”（已修正）；"
            "原回忆版参考答案整题错抄成了调幅解调，正确应由相量余弦定理与等幅条件 $U'_{cm}=U_{sm}$ 推导，无歧义单调鉴相范围为 $[0,\\pi]$（跨度 $\\pi$）。"
        ),
    },

    # =========================================================================
    # 第 5 章  信号分离电路（9 题 -> 5 题）
    # =========================================================================
    {
        "id": "5-1",
        "chapter": 5,
        "title": "压控电压源（VCVS）二阶低通滤波器综合母题",
        "sources": ["2018-5", "2019-5", "2021-4", "2022-3", "2026-4"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第五章》P18–26, P38",
        "stem": "如图所示为二阶有源滤波电路。",
        "images": [
            {"file": "5-1.png", "caption": "", "width_md": "58%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            ("[2021-4][2026-4]", "写出图示滤波器的具体名称（是压控电压源型还是无限增益多路反馈型？），并指出其阶数。"),
            ("[2018-5][2021-4]", "推导一般参数（$R_1, R_2, C_1, C_2, R, R_0$）下的传递函数 $H(s)$、固有频率 $f_0$ 和品质因数 $Q$。"),
            ("[2019-5]", "若取等阻等容 $R_1=R_2=R$、$C_1=C_2=C$，求传递函数 $H(s)$、固有频率 $f_0$ 和阻尼系数 $\\alpha$。"),
            ("[2022-3]", "若取 $R_1=R_2=15.9\\,\\text{k}\\Omega$，$R=10\\,\\text{k}\\Omega$，$R_0=5.9\\,\\text{k}\\Omega$，$C_1=C_2=1\\,\\mu\\text{F}$，代入计算其传递函数、品质因数 $Q$ 和固有频率 $f_0$。"),
            ("[2026-4]", "（a）要使通带内的幅频特性平坦，应选用什么逼近方法？（b）该电路的增益有什么特点？增益过大会怎样？（c）求转折角频率（说明一般特征角频率 $\\omega_0$ 与 $-3\\,\\text{dB}$ 转折角频率的关系）。"),
        ],
        "param_variants": None,
        "errata": (
            "2019 原题“固定频率”系“固有频率”笔误；"
            "2026 原答案传递函数分母存在笔误，稳定条件须满足 $K_f<1+\\frac{C_2}{C_1}(1+\\frac{R_2}{R_1})$（等阻等容时 $K_f<3$），"
            "且仅在巴特沃斯逼近（$Q=\\sqrt{2}/2$）时 $-3\\,\\text{dB}$ 转折角频率才等于 $\\omega_0$。"
        ),
    },
    {
        "id": "5-2",
        "chapter": 5,
        "title": "二阶有源滤波器通用五导纳结构选型",
        "sources": ["2020-4"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第五章》P25–27",
        "stem": "根据如图所示的通用二阶有源滤波电路和幅频特性曲线回答下列问题。",
        "images": [
            {"file": "5-2-1.png", "caption": "通用五导纳电路", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
            {"file": "5-2-2.png", "caption": "幅频特性曲线", "width_md": "42%", "max_h_tex": "0.20\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "图示为压控电压源型滤波器还是多路反馈型滤波器？"),
            (None, "根据幅频特性曲线，判断图示为低通滤波器还是高通滤波器？"),
            (None, "现给阻值为 $R$ 的电阻 $3$ 个、阻值为 $R_0$ 的电阻 $1$ 个、电容值为 $C$ 的电容 $2$ 个，支路 $Y_1\\sim Y_5$（以及内部 $R, R_0$）应如何配置？"),
        ],
        "param_variants": None,
        "errata": "注意审图：图中运放框内已有比例反馈电阻 $R, R_0$，前向五导纳实现低通时 $Y_1, Y_2$ 选 $R$，$Y_3, Y_5$ 选 $C$，$Y_4$ 开路（剩余 1 只 $R$ 与 $R_0$ 即构成虚线框内放大支路）。",
    },
    {
        "id": "5-3",
        "chapter": 5,
        "title": "给定 $Q, f_0$ 指标正向设计二阶低通滤波器",
        "sources": ["2024-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第五章》P25–29, P35, P38",
        "stem": "设计一个二阶低通滤波器，要求品质因数 $Q=0.707$，固有频率 $f_c=f_0=500\\,\\text{Hz}$。",
        "images": [],
        "questions": [
            (None, "写出二阶低通滤波器一般形式的传递函数。"),
            (None, "画出所设计的滤波电路原理图。"),
            (None, "若电路中所有电阻均取 $50\\,\\text{k}\\Omega$，求电路中各电容的大小。"),
        ],
        "param_variants": None,
        "errata": "当所有电阻均相等（$R_1=R_2=R=R_0=50\\,\\text{k}\\Omega$）时，若选等容（$C_1=C_2$）结构则 $K_p=2$ 对应 $\\alpha=1, Q=1\\ne 0.707$；必须令电容不等值（如 $C_1/C_2=2Q^2$ 或按 $\\alpha=2\\sqrt{C_2/C_1}-\\sqrt{C_1/C_2}=\\sqrt{2}$）反求 $C_1, C_2$。",
    },
    {
        "id": "5-4",
        "chapter": 5,
        "title": "压控电压源（VCVS）单位增益二阶高通滤波器设计",
        "sources": ["2025-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第五章》P27",
        "stem": "设计一个单位增益（$K_f=1$）的压控电压源（VCVS）二阶高通滤波器（画出电路原理图并推导）。",
        "images": [],
        "questions": [
            (None, "写出该滤波器的传递函数。"),
            (None, "求特征角频率 $\\omega_0$ 以及相应元器件参数之间的关系。"),
        ],
        "param_variants": None,
        "errata": "2025 原扫描答案代入 $K_f=1$ 后仍错误残留一次项，且将 $\\omega_0$ 分母中的 $C_1C_2$ 误写为 $C_1C_1$；正确式为 $\\omega_0=1/\\sqrt{R_1R_2C_1C_2}$，$Q=\\frac{\\sqrt{R_2C_1C_2}}{\\sqrt{R_1}(C_1+C_2)}$。",
    },
    {
        "id": "5-5",
        "chapter": 5,
        "title": "无限增益多路反馈（MFB）二阶低通滤波器",
        "sources": ["2023-3"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第五章》P31–34, P38",
        "stem": "分析如图所示滤波电路。",
        "images": [
            {"file": "5-5.png", "caption": "", "width_md": "58%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            (None, "判断该滤波器的具体类型（拓扑与滤波特性）及阶数。"),
            (None, "求电路的传递函数。"),
            (None, "求电路的固有频率 $f_0$、品质因数 $Q$ 与通带增益 $K_p$。"),
        ],
        "param_variants": None,
        "errata": "MFB 二阶低通为反相结构，通带增益为负值：$K_p=-R_3/R_1$。",
    },

    # =========================================================================
    # 第 6 章  信号运算电路（10 题 -> 6 题）
    # =========================================================================
    {
        "id": "6-1",
        "chapter": 6,
        "title": "运放加减法混合运算电路设计（双输入 $\\to$ 三输入配平）",
        "sources": ["2020-5", "2021-8", "2022-8", "2025-7"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第六章》P3–6, P19–20",
        "stem": "利用理想运算放大器和电阻，按以下各年份指标设计加减法混合运算电路（画出电路原理图并给出电阻选值或比例关系）。",
        "images": [],
        "questions": [
            ("[2020-5]", "现有若干理想运算放大器以及 $10\\,\\text{k}\\Omega$、$20\\,\\text{k}\\Omega$ 两种定值电阻，试设计一个减法运算电路，满足 $u_o=u_{i1}-u_{i2}$，画出电路原理图并说明选定电阻大小。"),
            ("[2022-8]", "用运放和电阻设计一个电路，使输出满足 $u_o=4u_{i3}-0.5u_{i2}-3u_{i1}$。"),
            ("[2021-8]", "用运放和电阻设计一个电路，使输出满足 $u_o=6u_{i3}-0.5u_{i2}-4u_{i1}$。"),
            ("[2025-7]", "用若干放大器和电阻设计一个减法电路，使输出满足 $u_o=10u_{i3}-0.5u_{i2}-2u_{i1}$，给出相应的电阻比例关系。"),
        ],
        "param_variants": None,
        "errata": (
            "单运放实现多输入加减法时，须先比较正输入总系数与“$1+$ 负输入系数和”的大小："
            "`2021-8`（$6 > 1+4+0.5=5.5$）与 `2025-7`（$10 > 1+2+0.5=3.5$）均须在反相端对地补接平衡电阻 $R_Y$。"
            "2025 原扫描答案把 $Z=10-2-0.5-1$ 误算成 $3.5$（正确应为 $Z=R_F/R_Y=6.5$，即 $R_Y=\\frac{2}{13}R_F$，直流平衡电阻 $R_1=\\frac{1}{10}R_F$）。"
        ),
    },
    {
        "id": "6-2",
        "chapter": 6,
        "title": "比例积分（PI）电路方波响应波形",
        "sources": ["2018-8", "2022-2"],
        "merge_type": "去重精选",
        "table_type": "去重",
        "courseware": "《第六章》P8",
        "stem": (
            "如图所示比例积分（PI）电路，$u_i$ 为占空比 $1:1$ 的方波信号，幅值为 $\\pm 2\\,\\text{V}$，"
            "周期为 $10\\,\\text{ms}$。设 $t=0$ 时电容初始电压为 $0$，$R_1=R_2=5\\,\\text{k}\\Omega$，$C=1\\,\\mu\\text{F}$。"
        ),
        "images": [
            {"file": "6-2-1.png", "caption": "电路图", "width_md": "48%", "max_h_tex": "0.22\\textheight"},
            {"file": "6-2-2.png", "caption": "输入方波 $u_i$", "width_md": "42%", "max_h_tex": "0.20\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "求输出电压 $u_o$ 的波形图（标明各跳变点及峰谷关键电平）。"),
        ],
        "param_variants": "`[2018-8]` 方波周期改为 $20\\,\\text{ms}$，电阻改为 $R_1=R_2=10\\,\\text{k}\\Omega$，其余条件相同（计算得每半周比例跳变及积分斜坡绝对幅值均与 `2022-2` 相同）。",
        "errata": None,
    },
    {
        "id": "6-3",
        "chapter": 6,
        "title": "基本积分与比例积分（PI）电路双图对比",
        "sources": ["2024-4"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第六章》P7–9",
        "stem": "分析如图所示的两个积分电路（图 1 为基本积分电路，图 2 为比例积分电路）。",
        "images": [
            {"file": "6-3-1.png", "caption": "图 1", "width_md": "44%", "max_h_tex": "0.21\\textheight"},
            {"file": "6-3-2.png", "caption": "图 2", "width_md": "44%", "max_h_tex": "0.21\\textheight"},
        ],
        "pair_images": True,
        "questions": [
            (None, "求两个电路的传递函数。"),
            (None, "求两个电路输出电压 $U_o$ 的时域（或复频域）表达式。"),
            (None, "说明图 2 中电阻 $R_2$ 的作用。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "6-4",
        "chapter": 6,
        "title": "基本微分与积分识别及 PI 响应提速改造",
        "sources": ["2026-5"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第六章》P7–10",
        "stem": "分析如图所示两个基本运算电路。",
        "images": [
            {"file": "6-4.png", "caption": "", "width_md": "78%", "max_h_tex": "0.20\\textheight"},
        ],
        "questions": [
            (None, "求积分电路的传递函数，并说明它能实现什么运算。"),
            (None, "求微分电路的传递函数，并说明它能实现什么运算。"),
            (None, "若要提高积分电路的响应速度，需要加入什么功能？画出相应电路图（或响应波形）并写出传递函数。"),
        ],
        "param_variants": None,
        "errata": "左图为微分电路（$H(s)=-RCs$）、右图为积分电路（$H(s)=-1/(R_1Cs)$），与第 1、2 问提问顺序相反，读图切勿看反。",
    },
    {
        "id": "6-5",
        "chapter": 6,
        "title": "理想微分与实用微分电路稳定性对比",
        "sources": ["2023-4"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第六章》P10–13",
        "stem": "如图所示电路（a）和电路（b）。",
        "images": [
            {"file": "6-5.png", "caption": "", "width_md": "74%", "max_h_tex": "0.23\\textheight"},
        ],
        "questions": [
            (None, "求两个电路各自的传递函数。"),
            (None, "分析为什么电路（a）不实用，而电路（b）实用。"),
        ],
        "param_variants": None,
        "errata": "2023 老答案把实用微分的稳定化原理误说成“克服静差构成比例微分”；正确机理是串接 $R_1$ 与并接 $C_1$ 限制高频增益并引入极点改善相位裕度、防止高频自激振荡与噪声放大。",
    },
    {
        "id": "6-6",
        "chapter": 6,
        "title": "微分—积分级联电路输出波形分析",
        "sources": ["2019-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《第六章》P10–11, P21（习题 6-4）",
        "stem": (
            "理想运放构成如图所示电路，其中 $R_1=R_2=100\\,\\text{k}\\Omega$，$C_1=10\\,\\mu\\text{F}$，$C_2=5\\,\\mu\\text{F}$，"
            "输入信号 $u_i$ 的波形如图所示（设电容初始电压为 $0$）。"
        ),
        "images": [
            {"file": "6-6.png", "caption": "", "width_md": "80%", "max_h_tex": "0.21\\textheight"},
        ],
        "questions": [
            (None, "分别画出 $u_{o1}$ 和 $u_{o2}$ 的输出波形（标出各关键时间点及幅值）。"),
        ],
        "param_variants": None,
        "errata": "此题为微分器与积分器级联（原教材习题 6-4），切勿与压电电荷放大器混淆；两级反相放大使 $u_{o2}$ 最终与 $u_i$ 同相且幅值缩放倍数为 $\\frac{R_1C_1}{R_2C_2}=2$。",
    },

    # =========================================================================
    # 第 7 章  信号转换电路（17 题 -> 12 题）
    # =========================================================================
    {
        "id": "7-1",
        "chapter": 7,
        "title": "积分复原式 $V/f$ 转换电路",
        "sources": ["2018-7", "2022-5"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《信号转换IV》P1–3",
        "stem": "如图所示为积分复原式 $V/f$ 转换电路，稳压管 $\\mathrm{VS}_2$、$\\mathrm{VS}_3$ 的稳压值均为 $U_z$。",
        "images": [
            {"file": "7-1.png", "caption": "", "width_md": "66%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            ("[2022-5]", "求由 $N_2$ 组成的滞回比较器的门限电平 $U_1$ 和 $U_2$。"),
            ("[2018-7]", "简述该 $V/f$ 转换电路的工作原理。"),
            (
                "[2018-7][2022-5]",
                "若电容放电时的平均电流 $|I|\\approx\\left|\\dfrac{U_1+U_2}{2(R_3+r_{ce})}\\right|$"
                "（其中 $r_{ce}$ 为三极管集射极等效电阻），且满足 $\\dfrac{R_1}{u_i}\\gg\\left|\\dfrac{2(R_3+r_{ce})}{U_1+U_2}\\right|$，"
                "求输出脉冲频率（注：`2018-7` 中输入电阻亦作 $R_i$ 记）。",
            ),
        ],
        "param_variants": None,
        "errata": "2018 原扫描件存在公式排版错位；注意必须使比较器两门限满足负电压关系 $U_2<U_1<0$，方可保证 $u_i>0$ 时正向积分触发。",
    },
    {
        "id": "7-2",
        "chapter": 7,
        "title": "电荷平衡式 $V/f$ 转换电路",
        "sources": ["2019-7", "2021-5"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《信号转换IV》P3–5",
        "stem": "如图所示为电荷平衡式 $V/f$ 转换电路。",
        "images": [
            {"file": "7-2.png", "caption": "", "width_md": "64%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            ("[2019-7]", "说明该电路的组成及电路特点。"),
            ("[2019-7][2021-5]", "简述该电路的工作原理（工作过程）。"),
            ("[2021-5]", "画出积分器输出 $u_c$ 和输出脉冲电压 $u_o$ 的波形。"),
            ("[2019-7][2021-5]", "根据电荷平衡关系（结合 $u_c$ 与 $u_o$ 的波形），求输出脉冲电压 $u_o$ 的频率表达式。"),
            ("[2021-5]", "与积分复原式 $V/f$ 转换电路相比，本电路的优点是什么？"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "7-3",
        "chapter": 7,
        "title": "集成 LM131/LM331 $f/V$ 转换电路",
        "sources": ["2020-7", "2025-4"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《信号转换IV》P9（及 P6–7）",
        "stem": (
            "如图所示为由集成芯片 LM131/LM331 构成的 $f/V$ 转换器原理图。输出滤波电容统一记作 $C_L$，"
            "定时电容为 $C_t$，定时比较器反相端基准电压为 $U^-=\\frac{2}{3}U$，内部恒流源输出电流受电阻 $R_s$ 控制，$I_s=1.9\\,\\text{V}/R_s$。"
        ),
        "images": [
            {"file": "7-3.png", "caption": "", "width_md": "70%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            ("[2025-4]", "说明 $u_i$ 端无负脉冲输入时电路所处的状态。"),
            ("[2025-4]", "说明 $u_i$ 端有负脉冲输入时电路各部分状态的变化过程。"),
            ("[2020-7][2025-4]", "求单个脉冲周期内恒流源向输出节点（$C_L\\parallel R_L$）提供的总电荷量 $Q_s$。"),
            ("[2020-7][2025-4]", "求负载电阻 $R_L$ 在一个周期内消耗的电量以及输出平均电压 $u_o$。"),
        ],
        "param_variants": None,
        "errata": (
            "2025 原扫描图将输出电容标作 $C_I$（易误读为 $C_1$）且定时比较器基准文字重叠（已依勘误版统一为 $C_L$ 与 $\\frac{2}{3}U$）；"
            "2025 原答案混写标号并漏常数 $2.09\\,\\text{V}$ 的电压量纲，正确结果为 $Q_s\\approx(2.09\\,\\text{V})\\frac{R_tC_t}{R_s}$、$u_o\\approx(2.09\\,\\text{V})\\frac{R_L}{R_s}R_tC_tf_i$。"
        ),
    },
    {
        "id": "7-4",
        "chapter": 7,
        "title": "集成 LM131 $V/f$ 转换电路",
        "sources": ["2024-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换IV》P6–7",
        "stem": "如图所示为集成 LM131 $V/f$ 转换电路。",
        "images": [
            {"file": "7-4.png", "caption": "", "width_md": "66%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "$u_i>u_6$ 时，说明输入比较器、单稳态触发器、电容 $C_L$ 和 $C_t$、晶体管 $V$ 的工作状态，并求出 $u_o$。"),
            (None, "$u_{C_t}$ 上升到何值时，单稳态触发器输出翻转？此时说明输入比较器、单稳态触发器、电容 $C_L$ 和 $C_t$、晶体管 $V$ 的工作状态及 $u_o$。"),
            (None, "设定时充电时间为 $t_0$，求电容 $C_L$ 获得的充电电荷量 $Q_s$；设工作周期为 $T$，求流过 $R_L$ 的电荷总量。"),
            (None, "求电路的输出频率 $f_0$。"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "7-5",
        "chapter": 7,
        "title": "通用运放单稳态 $f/V$ 转换电路",
        "sources": ["2026-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换IV》P8–9",
        "stem": "如图所示为通用运放构成的 $f/V$ 转换电路。",
        "images": [
            {"file": "7-5.png", "caption": "", "width_md": "78%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "滞回比较器的作用是什么？$N_3$、$R_{12}$、$C_2$ 构成什么电路？"),
            (None, "说明二极管 $\\mathrm{VD}_1$、$\\mathrm{VD}_2$ 的作用。"),
            (None, "$N_1$ 的输出信号经 $C_1$、$\\mathrm{VD}_3$ 送入单稳态电路 $N_2$ 后，说明其工作原理。"),
            (None, "当 $u_i$ 为正弦信号时，画出 $u_1$、$u_2$、$u_P$、$u_N$ 的波形，并写出 $u_o$ 的表达式。"),
        ],
        "param_variants": None,
        "errata": (
            "2026 原答案在定宽脉宽公式中误将 $\\frac{R}{R+R_6}$ 移出对数括号外；"
            "正确式应为 $T_w=RC\\ln\\left[\\frac{(R_1+R_2)E}{(R_1+R_2)E-(R_1U_m-R_2E)\\cdot\\frac{R}{R+R_6}}\\right]$，输出直流均值 $u_o=T_w U_m f_i$。"
        ),
    },
    {
        "id": "7-6",
        "chapter": 7,
        "title": "比较器与 n-JFET 切换增益电路设计（对称 $\\to$ 非对称）",
        "sources": ["2023-8", "2026-7"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《信号转换II》P17",
        "stem": "基于 741 运算放大器、LM339 比较器与 n 沟道 JFET 设计受控切换增益放大电路（按各小问指定器件与指标分别设计）。",
        "images": [],
        "questions": [
            (
                "[2023-8]",
                "用 $1$ 个 741 运放、$1$ 个 LM339 比较器、$1$ 个 n 沟道 JFET 和若干电阻设计电路。"
                "输入为 $u_i$，输出为 $u_o$，控制电压为 $V_1$、$V_2$，要求 $V_1>V_2$ 时 $u_o=2u_i$，$V_1<V_2$ 时 $u_o=-2u_i$。",
            ),
            (
                "[2026-7]",
                "采用 $1$ 个 LM339 比较器、$1$ 个 LM385 稳压管（$2.5\\,\\text{V}$，$I_R=1\\,\\text{mA}$）、$1$ 个 2N4391 n 沟道 JFET 和 $1$ 个 741 运算放大器设计电路。"
                "输入为模拟信号 $u_i$ 和控制信号 $u_c$，电源为 $\\pm 15\\,\\text{V}$，要求 $u_c>2.5\\,\\text{V}$ 时 $u_o=2u_i$，$u_c<2.5\\,\\text{V}$ 时 $u_o=-u_i$。",
            ),
        ],
        "param_variants": None,
        "errata": (
            "2026 原回忆版附图及参考答案错误使用两片运放并作答 $\\pm 2u_i$；"
            "严格使用单片 741 时应取反相端 $R_i=R_g=R_f=10\\,\\text{k}\\Omega$（得 $u_o=3v_+-u_i$），"
            "且 LM339 开集电极输出必须上拉至地（GND）而非 $+15\\,\\text{V}$，以防 n-JFET 栅结正向导通损坏。"
        ),
    },
    {
        "id": "7-7",
        "chapter": 7,
        "title": "双门限绝对值窗口比较器驱动单 LED 设计",
        "sources": ["2024-7"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换II》P14–16",
        "stem": (
            "用 $1$ 个 741 运算放大器、$1$ 个 LM339（内置 $4$ 个独立的电压比较器）、$1$ 个晶体管（$I_C=1\\,\\text{mA}$ 或驱动缓冲）、"
            "电阻若干，稳压电源为 $+15\\,\\text{V}$，输入信号为 $u_i$，固定基准信号为 $u_t$。"
        ),
        "images": [],
        "questions": [
            (None, "设计一个电路，使 $-u_t<u_i<u_t$ 时，驱动 $1$ 个 LED（$I=10\\,\\text{mA}$，$u=1.5\\,\\text{V}$）发光。"),
        ],
        "param_variants": None,
        "errata": "原汇编参考答案所附电路图误将比较器标成 `311`，答题时应严格按题面给定器件标注为 LM339 线与输出结构。",
    },
    {
        "id": "7-8",
        "chapter": 7,
        "title": "电源 $15\\,\\text{V}\\pm 5\\%$ 窗口监控双色 LED 设计",
        "sources": ["2025-8"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换II》P15–16（课外作业）",
        "stem": (
            "采用 LM339 的三个比较器、一个 LM385 基准二极管（$2.5\\,\\text{V}$，$1\\,\\text{mA}$）和若干电阻设计一个电源监控电路。"
            "要求对 $15\\,\\text{V}\\pm 5\\%$ 的电源进行监控，电压在范围内时绿灯发光，超出范围时红灯发光；"
            "两只发光二极管的参数均为 $2\\,\\text{mA}$、$1.8\\,\\text{V}$。"
        ),
        "images": [],
        "questions": [
            (None, "画出完整电路原理图，并给出各电阻阻值计算与工作状态验证。"),
        ],
        "param_variants": None,
        "errata": "设计时须在红灯两端并联旁路电阻（如 $10\\,\\text{k}\\Omega$）并在公共节点对地分压送入第三比较器，确保红灯在窗口内彻底熄灭且第三比较器工作在有效共模输入范围 $[0, V-1.5\\,\\text{V}]$ 内。",
    },
    {
        "id": "7-9",
        "chapter": 7,
        "title": "T 型 $R\\text{-}2R$ 电阻网络 D/A 转换器",
        "sources": ["2019-2", "2021-7"],
        "merge_type": "去重精选",
        "table_type": "去重",
        "courseware": "《信号转换III》P4, P16（习题 7-16）",
        "stem": "T 型 $R\\text{-}2R$ 电阻网络 D/A 转换电路如图所示，已知位数 $n=6$，参考电压 $U_R=10\\,\\text{V}$，输入数字量 $D_{\\mathrm{in}}=110011$，$R_1=2R$。",
        "images": [
            {"file": "7-9.png", "caption": "", "width_md": "70%", "max_h_tex": "0.23\\textheight"},
        ],
        "questions": [
            (None, "求输出电压 $U_o$（原题图中记作 $U_0$）。"),
        ],
        "param_variants": "`[2021-7]` 位数改为 $n=8$，输入数字量改为 $D_{\\mathrm{in}}=11010101$，$R_1=2R$（原卷未明示 $U_R$ 数值时，答案可按 $U_R=10\\,\\text{V}$ 得 $-16.64\\,\\text{V}$，或保留符号 $-\\frac{213}{128}U_R$）。",
        "errata": "2021 原汇编答案误将 $D_{\\mathrm{in}}=11010101$ 按错误位权算出 $-8.32\\,\\text{V}$（实为 $(11010101)_2=213$，当 $U_R=10\\,\\text{V}, R_1=2R$ 时应为 $-20\\times\\frac{213}{256}=-16.640625\\,\\text{V}$）。",
    },
    {
        "id": "7-10",
        "chapter": 7,
        "title": "加权电阻网络 D/A 转换器",
        "sources": ["2022-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换III》P3",
        "stem": (
            "如图所示的加权电阻网络 D/A 转换电路，已知 $n=4$，$U_R=5\\,\\text{V}$，$R_1=5\\,\\text{k}\\Omega$，"
            "$R=10\\,\\text{k}\\Omega$，输入二进制代码 $d_1d_2d_3d_4=1010$。"
        ),
        "images": [
            {"file": "7-10.png", "caption": "", "width_md": "66%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            (None, "求电路的输出电压 $U_o$。"),
        ],
        "param_variants": None,
        "errata": "注意图中最高位 $d_1$ 支路电阻为 $R$（非 $2R$），因此总电流 $I_o=\\frac{U_R}{R}(d_1+\\frac{d_2}{2}+\\frac{d_3}{4}+\\frac{d_4}{8})=\\frac{2U_R}{R}\\sum_{i=1}^4 d_i 2^{-i}$。",
    },
    {
        "id": "7-11",
        "chapter": 7,
        "title": "双积分式 A/D 转换器",
        "sources": ["2020-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换III》P7–8",
        "stem": (
            "双积分式 ADC 电路如图所示，基准时钟频率 $f_{cp}=20\\,\\text{kHz}$，参考电压 $-U_R=-10\\,\\text{V}$，"
            "十进制计数器的最大计数值 $N=(3000)_{10}$。"
        ),
        "images": [
            {"file": "7-11.png", "caption": "", "width_md": "64%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "求最大转换时间。"),
            (None, "计数器数值为 $(750)_{10}$ 时，输入的模拟电压为多少？"),
            (None, "当输入的模拟电压为 $4.2\\,\\text{V}$ 时，经转换后的输出数字量为多少？"),
        ],
        "param_variants": None,
        "errata": None,
    },
    {
        "id": "7-12",
        "chapter": 7,
        "title": "逐次比较型（SAR）A/D 转换器",
        "sources": ["2023-6"],
        "merge_type": "独立真题",
        "table_type": "独立",
        "courseware": "《信号转换III》P9–13, P16",
        "stem": "如图所示为 6 位逐次比较型（SAR）A/D 转换器，输入模拟电压 $U_i=2.3\\,\\text{V}$，分辨率为 $0.05\\,\\text{V}$。",
        "images": [
            {"file": "7-12.png", "caption": "", "width_md": "64%", "max_h_tex": "0.25\\textheight"},
        ],
        "questions": [
            (None, "写出逐次比较的完整过程与最后输出的数字量。"),
        ],
        "param_variants": None,
        "errata": "2023 原汇编参考答案存在比较判据与位权错位错误（把最低位权写错并输出 `010111`）；正确 6 位权值从 $D_5$ 到 $D_0$ 为 $2^5\\sim 2^0$（对应 $1.6, 0.8, 0.4, 0.2, 0.1, 0.05\\,\\text{V}$），因 $2.3/0.05=46$，最终输出应为 `101110`。",
    },

    # =========================================================================
    # 第 8 章  细分与辨向电路（8 题 -> 3 题）
    # =========================================================================
    {
        "id": "8-1",
        "chapter": 8,
        "title": "微机量化细分（相位函数、卦限判别与位移读数）",
        "sources": ["2018-6", "2020-8", "2023-7"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第八章第一部分》P11–12, P16–17",
        "stem": "如图所示为微机量化细分电路原理框图，给定两路原始正余弦信号 $u_1=A\\sin x$、$u_2=A\\cos x$，按下列各年份工况求解。",
        "images": [
            {"file": "8-1.png", "caption": "", "width_md": "60%", "max_h_tex": "0.24\\textheight"},
        ],
        "questions": [
            (
                "[2020-8]",
                "如何利用该电路实现 $400$ 细分？说明八个卦限各自对应的相位函数表达式；"
                "当某时刻 $u_{i1}=-1\\,\\text{V}$，$u_{i2}=0.5\\,\\text{V}$，可逆计数器的计数值为 $5$ 时，显示电路显示什么？",
            ),
            (
                "[2018-6]",
                "某光栅测量系统的光栅栅距为 $20\\,\\mu\\text{m}$，若某时刻待细分信号为 $u_1=-0.57\\,\\text{V}$，$u_2=-1\\,\\text{V}$，"
                "采用微机进行 $200$ 细分，可逆计数器的读数为 $10$，求光栅的读数和最终测量值。",
            ),
            (
                "[2023-7]",
                "某光栅测量系统的光栅栅距为 $20\\,\\mu\\text{m}$，若某时刻待细分信号为 $u_1=-2.65\\,\\text{V}$，$u_2=-1.33\\,\\text{V}$，"
                "采用微机进行 $400$ 细分，判断所属卦限并求出对应的 $\\theta$ 和 $k$ 值；若可逆计数器的读数为 $8$，求光栅读数和最终测量值。",
            ),
        ],
        "param_variants": None,
        "errata": "注意各年细分倍数与信号符号：`2018-6` 为 $200$ 细分（$25/$ 卦限，$u_2<u_1<0$ 属第 5 卦限）；`2020-8` 与 `2023-7` 为 $400$ 细分（$50/$ 卦限，`2023-7` 属第 6 卦限）。",
    },
    {
        "id": "8-2",
        "chapter": 8,
        "title": "电阻链倍频细分电路（二倍频分析、阻值设计与级联细分）",
        "sources": ["2019-8", "2024-8", "2026-8"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第八章第一部分》P8–9, P16（习题 8-2）",
        "stem": "如图所示分别为电阻链二倍频细分电路（图 1）与电阻链五倍频细分电路（图 2）。",
        "images": [
            {"file": "8-2-1.png", "caption": "图 1：电阻链二倍频细分电路（供第 1–3 问）", "width_md": "58%", "max_h_tex": "0.18\\textheight", "compact_h_tex": "0.18\\textheight"},
            {"file": "8-2-2.png", "caption": "图 2：电阻链五倍频细分电路（供第 4 问）", "width_md": "70%", "max_h_tex": "0.32\\textheight", "compact_h_tex": "0.32\\textheight"},
        ],
        "questions": [
            ("[2019-8][2024-8]", "结合图 1，说明滞回比较电路的优点。"),
            ("[2019-8][2024-8]", "图 1 中 $N_1$、$N_2$、$N_3$、$N_4$ 为过零比较器，画出节点 1、2、3、4 的输出波形。"),
            ("[2019-8][2024-8]", "将图 1 的输出 $A$、$B$ 接入单稳四细分辨向电路，共可以实现多少细分？"),
            (
                "[2026-8]",
                "已知图 2 电阻链五倍频细分电路在第一、第二象限的移位角为 $0^\\circ, 18^\\circ, \\dots, 162^\\circ$："
                "（a）据此画出二倍频电阻链细分电路，说明第一、二象限各自的移位角，并在图上标出移相网络的电阻阻值；"
                "（b）三个输入为 $E\\sin\\omega t$、$E\\cos\\omega t$、$-E\\sin\\omega t$，画出端 1、2、3、4 及输出 $u_{o1}$、$u_{o2}$ 的波形；"
                "（c）若将图 2 所示五倍频细分电路接到单稳态四细分辨向电路，可实现多少细分？",
            ),
        ],
        "param_variants": None,
        "errata": (
            "设计二倍频移相网络时，$45^\\circ$ 与 $135^\\circ$ 支路采用两只 $18\\,\\text{k}\\Omega$ 电阻分压，"
            "其戴维南等效源内阻为 $18\\,\\text{k}\\Omega\\parallel 18\\,\\text{k}\\Omega=9\\,\\text{k}\\Omega$，"
            "因此 $0^\\circ$ 和 $90^\\circ$ 支路串联的源内阻均衡电阻精确匹配值应为 $9\\,\\text{k}\\Omega$（切勿沿用五倍频的 $12\\,\\text{k}\\Omega$）。"
        ),
    },
    {
        "id": "8-3",
        "chapter": 8,
        "title": "单稳态四细分辨向电路",
        "sources": ["2021-6", "2025-5"],
        "merge_type": "融合母题",
        "table_type": "融合",
        "courseware": "《第八章第一部分》P4–5",
        "stem": "如图所示为单稳态四细分辨向电路，正交方波输入信号 $A$ 与 $B$ 的相位差为 $90^\\circ$。",
        "images": [
            {"file": "8-3.png", "caption": "", "width_md": "58%", "max_h_tex": "0.28\\textheight"},
        ],
        "questions": [
            (
                "[2021-6][2025-5]",
                "正向运动时（$A$ 超前 $B$ $90^\\circ$），具体分析 $A$ 发生正、负跳变时电路状态的变化及 $\\mathrm{DG}_5$、$\\mathrm{DG}_{10}$ 的输出，"
                "说明实现四细分的方法，并画出正向运动时 $A$、$B$、四个单稳态与门（$\\mathrm{DG}_3, \\mathrm{DG}_4, \\mathrm{DG}_8, \\mathrm{DG}_9$）及 $u_{o1}$、$u_{o2}$ 的波形。",
            ),
            (
                "[2021-6][2025-5]",
                "负向运动时（$A$ 滞后 $B$ $90^\\circ$），画出对应的各节点及 $u_{o1}$、$u_{o2}$ 波形。",
            ),
            ("[2025-5]", "简要说明该电路如何实现辨相。"),
        ],
        "param_variants": None,
        "errata": (
            "2021 原卷第（3）问错印作“画出正向移动时波形”（实应为负向移动，已修正）；"
            "2025 原扫描答案将题号误标为 4 且遗漏 $A$ 下降沿状态分析。"
        ),
    },
]
