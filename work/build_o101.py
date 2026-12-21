"""Build O-101 from the seven maxima on page 6 of the reference notebook."""
from pathlib import Path
import runpy
import pymupdf as pdf
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'outputs/o101'
out.mkdir(parents=True,exist_ok=True)
helper=Path('skills/physics-lab/scripts/plot_bw.py')
script=next(folder/helper for folder in (root,root/'work/PhysLabs_publish',Path.home()/'.codex') if (folder/helper).exists())
projections=runpy.run_path(str(script))['projections']
m=np.arange(-3,4)
x=np.array([-8.9181,-5.7544,-2.8898,.0145,2.5594,5.5081,8.1677])
L,d=400.,.090
assert m.sum()==0
A,B=(m@x)/(m@m),x.mean()
r=x-(A*m+B)
sA=np.sqrt((r@r)/((len(m)-2)*(m@m)))
wave=A*d/L*1e6
err=sA*d/L*1e6
coeff,cov=np.polyfit(m,x,1,cov=True)
np.testing.assert_allclose([A,B,sA],[*coeff,np.sqrt(cov[0,0])])
def f(v,n=4):
    return f'{v:.{n}f}'.replace('.',',').replace('-','−')
print(A,B,sA,wave,err)

# Reuse the original frame, without the reference document's page layout.
with pdf.open(root/'outputs/reference-pr1/o101/figures-a4.pdf') as doc:
    im=next(i for i in doc[0].get_images() if i[2:4]==(438,340))
    pix=pdf.Pixmap(doc,im[0])
    pix.save(out/'fringes.png')
    ratio=pix.width/pix.height

fig,ax=plt.subplots(figsize=(16/2.54,7/2.54))
fig.subplots_adjust(left=.16,right=.975,bottom=.19,top=.866)
ax.set(xlim=(-3.25,3.25),ylim=(-10,10),xlabel='Порядок максимума m',ylabel='Координата $x_m$, мм')
ax.set_xticks(m)
ax.set_yticks(x,[f(v) for v in x])
ax.tick_params(labelsize=8,pad=2)
ax.set_axisbelow(True)
ax.grid(True,color='.91',lw=.45)
projections(ax,m,x)
ax.plot(m,x,'ko',ms=4,label='Максимумы')
q=np.array([-3.18,3.18])
ax.plot(q,A*q+B,'k--',lw=1,label='МНК: $x_m$ = '+f(A)+'m − '+f(abs(B))+' мм')
ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),ncol=2,fontsize=8,frameon=False,borderaxespad=0)
fig.savefig(out/'maxima.png',dpi=300)
plt.close(fig)

cm=72/2.54
font=pdf.Font(fontfile=matplotlib.font_manager.findfont('DejaVu Sans'))
def rect(x0,y,w,h):
    return pdf.Rect(x0*cm,y*cm,(x0+w)*cm,(y+h)*cm)
def table(page,full):
    page.insert_font(fontname='arial',fontbuffer=font.buffer)
    def cell(col,row,text,w=2):
        box=rect(2*col,row,w,1)
        page.draw_rect(box,width=.6)
        if not text:return
        size=min(10.5,(box.width-5)/font.text_length(text,fontsize=1))
        page.insert_text((box.x0+(box.width-font.text_length(text,fontsize=size))/2,box.y0+.5*cm+.35*size),
                         text,fontname='arial',fontsize=size)
    cell(0,0,'Таблица 1. Координаты максимумов и расчёт по МНК',12)
    cell(0,1,'L = 400 мм',6)
    cell(3,1,'d = 0,090 мм',6)
    rows=[['m','xₘ, мм','m²','m·xₘ, мм','r, мм','r², мм²']]
    for k,v,u in zip(m,x,r):
        rows.append([f(k,0),f(v)]+([str(k*k),f(k*v),f(u),f(u*u,6)] if full else ['']*4))
    rows.append(['Σ']+([f(sum(x)),str(m@m),f(m@x),'0',f(r@r,6)] if full else ['']*5))
    for j,row in enumerate(rows,2):
        for i,v in enumerate(row):cell(i,j,v)
def figures(page,y):
    for name,w in [('fringes',7*ratio),('maxima',16)]:
        area=rect(0,y,w,7)
        page.insert_image(area,filename=str(out/(name+'.png')),keep_proportion=False)
        page.draw_rect(area,width=.6)
        y+=7

for mode in ['raw','processed','figures']:
    with pdf.open() as doc:
        page=doc.new_page(width=21*cm,height=29.7*cm)
        if mode!='figures':table(page,mode=='processed')
        if mode!='raw':figures(page,11 if mode=='processed' else 0)
        doc.save(out/f'O101_{mode}_A4_NO_MARGINS.pdf',deflate=True,garbage=4)

md=r"""# О-101. Обработка экспериментальных данных

[Таблица 1 с пустыми полями](O101_raw_A4_NO_MARGINS.pdf) · [Заполненная таблица и рисунки](O101_processed_A4_NO_MARGINS.pdf) · [Только рисунки](O101_figures_A4_NO_MARGINS.pdf)

## 11–12. Расстояние до экрана и интерференционная картина

Расстояние от щелей до экрана принято равным L = 400 мм. Расстояние между центрами щелей d = 90 мкм = 0,090 мм.

![Семь максимумов на экране](fringes.png)

Рисунок 1. Интерференционные полосы с отметками максимумов. [Источник снимка](../reference-pr1/o101/figures-a4.pdf).

## 16–18. Координаты максимумов

В [таблице 1 «Координаты максимумов и расчёт по МНК»](O101_processed_A4_NO_MARGINS.pdf) приведены семь максимумов от m = −3 до m = 3. Координаты взяты со [страницы 6 тетради](../reference-pr1/o101/notebook.pdf#page=6). Центральной полосе соответствует m = 0.

## 19. Линейная аппроксимация

![График координаты максимума от порядка](maxima.png)

Рисунок 2. Зависимость координаты максимума от его порядка. Пунктиром показана прямая, построенная методом наименьших квадратов.

$$
x_m=Am+B.
$$

Наклон A равен расстоянию между соседними максимумами, то есть ширине полосы h. Свободный член B учитывает смещение начала отсчёта. Поскольку сумма порядков равна нулю, формулы МНК упрощаются.

$$
A=\frac{\sum m x_m}{\sum m^2}
=\frac{79{,}2316}{28}=2{,}8297\ \text{мм}.
$$

$$
B=\frac{\sum x_m}{n}=\frac{-1{,}3126}{7}
\approx-0{,}1875\ \text{мм}.
$$

## 20. Отклонение наклона и длина волны

Остаток r — разность измеренной координаты и значения на прямой. Для m = −3

$$
r_m=x_m-(Am+B),
$$

$$
r_{-3}=-8{,}9181-[2{,}8297\cdot(-3)-0{,}1875]
\approx-0{,}2415\ \text{мм}.
$$

По [таблице 1](O101_processed_A4_NO_MARGINS.pdf) находим среднеквадратичное отклонение наклона. Число степеней свободы равно n − 2, поскольку определены два коэффициента A и B.

$$
\sigma_A=\sqrt{\frac{\sum r_m^2}{(n-2)\sum m^2}}
=\sqrt{\frac{0{,}150009}{5\cdot28}}
\approx0{,}032734\ \text{мм}.
$$

По формуле (12)

$$
\lambda=\frac{Ad}{L}
=\frac{2{,}8297\cdot0{,}090}{400}\ \text{мм}
=636{,}6825\ \text{нм}.
$$

## 21. Погрешность длины волны

При фиксированных d и L учитываем погрешность наклона.

$$
\sigma_\lambda=\frac{d}{L}\sigma_A
=\frac{0{,}090}{400}\cdot0{,}032734\ \text{мм}
\approx7{,}37\ \text{нм}.
$$

$$
\delta_\lambda=\frac{\sigma_A}{A}\cdot100\%
=\frac{0{,}032734}{2{,}8297}\cdot100\%
\approx1{,}16\%.
$$

## 22. Окончательный результат

$$
h=(2{,}830\pm0{,}033)\ \text{мм}.
$$

$$
\lambda=(636{,}7\pm7{,}4)\ \text{нм}.
$$

**Вывод.** Координаты семи максимумов почти линейно зависят от их порядка, поэтому расстояние между соседними светлыми полосами практически постоянно. По ширине полосы 2,830 мм при L = 400 мм получена длина волны 636,7 нм, что соответствует красному свету. Относительная погрешность по наклону прямой составила 1,16 %.
"""
(out/'report.md').write_text(md,encoding='utf8')
