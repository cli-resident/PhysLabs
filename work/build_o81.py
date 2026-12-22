"""O-81. Rebuild with numpy, matplotlib and PyMuPDF."""
from pathlib import Path
import runpy
import pymupdf as pdf
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'outputs/o81'
out.mkdir(parents=True,exist_ok=True)
helper=Path('skills/physics-lab/scripts/plot_bw.py')
script=next(folder/helper for folder in (root,root/'work/PhysLabs_publish',Path.home()/'.codex') if (folder/helper).exists())
projections=runpy.run_path(str(script))['projections']
# The series selected from outputs/reference-pr1/o81/report.md
z=np.arange(350,391,2)
u=np.array([1.21,1.20,1.27,1.35,1.47,1.60,1.55,1.37,1.23,1.17,1.18,1.22,1.31,1.37,1.40,1.33,1.27,1.18,1.12,1.11,1.11])
mins=np.where((u[1:-1]<u[:-2]) & (u[1:-1]<u[2:]))[0]+1
assert list(z[mins])==[352,368]
dz=z[mins[1]]-z[mins[0]]
lam=2*dz/10
nu=3e8/(lam/100)
ratio=(.06/.26)**2
n2=np.sqrt(2/(1-ratio))
d3=np.arange(5)/2
v3=np.array([.65,.79,.59,.31,.25])
T=(v3/v3[0])**2
d4=18*np.arange(1,6)
v4=np.array([.77,.83,.55,.45,.33])
I=(v4[0]/v4)**2
def fit(d,r):
    y=np.log(r)
    k,b=np.polyfit(d,y,1)
    centered=d-d.mean()
    assert np.isclose(k,centered@y/(centered@centered))
    return y,k,b
y3,k3,b3=fit(d3,T)
y4,k4,b4=fit(d4,I)
sigma=-2/k3
n3=np.sqrt(1+(lam/(2*np.pi*sigma))**2)
print(lam,nu,n2,sigma,n3,(n2-n3)/n2*100,k4*1000)
def f(x,n=2):
    return f'{x:.{n}f}'.replace('.',',').replace('-','−')
def plot(name,x,y,xlabel,ylabel,k=None,b=None):
    fig,ax=plt.subplots(figsize=(16/2.54,7/2.54))
    stand=k is None
    fig.subplots_adjust(left=.133 if stand else .174,right=.972,bottom=.18,top=.95 if stand else .867)
    ax.set_xlabel(xlabel,fontsize=9,labelpad=2)
    ax.set_ylabel(ylabel,fontsize=9,labelpad=4)
    ax.tick_params(labelsize=8,pad=2)
    ax.set_axisbelow(True)
    ax.set_xticks(x,[f(v,1 if name=='tunnel' else 0) for v in x])
    ax.grid(color='.91',lw=.45)
    if stand:
        ax.tick_params(axis='x',labelsize=7.3)
        ax.set_xlim(349,391)
        ax.set_ylim(1.075,1.63)
        ax.set_yticks([])
        # Separate the closely spaced readings with leader lines.
        levels=np.unique(y)
        pos=levels.copy()
        for i in range(1,len(pos)):pos[i]=max(pos[i],pos[i-1]+.028)
        assert pos[-1]<1.63
        for v,h in zip(levels,pos):
            ax.plot([349,348.15],[v,h],color='k',lw=.45,clip_on=False)
            ax.text(347.95,h,f(v),ha='right',va='center',fontsize=7.3)
        ax.yaxis.set_label_coords(-.129,.5)
        ax.plot(x,y,'ko-',ms=3,lw=.85)
        ax.plot(x[mins],y[mins],'ko',mfc='none',ms=7)
    else:
        line=k*x+b
        pad=(x[-1]-x[0])*.045
        ax.set_xlim(x[0]-pad,x[-1]+pad)
        ax.set_ylim(min(y.min(),line.min())-.19,max(y.max(),line.max())+.19)
        ax.set_yticks(np.sort(y),[f(v,4) for v in np.sort(y)])
        ax.plot(x,y,'ko',ms=4,label='Измерения')
        eq=ylabel+' = '+f(k,5 if name=='tunnel' else 6)+'d'+(' + ' if b>0 else ' − ')+f(abs(b),5)
        ax.plot(x,line,'k--',lw=1,label='МНК: '+eq)
        ax.legend(loc='lower center',bbox_to_anchor=(.5,1.005),ncol=2,fontsize=8,frameon=False,borderaxespad=0)
    projections(ax,x,y)
    fig.savefig(out/(name+'.png'),dpi=300,facecolor='white')
    plt.close(fig)
plot('standing',z,u,'Координата приёмника z, мм','U, В')
plot('tunnel',d3,y3,'Воздушный зазор d, см','ln T',k3,b3)
plot('absorption',d4,y4,'Толщина слоя d, мм','$\\ln(I_1/I_N)$',k4,b4)

cm=72/2.54
font=pdf.Font(fontfile=matplotlib.font_manager.findfont('DejaVu Sans'))
def page(doc):
    p=doc.new_page(width=21*cm,height=29.7*cm)
    p.insert_font(fontname='dejavu',fontbuffer=font.buffer)
    return p
def cell(p,i,j,text,w=1,h=1):
    r=pdf.Rect(2*i*cm,j*cm,2*(i+w)*cm,(j+h)*cm)
    p.draw_rect(r,width=.6)
    if not text:return
    lines=text.split('|')
    if text.startswith('$'):
        from matplotlib.mathtext import math_to_image
        from io import BytesIO
        for k,line in enumerate(lines):
            buf=BytesIO()
            math_to_image(line,buf,format='pdf',dpi=300)
            with pdf.open(stream=buf.getvalue(),filetype='pdf') as sub:
                size=sub[0].rect
                factor=min(1.,(r.width-5)/size.width,(r.height/len(lines)-1.6)/size.height)
                cx=(r.x0+r.x1)/2
                cy=r.y0+r.height*(k+.5)/len(lines)
                dx,dy=size.width*factor/2,size.height*factor/2
                p.show_pdf_page(pdf.Rect(cx-dx,cy-dy,cx+dx,cy+dy),sub,0)
        return
    size=min(10.3,(r.width-4)/max(font.text_length(line,fontsize=1) for line in lines))
    for k,line in enumerate(lines):
        x=r.x0+(r.width-font.text_length(line,fontsize=size))/2
        y=r.y0+r.height/2+size*(.35+1.15*(k-(len(lines)-1)/2))
        p.insert_text((x,y),line,fontname='dejavu',fontsize=size)
def row(p,j,values):
    for i,txt in enumerate(values):cell(p,i,j,txt)
def tables(doc,full):
    p=page(doc)
    cell(p,0,0,'Таблица 1. Стоячая волна',6)
    row(p,1,['$z_{изл}$, мм','z, мм','U, В','Δz, мм','λ, см','ν = c/λ, Гц'])
    for i,txt in [(0,'50'),(3,str(dz)),(4,f(lam,1)),(5,f(nu/1e9,3)+'·10⁹')]:
        cell(p,i,2,txt if full or i==0 else '',1,21)
    for j,(a,b) in enumerate(zip(z,u),2):
        cell(p,1,j,str(a))
        cell(p,2,j,f(b))
    cell(p,0,23,'Таблица 2. Поляризация при отражении',5)
    row(p,24,['φ','${U}_{min}$, В','${U}_{max}$, В','$(E_{min}/E_{max})^2$|$=(U_{min}/U_{max})^2$','n'])
    row(p,25,['π/4','0,06','0,26',f(ratio,5) if full else '',f(n2,3) if full else ''])
    p=page(doc)
    cell(p,0,0,'Таблица 3. Волновой туннельный эффект',5)
    row(p,1,['φ','d, см','U, В','T = U²/U₀²','ln T'])
    cell(p,0,2,'π/2',1,5)
    for j in range(5):
        vals=[f(d3[j],1),f(v3[j]),f(T[j],4) if full or j==0 else '',f(y3[j],4) if full or j==0 else '']
        for i,v in enumerate(vals,1):cell(p,i,j+2,v)
    cell(p,0,7,'Таблица 4. Поглощение в дереве, d₁ = 18 мм',5)
    row(p,8,['N','d = d₁N, мм','$U_N$, В','$I_1/I_N=$|$U_1^2/U_N^2$','$\\ln(I_1/I_N)$'])
    for j in range(5):
        row(p,9+j,[str(j+1),str(d4[j]) if full or j==0 else '',f(v4[j]),f(I[j],4) if full or j==0 else '',f(y4[j],4) if full or j==0 else ''])
    return p
def graphs(p,start,names):
    for j,name in enumerate(names):
        y=start+7*j
        box=pdf.Rect(0,y*cm,16*cm,(y+7)*cm)
        p.insert_image(box,filename=str(out/(name+'.png')),keep_proportion=False)
        p.draw_rect(box,width=.6)
for mode in ['raw','processed','figures','standing']:
    with pdf.open() as doc:
        if mode=='standing':
            graphs(page(doc),0,['standing'])
        elif mode=='figures':
            graphs(page(doc),0,['standing','tunnel','absorption'])
        else:
            p=tables(doc,mode=='processed')
            if mode=='processed':
                graphs(p,14,['tunnel','absorption'])
                graphs(page(doc),0,['standing'])
        doc.save(out/f'O81_{mode}_A4_NO_MARGINS.pdf',deflate=True,garbage=4)

md=r"""# О-81. Обработка экспериментальных данных

[Исходные таблицы](O81_raw_A4_NO_MARGINS.pdf) · [Заполненные таблицы и графики](O81_processed_A4_NO_MARGINS.pdf) · [Все графики](O81_figures_A4_NO_MARGINS.pdf)

## Опыт 1. Стоячая волна

> **Здесь вклеить таблицу 1 «Стоячая волна» (12 × 23 см).**
>
> Лист 1 · [Исходная таблица](O81_raw_A4_NO_MARGINS.pdf#page=1) · [Заполненная таблица](O81_processed_A4_NO_MARGINS.pdf#page=1)

Соседние минимумы напряжения наблюдаются при 352 мм (1,20 В) и 368 мм (1,17 В). Между ними при 360 мм напряжение достигает 1,60 В.

[График 1. Стоячая волна — отдельный лист для печати](O81_standing_A4_NO_MARGINS.pdf)

![Напряжение на приёмнике в зависимости от координаты](standing.png)

Расстояние между соседними узлами равно половине длины волны.

$$
\Delta z=z_2-z_1=368-352=16\ \text{мм}.
$$

$$
\lambda=2\Delta z=2\cdot16=32\ \text{мм}=3{,}2\ \text{см}.
$$

$$
\nu=\frac{c}{\lambda}=\frac{3\cdot10^8}{0{,}032}
=9{,}375\cdot10^9\ \text{Гц}=9{,}375\ \text{ГГц}.
$$

## Опыт 2. Поляризация при отражении

> **Здесь вклеить таблицу 2 «Поляризация при отражении» (10 × 3 см).**
>
> Лист 1 · [Исходная таблица](O81_raw_A4_NO_MARGINS.pdf#page=1) · [Заполненная таблица](O81_processed_A4_NO_MARGINS.pdf#page=1)

При повороте приёмного рупора напряжение менялось от 0,06 до 0,26 В. Различие максимума и ненулевого минимума согласуется с эллиптической поляризацией.

$$
\left(\frac{E_{\min}}{E_{\max}}\right)^2
=\left(\frac{U_{\min}}{U_{\max}}\right)^2
=\left(\frac{0{,}06}{0{,}26}\right)^2\approx0{,}05325.
$$

При угле падения 45° показатель преломления парафина по формуле (26) равен

$$
n_2=\frac{\sqrt{2}}{\sqrt{1-(U_{\min}/U_{\max})^2}}
=\sqrt{\frac{2}{1-0{,}05325}}\approx1{,}453.
$$

## Опыт 3. Волновой туннельный эффект

> **Здесь вклеить таблицу 3 «Волновой туннельный эффект» (10 × 7 см).**
>
> Лист 2 · [Исходная таблица](O81_raw_A4_NO_MARGINS.pdf#page=2) · [Заполненная таблица](O81_processed_A4_NO_MARGINS.pdf#page=2)

За опорное напряжение берём U₀ = 0,65 В при нулевом зазоре. Интенсивность пропорциональна квадрату напряжения. Для d = 1 см получаем

$$
T=\left(\frac{U}{U_0}\right)^2
=\left(\frac{0{,}59}{0{,}65}\right)^2\approx0{,}8239,
\qquad \ln T\approx-0{,}1937.
$$

![Логарифм коэффициента прохождения и ширина зазора](tunnel.png)

По формуле (21) наклон прямой равен −2/σ. Для прямой y = kd + b по всем пяти точкам используем метод наименьших квадратов. Здесь y = ln T, d выражено в сантиметрах.

$$
k_3=\frac{\sum(d_i-\overline{d})y_i}{\sum(d_i-\overline{d})^2}
=\frac{-2{,}84648}{2{,}5}\approx-1{,}13859\ \text{см}^{-1}.
$$

$$
b_3=\overline{y}-k_3\overline{d}
=-0{,}63908+1{,}13859\cdot1=0{,}49951.
$$

Глубина проникновения волны

$$
\sigma=-\frac{2}{k_3}=\frac{2}{1{,}13859}\approx1{,}757\ \text{см}.
$$

По формуле (22) при φ = 90° и λ = 3,2 см

$$
n_3=\sqrt{1+\left(\frac{\lambda}{2\pi\sigma}\right)^2}
=\sqrt{1+\left(\frac{3{,}2}{2\pi\cdot1{,}757}\right)^2}
\approx1{,}041.
$$

**Сравнение с опытом 2.** Относительное расхождение составляет

$$
\frac{|n_2-n_3|}{n_2}\cdot100\%
=\frac{|1{,}453-1{,}041|}{1{,}453}\cdot100\%
\approx28{,}4\%.
$$

При d = 0,5 см напряжение выросло до 0,79 В, поэтому T = 1,4772. Эта точка отклоняется от модели экспоненциального убывания и влияет на оценку наклона.

## Опыт 4. Поглощение электромагнитных волн

> **Здесь вклеить таблицу 4 «Поглощение в дереве» (10 × 7 см).**
>
> Лист 2 · [Исходная таблица](O81_raw_A4_NO_MARGINS.pdf#page=2) · [Заполненная таблица](O81_processed_A4_NO_MARGINS.pdf#page=2)

Толщина одной деревянной пластины d₁ = 18 мм. Опорное напряжение U₁ = 0,77 В измерено с одной пластиной. Для трёх пластин

$$
d=Nd_1=3\cdot18=54\ \text{мм}.
$$

$$
\frac{I_1}{I_N}=\left(\frac{U_1}{U_N}\right)^2
=\left(\frac{0{,}77}{0{,}55}\right)^2=1{,}96,
\qquad \ln(1{,}96)\approx0{,}6729.
$$

![Логарифм отношения интенсивностей и толщина деревянного слоя](absorption.png)

По закону Бугера логарифм отношения интенсивностей зависит от добавленной толщины слоя.

$$
y=\ln\left(\frac{I_1}{I_N}\right)=\alpha(d-d_1).
$$

Наклон наилучшей прямой по пяти точкам даёт коэффициент затухания. Толщина d выражена в миллиметрах.

$$
k_4=\frac{\sum(d_i-\overline{d})y_i}{\sum(d_i-\overline{d})^2}
=\frac{83{,}04386}{3240}\approx0{,}025631\ \text{мм}^{-1}.
$$

$$
b_4=\overline{y}-k_4\overline{d}
\approx0{,}65835-0{,}0256308\cdot54\approx-0{,}72571.
$$

$$
\alpha=k_4\approx0{,}02563\ \text{мм}^{-1}=25{,}63\ \text{м}^{-1}.
$$

При двух пластинах U₂ = 0,83 В превышает U₁, поэтому логарифм отрицателен. Далее напряжение снижается до 0,33 В при пяти пластинах.

**Вывод.** По расстоянию между узлами стоячей волны получены длина волны 3,2 см и частота 9,375 ГГц. Показатели преломления парафина по отражению и туннельному эффекту составили 1,453 и 1,041, расхождение — 28,4 %. С увеличением толщины дерева интенсивность в целом уменьшалась, коэффициент затухания составил 25,63 м⁻¹.
"""
(out/'report.md').write_text(md,encoding='utf8')
