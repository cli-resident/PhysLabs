from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import re,shutil
from matplotlib.mathtext import MathTextParser

root=Path(__file__).resolve().parents[1];out=root/'outputs/o81'
p=out/'О-81.md'
if 'images/formulas/' in p.read_text(encoding='utf-8'):
    shutil.copyfile(p,out/'О-81_формулы_изображениями.md')
s=(out/'О-81_LaTeX.md').read_text(encoding='utf-8')
# Short variable names and elementary relations remain readable as ordinary text.
# All actual typeset equations use standalone display delimiters, with no inline-math dependency.
tokens={r'\varepsilon':'ε',r'\varphi':'φ',r'\lambda':'λ',r'\omega':'ω',r'\sigma':'σ',
        r'\alpha':'α',r'\delta':'δ',r'\theta':'θ',r'\Delta':'Δ',r'\mu':'μ',r'\nu':'ν',r'\pi':'π',
        r'\approx':' ≈ ',r'\sim':' ∼ ',r'\ne':' ≠ ',r'\cdot':'·',r'\ln':'ln ',r'\times':' × '}
special={r'\mathbf{E}':'E',r'\mathbf{E}_0,\mathbf{H}_0':'E₀, H₀',r'\theta_{\text{Б}}':'θБ',
         r'\Delta A_\perp':'ΔA⊥',r'U_{\min},U_{\max}':'Umin, Umax',r'E_{01},E_{02}':'E₀₁, E₀₂',
         r'E_{01}=E_{02}':'E₀₁ = E₀₂',r'E_{01}\ne E_{02}':'E₀₁ ≠ E₀₂',
         r'\delta=\pi/2+m\pi':'δ = π/2 + mπ',r'\delta=m\pi':'δ = mπ',
         r'45^\circ':'45°',r'90^\circ':'90°',r'\varphi=90^\circ':'φ = 90°',
         r'[\alpha]=\text{м}^{-1}':'[α] = м⁻¹',r'\text{мм}^{-1}':'мм⁻¹'}
def inline(m):
    v=m.group(1)
    if v in special:return special[v]
    # Render equations with fractions, radicals, vectors or a derivation as blocks.
    if any(t in v for t in [r'\sqrt',r'\frac',r'\Rightarrow',r'\mathbf{S}']):
        return '\n\n$$\n'+v+'\n$$\n\n'
    for a,b in tokens.items():v=v.replace(a,b)
    v=v.replace('^\\circ','°').replace('^{10}','¹⁰').replace('^8','⁸').replace('^2','²')
    v=re.sub(r'_\{(\d+)\}',lambda m:''.join(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉').get(ord(ch),ord(ch)).to_bytes(4,'big').decode('utf-32-be') for ch in m.group(1)),v)
    v=re.sub(r'_(\d)',lambda m:m.group(1).translate(str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉')),v)
    v=v.replace('U_N','Uₙ')
    if '\\' in v or '{' in v or '}' in v:
        return '\n\n$$\n'+m.group(1)+'\n$$\n\n'
    return v
parts=re.split(r'(\$\$.*?\$\$)',s,flags=re.S)
for i in range(0,len(parts),2):parts[i]=re.sub(r'\$([^$\n]+)\$',inline,parts[i])
s=''.join(parts)
s=re.sub(r'(?m)^[.;,]\s*\n','',s)
s=re.sub(r'(?m)^[;,]\s+','',s)
s=re.sub(r'\n{3,}','\n\n',s)
# Split long displays into short independent equations instead of wide multi-equation lines.
def block(m):
    equations=re.split(r',\\qquad\s*',m.group(1).strip())
    return '\n\n'.join('$$\n'+eq.strip().rstrip(',.')+'\n$$' for eq in equations)
s=re.sub(r'\$\$(.*?)\$\$',block,s,flags=re.S)
parser=MathTextParser('path')
formulas=re.findall(r'\$\$(.*?)\$\$',s,re.S)
for formula in formulas:parser.parse('$'+formula.replace('\n',' ')+'$',dpi=120)
assert '$' not in re.sub(r'\$\$.*?\$\$','',s,flags=re.S)
refs=re.findall(r'!\[[^]]*\]\(([^)]+)\)',s)
assert len(refs)==11 and all((out/r).is_file() for r in refs)
p.write_text(s,encoding='utf-8')
(out/'О-81_LaTeX.md').write_text(s,encoding='utf-8')
with ZipFile(out/'О-81.zip','w',ZIP_DEFLATED) as z:
    z.write(p,p.name)
    for r in refs:z.write(out/r,r)
with ZipFile(out/'О-81.zip') as z:assert z.testzip() is None
repo=root/'work/PhysLabs_publish'
for name in ['О-81.md','О-81_LaTeX.md','О-81_формулы_изображениями.md','О-81.zip']:
    shutil.copyfile(out/name,repo/'outputs/o81'/name)
shutil.copyfile(Path(__file__),repo/'work'/Path(__file__).name)
print('Checked LaTeX display blocks:',len(formulas),'original figures:',len(refs))
