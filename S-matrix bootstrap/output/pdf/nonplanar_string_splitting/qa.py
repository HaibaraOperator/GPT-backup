from pathlib import Path
from PIL import Image, ImageDraw
from pypdf import PdfReader

root=Path(__file__).parent
pdf=PdfReader(root/'build/main.pdf')
assert len(pdf.pages)==12
for start in (0,6):
    canvas=Image.new('RGB',(1200,1180),'#d8d8d8')
    draw=ImageDraw.Draw(canvas)
    for k in range(6):
        page=start+k+1
        im=Image.open(root/f'qa/review-{page:02}.png').convert('RGB')
        im.thumbnail((390,550))
        x=(k%3)*400+(400-im.width)//2
        y=(k//3)*590+25
        canvas.paste(im,(x,y))
        draw.text(((k%3)*400+15,(k//3)*590+7),f'Page {page}',fill='black')
    canvas.save(root/f'qa/sheet-{start//6+1}.png')
for i,page in enumerate(pdf.pages,1):
    text=page.extract_text()
    assert '??' not in text,(i,'undefined reference')
    print(i,len(text))
