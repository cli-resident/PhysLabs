"""O-101: seven measured maxima, five-point fit displayed by the lab software."""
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
orders=np.arange(-3,4)
coords=np.array([-8.9181,-5.7544,-2.8898,.0145,2.5594,5.5081,8.1677])
L,d=400.,.090
used=np.abs(orders)<=2
m,x=orders[used],coords[used]
# Use the values displayed in the Graph X(m) window, including its dA.
A,B,sA,sB=2.80,-.112,.0265,.0375
slope,offset=np.polyfit(m,x,1)
assert (round(slope,2),round(offset,3))==(A,B)
wave=A*d/L*1e6
err=sA*d/L*1e6
relative=100*sA/A
np.testing.assert_allclose([wave,err,relative],[630,5.9625,.94642857143])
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
ax.set(xlim=(-2.3,2.3),ylim=(-6.6,6.6),xlabel='Порядок максимума m',ylabel='Координата $x_m$, мм')
ax.set_xticks(m)
ax.set_yticks(x,[f(v) for v in x])
ax.tick_params(labelsize=8,pad=2)
ax.set_axisbelow(True)
ax.grid(True,color='.91',lw=.45)
projections(ax,m,x)
ax.plot(m,x,'ko',ms=4,label='Максимумы')
q=np.array([-2.25,2.25])
ax.plot(q,A*q+B,'k--',lw=1,label='МНК: $x_m$ = '+f(A,2)+'m − '+f(abs(B),3)+' мм')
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
    cell(0,0,'Таблица 1. Координаты максимумов',8)
    cell(0,1,'L = 400 мм',4)
    cell(2,1,'d = 0,090 мм',4)
    rows=[['№ на фото','m','xₘ, мм','В МНК']]
    for idx,k,v,take in zip([5,4,3,1,2,6,7],orders,coords,used):
        rows.append([str(idx),f(k,0),f(v),'да' if take else 'нет'])
    rows+=[['A, мм','B, мм','dA, мм','dB, мм'],
           [f(A,2),f(B,3),f(sA),f(sB)],
           ['h, мм','λ, нм','σλ, нм','δλ, %'],
           [f(A,2),f(wave,0),f(err,2),f(relative,2)] if full else ['']*4]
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
        if mode!='raw':figures(page,14 if mode=='processed' else 0)
        doc.save(out/f'O101_{mode}_A4_NO_MARGINS.pdf',deflate=True,garbage=4)

md=r"""# О-101. Обработка экспериментальных данных

[Таблица 1 с пустыми полями](O101_raw_A4_NO_MARGINS.pdf) · [Заполненная таблица и рисунки](O101_processed_A4_NO_MARGINS.pdf) · [Только рисунки](O101_figures_A4_NO_MARGINS.pdf)

## 11–12. Расстояние до экрана и интерференционная картина

Расстояние от щелей до экрана принято равным L = 400 мм. Расстояние между центрами щелей d = 90 мкм = 0,090 мм.

![Семь максимумов на экране](fringes.png)

Рисунок 1. Интерференционные полосы с отметками максимумов. [Источник снимка](../reference-pr1/o101/figures-a4.pdf).

## 16–18. Координаты максимумов

В [таблице 1 «Координаты максимумов»](O101_processed_A4_NO_MARGINS.pdf) приведены все семь измерений. На графике программы использованы пять центральных максимумов от m = −2 до m = 2. Крайние точки m = ±3 в аппроксимацию не вошли.

## 19. Линейная аппроксимация

![График по пяти центральным максимумам](maxima.png)

Рисунок 2. Пять экспериментальных точек и прямая по коэффициентам программы.

$$
x_m=Am+B=(2{,}80m-0{,}112)\ \text{мм}.
$$

Наклон A равен ширине интерференционной полосы h, поскольку при увеличении порядка на единицу координата максимума изменяется на A. Свободный член B учитывает смещение начала отсчёта.

## 20. Длина волны

С графика программы берём наклон и его среднеквадратичное отклонение.

$$
A=2{,}80\ \text{мм},\qquad \sigma_A=0{,}0265\ \text{мм}.
$$

По формуле (12)

$$
\lambda=\frac{Ad}{L}
=\frac{2{,}80\cdot0{,}090}{400}\ \text{мм}
=0{,}000630\ \text{мм}=630\ \text{нм}.
$$

## 21. Погрешность длины волны

При фиксированных d и L погрешность длины волны определяется погрешностью наклона.

$$
\sigma_\lambda=\frac{d}{L}\sigma_A
=\frac{0{,}090}{400}\cdot0{,}0265\ \text{мм}
=5{,}9625\ \text{нм}\approx6\ \text{нм}.
$$

$$
\delta_\lambda=\frac{\sigma_A}{A}\cdot100\%
=\frac{0{,}0265}{2{,}80}\cdot100\%
\approx0{,}95\%.
$$

## 22. Окончательный результат

$$
\lambda=(630\pm6)\ \text{нм}.
$$

**Вывод.** Координаты пяти центральных максимумов почти линейно зависят от порядка, поэтому соседние светлые полосы расположены примерно через 2,80 мм. По этому расстоянию получена длина волны 630 нм, что соответствует красному свету. Относительная погрешность по наклону прямой составила 0,95 %.
"""
(out/'report.md').write_text(md,encoding='utf8')
