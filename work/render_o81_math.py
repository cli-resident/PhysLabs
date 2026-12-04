from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re, hashlib, shutil
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
from PIL import Image,ImageOps,ImageDraw

root=Path(__file__).resolve().parents[1]
out=root/'outputs/o81'
source=out/'О-81_LaTeX.md'
if not source.exists():shutil.copyfile(out/'О-81.md',source)
s=source.read_text(encoding='utf-8')
formula_dir=out/'images/formulas';formula_dir.mkdir(exist_ok=True)
samples=[];count=0
def render(m):
    global count
    display=m.group(1) is not None
    formula=(m.group(1) if display else m.group(2)).strip().replace('\n',' ')
    name=hashlib.sha256((str(display)+formula).encode()).hexdigest()[:16]+'.png'
    dest=formula_dir/name
    math_to_image('$'+formula+'$',str(dest),prop=FontProperties(family='DejaVu Sans',size=13 if not display else 14),dpi=110 if not display else 130,format='png',color='black')
    im=Image.open(dest).convert('RGBA')
    background=Image.new('RGBA',im.size,'white');background.alpha_composite(im)
    ImageOps.expand(background.convert('RGB'),border=2,fill='white').save(dest)
    count+=1
    if display:samples.append(dest)
    link='![Формула](images/formulas/'+name+')'
    return '\n\n'+link+'\n\n' if display else link
main=re.sub(r'\$\$(.*?)\$\$|(?<!\$)\$([^$\n]+)\$(?!\$)',render,s,flags=re.S)
main=re.sub(r'\n{3,}','\n\n',main)
(out/'О-81.md').write_text(main,encoding='utf-8')
for p in [out/'О-81.md',source]:
    text=p.read_text(encoding='utf-8')
    refs=re.findall(r'!\[[^]]*\]\(([^)]+)\)',text)
    assert all((out/r).is_file() for r in refs)
with ZipFile(out/'О-81.zip','w',ZIP_DEFLATED) as z:
    for p in [out/'О-81.md',source]+list((out/'images').rglob('*.png')):
        z.write(p,p.relative_to(out).as_posix())
with ZipFile(out/'О-81.zip') as z:assert z.testzip() is None
sheet=Image.new('RGB',(1400,len(samples)*75),'white');draw=ImageDraw.Draw(sheet)
for i,p in enumerate(samples):
    im=Image.open(p).convert('RGBA');white=Image.new('RGBA',im.size,'white');white.alpha_composite(im)
    preview=ImageOps.contain(white.convert('RGB'),(1320,68))
    sheet.paste(preview,(55,i*75));draw.text((3,i*75+8),str(i+1),fill='black')
sheet.save(root/'work/o81_math_check.png')
print('Rendered formulas:',count,'unique files:',len(list(formula_dir.glob('*.png'))),'display formulas:',len(samples))
