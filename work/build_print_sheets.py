from pathlib import Path
import re, json, math
from PIL import Image, ImageChops
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
import pypdfium2 as pdfium

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/print'
QA=ROOT/'work/qa_print_updated'
OUT.mkdir(exist_ok=True);QA.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('Arial',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialBold',r'C:\Windows\Fonts\arialbd.ttf'))

def tables(path):
    text=path.read_text(encoding='utf-8')
    blocks=re.findall(r'(?m)^\|.*(?:\n\|.*)*',text)
    result=[]
    for block in blocks:
        rows=[[v.strip() for v in line.strip().strip('|').split('|')] for line in block.splitlines()]
        result.append([rows[0]]+rows[2:])
    return result

t2=tables(ROOT/'outputs/e2/report.md')
t80=tables(ROOT/'outputs/e80/report.md')
assert len(t2)==2 and len(t80)==4
data={
    'e2_rc': [['Э2<br/>ν, Гц','U<sub>R</sub>, В','U<sub>C</sub>, В']]+t2[0][1:],
    'e2_chi': [['Э2<br/>U, В','h<sub>X</sub>, мм','h<sub>Y</sub>, мм','χ<sub>X</sub>, мм/В','χ<sub>Y</sub>, мм/В','ε<sub>X</sub>, %','ε<sub>Y</sub>, %','Δχ<sub>X</sub>, мм/В','Δχ<sub>Y</sub>, мм/В']]+t2[1][1:],
    'e80_raw': [['Э80<br/>№','I<sub>г</sub>, мА','B<sub>г</sub>, мТл','φ, °','η, °','η<sub>0</sub> − η, °']]+t80[0][1:],
    'e80_cal': [['Э80<br/>I<sub>г</sub>, мА','B<sub>г</sub>, мкТл','B<sub>г</sub>, мТл']]+t80[1][1:],
    'e80_scale': [['Э80<br/>I<sub>г</sub>, мА','m исх.,<br/>мкТл/см']]+t80[2][1:],
    'e80_result': [['Э80<br/>I<sub>г</sub>, мА','B<sub>г</sub>, мТл','η, °','η<sub>0</sub> − η, °','Bз гор.,<br/>мкТл','0A исх.,<br/>см']]+t80[3][1:],
}
manifest=[]
page_w,page_h=A4
c=canvas.Canvas(str(OUT/'E2_E80_print_A4_updated.pdf'),pagesize=A4)
c.setTitle('Таблицы и рисунки Э2 и Э80 для вырезания')
c.setAuthor('')
page=1
margin=.5

def record(name,x,y,w,h,kind):
    # Top-left coordinates in centimetres, with exact block edges shared.
    assert x>=0 and y>=0 and x+w<=20.0001 and y+h<=28.7001,(name,x,y,w,h)
    item={'page':page,'name':name,'kind':kind,'x_cm':x+margin,'y_cm':y+margin,'width_cm':w,'height_cm':h}
    for other in manifest:
        if other['page']!=page:continue
        ox,oy=other['x_cm']-margin,other['y_cm']-margin
        overlap=min(x+w,ox+other['width_cm'])-max(x,ox)>1e-6 and min(y+h,oy+other['height_cm'])-max(y,oy)>1e-6
        assert not overlap,(name,other['name'])
    manifest.append(item)

def table(name,x,y):
    rows=data[name]
    w,h=2*len(rows[0]),len(rows)
    ps=ParagraphStyle('cell',fontName='Arial',fontSize=9,leading=10.4,alignment=1)
    hs=ParagraphStyle('head',parent=ps,fontName='ArialBold',fontSize=8,leading=9.1)
    flow=[[Paragraph(v,hs if r==0 else ps) for v in row] for r,row in enumerate(rows)]
    tab=Table(flow,colWidths=[2*cm]*len(rows[0]),rowHeights=[cm]*len(rows))
    tab.setStyle(TableStyle([
      ('GRID',(0,0),(-1,-1),.45,colors.black),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
      ('LEFTPADDING',(0,0),(-1,-1),2),('RIGHTPADDING',(0,0),(-1,-1),2),
      ('TOPPADDING',(0,0),(-1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),1),
    ]))
    tw,th=tab.wrap(w*cm,h*cm)
    assert abs(tw-w*cm)<1e-6 and abs(th-h*cm)<1e-6
    # Ensure no text exceeds the fixed one-centimetre row height.
    for row in flow:
        for cell in row:
            _,height=cell.wrap(2*cm-4,1000)
            assert height<=cm-2,(name,height)
    tab.drawOn(c,(x+margin)*cm,page_h-(y+margin+h)*cm)
    record(name,x,y,w,h,'table')

def pic(name,path,x,y,crop=False,old_scale=None):
    im=Image.open(path).convert('RGB')
    if crop:
        # Crop only the surrounding blank paper; keep all marks and text.
        diff=ImageChops.difference(im,Image.new('RGB',im.size,'white'))
        bbox=diff.convert('L').point(lambda p:255 if p>25 else 0).getbbox()
        assert bbox
        pad=14
        bbox=(max(0,bbox[0]-pad),max(0,bbox[1]-pad),min(im.width,bbox[2]+pad),min(im.height,bbox[3]+pad))
        original_h=im.height
        im=im.crop(bbox)
        output=QA/(name+'.png');im.save(output)
        path=output
        actual_scale=old_scale*(im.height/original_h*21)/7
    else:actual_scale=None
    h=7;w=h*im.width/im.height
    c.drawImage(str(path),(x+margin)*cm,page_h-(y+margin+h)*cm,width=w*cm,height=h*cm)
    c.setLineWidth(.3)
    c.rect((x+margin)*cm,page_h-(y+margin+h)*cm,w*cm,h*cm,stroke=1,fill=0)
    if actual_scale is not None:
        # This printed copy has a new size, so label its actual physical scale.
        label=f'{name.replace("vector_", "Э80 ").replace("mA", " мА")}  |  1 см = {actual_scale:.3f} мкТл'
        c.setFont('Arial',6.5)
        width=pdfmetrics.stringWidth(label,'Arial',6.5)+5
        lx=(x+margin)*cm+2;ly=page_h-(y+margin+h)*cm+2
        c.setFillColor(colors.white);c.rect(lx-1,ly-1,width,9,stroke=0,fill=1)
        c.setFillColor(colors.black);c.drawString(lx,ly,label)
    record(name,x,y,w,h,'image')
    if actual_scale is not None:manifest[-1]['printed_scale_microtesla_per_cm']=actual_scale
    return w

# Sheet 1: the wide table is directly above the tall table and four photographs.
table('e2_chi',0,0)
table('e2_rc',0,5)
pic('e2_sine',ROOT/'outputs/e2/sine.png',6,5)
pic('e2_lissajous_1',ROOT/'outputs/e2/lissajous-1.png',6,12)
w=pic('e2_rc_graph',ROOT/'outputs/e2/rc.png',0,21)
pic('e2_lissajous_2',ROOT/'outputs/e2/lissajous-2.png',w,21)
c.showPage();page+=1

# Sheet 2: all E80 tables, plus the two remaining non-vector images.
table('e80_raw',0,0)
table('e80_cal',12,0)
table('e80_scale',12,8)
table('e80_result',0,13)
w=pic('e80_calibration',ROOT/'outputs/e80/calibration.png',0,17)
pic('e2_lissajous_3',ROOT/'outputs/e2/lissajous-3.png',w,17)
c.showPage();page+=1

# Sheet 3: separate vector diagrams, with borders sharing their cutting lines.
for i,(current,scale) in enumerate([(10,.75),(40,3),(70,6)]):
    pic(f'vector_{current}mA',ROOT/f'outputs/e80/vector_{current}mA.png',0,i*7,crop=True,old_scale=scale)
w=pic('e2_sine_annotated',ROOT/'outputs/e2/sine_annotated.png',0,21)
pic('e80_horizontal_vs_sine_ratio',ROOT/'outputs/e80/horizontal_vs_sine_ratio.png',w,21)
c.save()
assert sum(x['kind']=='table' for x in manifest)==6
assert sum(x['kind']=='image' for x in manifest)==11
assert all(abs(x['height_cm']-7)<1e-9 for x in manifest if x['kind']=='image')
(QA/'layout.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
pdf=pdfium.PdfDocument(str(OUT/'E2_E80_print_A4_updated.pdf'))
assert len(pdf)==3
for i,p in enumerate(pdf):
    assert abs(p.get_width()-page_w)<.01 and abs(p.get_height()-page_h)<.01
    p.render(scale=1.5).to_pil().save(QA/f'page_{i+1}.png')
print('Created',OUT/'E2_E80_print_A4_updated.pdf')
print('3 A4 sheets; 6 tables; 11 images; cell 2 x 1 cm; image height 7 cm.')
