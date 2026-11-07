from pathlib import Path
import pdfplumber
from PIL import Image, ImageDraw

root=Path(__file__).parent
out=root/'qa'
out.mkdir(exist_ok=True)
with pdfplumber.open(root/'build/main.pdf') as doc:
    thumbs=[]
    for i,page in enumerate(doc.pages):
        text=page.extract_text() or ''
        assert '??' not in text
        im=page.to_image(resolution=120).original.convert('RGB')
        im.save(out/f'page-{i+1:02d}.png')
        im.thumbnail((400,570))
        canvas=Image.new('RGB',(420,600),'#e6e6e6')
        canvas.paste(im,((420-im.width)//2,20))
        ImageDraw.Draw(canvas).text((12,580),f'Page {i+1}',fill='black')
        thumbs.append(canvas)
    for k in range(0,len(thumbs),6):
        sheet=Image.new('RGB',(1260,1200),'white')
        for j,im in enumerate(thumbs[k:k+6]): sheet.paste(im,((j%3)*420,(j//3)*600))
        sheet.save(out/f'sheet-{k//6+1}.png')
    print(f'Rendered {len(doc.pages)} pages; no unresolved references.')
