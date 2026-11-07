"""Extract the supplied catalogue's X-form equations without evaluating PDF text."""
import json
import re
from pathlib import Path
from pypdf import PdfReader

SOURCE = Path('/Users/zhi-zhenwang/Downloads/n678_union_difference_zeros_report.pdf')
OUT = Path(__file__).with_name('catalogue_145.json')
pages = [p.extract_text() for p in PdfReader(SOURCE).pages]
text = '\n'.join(pages)
starts = list(re.finditer(r'Z\s*([678])\.(\d)\.(\d+)\s*\[([^\]]+)\]', text))
records = []
for k, match in enumerate(starts):
    block = text[match.end():starts[k+1].start() if k+1 < len(starts) else len(text)]
    n, rank, index = map(int, match.group(1, 2, 3))
    part = block.split('X-form', 1)[1]
    rows = []
    for line in part.splitlines():
        if '=' not in line or 'X' not in line:
            continue
        line = line.replace('\u2212', '-').replace(' ', '').replace('\u00a0', '')
        if not re.fullmatch(r'(?:[+-]?X\d,\d)+=0[,.;]?', line):
            raise ValueError((match.group(0), line))
        row = {}
        for sign, a, b in re.findall(r'([+-]?)X(\d),(\d)', line):
            key = a+b
            row[key] = row.get(key, 0) + (-1 if sign == '-' else 1)
        rows.append(row)
        if len(rows) == rank:
            break
    assert len(rows) == rank, (match.group(0), rows)
    records.append(dict(id=f'Z{n}.{rank}.{index}', n=n, rank=rank,
                        index=index, metadata=match.group(4), rows=rows))
assert len(records) == 145, len(records)
assert len({r['id'] for r in records}) == 145
OUT.write_text(json.dumps(dict(source=str(SOURCE), records=records), indent=2))
from collections import Counter
print('Extracted', len(records), 'records:', Counter(r['n'] for r in records))
print(next(r for r in records if r['id']=='Z6.6.11'))
