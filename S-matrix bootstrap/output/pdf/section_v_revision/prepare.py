"""Assemble a Section V excerpt and retain the supplied draft's reference context."""
from pathlib import Path
import difflib
import json
import re
import sys

root = Path(__file__).parent
source = Path('/Users/zhi-zhenwang/Downloads/Arxiv v2.tex')
draft = source.read_text()
start = draft.index(r'\section{One-loop surface integrands}')
end = draft.index(r'\section{Uniqueness from hidden zeros}', start)
section = (root / 'section_v.tex').read_text()
unchanged = r'\subsection{Inverse KLT}'
assert draft[draft.index(unchanged, start):end].strip() == section[section.index(unchanged):].strip()

if len(sys.argv) == 1 or sys.argv[1] == 'context':
    (root / 'context.tex').write_text(draft[:start] + section + '\n\\end{document}\n')
    revised = draft[:start] + section + '\n\n' + draft[end:]
    (root / 'Arxiv_v2_section_V_revised.tex').write_text(revised)
    (root / 'section_v.diff').write_text(''.join(difflib.unified_diff(
        draft[start:end].splitlines(keepends=True), section.splitlines(keepends=True),
        fromfile='Original Section V', tofile='Revised Section V')))
    print('Context and revised draft assembled; Sections V.B and V.C unchanged.')
elif sys.argv[1] == 'labels':
    aux = (root / 'build/context.aux').read_text()
    external = ('tree', 'klt-lagrangian', 'pionlimit')
    labels = [line for line in aux.splitlines()
              if any(line.startswith(r'\newlabel{' + key + '}') for key in external)]
    assert len(labels) == len(external)
    assert r'\newlabel{loop}{{30}' in aux
    assert r'\newlabel{loop-zero-conditions}{{32}' in aux
    keys = []
    for group in re.findall(r'\\citation\{([^}]+)\}', aux):
        for key in group.split(','):
            if key not in keys:
                keys.append(key)
    citations = [rf'\bibcite{{{key}}}{{{{{i}}}{{}}{{{{}}{{}}}}{{}}}}'
                 for i, key in enumerate(keys, 1)]
    (root / 'draft-labels.tex').write_text('\n'.join(labels + citations) + '\n')
    (root / 'reference-map.json').write_text(json.dumps(
        {'external_labels': labels, 'citation_order': dict(zip(keys, range(1, len(keys)+1))),
         'loop_equation': 30, 'zero_equation': 32}, indent=2))
    print('External labels and citation order recovered from the supplied draft context.')
else:
    raise SystemExit('Use context or labels.')
