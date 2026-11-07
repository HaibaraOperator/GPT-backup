"""Generate PDF overview sheets and report text overflow."""
from pathlib import Path
import json
from PIL import Image, ImageOps, ImageDraw
import pdfplumber

root=Path(__file__).parent
pdf=root/'build/main.pdf'
with pdfplumber.open(pdf) as doc:
    page_count=len(doc.pages)
pages=sorted(Path('/tmp').glob('transport-final-*.png'))[:page_count]
for start in range(0,len(pages),6):
    sheet=Image.new('RGB',(1200,1740),'#dddddd')
    draw=ImageDraw.Draw(sheet)
    for slot,path in enumerate(pages[start:start+6]):
        im=Image.open(path).convert('RGB')
        im.thumbnail((580,825))
        x=(slot%2)*600+(600-im.width)//2
        y=(slot//2)*580
        # Three rows require thumbnails of at most 540 px height.
        im.thumbnail((390,540))
        x=(slot%2)*600+(600-im.width)//2
        sheet.paste(im,(x,y+25))
        draw.text((x,y+5),f'Page {start+slot+1}',fill='black')
    sheet.save(f'/tmp/transport-overview-{start//6+1}.png')

report=[]
with pdfplumber.open(pdf) as doc:
    for i,p in enumerate(doc.pages,1):
        chars=p.chars
        outside=[c.get('text') for c in chars if c['x0']<35 or c['x1']>p.width-35
                 or c['top']<15 or c['bottom']>p.height-15]
        report.append(dict(page=i,characters=len(chars),outside=outside,
                           text_start=p.extract_text()[:140]))
root.joinpath('layout_check.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
