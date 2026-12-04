from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

base=Path(r'C:\Users\grogg\.codex\skills\physics-lab')
p=base/'SKILL.md'
s=p.read_text(encoding='utf-8')
rule='- На координатных осях каждого графика обязательно подписывать значения координат всех нанесённых точек. Повторяющиеся значения подписывать один раз. Подписи должны быть читаемыми и не перекрываться; для близких значений использовать выноски или разнос подписей. Обычная равномерная шкала без значений координат точек недостаточна.\n'
anchor='- Лёгкая сетка; легенда, если серий больше одной или есть аппроксимация.\n'
assert anchor in s
if rule not in s:s=s.replace(anchor,rule+anchor)
p.write_text(s,encoding='utf-8')
p=base/'scripts/plot_bw.py'
s=p.read_text(encoding='utf-8')
anchor='    ax.grid(True, color="0.85", linewidth=0.6)'
code='''    # Every plotted measurement must have its coordinate value on the axes.
    all_x = np.unique(np.concatenate([np.asarray(s["x"], dtype=float) for s in spec["series"]]))
    all_y = np.unique(np.concatenate([np.asarray(s["y"], dtype=float) for s in spec["series"]]))
    def coordinate_label(v, axis):
        value_format = spec.get(axis + "format", ".6g")
        return format(v, value_format).replace(".", ",")
    ax.set_xticks(all_x, [coordinate_label(v, "x") for v in all_x])
    ax.set_yticks(all_y, [coordinate_label(v, "y") for v in all_y])
    if len(all_x) > 10:
        ax.tick_params(axis="x", labelrotation=90, labelsize=8)

'''
assert anchor in s
if '# Every plotted measurement' not in s:s=s.replace(anchor,code+anchor)
p.write_text(s,encoding='utf-8')
out=Path(r'C:\Users\grogg\Downloads\physics\outputs\physics-lab.skill')
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in base.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            z.write(p,(Path(base.name)/p.relative_to(base)).as_posix())
with ZipFile(out) as z:assert z.testzip() is None
print('Updated SKILL.md, plotting helper and physics-lab.skill')
