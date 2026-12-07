from pathlib import Path
import json
W=Path(__file__).resolve().parent
audit=json.loads((W/'source_audit.json').read_text(encoding='utf8'))
general={'02-02','03-03','03-06','03-07','04-03','04-04','06-04'}
tags=[]
for row in audit['topics']:
    label='一般题型' if row['id'] in general else '重点题型'
    tags.append('\\csdef{priority@'+row['id']+'}{'+label+'｜'+ '、'.join(map(str,row['years']))+'}')
for id in ['01-01','02-01','05-01 / 05-02']:
    tags.append('\\csdef{priority@'+id+'}{解题必需基础｜不按被调用次数计频}')
tags.append('\\csdef{priority@05-04 / 05-05}{重点题型｜2023传函、2024元件设计}')
tags.append('\\csdef{priority@06-02 / 06-03 / 06-04}{重点：06-02（2019、2023）、06-03（2020--2022）；一般：06-04（2017）}')
(W/'priority_tags.tex').write_text('\n'.join(tags)+'\n',encoding='utf8')
def change(file,old,new):
    p=W/file;t=p.read_text(encoding='utf8')
    if old not in t: raise ValueError((file,old[:80]))
    p.write_text(t.replace(old,new,1),encoding='utf8')
change('quick_34.tex',r'\src{E（806B历年真题.pdf）：2018、2021单运放；2022、2024双运放。详解见进阶册03-01。}',r'\src{E：2018第1题/第1页、2021第1题/第13页；2022第7题/第20页、2024第1题/第25页。}')
change('quick_34.tex',r'\src{E：三运放2019第3题、2023第1题；自举2018第2题、2019第1题。进阶03-02、03-03。}',r'\src{E：2019第3题（第6页）、2023第1题（第21页）；完整解法见进阶03-02。}')
change('quick_34.tex',r'\src{E：2024第2题、2021第2题；2017回忆题也有自动调零。进阶03-04。}',r'\src{E：2024第2题（第25页）、2021第2题（第13页）；O17第1题（007.jpg）。}')
change('quick_34.tex',r'\src{E：2022第1题、2023第2题；旧回忆题：2015电流放大/屏蔽、2017隔离。进阶03-05至03-07。}',r'\src{E：2022第1题（第17页）、2023第2题（第21页）；O15第8题（003.jpg）、O17第2题（007.jpg）。}')
change('quick_34.tex',r'\src{E：2024第5题、2019第4题。进阶04-01。}',r'\src{E：2024第5题（第27页）、2019第4题（第6页）。进阶04-01。}')
change('quick_34.tex',r'\src{E：2023第5题；2018第3题；2020、2022比较检波结构。进阶04-02。}',r'\src{E：2023第5题（第23页）、2018第3题（第2页）、2020第3题（第10页）、2022第4题（第18页）。}')
change('quick_34.tex',r'\src{E：2018第4题；2015回忆资料第2题。进阶04-03。}',r'\src{E：2018第4题（第2页）；O15第2题（001.jpg）；04-04见O17第4题（008.jpg）。}')
change('quick_56.tex',r'\paragraph{2020导纳选型的入口}',r'\begin{center}\includegraphics[width=.39\linewidth]{assets/exam_p10_i1.png}\hspace{10mm}\includegraphics[width=.36\linewidth]{../book_assets/sk_hp.png}\end{center}'+'\n'+r'{\footnotesize 左：2020导纳原图；右：课件第27页高通，标号与下面公式对应。}'+'\n'+r'\paragraph{2020导纳选型的入口}')
change('quick_56.tex',r'\paragraph{06-04 一般题型：PID参数识别}',r'\fig{assets/sum_design_56.pdf}{0.62}{2022加减法设计重绘；各电阻按上文数值与节点式核验。}'+'\n'+r'\paragraph{06-04 一般题型：PID参数识别}')
change('quick_78.tex',r'\paragraph{必要知识}比较器输出',r'\fig{assets/hysteresis_ref.pdf}{0.56}{为本册重绘：输入接负端，正反馈接正端。}'+'\n'+r'\paragraph{必要知识}比较器输出')
change('quick_78.tex',r'\paragraph{时序口诀}',r'\fig{assets/exam_p27_i1.png}{0.55}{2024第6题原图；定时与储能电容分别为$C_t,C_L$。}'+'\n'+r'\paragraph{时序口诀}')
print('Updated priority labels, source locators and quick-reference diagrams')
