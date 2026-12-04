from pathlib import Path
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

out=Path('outputs')
I=np.array([.01,.04,.07,.10,.16,.22,.28,.34,.40,.46,.52,.58])
B=np.array([.03,.05,.06,.08,.12,.17,.21,.25,.30,.34,.38,.44])
phi=np.array([62,73,81,86,88,88,89,89,89,89,89,89])
k_raw=float(np.dot(I,B)/np.dot(I,I))
k_micro=round(k_raw*1000,1)
k=k_micro/1000
eta=90-phi
used=[0,1,2]
B_used=[k*I[0],k*I[1],B[2]]
H=[1000*b*math.sin(math.radians(eta[j]))/math.sin(math.radians(phi[j])) for b,j in zip(B_used,used)]
Hmean=sum(H)/len(H)
V=Hmean*math.tan(math.radians(78))
T=Hmean/math.cos(math.radians(78))

plt.rcParams['font.family']='DejaVu Sans'
fig,ax=plt.subplots(figsize=(6.4,4.8))
ax.plot(I,B,'ko',mfc='white',label='Измерения')
xx=np.linspace(0,.6,200)
ax.plot(xx,k*xx,'k--',label=f'Калибровка: B = {k:.4f}I')
ax.set(xlabel='Iг, А',ylabel='Bг, мТл',xlim=(0,.61),ylim=(0,.48))
ax.grid(color='0.85',linewidth=.6)
ax.legend()
fig.tight_layout();fig.savefig(out/'calibration.png',dpi=300,facecolor='white');plt.close(fig)

# Векторная диаграмма: каждый треугольник построен с общим полюсом и
# собственным расчётным H. Различия результатов видны на одном чертеже.
fig,ax=plt.subplots(figsize=(11.69,8.27))
sc=0.25 # условная единица длины на микротесла
ax.plot([0,16.2],[0,0],'k-',lw=.8)
ax.text(16.3,0,'0a, ось катушек',va='center',fontsize=9)
ax.plot([0,0],[0,7],'k-',lw=.8)
ax.text(.2,6.8,'0в, север',fontsize=9)
marks=['o','s','^']
for j,(idx,b,h,mark) in enumerate(zip(used,B_used,H,marks)):
    x=b*1000*sc
    y=h*sc
    ax.annotate('',xy=(x,0),xytext=(0,0),arrowprops=dict(arrowstyle='->',color='black',lw=1))
    ax.plot([x,x],[0,y],'k:',lw=.8)
    ax.plot([0,x],[y,y],'k:',lw=.8)
    ax.plot([0,x],[0,y],color='black',ls=['-','--','-.'][j],lw=1,label=f'{int(I[idx]*1000)} мА: η={eta[idx]}°, Bз={h:.1f} мкТл')
    ax.plot(x,y,marker=mark,mec='black',mfc='white',color='black')
ax.plot(0,0,'ko');ax.text(-.4,-.35,'0',fontsize=10)
ax.set_aspect('equal');ax.set(xlim=(-1,18),ylim=(-1,8))
ax.axis('off');ax.legend(loc='upper right',frameon=False,fontsize=9)
fig.tight_layout();fig.savefig(out/'vector_diagram.png',dpi=300,facecolor='white');plt.close(fig)

rows='\n'.join(f'| {j+1} | {I[j]:.2f} | {B[j]:.2f} | {phi[j]} | {eta[j]} |' for j in range(12))
calc='\n'.join(f'| {int(I[j]*1000)} | {b:.5f} | {eta[j]} | {phi[j]} | {h:.2f} |' for j,b,h in zip(used,B_used,H))
subs='\n'.join(f'\\(B_{{З,гор}}({int(I[j]*1000)}\\,\\mathrm{{мА}})={b*1000:.3f}\\cdot\\sin {eta[j]}^\\circ/\\sin {phi[j]}^\\circ={h:.2f}\\,\\mathrm{{мкТл}}\\).' for j,b,h in zip(used,B_used,H))
report=f'''# Измерение составляющих магнитного поля Земли методом наложения внешнего поля

## Исходные измерения

По указанию преподавателя токи отличаются от примерного набора в таблице 1 методички. Углы φ отсчитаны от магнитного севера; ось катушек перпендикулярна ему. Поэтому η₀ = 90° по схеме установки, ηᵢ = 90° − φᵢ.

| № | Iг, А | Bг, мТл | φᵢ, ° | ηᵢ, ° |
|---:|---:|---:|---:|---:|
{rows}

## Калибровка катушек

Зависимость принимается в виде \\(B_г=kI_г\\). Осреднённая прямая через начало координат для 12 измерений даёт
\\[k=\\frac{{\\sum I_г B_г}}{{\\sum I_г^2}}={k_raw:.4f}\\,\\mathrm{{мТл/А}}={k_micro:.1f}\\,\\mathrm{{мкТл/А}}.\\]
По методичке коэффициент указан с одним знаком после запятой; единица мкТл/А сохраняет точность калибровки. Для токов ниже 60 мА используем калиброванное поле:
\\[B_г(10\\,\\mathrm{{мА}})={k_micro:.1f}\\cdot0.010={B_used[0]*1000:.3f}\\,\\mathrm{{мкТл}},\\qquad B_г(40\\,\\mathrm{{мА}})={k_micro:.1f}\\cdot0.040={B_used[1]*1000:.3f}\\,\\mathrm{{мкТл}}.\\]
При 70 мА оставлено измеренное значение 0,060 мТл. Калиброванные значения отличаются от прямых показаний 0,030 и 0,050 мТл; это существенное расхождение для малых токов.

![График зависимости поля катушек от тока](calibration.png)

Рисунок 1 — Зависимость \\(B_г(I_г)\\), измерения и калибровочная прямая.

## Векторная диаграмма и горизонтальная составляющая

На одной диаграмме построены три измеренные точки с наименьшими токами: 10, 40 и 70 мА. Углов для примерных токов 20 и 30 мА в исходных данных нет.

![Векторная диаграмма](vector_diagram.png)

Рисунок 2 — Векторные построения для 10, 40 и 70 мА. Разные положения концов вертикальных составляющих показывают разброс оценки поля Земли.

Из теоремы синусов для каждого треугольника:
\\[B_{{З,гор}}=B_г\\frac{{\\sin\\eta_i}}{{\\sin(\\eta_0-\\eta_i)}}=B_г\\frac{{\\sin\\eta_i}}{{\\sin\\varphi_i}}.\\]
{subs}

| Iг, мА | Bг для расчёта, мТл | ηᵢ, ° | η₀ − ηᵢ, ° | BЗ,гор, мкТл |
|---:|---:|---:|---:|---:|
{calc}

Среднее по трём построениям:
\\[\\overline{{B}}_{{З,гор}}=({H[0]:.2f}+{H[1]:.2f}+{H[2]:.2f})/3={Hmean:.2f}\\,\\mathrm{{мкТл}}.\\]
Разброс трёх оценок велик; отдельная статистическая погрешность в методичке не задана и здесь не приписывается.
Полученное среднее ниже ориентира 20–50 мкТл, приведённого на с. 22 методички. Поэтому численный итог следует проверить по первичной записи измерений и настройке нуля магнитометра перед сдачей.

## Вертикальная составляющая и полное поле

В соответствии со с. 28 методички для расчёта принимается \\(\\alpha=78^\\circ\\):
\\[B_{{З,верт}}=\\overline{{B}}_{{З,гор}}\\tan\\alpha={Hmean:.2f}\\tan78^\\circ={V:.2f}\\,\\mathrm{{мкТл}},\\]
\\[B_З=\\frac{{\\overline{{B}}_{{З,гор}}}}{{\\cos\\alpha}}=\\frac{{{Hmean:.2f}}}{{\\cos78^\\circ}}={T:.2f}\\,\\mathrm{{мкТл}}.\\]
'''
(out/'report.md').write_text(report,encoding='utf-8')
print(f'k={k_raw:.5f}, H={H}, Hmean={Hmean:.3f}, V={V:.3f}, T={T:.3f}')
