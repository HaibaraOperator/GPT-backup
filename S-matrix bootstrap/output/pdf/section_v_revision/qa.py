"""Render the excerpt and check its equation numbering and unchanged scope."""
from pathlib import Path
import json
import re

import pdfplumber
from PIL import Image, ImageDraw

root = Path(__file__).parent
output = root / 'qa'
output.mkdir(exist_ok=True)
with pdfplumber.open(root / 'build/main.pdf') as pdf:
    images = []
    texts = []
    for index, page in enumerate(pdf.pages, 1):
        text = page.extract_text() or ''
        assert '??' not in text and '[?]' not in text
        texts.append(text)
        rendered = page.to_image(resolution=160).original.convert('RGB')
        rendered.save(output / f'page-{index:02d}.png')
        rendered.thumbnail((420, 590))
        tile = Image.new('RGB', (440, 630), '#eeeeee')
        tile.paste(rendered, ((440-rendered.width)//2, 10))
        ImageDraw.Draw(tile).text((12, 610), f'Page {index}', fill='black')
        images.append(tile)
    sheet = Image.new('RGB', (440*len(images), 630), 'white')
    for index, tile in enumerate(images):
        sheet.paste(tile, (440*index, 0))
    sheet.save(output / 'contact-sheet.png')
    (output / 'extracted.txt').write_text('\n\n'.join(texts))

aux = (root / 'build/main.aux').read_text()
for label, number in [('loop-two-main', 29), ('loop', 30), ('looptrees', 31),
                      ('loop-zero-conditions', 32), ('loop-sine', 33),
                      ('pion-radial-shifts', 34), ('pion-loop', 35),
                      ('pion-projected-factors', 36)]:
    assert rf'\newlabel{{{label}}}{{{{{number}}}' in aux
draft = Path('/Users/zhi-zhenwang/Downloads/Arxiv v2.tex').read_text()
revision = (root / 'Arxiv_v2_section_V_revised.tex').read_text()
start = r'\section{One-loop surface integrands}'
end = r'\section{Uniqueness from hidden zeros}'
assert draft[:draft.index(start)] == revision[:revision.index(start)]
assert draft[draft.index(end):] == revision[revision.index(end):]
new_section = (root / 'section_v.tex').read_text()
old_section = draft[draft.index(start):draft.index(end)]
marker = r'\subsection{Inverse KLT}'
assert old_section[old_section.index(marker):].strip() == new_section[new_section.index(marker):].strip()
assert set(re.findall(r'\\cite\{([^}]+)\}', new_section)) <= set(re.findall(r'\\cite\{([^}]+)\}', old_section))
old_assets = root.parents[1] / 'figures/mountain_two_point'
assert not (old_assets / 'mountain.tex').exists()
assert not (old_assets / 'caption.tex').exists()
assert r'\input{mountain.tex}' not in new_section
assert r'\input{caption.tex}' not in new_section
assert 'Overfull' not in (root / 'build/main.log').read_text()
report = {'pdf_pages': len(images), 'equations_29_to_36_preserved': True,
          'outside_section_V_unchanged': True, 'subsections_VB_VC_unchanged': True,
          'no_new_citation_keys': True, 'no_unresolved_references': True,
          'separate_mountain_and_caption_files_removed': True,
          'no_overfull_boxes': True}
(output / 'verification.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
