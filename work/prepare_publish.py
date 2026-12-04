from pathlib import Path
import shutil, os, re
from zipfile import ZipFile, ZIP_DEFLATED

root=Path(__file__).resolve().parents[1]
dest=root/'work/PhysLabs_publish'
assert (dest/'.git').is_dir()
files=[p for p in root.rglob('*') if p.is_file() and dest not in p.parents and '.git' not in p.parts and '__pycache__' not in p.parts]
for source in files:
    target=dest/source.relative_to(root)
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(source,target)
    if target.suffix=='.md':
        text=target.read_text(encoding='utf-8')
        def link(m):
            path=m.group(1).replace('\\','/')
            if path.lower().startswith(root.as_posix().lower()+'/'):
                local=dest/path[len(root.as_posix())+1:]
                return ']('+os.path.relpath(local,target.parent).replace('\\','/').replace(' ','%20')+')'
            return m.group(0)
        target.write_text(re.sub(r'\]\(([^)]+)\)',link,text),encoding='utf-8')
skill=Path(r'C:\Users\grogg\.codex\skills\physics-lab')
for p in skill.rglob('*'):
    if p.is_file() and '__pycache__' not in p.parts:
        target=dest/'skills/physics-lab'/p.relative_to(skill)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(p,target)
with ZipFile(dest/'outputs/physics-lab.skill','w',ZIP_DEFLATED) as z:
    for p in (dest/'skills/physics-lab').rglob('*'):
        if p.is_file():z.write(p,p.relative_to(dest/'skills').as_posix())
(dest/'.gitignore').write_text('__pycache__/\n*.py[cod]\n.env\n.env.*\n!.env.example\n',encoding='utf-8')
(dest/'README.md').write_text('''# PhysLabs

Материалы лабораторных работ по физике Э-2 и Э-80: методички, исходные записи, обработки экспериментальных данных, графики и пояснения.

## Актуальные материалы

- [Обработка Э-2](outputs/e2/report.md) — R = 100 Ом, C = 5 мкФ; расчёт пересечения RC-кривых и график синусоиды.
- [Обработка Э-80](outputs/e80/report.md) — калибровка, три векторные диаграммы и график горизонтальной составляющей от отношения синусов.
- [PDF для печати](outputs/print/E2_E80_print_A4_updated.pdf) — 3 листа А4, 6 таблиц и 11 изображений. Печатать в фактическом размере 100 %; высота изображений 7 см, ячейки таблиц 2 × 1 см.
- [Пояснения и вопросы по Э-2](outputs/explanations/E2_explanation.docx).
- [Пояснения и вопросы по Э-80](outputs/explanations/E80_explanation.docx).

## Скилл physics-lab

- [Инструкции](skills/physics-lab/SKILL.md).
- [Скрипт чёрно-белых графиков](skills/physics-lab/scripts/plot_bw.py).
- [Архив для переноса](outputs/physics-lab.skill).

## Структура

- Корень — методические указания в PDF.
- `attachments/` — фотографии и исходные записи.
- `outputs/e2/`, `outputs/e80/` — актуальные обработки и графики.
- `outputs/explanations/` — пояснения к расчётам в Word.
- `outputs/print/` — макеты для печати и вырезания.
- `work/` — расчётные скрипты, извлечённые тексты методичек и изображения проверки оформления.
- `skills/physics-lab/` — исходники скилла.

Ранние версии и архивы сохранены вместе с рабочими материалами; для продолжения работы используйте ссылки из раздела «Актуальные материалы». Скрипты создавались в Windows и могут содержать локальные пути, которые потребуется адаптировать на другом компьютере. Исходные данные и ограничения обработки описаны в соответствующих материалах.
''',encoding='utf-8')
print('Copied files:',len(files))
print('Total source MB:',round(sum(p.stat().st_size for p in files)/1e6,1))
