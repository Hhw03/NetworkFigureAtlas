"""Print-size review for a locally generated, one-page PDF. No network."""
from pathlib import Path
import argparse, json
import fitz
from PIL import Image, ImageDraw

def proof(pdf, width_mm, out):
    if not 20<=width_mm<=500:raise ValueError("Expected 20–500 mm")
    out.mkdir(exist_ok=True,parents=True)
    with fitz.open(pdf) as doc:
        if len(doc)!=1:raise ValueError("Expected a single-page figure")
        page=doc[0];scale=width_mm*72/25.4/page.rect.width
        pix=page.get_pixmap(matrix=fitz.Matrix(scale*2,scale*2),alpha=False,colorspace=fitz.csRGB)
        im=Image.frombytes("RGB",(pix.width,pix.height),pix.samples)
        preview=Image.new('RGB',(im.width,2*im.height+18),'white')
        preview.paste(im);preview.paste(im.convert("L").convert("RGB"),(0,im.height+18))
        ImageDraw.Draw(preview).line((0,im.height+9,im.width,im.height+9),fill="#ccc")
        preview.save(out/"proof.png")
        sizes=[round(span["size"]*scale,2) for b in page.get_text("dict",flags=0)['blocks'] for line in b.get('lines',[]) for span in line['spans'] if span['text'].strip()]
        flags=[]
        if not sizes:flags.append("No extractable text. Inspect PDF manually.")
        elif min(sizes)<5.5:flags.append("Inspect smallest print text, including subscripts, below 5.5 pt.")
        meta=dict(width_mm=width_mm,original_mm=round(page.rect.width*25.4/72,2),
                  smallest_text_pt=min(sizes,default=None),raster_objects=len(page.get_images()),warnings=flags)
        (out/'proof.json').write_text(json.dumps(meta,indent=2)+'\n')
        print(json.dumps(meta))

if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('pdf',type=Path)
    cmd.add_argument('--mm',type=float,required=True)
    cmd.add_argument('--out',type=Path,required=True)
    args=cmd.parse_args()
    proof(args.pdf,args.mm,args.out)
