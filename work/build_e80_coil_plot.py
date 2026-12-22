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

# Table 3, in order of increasing coil current (10, 40, 70 mA).
eta = np.deg2rad([28, 17, 9])
x = np.sin(np.pi/2 - eta) / np.sin(eta)
b = np.array([7.467, 29.868, 60.000])
mean = np.mean(b/x)
print(x, b/x, mean)
fig, ax = plt.subplots(figsize=(16/2.54, 7/2.54), dpi=300)
fig.subplots_adjust(left=.145, right=.972, bottom=.225, top=.965)
ax.set(xlim=(0,6.7), ylim=(0,65))
ax.set_xticks([0,*x], ['0',*[f'{v:.4f}'.replace('.',',') for v in x]])
ax.set_yticks([0,*b], ['0','7,467','29,868','60,000'])
ax.tick_params(labelsize=9)
ax.set_xlabel(r'$\sin(\eta_0-\eta_i)\,/\,\sin\eta_i$', fontsize=11)
ax.set_ylabel(r'$B_{\mathrm{Г}}$, мкТл', fontsize=11)
ax.set_axisbelow(True)
ax.grid(color='.89', linewidth=.45)
projections(ax, x, b)
ax.plot(x,b,'ko-',lw=1, ms=4, label='Данные таблицы 3')
ax.plot([0,6.7],[0,6.7*mean],'k--',lw=1, label=r'Расчёт при $\overline{B}_{\mathrm{з}}^{\mathrm{гор}}=7{,}535$ мкТл')
ax.legend(loc='upper left',bbox_to_anchor=(0,.88),fontsize=9,frameon=False)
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
