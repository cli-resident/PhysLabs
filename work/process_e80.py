from pathlib import Path
import json
import math
import subprocess
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs' / 'e80'
OUT.mkdir(exist_ok=True)
I = np.array([.01,.04,.07,.10,.16,.22,.28,.34,.40,.46,.52,.58])
B = np.array([.03,.05,.06,.08,.12,.17,.21,.25,.30,.34,.38,.44])
phi = np.array([62,73,81,86,88,88,89,89,89,89,89,89])
eta = 90 - phi
mask = I >= .060
k_raw = float(I[mask] @ B[mask] / (I[mask] @ I[mask]))
k = round(k_raw * 1000, 1)  # microtesla per ampere
Bcalc = B * 1000
Bcalc[I < .060] = k * I[I < .060]
chosen = [0,1,2]
H = [float(Bcalc[j] * math.tan(math.radians(eta[j]))) for j in chosen]
mean = float(np.mean(H))
vertical = mean * math.tan(math.radians(78))
total = mean / math.cos(math.radians(78))

def f(v, n=2):
    return f'{v:.{n}f}'.replace('.', ',')

spec = {
    'output': str(OUT / 'calibration.png'),
    'xlabel': 'Ток катушек Iг, А',
    'ylabel': 'Индукция поля Bг, мТл',
    'figsize': [8, 5.5],
    'series': [
        {'x': I[mask].tolist(), 'y': B[mask].tolist(), 'label': 'Измерения для калибровки', 'line': 'none'},
        {'x': I[~mask].tolist(), 'y': B[~mask].tolist(), 'label': 'Прямые показания при Iг < 60 мА', 'line': 'none'},
        {'x': [0,.60], 'y': [0,k/1000*.60], 'marker': '', 'label': f'Bг = {f(k/1000,4)} Iг (мТл; А)', 'line': 'dashed'},
    ]
}
(OUT / 'calibration_spec.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable, str(Path.home()/'.codex/skills/physics-lab/scripts/plot_bw.py'), str(OUT/'calibration_spec.json')], check=True)

plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':12, 'mathtext.fontset':'dejavusans'})
# A4 landscape. Axes occupy the full sheet: one data unit is exactly 1 cm.
# No tight bounding box: physical scale is preserved in both PNG and PDF.
scales = [.75, 3.0, 6.0]  # microtesla / cm; each A4 sheet has its own scale
for idx, h, scale in zip(chosen, H, scales):
    x, y = Bcalc[idx]/scale, h/scale
    theta = int(eta[idx])
    fig = plt.figure(figsize=(29.7/2.54,21/2.54))
    ax = fig.add_axes([0,0,1,1])
    ax.set(xlim=(-3,26.7), ylim=(-3,18), aspect='equal')
    ax.axis('off')

    def arrow(start,end,lw=1.3, style='-|>'):
        ax.add_patch(FancyArrowPatch(start,end,arrowstyle=style,mutation_scale=12,
                                    linewidth=lw,color='black',shrinkA=0,shrinkB=0))

    # 0a, 0b and 0c are rays, as in Fig. 22.
    ax_end = max(x+3,14)
    by = max(y+4,7)
    cx = x+2.6
    cy = cx*math.tan(math.radians(theta))
    arrow((0,0),(ax_end,0),.9)
    arrow((0,0),(0,by),.9)
    arrow((0,0),(cx,cy),.9)
    ax.text(ax_end+.15,-.10,'a')
    ax.text(-.10,by+.25,'b')
    ax.text(cx+.12,cy+.12,'c')
    ax.text(-.32,-.38,'0')
    ax.text(ax_end/2,-.65,'линия начала отсчёта углов η',ha='center',fontsize=11)
    ax.text(-.55,by-.9,'«север–юг»',ha='right',fontsize=11)
    # Parallel through the base point on 0a; top edge A -> D carries Bг.
    ax.plot([x,x],[0,y+1.15],'k-',lw=.85)
    ax.plot([0,x],[y,y],'k-',lw=.8)
    arrow((0,0),(0,y),1.7)
    arrow((0,y),(x,y),1.7)
    arrow((0,0),(x,y),1.7)
    ax.plot([0,x,x],[y,y,0],'ko',ms=2.8)
    ax.text(-.4,y+.12,'A')
    ax.text(x+.18,y+.12,'D')
    ax.text(x*.55,y+.38,r'$\vec{B}_{\mathrm{г}}$',ha='center',fontsize=15)
    ax.text(-.60,y*.54,r'$\vec{B}_{\mathrm{з}}^{\mathrm{гор}}$',ha='right',fontsize=15)
    # Put resultant label below the ray, well away from angular arcs.
    ax.text(x*.64,y*.64-.65,r'$\vec{B}_{\Sigma}^{\mathrm{гор}}$',fontsize=15)

    def angular(radius, lo, hi, label, offset=0.25):
        ax.add_patch(Arc((0,0),2*radius,2*radius,theta1=lo,theta2=hi,color='black',lw=.8))
        mid = math.radians((lo+hi)/2)
        ax.text((radius+offset)*math.cos(mid),(radius+offset)*math.sin(mid),label,
                ha='center',va='center',fontsize=11)
    # Different radii keep the three angle labels distinct.
    angular(min(1.05,x*.28),0,90,r'$\eta_0$',.20)
    angular(min(2.05,x*.62),0,theta,r'$\eta_i$',.28)
    angular(min(2.7,x*.75),theta,90,r'$\eta_0-\eta_i$',.30)
    # Scale is in the report, as in the method's construction instructions.
    stem = f'vector_{int(I[idx]*1000)}mA'
    fig.savefig(OUT/(stem+'.png'),dpi=300,facecolor='white')
    fig.savefig(OUT/(stem+'.pdf'),facecolor='white')
    plt.close(fig)

input_rows = '\n'.join(f'| {j+1} | {int(round(I[j]*1000))} | {f(B[j],2)} | {phi[j]} | {eta[j]} | {phi[j]} |' for j in range(len(I)))
cal_rows = '\n'.join(f'| {ma} | {f(k*ma/1000,4)} | {f(k*ma/1e6,7)} |' for ma in [5,10,15,20,30,40,50])
work_rows = '\n'.join(f'| {int(I[j]*1000)} | {f(Bcalc[j]/1000,5)} | {eta[j]} | {phi[j]} | {f(h)} | {f(h/s,3)} |' for j,h,s in zip(chosen,H,scales))
substitutions = '\n\n'.join(
    r'$$B_{\mathrm{з},' + str(int(I[j]*1000)) + r'}^{\mathrm{гор}}='
    + f(Bcalc[j],3) + r'\frac{\sin ' + str(eta[j]) + r'^\circ}{\sin '
    + str(phi[j]) + r'^\circ}=' + f(h) + r'\;\text{мкТл}.$$'
    for j,h in zip(chosen,H))
diagrams = '\n\n'.join(
    f'![Векторная диаграмма при {int(I[j]*1000)} мА](vector_{int(I[j]*1000)}mA.png)\n\n'
    f'Рисунок {n} — Векторная диаграмма при Iг = {int(I[j]*1000)} мА; ηᵢ = {eta[j]}°. Масштаб: 1 см соответствует {f(s,2)} мкТл.'
    for n,(j,s) in enumerate(zip(chosen,scales),2))

report = r'''# Обработка экспериментальных данных

## Калибровка установки

Использован заданный преподавателем диапазон токов 10–580 мА. Все исходные значения поля выражены в мТл. В исходной записи углы φᵢ отсчитаны от магнитного севера. По подтверждённой геометрии установки ось катушек перпендикулярна направлению север–юг, поэтому при переходе к обозначениям методички:

$$\eta_0=90^\circ,\qquad \eta_i=90^\circ-\varphi_i,\qquad \eta_0-\eta_i=\varphi_i.$$

Значение η₀ получено из геометрии установки, а не из отдельного отсчёта по шкале.

Таблица 1 — Исходные данные и переход к углам методички.

| № | Iг, мА | Bг, мТл (исходное показание) | φᵢ, ° | ηᵢ, ° | η₀ − ηᵢ, ° |
|---:|---:|---:|---:|---:|---:|
INPUT_ROWS

По разделу «Калибровка установки» (с. 26) поле катушек пропорционально току:

$$B_{\mathrm{г}}=kI_{\mathrm{г}}.$$

Для определения калибровочной прямой использованы десять показаний при токах 70–580 мА. Показания при 10 и 40 мА показаны на графике отдельно и в определении коэффициента не участвуют: согласно методичке, при Iг < 60 мА поле определяется по калибровке.

Осреднённая прямая проведена через начало координат согласно зависимости Bг = kIг. Её коэффициент найден минимизацией суммы квадратов отклонений полей от этой прямой:

$$k=\frac{\sum I_{\mathrm{г},j}B_{\mathrm{г},j}}{\sum I_{\mathrm{г},j}^{2}}
=\frac{0{,}9418\;\text{А}\cdot\text{мТл}}{1{,}2613\;\text{А}^{2}}
=0{,}7466899\;\frac{\text{мТл}}{\text{А}}
\approx746{,}7\;\frac{\text{мкТл}}{\text{А}}.$$

Коэффициент записан с одним знаком после запятой в мкТл/А. Для последующих вычислений:

$$B_{\mathrm{г}}[\text{мкТл}]=746{,}7I_{\mathrm{г}}[\text{А}]
=0{,}7467I_{\mathrm{г}}[\text{мА}].$$

![Калибровочная зависимость](calibration.png)

Рисунок 1 — Зависимость индукции поля катушек Гельмгольца от тока и осреднённая прямая.

По требованию с. 26 рассчитаны поля для токов 5, 10, 15, 20, 30, 40 и 50 мА:

$$B_{\mathrm{г}}(5\;\text{мА})=746{,}7\cdot0{,}005=3{,}7335\;\text{мкТл};$$
$$B_{\mathrm{г}}(10\;\text{мА})=746{,}7\cdot0{,}010=7{,}4670\;\text{мкТл};$$
$$B_{\mathrm{г}}(15\;\text{мА})=746{,}7\cdot0{,}015=11{,}2005\;\text{мкТл};$$
$$B_{\mathrm{г}}(20\;\text{мА})=746{,}7\cdot0{,}020=14{,}9340\;\text{мкТл};$$
$$B_{\mathrm{г}}(30\;\text{мА})=746{,}7\cdot0{,}030=22{,}4010\;\text{мкТл};$$
$$B_{\mathrm{г}}(40\;\text{мА})=746{,}7\cdot0{,}040=29{,}8680\;\text{мкТл};$$
$$B_{\mathrm{г}}(50\;\text{мА})=746{,}7\cdot0{,}050=37{,}3350\;\text{мкТл}.$$

Таблица 2 — Поле катушек при малых токах, рассчитанное по калибровке.

| Iг, мА | Bг, мкТл | Bг, мТл |
|---:|---:|---:|
CAL_ROWS

Эти значения являются расчётными. Углы для токов 5, 15, 20, 30 и 50 мА не измерены и не восстанавливаются по калибровке поля. Для построений использованы имеющиеся точки 10, 40 и 70 мА; для 70 мА взято измеренное поле 0,060 мТл.

## Построение векторной диаграммы

Построения выполнены по пп. 1–8 на с. 26–27 и рис. 22, для каждой из трёх точек на отдельном листе А4 альбомной ориентации. На каждом листе масштаб одинаков по обоим направлениям. Чтобы малое поле при 10 мА оставалось различимым, а большое поле при 70 мА помещалось на листе, выбраны следующие масштабы:

| Iг, мА | Масштаб, мкТл/см |
|---:|---:|
| 10 | 0,75 |
| 40 | 3,00 |
| 70 | 6,00 |

При печати файлов PDF необходимо выбрать «Фактический размер» / 100 %, чтобы сохранить масштаб.

Полюс 0 расположен в нижней левой части листа. Луч 0a направлен горизонтально вдоль оси катушек, луч 0b — по направлению север–юг, под углом η₀ = 90° к 0a. Луч 0c образует с 0a угол ηᵢ. На 0a отложен отрезок длиной Bг/m, где m — масштаб соответствующего листа. Через его конец проведена прямая, параллельная 0b, до пересечения с 0c в точке D. Горизонталь через D пересекает 0b в точке A.

Векторы направлены как на рис. 22: 0A — горизонтальная составляющая поля Земли, AD — поле катушек, 0D — результирующее поле:

$$\vec B_{\Sigma}^{\mathrm{гор}}=\vec B_{\mathrm{з}}^{\mathrm{гор}}+\vec B_{\mathrm{г}}.$$

В отличие от условного наклонного луча 0b на рис. 22, здесь 0b вертикален вследствие заданного η₀ = 90°. Углы и длины векторов при построении не изменены ради сходства с иллюстрацией.

DIAGRAMS

При выбранных масштабах длины основания, откладываемого на 0a (равного AD), составляют:

$$l_{10}=\frac{7{,}467}{0{,}75}=9{,}956\;\text{см},\quad
l_{40}=\frac{29{,}868}{3}=9{,}956\;\text{см},\quad
l_{70}=\frac{60{,}000}{6}=10{,}000\;\text{см}.$$

## Определение горизонтальной составляющей магнитного поля Земли

По теореме синусов для треугольника 0AD (п. 8, с. 27):

$$B_{\mathrm{з}}^{\mathrm{гор}}=B_{\mathrm{г}}\frac{\sin\eta_i}{\sin(\eta_0-\eta_i)}.$$

Для трёх выбранных токов:

SUBSTITUTIONS

Таблица 3 — Результаты трёх векторных построений и их расчётная проверка.

| Iг, мА | Bг для построения, мТл | ηᵢ, ° | η₀ − ηᵢ, ° | Bз,гор, мкТл | Длина 0A на чертеже, см |
|---:|---:|---:|---:|---:|---:|
WORK_ROWS

Переход от длины 0A на диаграмме к полю: Bз,гор = m·0A, где 0A выражено в см, а m — в мкТл/см. Например, для 40 мА:

$$B_{\mathrm{з}}^{\mathrm{гор}}=3\cdotLENGTH40=H40\;\text{мкТл}.$$

Среднее значение по трём построениям (п. 7, с. 27):

$$\overline{B}_{\mathrm{з}}^{\mathrm{гор}}
=\frac{B_{\mathrm{з},10}^{\mathrm{гор}}+B_{\mathrm{з},40}^{\mathrm{гор}}+B_{\mathrm{з},70}^{\mathrm{гор}}}{3}
=\frac{H10+H40+H70}{3}=HMEAN\;\text{мкТл}.$$

## Определение вертикальной составляющей и полного поля

По указанию на с. 28 для расчётов принимается αср = 78°.

Вертикальная составляющая:

$$B_{\mathrm{з}}^{\mathrm{верт}}=\overline B_{\mathrm{з}}^{\mathrm{гор}}\tan\alpha_{\mathrm{ср}}
=HMEANPRECISE\cdot\tan78^\circ=VERTICAL\;\text{мкТл}.$$

Полная индукция магнитного поля Земли:

$$B_{\mathrm{з}}=\frac{\overline B_{\mathrm{з}}^{\mathrm{гор}}}{\cos\alpha_{\mathrm{ср}}}
=\frac{HMEANPRECISE}{\cos78^\circ}=TOTAL\;\text{мкТл}.$$

В промежуточных вычислениях сохранены неокруглённые результаты. Количество приведённых десятичных знаков не является оценкой экспериментальной точности. Методичка предусматривает усреднение результатов трёх построений, но отдельной формулы для расчёта итоговой погрешности не задаёт.
'''
values = {'INPUT_ROWS':input_rows,'CAL_ROWS':cal_rows,'WORK_ROWS':work_rows,
          'SUBSTITUTIONS':substitutions,'DIAGRAMS':diagrams,
          'LENGTH40':f(H[1]/scales[1],4),'H10':f(H[0]),'H40':f(H[1]),'H70':f(H[2]),
          'HMEANPRECISE':f(mean,5),'HMEAN':f(mean),'VERTICAL':f(vertical),'TOTAL':f(total)}
for key in sorted(values,key=len,reverse=True):
    report=report.replace(key,values[key])
(OUT/'report.md').write_text(report,encoding='utf-8')
(OUT/'results.json').write_text(json.dumps({'k_microtesla_per_ampere':k,'horizontal':H,'mean':mean,'vertical':vertical,'total':total},indent=2),encoding='utf-8')
print((OUT/'report.md').as_posix())
print(json.dumps({'k':k,'H':H,'mean':mean,'vertical':vertical,'total':total}))
