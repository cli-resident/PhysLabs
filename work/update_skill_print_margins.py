from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import shutil
import re

root=Path(__file__).resolve().parents[1]
base=Path(r'C:\Users\grogg\.codex\skills\physics-lab')
p=base/'SKILL.md'
s=p.read_text(encoding='utf-8')
s=re.sub(r'^description: (.+)$',lambda m:'description: >-\n  '+m.group(1),s,count=1,flags=re.M)
section='''
## PDF для печати и вырезания

Применять этот раздел, когда пользователь просит собрать рисунки или таблицы на печатные листы.

- Сохранять заданные физические размеры изображений и ячеек; изображения масштабировать пропорционально. Если всё не помещается на одном листе, согласовать формат или число листов, а не уменьшать размеры молча.
- При запросе «без полей» размещать блоки от самого края страницы: первая колонка начинается с x = 0, верхний ряд — с верхней границы листа. Не добавлять стандартный отступ 5 мм или иной скрытый сдвиг контейнера, рамки или содержимого.
- Соседние блоки для вырезания располагать вплотную, с общими линиями реза. Незанятое место из-за разной ширины блоков не заполнять растяжением или искажением рисунков.
- Проверять именно экспортированный PDF: размер страницы, физические размеры блоков и нулевые координаты начала раскладки. Отрисовать страницы и визуально проверить отсутствие белой полосы между краем листа и первой рамкой сверху и слева.
- После исправления полей выдавать PDF под новым именем, например с суффиксом `_NO_MARGINS`, и ссылку именно на него, чтобы исключить повторное открытие закэшированной прежней версии. Не считать кэш причиной проблемы без проверки нового файла.
- Рекомендовать печать в режиме «Фактический размер / 100 %». Поля, добавляемые принтером, отличать от полей самого PDF; не компенсировать их изменением заданного масштаба.
'''
if '## PDF для печати и вырезания' not in s:s=s.rstrip()+'\n'+section
p.write_text(s,encoding='utf-8')
repo=root/'work/PhysLabs_publish'
for source in base.rglob('*'):
    if source.is_file() and '__pycache__' not in source.parts:
        target=repo/'skills/physics-lab'/source.relative_to(base)
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
archive=root/'outputs/physics-lab.skill'
with ZipFile(archive,'w',ZIP_DEFLATED) as z:
    for source in base.rglob('*'):
        if source.is_file() and '__pycache__' not in source.parts:
            z.write(source,(Path('physics-lab')/source.relative_to(base)).as_posix())
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert z.read('physics-lab/SKILL.md')==p.read_bytes()
shutil.copyfile(archive,repo/'outputs/physics-lab.skill')
shutil.copyfile(Path(__file__),repo/'work'/Path(__file__).name)
print('Updated installed skill, repository copy, and both skill archives.')
