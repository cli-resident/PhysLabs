from pathlib import Path
import math, json, subprocess, sys

root=Path(__file__).resolve().parents[1]
out=root/'outputs/e80'
angles=[(28,62),(17,73),(9,81)]
x=[math.sin(math.radians(a))/math.sin(math.radians(b)) for a,b in angles]
# Ordinates are the published values of table 3.
y=[3.97,9.13,9.50]
points=sorted(zip(x,y))
spec={'output':str(out/'horizontal_vs_sine_ratio.png'),
      'xlabel':r'$\sin\eta_i\,/\,\sin(\eta_0-\eta_i)$ (безразмерная величина)',
      'ylabel':r'$B_{\mathrm{з}}^{\mathrm{гор}}$, мкТл',
      'xformat':'.4f','yformat':'.2f',
      'series':[{'x':[a for a,b in points],'y':[b for a,b in points],'line':'solid'}]}
path=out/'horizontal_vs_sine_ratio.json'
path.write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,str(Path.home()/'.codex/skills/physics-lab/scripts/plot_bw.py'),str(path)],check=True)
p=out/'report.md'
s=p.read_text(encoding='utf-8')
if 'horizontal_vs_sine_ratio.png' not in s:
    anchor='## Определение вертикальной составляющей и полного поля'
    section=r'''### Зависимость горизонтальной составляющей от отношения синусов

По оси абсцисс отложено безразмерное отношение:

$$
x_i=\frac{\sin\eta_i}{\sin(\eta_0-\eta_i)}.
$$

Для точек таблицы 3:

$$
x_{10}=\frac{\sin28^\circ}{\sin62^\circ}\approx0{,}5317,\quad
x_{40}=\frac{\sin17^\circ}{\sin73^\circ}\approx0{,}3057,\quad
x_{70}=\frac{\sin9^\circ}{\sin81^\circ}\approx0{,}1584.
$$

По оси ординат отложены соответствующие значения Bз,гор: 3,97; 9,13; 9,50 мкТл. Каждая точка относится к своему току катушек. Аппроксимация не выполнялась.

![Горизонтальная составляющая поля Земли от отношения синусов](@IMAGE@)

Рисунок 5 — Зависимость Bз,гор от sin ηᵢ / sin(η₀ − ηᵢ) по таблице 3.

'''.replace('@IMAGE@',(out/'horizontal_vs_sine_ratio.png').as_posix())
    assert anchor in s
    s=s.replace(anchor,section+anchor)
    p.write_text(s,encoding='utf-8')
s=p.read_text(encoding='utf-8')
s=s.replace('Каждая точка относится к своему току катушек. Аппроксимация не выполнялась.',
            'Каждая точка относится к своему току катушек. Точки соединены отрезками по возрастанию аргумента; значения координат подписаны на осях. Аппроксимация не выполнялась.')
p.write_text(s,encoding='utf-8')
print(list(zip(x,y)))
