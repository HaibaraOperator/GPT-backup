"""Check PDF text coverage and make visual QA contact sheets."""
from pathlib import Path
import json
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw

ROOT=Path(__file__).resolve().parent
WORK=ROOT.parent.parent
pdf=ROOT/'build/lauricella/lauricella_145_zero_audit.pdf'
reader=PdfReader(pdf)
text='\n'.join(page.extract_text() for page in reader.pages)
records=json.loads((ROOT/'catalogue_145_audit.json').read_text())
for rec in records:
    assert rec['id']+'.' in text, rec['id']
assert len(records)==145
assert sum(r['native_verdict']=='exact_zero' for r in records)==8
assert sum(r['native_verdict']=='unresolved_after_weight_4' for r in records)==4
assert sum(bool(r['five_planes']) for r in records)==19
assert '\x00' not in text
assert '??' not in text
images=sorted((WORK/'tmp/pdfs').glob('lauricella-audit-*.png'))
assert len(images)==len(reader.pages),(len(images),len(reader.pages))
for start in range(0,len(images),4):
    opened=[Image.open(path).convert('RGB') for path in images[start:start+4]]
    width,height=opened[0].size
    canvas=Image.new('RGB',(2*width,2*(height+28)),(218,223,228))
    draw=ImageDraw.Draw(canvas)
    for index,im in enumerate(opened):
        x=(index%2)*width;y=(index//2)*(height+28)
        canvas.paste(im,(x,y+28))
        draw.text((x+12,y+7),f'Page {start+index+1}',fill=(0,0,0))
    canvas.save(WORK/f'tmp/pdfs/lauricella-contact-{start//4+1:02d}.png')
print('PDF QA:',len(reader.pages),'pages, all 145 IDs present, census checks passed')
