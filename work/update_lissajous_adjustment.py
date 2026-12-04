from pathlib import Path

p=Path(__file__).resolve().parents[1]/'outputs/e2/report.md'
s=p.read_text(encoding='utf-8')
heading='## Задание 5. Наблюдение фигур Лиссажу'
start=s.index(heading)+len(heading)
end=s.index('![Первая фигура Лиссажу]',start)
intro=r'''

Симметричного положения добивались небольшой расстройкой частоты генератора: фигура медленно изменяла форму. При достижении нужного положения частоту возвращали к кратному значению, останавливая изменение фигуры.

При расстройке δν относительная фаза меняется со временем:

$$
\delta(t)=\delta_0+2\pi\delta\nu\,t.
$$

При δν ≈ 0 изменение формы практически прекращается. Для описания фигур выберем:

$$
x=A\cos\omega t,\qquad y=B\cos(n\omega t+\delta),\qquad n=\frac{\nu_Y}{\nu_X}.
$$

При разных частотах δ — относительная начальная фаза в этой записи, а не постоянная разность мгновенных фаз.

'''
s=s[:start]+intro+s[end:]
p.write_text(s,encoding='utf-8')
assert s.count('$$')%2==0
print('Updated:',p)
