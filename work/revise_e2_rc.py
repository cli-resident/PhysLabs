from pathlib import Path
import json, math, re, shutil
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'outputs/e2'
spec=json.loads((out/'rc_spec.json').read_text(encoding='utf-8'))
v=np.array(spec['series'][0]['x']); r=np.array(spec['series'][0]['y']); c=np.array(spec['series'][1]['y'])
a,b=2,3
d1=r[a]-c[a];d2=r[b]-c[b]
ve=float(v[a]-d1*(v[b]-v[a])/(d2-d1))
ue=float(r[a]+(r[b]-r[a])*(ve-v[a])/(v[b]-v[a]))
vt=1/(2*math.pi*100*5e-6)
diff=abs(ve-vt)/vt*100
assert abs(ue-(c[a]+(c[b]-c[a])*(ve-v[a])/(v[b]-v[a])))<1e-10
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12})
fig,ax=plt.subplots(figsize=(10,7))
fig.subplots_adjust(left=.16,right=.84,bottom=.15,top=.89)
ax.set(xlim=(0,1600),ylim=(0,7.2),xlabel='Частота ν, Гц')
ax.set_xticks(v)
ax.tick_params(axis='x',labelrotation=90,labelsize=11)
ax.set_yticks([])
ax.plot(v,r,'ko-',ms=4,label='На резисторе U_R')
ax.plot(v,c,'ks--',ms=4,label='На конденсаторе U_C')
for x,y,z in zip(v,r,c):
    ax.plot([x,x],[0,max(y,z)],color='black',lw=.4,ls=':',alpha=.45,zorder=0)
    ax.plot([0,x],[z,z],color='black',lw=.4,ls=':',alpha=.45,zorder=0)
    ax.plot([x,1600],[y,y],color='black',lw=.4,ls=':',alpha=.45,zorder=0)
# Leaders keep all coordinate labels legible, including densely spaced high U_R values.
for values,side in [(sorted(set(c)),0),(sorted(set(r)),1600)]:
    positions=np.array(values,dtype=float)
    for i in range(len(positions)-2,-1,-1):positions[i]=min(positions[i],positions[i+1]-.34)
    if positions[0]<.35:positions+=.35-positions[0]
    for y,py in zip(values,positions):
        left=side==0
        end=-100 if left else 1700
        ax.plot([side,end],[y,py],color='black',lw=.55,clip_on=False)
        ax.text(end+(-12 if left else 12),py,f'{y:.2f}'.replace('.',','),ha='right' if left else 'left',va='center',fontsize=11,clip_on=False)
ax.text(-.06,1.04,'U_C, В',transform=ax.transAxes,ha='center')
ax.text(1.06,1.04,'U_R, В',transform=ax.transAxes,ha='center')
ax.plot(ve,ue,'k*',ms=11,label='Пересечение по интерполяции')
ax.annotate('308,5 Гц; 4,69 В',xy=(ve,ue),xytext=(620,4.35),arrowprops={'arrowstyle':'->','color':'black'},fontsize=12)
ax.legend(loc='lower right',fontsize=10)
fig.savefig(out/'rc.png',dpi=300,facecolor='white')
fig.savefig(out/'rc.pdf',facecolor='white')
plt.close(fig)
shutil.copyfile(out/'rc.png',root/'outputs/rc.png')

p=out/'report.md'
s=p.read_text(encoding='utf-8').replace('750 Ом','100 Ом')
start=s.index('Поэтому Uᵣ возрастает')
end=s.index('## Задание 3.',start)
section=r'''Поэтому Uᵣ возрастает, а U꜀ уменьшается. При пересечении Uᵣ = U꜀, следовательно R = X꜀.

**Экспериментальное пересечение.** Между точками 300 и 400 Гц используем линейную интерполяцию. Разности напряжений:

$$
D_1=4{,}64-4{,}75=-0{,}11\;\text{В},\qquad
D_2=5{,}21-4{,}02=1{,}19\;\text{В}.
$$

В точке пересечения D = 0:

$$
\nu_{\text{эксп}}=\nu_1-\frac{D_1}{D_2-D_1}(\nu_2-\nu_1)
=300+\frac{0{,}11}{1{,}19+0{,}11}(400-300)
\approx308{,}5\;\text{Гц}.
$$

Напряжение в этой точке:

$$
U_{\text{пер}}=U_{R1}+\frac{\nu_{\text{эксп}}-\nu_1}{\nu_2-\nu_1}(U_{R2}-U_{R1})
=4{,}64+\frac{308{,}46-300}{100}(5{,}21-4{,}64)
\approx4{,}69\;\text{В}.
$$

**Теоретическое пересечение.** Из R = X꜀ = 1/(2πνC):

$$
\nu_{\text{теор}}=\frac{1}{2\pi RC}
=\frac{1}{2\pi\cdot100\cdot5\cdot10^{-6}}
\approx318{,}3\;\text{Гц}.
$$

Расхождение частот относительно теоретического значения:

$$
\delta=\frac{|\nu_{\text{эксп}}-\nu_{\text{теор}}|}{\nu_{\text{теор}}}\cdot100\%
=\frac{|308{,}46-318{,}31|}{318{,}31}\cdot100\%
\approx3{,}1\%.
$$

Экспериментальная точка пересечения: (308,5 Гц; 4,69 В). Теоретическое напряжение пересечения равно Uвх/√2; численно оно не определяется без отдельного значения входного напряжения.

'''
s=s[:start]+section+s[end:]
s=s.replace('Рисунок 1 — Напряжения на резисторе и конденсаторе в зависимости от частоты.','Рисунок 1 — Напряжения на резисторе и конденсаторе, проекции измеренных точек на оси и точка пересечения. Значения U꜀ подписаны слева, Uᵣ — справа; совпадающие значения имеют общую подпись.')
p.write_text(s,encoding='utf-8')

builder=root/'work/build_explanations.py'
s=builder.read_text(encoding='utf-8')
s=s.replace("p(d,'Особенность данных.','Указанные R = 750 Ом и C = 5 мкФ дают равенство напряжений примерно при 42,4 Гц. Это не совпадает с пересечением экспериментальных кривых. Тенденция верная, но количественного согласования с этими номиналами нет.')",
"p(d,'Как нашли пересечение.','Между 300 и 400 Гц разность U_R − U_C меняется от −0,11 до +1,19 В. Линейная интерполяция даёт ν = 300 + 100·0,11 / 1,30 = 308,5 Гц и U = 4,69 В. При R = 100 Ом и C = 5 мкФ теория даёт 1 / (2πRC) = 318,3 Гц. Расхождение частот — 3,1 %.')")
s=s.replace('Нет полностью: 750 Ом и 5 мкФ дают пересечение около 42,4 Гц. Причину расхождения по имеющимся данным установить нельзя.','При R = 100 Ом и C = 5 мкФ теория даёт 318,3 Гц; интерполяция измерений — 308,5 Гц. Расхождение — 3,1 %.')
builder.write_text(s,encoding='utf-8')
# Keep the maintained E2 sources consistent with the new resistance.
for p in [out/'notes.md',root/'work/process_e2.py']:
    text=p.read_text(encoding='utf-8').replace('750','100').replace('42{,}4','318{,}3').replace('42,4','318,3')
    if p.name=='notes.md':
        text=re.sub(r'- R =.*', '- R = 100 Ом и C = 5 мкФ. Пересечение по интерполяции: 308,5 Гц; по теории: 318,3 Гц; расхождение: 3,1 %.',text)
    p.write_text(text,encoding='utf-8')
(out/'intersection.json').write_text(json.dumps({'R_ohm':100,'C_F':5e-6,'experimental_frequency_hz':ve,'intersection_voltage_v':ue,'theoretical_frequency_hz':vt,'relative_difference_percent':diff},indent=2),encoding='utf-8')
print(ve,ue,vt,diff)
