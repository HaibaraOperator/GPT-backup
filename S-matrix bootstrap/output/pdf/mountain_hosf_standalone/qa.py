"""Check PDF bounds and prepare page contact sheets for visual inspection."""
from pathlib import Path
import json
import pdfplumber
from PIL import Image, ImageOps, ImageDraw

root = Path(__file__).resolve().parent
with pdfplumber.open(root/"build/main.pdf") as pdf:
    bad = []
    headings = []
    for i,page in enumerate(pdf.pages,1):
        for c in page.chars:
            if c["x0"] < 35 or c["x1"] > page.width-35 or c["top"] < 15 or c["bottom"] > page.height-15:
                bad.append((i,c["text"]))
        headings.extend((i,line) for line in page.extract_text().splitlines()
                        if line.startswith(tuple("12."+str(k)+" " for k in range(1,9))))
    report = {"pages":len(pdf.pages),"margin_violations":bad,"subsections":headings}
    assert not bad, bad
    assert len(headings)==8, headings
    assert "(12.3)" in pdf.pages[0].extract_text()
    (root/"layout_check.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))
pages = sorted(Path("/private/tmp").glob("mountain-final-qa-*.png"))
for start in range(0,len(pages),4):
    canvas=Image.new("RGB",(1100,1600),"#dddddd")
    draw=ImageDraw.Draw(canvas)
    for k,p in enumerate(pages[start:start+4]):
        im=Image.open(p).convert("RGB")
        im.thumbnail((535,755))
        x=10+(k%2)*550
        y=28+(k//2)*800
        canvas.paste(im,(x,y))
        draw.text((x, y-20),p.stem,fill="black")
    canvas.save(f"/private/tmp/mountain-sheet-{start//4+1}.png")
