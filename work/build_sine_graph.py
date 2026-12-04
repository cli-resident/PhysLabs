from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root=Path(__file__).resolve().parents[1]
out=root/'outputs/e2'
T=4.8  # ms
A=36.0 # mV
t=np.linspace(0,12,1201)
u=A*np.sin(2*np.pi*t/T)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,ax=plt.subplots(figsize=(6,4))
ax.plot(t,u,'k-',lw=1.5)
ax.axhline(0,color='black',lw=.8)
ax.axvline(0,color='black',lw=.8)
ax.set(xlim=(0,12.8),ylim=(-59,62),xlabel='Время t, мс',ylabel='Напряжение u, мВ')
xt=[0,2.4,4.8,7.2,9.6,12]
ax.set_xticks(xt,[str(x).replace('.',',') for x in xt])
ax.set_yticks([-36,0,36])
ax.grid(color='.85',lw=.5)
ax.set_axisbelow(True)
ax.plot([0,0],[0,49],'k:',lw=.8)
ax.plot([T,T],[0,49],'k:',lw=.8)
ax.annotate('',xy=(0,48),xytext=(T,48),arrowprops={'arrowstyle':'<->','color':'black','lw':1})
ax.text(T/2,52,'T = 4,8 мс',ha='center',fontsize=11)
ax.annotate('',xy=(1.2,36),xytext=(1.2,0),arrowprops={'arrowstyle':'<->','color':'black','lw':1})
ax.text(2.4,28,'A = 36 мВ',ha='left',va='center',fontsize=10)
ax.plot([10.8,12.3],[36,36],'k:',lw=.8)
ax.plot([8.4,12.3],[-36,-36],'k:',lw=.8)
ax.annotate('',xy=(12.2,36),xytext=(12.2,-36),arrowprops={'arrowstyle':'<->','color':'black','lw':1})
ax.text(11.9,0,'2A = 72 мВ',ha='right',va='center',fontsize=10,bbox={'facecolor':'white','edgecolor':'none','pad':1})
ax.text(6.7,-51,'ν = 1/T ≈ 208 Гц',ha='center',fontsize=11)
fig.tight_layout()
fig.savefig(out/'sine_annotated.png',dpi=300,facecolor='white')
fig.savefig(out/'sine_annotated.pdf',facecolor='white')
plt.close(fig)

p=out/'report.md'
s=p.read_text(encoding='utf-8')
anchor='Рисунок 2 — Осциллограмма гармонического сигнала.'
if 'sine_annotated.png' not in s:
    block='\n\n![Синусоида с отмеченными параметрами]('+ (out/'sine_annotated.png').as_posix()+')\n\nРисунок 3 — Схематическая синусоида по рассчитанным параметрам: T = 4,8 мс, A = 36 мВ, ν ≈ 208 Гц; полный размах 2A = 72 мВ. Начало отсчёта времени выбрано в нулевом переходе.'
    for old,new in [(5,6),(4,5),(3,4)]:
        s=s.replace(f'Рисунок {old} —',f'Рисунок {new} —')
    s=s.replace(anchor,anchor+block)
p.write_text(s,encoding='utf-8')
print(out/'sine_annotated.png')
