"""Measure visible geometry of local figure previews. No image downloads or uploads.

Run from the repository with python tools/measure.py DIR [DIR...] --out measures.tsv
Point DIR at reviewed images (ID.jpg/webp/png). The stored review used the
200 v0.1 WebP crops and 5000 source JPEGs. PDF crops and re-encoding affect results.
"""
import argparse, csv, sys, concurrent.futures
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills'/'network-figure-atlas'/'scripts'))
import atlas

def measure(job):
    identifier, filename = job
    with Image.open(filename) as src:
        src.thumbnail((520,520), Image.Resampling.LANCZOS)
        img = np.asarray(src.convert('RGB'))
    # Trim only the outside background, then count strongly chromatic grid points.
    dark = img.min(2) < 215
    y, x = np.nonzero(dark)
    if not len(y):
        raise ValueError(identifier+' has no visible marks')
    box = img[y.min():y.max()+1,x.min():x.max()+1]
    h,w = box.shape[:2]
    ink = box.min(2) < 215
    chromatic = np.ptp(box,axis=2) >= 48
    return [identifier,round(w/h,4),round(100*ink.mean(),3),round(100*chromatic.mean(),3)]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folders',nargs='+',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    args=ap.parse_args()
    jobs=[]
    for r in atlas.gallery():
        fn=next((d/(r['id']+ext) for d in args.folders for ext in ('.jpg','.webp','.png') if (d/(r['id']+ext)).is_file()),None)
        if fn: jobs.append((r['id'],fn))
    if not jobs:raise SystemExit("No named previews in folder")
    with concurrent.futures.ProcessPoolExecutor(max_workers=5) as pool, args.out.open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['id','width_height','ink_pct','chroma_pct'])
        w.writerows(pool.map(measure,jobs,chunksize=16))
    print(len(jobs),'measurements')
if __name__=='__main__': main()
