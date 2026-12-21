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
# Bound the measured intervals with straight lines through the common initial value.
results=[]
for t,y,y0,name,label in [(x,10-A,10.,'charge','ε − U, В'),(z,B,B[0],'discharge','U, В')]:
    tau=(t[-1]-t[0])/np.log(y[0]/y[-1])
    times=t[t>0]
    obs=y[t>0]
    lower=times/np.log(y0/(obs-s))
    upper=times/np.log(y0/(obs+s))
    i,j=lower.argmin(),upper.argmax()
    lo,hi=lower[i],upper[j]
    err=(hi-lo)/2
    assert np.all(y0*np.exp(-times/lo)<=obs-s+1e-10)
    assert np.all(y0*np.exp(-times/hi)>=obs+s-1e-10)
    assert lo < tau < hi
    results.append((tau,lo,hi,err,times[i],times[j],obs[i],obs[j]))
    fig,ax=frame(np.r_[0,times],label)
    ax.set_yscale('log')
    ax.set_xlim(0,t[-1]+1)
    ax.set_ylim(y0*np.exp(-t[-1]/lo)*.92,y0*1.12)
    ticks(ax,np.r_[y0,obs])
    projections(ax,times,obs)
    ax.errorbar(times,obs,yerr=s,fmt='ko',ms=3,capsize=2.7,elinewidth=.9,label='Опыт ± σᵤ',zorder=4)
    for bound,style,caption in [(lo,'-','τ мин.'),(hi,'--','τ макс.')]:
        ax.plot([0,t[-1]],[y0,y0*np.exp(-t[-1]/bound)],style,color='k',lw=.95,
                label=caption+' = '+f(bound)+' с')
    ax.legend(loc='upper right',fontsize=7.6,framealpha=1)
    save(fig,name)
print(results)
def summary(k):
    tau,_,_,err,*_=results[k]
    return f(tau,1)+'|± '+f(err,1)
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
def graph_page(doc,names):
    p=page(doc)
    for j,name in enumerate(names):
        r=pdf.Rect(0,j*7*M,16*M,(j+1)*7*M)
        p.insert_image(r,filename=str(out/(name+'.png')),keep_proportion=False)
        p.draw_rect(r,width=.65)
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
    cell(p,7,1,1,summary(0) if full else '',6)
    for j,k in [(1,0),(4,6)]:
        vals=A[k:k+6]
        pad=['']*(6-len(vals))
        band(j,'Время|зарядки t, с',[str(t) for t in x[k:k+6]]+pad)
        band(j+1,'U, В',[f(v) for v in vals]+pad)
        band(j+2,'ε − U, В',[f(10-v) if full else '' for v in vals]+pad)
    cell(p,0,7,7,'Таблица 2. Разрядка')
    cell(p,7,7,1,'τраз ± Δτраз,|с')
    cell(p,7,8,1,summary(1) if full else '',6)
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
        graph_page(doc,['curves','charge','discharge'])
    doc.save(out/('E3_'+('processed' if full else 'raw')+'_A4_NO_MARGINS.pdf'),garbage=4,deflate=True)
tables(False)
tables(True)
with pdf.open() as pair:
    graph_page(pair,['charge','discharge'])
    pair.save(out/'E3_figures_2_3_A4_NO_MARGINS.pdf',deflate=True)

md=r"""# Э-3. Обработка экспериментальных данных

ε = 10 В, Δt = 4 с, C = 2000 мкФ, U₀ = 8,17 В.

**Таблицы для печати · страница 1**

- **[Таблица 1. Зарядка](E3_processed_A4_NO_MARGINS.pdf)**
- **[Таблица 2. Разрядка](E3_processed_A4_NO_MARGINS.pdf)**
- **[Таблица 3. Повторные измерения](E3_processed_A4_NO_MARGINS.pdf)**

[Исходные таблицы с пустыми полями для расчётов](E3_raw_A4_NO_MARGINS.pdf)

[Рисунки 2 и 3 для печати](E3_figures_2_3_A4_NO_MARGINS.pdf)

## 1. Источники погрешности

Систематические погрешности связаны с градуировкой Δt и разрядкой через вольтметр. Случайные — с длительностью нажатия кнопки и временем срабатывания реле.

Погрешности В7-27 (0,003 В) и В7-16 (0,006 В) малы по сравнению с σᵤ.

## 2. Погрешность единичного измерения

По данным [таблицы 3 «Повторные измерения»](E3_processed_A4_NO_MARGINS.pdf) для t = 4 с

$$
\overline{U}=\frac{\sum_{i=1}^{10} U_i}{10}=\frac{14{,}10}{10}=1{,}41\ \text{В}.
$$

U₁ − Ū = 1,42 − 1,41 = 0,01 В. (U₁ − Ū)² = 0,0001 В².

$$
\sigma_U=\sqrt{\frac{\sum_{i=1}^{10}(U_i-\overline{U})^2}{10-1}}
=\sqrt{\frac{0{,}0152}{9}}=0{,}0411\ \text{В}.
$$

## 3. Графическое определение постоянных времени

![Рисунок 1. Зарядка и разрядка](curves.png)

Рисунок 1. Зарядка (левая шкала) и разрядка (правая шкала).

За время τ напряжение при зарядке достигает примерно 63 % от ε, а при разрядке падает до 37 % от U₀. Вычислим эти уровни напряжения U∗.

- При зарядке U∗ = 0,63ε = 0,63 · 10 = 6,30 В.
- При разрядке U∗ = 0,37U₀ = 0,37 · 8,17 = 3,0229 В.

От пересечения каждого уровня со своей кривой опускаем перпендикуляр на ось времени. Полученное время и есть τ для этой кривой.

Оба уровня лежат между показаниями при 24 и 28 с (см. [таблицы 1 и 2](E3_processed_A4_NO_MARGINS.pdf)). Чтобы уточнить τ, считаем участок между соседними точками прямым и используем линейную интерполяцию.

$$
\tau = t_1+(t_2-t_1)\frac{U_*-U_1}{U_2-U_1}.
$$

$$
\tau_{\text{зар}}=24+4\frac{6{,}30-6{,}25}{6{,}76-6{,}25}=24{,}39\ \text{с}.
$$

$$
\tau_{\text{раз}}=24+4\frac{3{,}40-3{,}0229}{3{,}40-2{,}95}=27{,}35\ \text{с}.
$$

При t = 4 с на обеих кривых отмечена погрешность напряжения ±σᵤ = ±0,0411 В. Полная длина отрезка равна 2σᵤ = 0,0822 В.

## 4. Проверка экспоненциальной зависимости

![Рисунок 2. Зарядка](charge.png)

Рисунок 2. Зарядка, Y = ε − U. Для первой точки Y = 10 − 1,46 = 8,54 В.

![Рисунок 3. Разрядка](discharge.png)

Рисунок 3. Разрядка, Y = U.

В полулогарифмическом масштабе точки обеих серий лежат примерно на прямых. Это согласуется с экспоненциальным законом. Предельные прямые построены в п. 6.

## 5. Постоянные времени по формуле (13)

Используем первую и последнюю точки каждой серии из [таблиц 1 и 2](E3_processed_A4_NO_MARGINS.pdf).

$$
\tau=\frac{t_{\text{к}}-t_{\text{н}}}{\ln(Y_{\text{н}}/Y_{\text{к}})}.
$$

$$
\tau_{\text{зар}}=\frac{44-4}{\ln(8{,}54/1{,}83)}=25{,}97\ \text{с}.
$$

$$
\tau_{\text{раз}}=\frac{68-0}{\ln(8{,}17/0{,}78)}=28{,}95\ \text{с}.
$$

По сравнению с п. 3 разница составляет +1,58 с при зарядке и +1,60 с при разрядке.

## 6. Оценка случайной погрешности

По образцу рис. 6 методички проводим две прямые из общей начальной точки при t = 0. Для зарядки Y₀ = ε = 10 В, для разрядки Y₀ = U₀ = 8,17 В.

В расчётах используем неокруглённое значение σᵤ. Выбираем наклоны так, чтобы прямые вплотную ограничивали все отрезки Yᵢ ± σᵤ при tᵢ > 0. Более крутая прямая касается нижней границы и даёт минимальное τ, более пологая — верхней и даёт максимальное τ.

$$
\tau_{\min}=\min_{i}\frac{t_i}{\ln[Y_0/(Y_i-\sigma_U)]},
\qquad
\tau_{\max}=\max_{i}\frac{t_i}{\ln[Y_0/(Y_i+\sigma_U)]}.
$$

$$
\Delta\tau=\frac{\tau_{\max}-\tau_{\min}}{2}.
$$

**Зарядка** (рис. 2). Нижняя граница касается отрезка при 12 с, верхняя — при 40 с.

$$
\tau_{\min}=\frac{12}{\ln[10/(6{,}04-0{,}0411)]}\approx23{,}483\ \text{с}.
$$

$$
\tau_{\max}=\frac{40}{\ln[10/(2{,}15+0{,}0411)]}\approx26{,}347\ \text{с}.
$$

$$
\Delta\tau_{\text{зар}}=\frac{26{,}347-23{,}483}{2}\approx1{,}43\ \text{с}.
$$

**Разрядка** (рис. 3). Нижняя граница касается отрезка при 4 с, верхняя — при 64 с.

$$
\tau_{\min}=\frac{4}{\ln[8{,}17/(6{,}86-0{,}0411)]}\approx22{,}128\ \text{с}.
$$

$$
\tau_{\max}=\frac{64}{\ln[8{,}17/(0{,}91+0{,}0411)]}\approx29{,}759\ \text{с}.
$$

$$
\Delta\tau_{\text{раз}}=\frac{29{,}759-22{,}128}{2}\approx3{,}82\ \text{с}.
$$

## 7. Окончательный результат

$$
\tau_{\text{зар}}=(26{,}0\pm1{,}4)\ \text{с}.
$$

$$
\tau_{\text{раз}}=(28{,}9\pm3{,}8)\ \text{с}.
$$

**Вывод.** При зарядке напряжение на конденсаторе росло, приближаясь к 10 В, а при разрядке уменьшалось от 8,17 В к нулю. В обоих случаях напряжение быстрее всего менялось в начале опыта. На полулогарифмических графиках точки легли почти на прямые, что согласуется с экспоненциальным законом зарядки и разрядки.

Постоянная времени τ показывает, за какое время напряжение проходит около 63 % пути от начального значения к конечному. По графику при зарядке напряжение достигло 6,30 В за 24,39 с, а при разрядке снизилось до 3,02 В за 27,35 с.

По формуле (13) получили для зарядки (26,0 ± 1,4) с, для разрядки (28,9 ± 3,8) с. Разница между оценками составляет 2,9 с, что меньше погрешности разрядки (3,8 с). Поэтому точности опыта недостаточно, чтобы установить, какой из двух процессов протекает быстрее.
"""
(out/'report.md').write_text(md,encoding='utf8')
