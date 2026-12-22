from pathlib import Path
import runpy
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pymupdf as pdf

root = Path(__file__).resolve().parents[1]
out = root / 'outputs/e80'
helper = next(p for base in (root, Path.home()/'.codex', root/'work/PhysLabs_publish')
              if (p := base/'skills/physics-lab/scripts/plot_bw.py').is_file())
projections = runpy.run_path(str(helper))['projections']

# Use original readings and angles from table 1.
table = (out/'report.md').read_text(encoding='utf-8').split('Таблица 1 —',1)[1].split('\n\n')[1]
rows = [[float(v.strip().replace(',', '.')) for v in line.strip('|').split('|')]
        for line in table.splitlines()[2:]]
idx, current, b, phi, eta, diff = np.array(rows).T
assert np.array_equal(idx, np.arange(1,13)) and np.all(eta+diff == 90)
x = np.sin(np.deg2rad(diff))/np.sin(np.deg2rad(eta))
ticks = np.unique(x)
mean = 7.535e-3  # Table 3 mean in mT, for the reference line only
fig, ax = plt.subplots(figsize=(16/2.54, 7/2.54), dpi=300)
fig.subplots_adjust(left=.139, right=.965, bottom=.233, top=.96)
ax.set(xlim=(0,60), ylim=(0,.46))
ax.set_xticks(ticks, [f'{v:.2f}'.replace('.',',') for v in ticks])
ax.set_yticks([0,*b], ['0',*[f'{v:.2f}'.replace('.',',') for v in b]])
ax.tick_params(labelsize=8, length=3)
for i, label in enumerate(ax.get_xticklabels()):
    if i == 1:
        label.set_y(-.067)
for i, label in enumerate(ax.get_yticklabels()):
    if i in (1,3):
        label.set_x(-.055)
        ax.plot([-.062,0],[b[i-1]]*2,transform=ax.get_yaxis_transform(),
                clip_on=False,color='k',lw=.45)
ax.set_xlabel(r'$\sin(\eta_0-\eta_i)\,/\,\sin\eta_i$', fontsize=10,labelpad=1)
ax.set_ylabel(r'$B_{\mathrm{Г}}$, мТл', fontsize=10,labelpad=2)
ax.set_axisbelow(True)
ax.grid(color='.89', linewidth=.45)
projections(ax, x, b)
ax.plot(x,b,'ko-',lw=.9, ms=3.6, label='Данные таблицы 1')
ax.plot([0,60],[0,60*mean],'k--',lw=1, label=r'Расчёт при $\overline{B}_{\mathrm{з}}^{\mathrm{гор}}=7{,}535$ мкТл')
ax.legend(loc='upper left',bbox_to_anchor=(0,.93),fontsize=8,frameon=True,framealpha=1,edgecolor='none')
png = out/'coil_vs_sine_ratio.png'
fig.savefig(png,facecolor='white')
plt.close(fig)

cm = 72/2.54
with pdf.open() as doc:
    page = doc.new_page(width=21*cm,height=29.7*cm)
    box = pdf.Rect(0,0,16*cm,7*cm)
    page.insert_image(box,filename=str(png),keep_proportion=False)
    page.draw_rect(box,width=.6)
    doc.save(out/'E80_fig6_A4_NO_MARGINS.pdf',garbage=4,deflate=True)
