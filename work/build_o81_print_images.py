from pathlib import Path
import json,shutil
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
import pypdfium2 as pdfium

root=Path(__file__).resolve().parents[1]
out=root/'outputs/print/O81_E80_E2_figures_A4_NO_MARGINS.pdf'
qa=root/'work/qa_o81_print';qa.mkdir(exist_ok=True)
items=[]
for path in sorted((root/'outputs/o81/images').glob('fig_*.png')):
    items.append((f'О-81 — рисунок {int(path.stem.split("_")[1])}',path))
items.extend([
    ('Э-80 — рисунок 5',root/'outputs/e80/horizontal_vs_sine_ratio.png'),
    ('Э-2 — RC-цепь',root/'outputs/e2/rc.png'),
    ('Э-2 — синусоида с параметрами',root/'outputs/e2/sine_annotated.png')])
assert len(items)==14
blocks=[]
for label,path in items:
    im=Image.open(path)
    blocks.append({'label':label,'path':path,'width':7*im.width/im.height})
    assert blocks[-1]['width']<=21
# Fixed-height shelves share all horizontal cut lines. Pair blocks where possible.
pending=sorted(blocks,key=lambda b:b['width'],reverse=True)
rows=[]
while pending:
    row=[pending.pop(0)]
    for i,b in enumerate(pending):
        if row[0]['width']+b['width']<=21:
            row.append(pending.pop(i));break
    rows.append(row)
c=canvas.Canvas(str(out),pagesize=A4)
c.setTitle('Рисунки О-81 и новые графики Э-80 и Э-2')
c.setAuthor('')
width,height=A4
manifest=[]
for i,row in enumerate(rows):
    if i and i%4==0:c.showPage()
    y=(i%4)*7;x=0
    for b in row:
        w=b['width']
        c.drawImage(str(b['path']),x*cm,height-(y+7)*cm,width=w*cm,height=7*cm)
        c.setLineWidth(.3);c.rect(x*cm,height-(y+7)*cm,w*cm,7*cm)
        bookmark='fig_'+str(len(manifest))
        c.bookmarkHorizontalAbsolute(bookmark,height-y*cm)
        c.addOutlineEntry(b['label'],bookmark,level=0)
        manifest.append({'label':b['label'],'page':i//4+1,'x_cm':x,'y_cm':y,'width_cm':w,'height_cm':7})
        x+=w
c.save()
assert len(manifest)==14
assert min(a['x_cm'] for a in manifest)==0
assert all(min(a['y_cm'] for a in manifest if a['page']==p)==0 for p in set(a['page'] for a in manifest))
assert all(a['x_cm']+a['width_cm']<=21.0001 and a['y_cm']+7<=29.7001 for a in manifest)
(qa/'layout.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
pdf=pdfium.PdfDocument(str(out));assert len(pdf)==(len(rows)+3)//4
for i,p in enumerate(pdf):
    assert abs(p.get_width()-width)<.01 and abs(p.get_height()-height)<.01
    p.render(scale=1.2).to_pil().save(qa/f'page_{i+1}.png')
print('Pages:',len(pdf),'Images:',len(manifest),'Every image height: 7 cm')
print(out)
