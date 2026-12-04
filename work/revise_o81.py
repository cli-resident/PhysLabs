from pathlib import Path
import re,shutil
from zipfile import ZipFile,ZIP_DEFLATED

root=Path(__file__).resolve().parents[1];out=root/'outputs/o81';p=out/'О-81.md'
s=p.read_text(encoding='utf-8')
s=s.replace(r',\qquad'+ '\n'+r'\frac EH=Z=\sqrt{\frac{\mu_0\mu}{\varepsilon_0\varepsilon}}.', '.')
s=s.replace('$Z$ — волновое сопротивление; поля колеблются в фазе.','Поля колеблются в фазе.')
s=s.replace(r'I=\langle S\rangle=\frac12E_0H_0',r'I=\langle S\rangle')
start=s.index('Выбрав начало координат в узле, можно записать:')
end=s.index('**Узел**',start)
s=s[:start]+r'''С учётом сдвига фазы при отражении уравнение стоячей волны имеет вид (9):

$$
E(z,t)=2E_0\cos\left(kz+\frac{k\lambda}{4}\right)
\cos\left(\omega t-\frac{k\lambda}{4}+\varphi_0\right).
$$

'''+s[end:]
s=s.replace(r'z_{\text{узл}}=m\frac\lambda2,\qquad'+ '\n'+r'z_{\text{пучн}}=(2m+1)\frac\lambda4,\qquad m\in\mathbb Z.',
 r'z_{\text{узл},m}=\frac{2m\lambda}{4},\qquad'+ '\n'+r'z_{\text{пучн},m}=\frac{(2m-1)\lambda}{4},\qquad m=1,2,\ldots .')
s=s.replace(' Узлы $E$ совпадают с пучностями $H$ и наоборот.','')
s=s.replace('Для линейно поляризованной волны $p=1$. Эта оценка характеризует контраст линейного анализа: круговая полностью поляризованная волна даёт $p=0$, поэтому данный показатель не различает круговую и неполяризованную волну.',
 'Для линейно поляризованной волны $p=1$: при повороте анализатора на $90^\circ$ интенсивность меняется от максимума до нуля.')
start=s.index('**Примечание об углах.**')
end=s.index('### 3.5.',start)
s=s[:start]+'''**Примечание.** В пояснении к (22) на с. 20 φ назван углом поляризации; п. 4 опыта 3 на с. 28 предписывает φ = 90°. Здесь сохранён расчётный алгоритм методички; обозначение угла требует уточнения у преподавателя.

'''+s[end:]
s=s.replace('У одиночной границы среднего потока энергии по нормали нет. ','')
s=s.replace(r'E(d)\sim e^{-d/\sigma},\qquad'+ '\n','')
s=s.replace(' На длине $1/\alpha$ интенсивность уменьшается в $e$ раз.','')
s=s.replace(' Наклон графика', ' Наклон графика')
# Full braces and explicit text arguments are supported consistently by MathJax and KaTeX.
replacements={r'\frac1{':r'\frac{1}{',r'\frac c{':r'\frac{c}{',r'\frac cn':r'\frac{c}{n}',
 r'\frac12':r'\frac{1}{2}',r'\tfrac12':r'\frac{1}{2}',r'\sqrt2':r'\sqrt{2}',
 r'\frac I{':r'\frac{I}{',r'\frac2\sigma':r'\frac{2}{\sigma}',r'\frac2a':r'\frac{2}{a}',
 r'\frac\lambda{':r'\frac{\lambda}{',r'\theta_{\mathrm Б}':r'\theta_{\text{Б}}'}
for a,b in replacements.items():s=s.replace(a,b)
s=re.sub(r'\\mathbf ([EHSkk])',lambda m:r'\mathbf{'+m.group(1)+'}',s)
# Put original formula numbers in prose instead of renderer-dependent equation tags.
s=s.replace(r'.\tag{26}', '.').replace(r'.\tag{22}', '.').replace(r'.\tag{23}', '.')
s=s.replace('Формула (26) используется для геометрии второго опыта.','Это формула (26) методички для геометрии второго опыта.')
s=s.replace('В методичке:\n','Глубина проникновения по формуле (22) методички:\n')
s=s.replace('Для однородного слоя:\n','Для однородного слоя закон Бугера (23) получают интегрированием:\n')
s=s.replace(r'$I=\langle S\rangle=\frac{1}{2}E_0H_0=\frac{1}{2}\sqrt{\varepsilon_0\varepsilon/(\mu_0\mu)}E_0^2$',
 r'$I=\langle S\rangle=\frac{1}{2}\sqrt{\frac{\varepsilon_0\varepsilon}{\mu_0\mu}}E_0^2$')
# Match the polarization notation of equations (13)-(16).
s=s.replace('E_x=A\\cos',r'E_x=E_{01}\cos').replace('E_y=B\\cos',r'E_y=E_{02}\cos')
s=s.replace(r'\frac{E_x^2}{A^2}+\frac{E_y^2}{B^2}',r'\frac{E_x^2}{E_{01}^2}+\frac{E_y^2}{E_{02}^2}')
s=s.replace(r'\frac{2E_xE_y}{AB}',r'\frac{2E_xE_y}{E_{01}E_{02}}')
s=s.replace('$A,B$ — амплитуды', '$E_{01},E_{02}$ — амплитуды').replace('$A=B$', '$E_{01}=E_{02}$').replace(r'$A\ne B$',r'$E_{01}\ne E_{02}$')
p.write_text(s,encoding='utf-8')
refs=re.findall(r'!\[[^]]*\]\(([^)]+)\)',s)
assert len(refs)==11 and all((out/r).is_file() for r in refs)
assert len(re.findall(r'^\*\*\d+\.',s,re.M))==12
assert s.count('$$')%2==0
with ZipFile(out/'О-81.zip','w',ZIP_DEFLATED) as z:
 z.write(p,p.name)
 for r in refs:z.write(out/r,r)
repo=root/'work/PhysLabs_publish'
for name in ['О-81.md','О-81.zip']:shutil.copyfile(out/name,repo/'outputs/o81'/name)
shutil.copyfile(Path(__file__),repo/'work'/Path(__file__).name)
print('Updated Markdown and ZIP')
