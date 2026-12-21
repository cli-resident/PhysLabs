from pathlib import Path
import numpy as np
import pymupdf as pdf
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[1]
out=root/'outputs/e3'
out.mkdir(parents=True,exist_ok=True)
A=np.array([1.46,2.81,3.96,4.86,5.62,6.25,6.76,7.20,7.56,7.85,8.17])
B=np.array([A[-1],6.86,6.04,5.22,4.52,3.92,3.40,2.95,2.56,2.26,1.97,1.71,1.51,1.32,1.17,1.02,.91,.78])
D=np.array([1.42,1.42,1.46,1.48,1.41,1.43,1.39,1.37,1.37,1.35])
x=np.arange(4,45,4)
z=4*np.arange(len(B))
assert B[-2] > .1*B[0] >= B[-1]
s=D.std(ddof=1)
dev=D-D.mean()
def f(v,n=2):return f'{v:.{n}f}'.replace('.',',')
def ticks(ax,y,right=False):
    yy=np.sort(y)
    vals=ax.transAxes.inverted().transform(ax.transData.transform(np.c_[yy*0,yy]))[:,1]
    pos=vals.copy()
    for i in range(1,len(pos)):pos[i]=max(pos[i],pos[i-1]+.049)
    pos[-1]=min(pos[-1],.989)
    for i in range(len(pos)-2,-1,-1):pos[i]=min(pos[i],pos[i+1]-.049)
    assert pos[0]>-.01
    for v,p,q in zip(yy,vals,pos):
        a,b,c=(1,1.017,1.022) if right else (0,-.017,-.022)
        ax.plot([a,b],[p,q],transform=ax.transAxes,clip_on=False,color='k',lw=.48)
        ax.text(c,q,f(v),ha='left' if right else 'right',va='center',transform=ax.transAxes,fontsize=8)

def projections(ax, x, y, right=False):
    # Draw to the visible axes even when the lower limit is nonzero or logarithmic.
    left, right_edge = ax.get_xlim()
    bottom = ax.get_ylim()[0]
    style = dict(colors='0.45', linewidths=0.55, linestyles=(0, (2, 2)), zorder=1.7)
    ax.hlines(y, x, right_edge if right else left, **style)
    ax.vlines(x, bottom, y, **style)

def frame(t,label):
    fig,ax=plt.subplots(figsize=(16/2.54,7/2.54))
    fig.subplots_adjust(left=.115,right=.902,bottom=.18,top=.964)
    ax.set_xticks(t)
    ax.set_xlim(t.min()-1,t.max()+1)
    ax.tick_params(axis='x',labelsize=8,pad=1)
    ax.set_xlabel('t, с',fontsize=9,labelpad=1)
    ax.set_ylabel(label,fontsize=9,labelpad=29)
    ax.tick_params(axis='y',which='both',left=False,labelleft=False)
    ax.grid(True,which='both',color='.91',lw=.4)
    ax.set_axisbelow(True)
    return fig,ax
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=300)
    plt.close(fig)
fig,ax=frame(z,'U, В')
ax.set_ylim(0,8.6)
ax.set_yticks(np.arange(9))
for t,y,j,m,l in [(x,A,6.3,'o-','Зарядка'),(z,B,.37*B[0],'s--','Разрядка')]:
    ax.plot(t,y,m,color='k',ms=3,lw=.95,label=l)
    i=int(t[0]==0)
    projections(ax,t,y,right=bool(i))
    ax.errorbar(t[i],y[i],yerr=s,color='k',capsize=3,fmt='none')
    h=np.interp(j,y,t) if i==0 else np.interp(j,y[::-1],t[::-1])
    ax.plot([0,h,h],[j,j,0],'k:',lw=.85)
    ax.text(4.2 if i else 12,j+.16,f(j,2 if not i else 3)+' В',fontsize=8,ha='center',bbox=dict(fc='white',ec='none',pad=.3))
    ax.annotate(f(h)+' с',(h,1.1),(h+(-7 if not i else 7),1.1),ha='center',va='center',fontsize=8,arrowprops=dict(arrowstyle='-',lw=.6))
ticks(ax,A)
ticks(ax,B,True)
ax.legend(fontsize=7.4,loc='center right',bbox_to_anchor=(1,.875),ncol=2,columnspacing=.8,handlelength=1.6,handletextpad=.4,borderpad=.22,framealpha=1)
save(fig,'curves')
results=[]
for t,y,name,label in [(x,10-A,'charge','ε − U, В'),(z,B,'discharge','U, В')]:
    fig,ax=frame(t,label)
    ax.set_yscale('log')
    ax.set_ylim(y[-1]*.87,y[0]*1.14)
    ticks(ax,y)
    projections(ax,t,y)
    ax.errorbar(t,y,yerr=s,fmt='ko-',ms=3,capsize=3,lw=.65,elinewidth=1,label='Опыт ± σᵤ')
    vals=[]
    for k,ls,l in [(0,'-','По крайним точкам'),(1,'--','Мин. τ'),(-1,':','Макс. τ')]:
        u,v=y[0]+k*s,y[-1]-k*s
        vals.append((t[-1]-t[0])/np.log(u/v))
        ax.plot([t[0],t[-1]],[u,v],ls,color='k',lw=1,label=l)
    ax.legend(loc='upper right',fontsize=7.6,framealpha=1)
    save(fig,name)
    results.append(vals)
print(results)
M=72/2.54
def page(doc):return doc.new_page(width=21*M,height=29.7*M)
font=pdf.Font(fontfile='C:/Windows/Fonts/arial.ttf')
def cell(p,i,j,n,txt,h=1):
    r=pdf.Rect(i*2*M,j*M,(i+n)*2*M,(j+h)*M)
    p.draw_rect(r,width=.65)
    if not txt:return
    lines=txt.split('|')
    size=min(11,(r.width-4)/max(font.text_length(line,fontsize=1) for line in lines))
    p.insert_font(fontname='arial',fontbuffer=font.buffer)
    for k,line in enumerate(lines):
        y=r.y0+M*h*.5+size*(.35+1.12*(k-(len(lines)-1)/2))
        p.insert_text((r.x0+(r.width-font.text_length(line,fontsize=size))/2,y),line,fontname='arial',fontsize=size)
def tables(full):
    doc=pdf.open()
    p=page(doc)
    # Page 6. Wrap long time series without scaling the 2 cm measurement columns.
    def band(j,label,values):
        label_cols=7-len(values)
        cell(p,0,j,label_cols,label)
        for k,v in enumerate(values):
            cell(p,label_cols+k,j,1,v)
    cell(p,0,0,7,'Таблица 1. Зарядка      ε = 10 В      Δt = 4 с      C = 2000 мкФ')
    cell(p,7,0,1,'τзар ± Δτзар,|с')
    cell(p,7,1,1,'25,97|± 0,46' if full else '',6)
    for j,k in [(1,0),(4,6)]:
        vals=A[k:k+6]
        pad=['']*(6-len(vals))
        band(j,'Время|зарядки t, с',[str(t) for t in x[k:k+6]]+pad)
        band(j+1,'U, В',[f(v) for v in vals]+pad)
        band(j+2,'ε − U, В',[f(10-v) if full else '' for v in vals]+pad)
    cell(p,0,7,7,'Таблица 2. Разрядка')
    cell(p,7,7,1,'τраз ± Δτраз,|с')
    cell(p,7,8,1,'28,95|± 0,71' if full else '',6)
    for j,k in enumerate(range(0,len(B),6)):
        band(8+2*j,'Время|разряда t, с',[str(t) for t in z[k:k+6]])
        band(9+2*j,'U, В',[f(v) for v in B[k:k+6]])
    cell(p,0,14,4,'Таблица 3. Повторные измерения')
    for k,label in enumerate(['i','Uᵢ, В','Uᵢ − Ū, В','(Uᵢ − Ū)², В²']):
        cell(p,k,15,1,label)
    for j,(v,d) in enumerate(zip(D,dev)):
        for k,value in enumerate([str(j+1),f(v),f(d) if full else '',f(d*d,4) if full else '']):
            cell(p,k,16+j,1,value)
    if full:
        p=page(doc)
        for j,name in enumerate(['curves','charge','discharge']):
            r=pdf.Rect(0,j*7*M,16*M,(j+1)*7*M)
            p.insert_image(r,filename=str(out/(name+'.png')),keep_proportion=False)
            p.draw_rect(r,width=.65)
    doc.save(out/('E3_'+('processed' if full else 'raw')+'_A4_NO_MARGINS.pdf'),garbage=4,deflate=True)
tables(False)
tables(True)

md=r"""# Э-3. Обработка экспериментальных данных

ε = 10 В, Δt = 4 с, C = 2000 мкФ. Время t = mΔt, где m — число нажатий «Запуск».

**Таблицы для печати · страница 1**

- **[Таблица 1. Зарядка](E3_processed_A4_NO_MARGINS.pdf)**
- **[Таблица 2. Разрядка](E3_processed_A4_NO_MARGINS.pdf)**
- **[Таблица 3. Повторные измерения](E3_processed_A4_NO_MARGINS.pdf)**

[Исходные таблицы с пустыми полями для расчётов](E3_raw_A4_NO_MARGINS.pdf)

## 1. Источники погрешности

Систематические погрешности связаны с градуировкой интервала Δt и частичной разрядкой через вольтметр. Случайный разброс вызван изменением длительности нажатия кнопки и времени срабатывания реле.

На диапазоне 10 В паспортные погрешности В7-27 и В7-16 по методичке равны 0,003 и 0,006 В соответственно. Обе меньше полученного σᵤ, поэтому для этих приборов инструментальной погрешностью пренебрегаем.

## 2. Погрешность единичного измерения

Для оценки погрешности используем десять измерений после одного цикла зарядки (см. **[таблицу 3 «Повторные измерения»](E3_processed_A4_NO_MARGINS.pdf)**).

$$
\overline{U}=\frac{\sum_{i=1}^{10} U_i}{10}=\frac{14{,}10}{10}=1{,}41\ \text{В}.
$$

Для первого измерения отклонение равно 1,42 − 1,41 = 0,01 В, его квадрат равен 0,0001 В².

$$
\sigma_U=\sqrt{\frac{\sum_{i=1}^{10}(U_i-\overline{U})^2}{10-1}}
=\sqrt{\frac{0{,}0152}{9}}=0{,}0411\ \text{В}.
$$

## 3. Графическое определение постоянных времени

Кривые напряжения строим по данным **[таблицы 1 «Зарядка»](E3_processed_A4_NO_MARGINS.pdf)** и **[таблицы 2 «Разрядка»](E3_processed_A4_NO_MARGINS.pdf)**. За начальное напряжение разрядки принимаем последнее напряжение зарядки U₀ = 8,17 В. Отсчёт времени начинаем заново. Порог 0,1U₀ = 0,817 В впервые пройден при t = 68 с (0,78 В).

![Рисунок 1. Зарядка и разрядка](curves.png)

Рисунок 1. Слева подписаны напряжения зарядки, справа — разрядки. При t = 4 с отмечены интервалы длиной 2σᵤ = 0,0822 В.

Уровни для зарядки и разрядки равны 0,63ε = 6,30 В и 0,37U₀ = 3,0229 В. Оба пересечения лежат между 24 и 28 с. На отрезке между соседними точками используем линейную интерполяцию.

$$
t_* = t_1+(t_2-t_1)\frac{U_*-U_1}{U_2-U_1}.
$$

$$
\tau_{\text{зар}}=24+4\frac{6{,}30-6{,}25}{6{,}76-6{,}25}=24{,}39\ \text{с}.
$$

$$
\tau_{\text{раз}}=24+4\frac{3{,}40-3{,}0229}{3{,}40-2{,}95}=27{,}35\ \text{с}.
$$

## 4. Проверка экспоненциальной зависимости

Для зарядки вычисляем ε − U (см. [таблицу 1](E3_processed_A4_NO_MARGINS.pdf)). Для первой точки ε − U = 10 − 1,46 = 8,54 В. Для разрядки берём U из [таблицы 2](E3_processed_A4_NO_MARGINS.pdf).

На логарифмической оси отмечены значения напряжений в вольтах. Для каждой точки показан интервал ±σᵤ. Штриховая и пунктирная прямые построены по крайним точкам по п. 6.

![Рисунок 2. Зарядка](charge.png)

Рисунок 2. Зарядка в полулогарифмическом масштабе, Y = ε − U.

![Рисунок 3. Разрядка](discharge.png)

Рисунок 3. Разрядка в полулогарифмическом масштабе, Y = U.

Обе зависимости близки к прямым в полулогарифмическом масштабе. Отклонения от прямых систематически превышают σᵤ на части интервала. Экспоненциальный закон выполняется приближённо.

## 5. Постоянные времени по формуле (13)

По первой и последней точкам из [таблиц 1 и 2](E3_processed_A4_NO_MARGINS.pdf) находим постоянные времени.

$$
\tau=\frac{t_{\text{к}}-t_{\text{н}}}{\ln(Y_{\text{н}}/Y_{\text{к}})}.
$$

$$
\tau_{\text{зар}}=\frac{44-4}{\ln(8{,}54/1{,}83)}=25{,}97\ \text{с}.
$$

$$
\tau_{\text{раз}}=\frac{68-0}{\ln(8{,}17/0{,}78)}=28{,}95\ \text{с}.
$$

Значения выше графических на 1,58 с при зарядке и на 1,60 с при разрядке.

## 6. Оценка случайной погрешности

Прямой, пересекающей все интервалы ±σᵤ, нет ни для одной серии. Например, при зарядке в середине интервала (24 с) нижняя граница прямых через крайние интервалы равна √((8,54 − 0,0411)·(1,83 − 0,0411)) = 3,899 В. Верхняя граница опыта равна 3,75 + 0,0411 = 3,791 В.

Поэтому оценим только влияние разброса двух крайних точек на формулу (13). Для наиболее крутого наклона берём верхний конец первого интервала и нижний конец последнего, для наиболее пологого — наоборот.

$$
\tau_{\min,\max}=\frac{t_{\text{к}}-t_{\text{н}}}
{\ln[(Y_{\text{н}}\pm\sigma_U)/(Y_{\text{к}}\mp\sigma_U)]},
\qquad \Delta\tau=\frac{\tau_{\max}-\tau_{\min}}{2}.
$$

**Зарядка**

$$
\tau_{\min}=\frac{40}{\ln(8{,}5811/1{,}7889)}=25{,}511\ \text{с},
\quad \tau_{\max}=\frac{40}{\ln(8{,}4989/1{,}8711)}=26{,}430\ \text{с}.
$$

$$
\Delta\tau_{\text{зар}}=\frac{26{,}430-25{,}511}{2}\approx0{,}46\ \text{с}.
$$

**Разрядка**

$$
\tau_{\min}=\frac{68}{\ln(8{,}2111/0{,}7389)}=28{,}238\ \text{с},
\quad \tau_{\max}=\frac{68}{\ln(8{,}1289/0{,}8211)}=29{,}661\ \text{с}.
$$

$$
\Delta\tau_{\text{раз}}=\frac{29{,}661-28{,}238}{2}\approx0{,}71\ \text{с}.
$$

## 7. Результат по крайним точкам

$$
\tau_{\text{зар}}=(25{,}97\pm0{,}46)\ \text{с}.
$$

$$
\tau_{\text{раз}}=(28{,}95\pm0{,}71)\ \text{с}.
$$

Погрешности учитывают только разброс крайних измерений. Расхождение двух методов превышает эти оценки.
"""
(out/'report.md').write_text(md,encoding='utf8')
