"""Measure chromatic marks from local ID.jpg/webp/png previews at two scales.

python tools/colours.py crops/ images/ --out colours.tsv
No detection of series identity. Hue presence does not imply aesthetic preference.
"""
import argparse,csv,sys,concurrent.futures
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'skills'/'network-figure-atlas'/'scripts'))
import atlas

def channels(job):
    code,path=job
    with Image.open(path) as im:
        im.draft("RGB",(260,260))
        im.thumbnail((480,480),Image.Resampling.BILINEAR)
        a=np.asarray(im.convert("RGB"))
    # Vertex/line-like ink is estimated by a local white-background test.
    rgb=a.reshape(-1,3)
    keep=(np.ptp(rgb,axis=1)>=48)&(rgb.min(1)<190)
    if not keep.any():return [code,"","",""]
    ix=np.flatnonzero(keep);y,x=np.divmod(ix,a.shape[1])
    w=np.pad((rgb.min(1)>218).reshape(a.shape[:2]),3)
    nearby=sum(w[y+dy+3,x+dx+3].astype('uint8') for dx,dy in [(-3,0),(3,0),(0,-3),(0,3),(-2,-2),(2,-2),(2,2),(-2,2)])
    vals=rgb[ix]
    hue=np.array(Image.fromarray(vals.reshape(-1,1,3)).convert('HSV'))[:,0,0]
    bucket=((hue.astype(int)*360/255+15)%360//30).astype(int)
    def bands(which):
        cnt=np.bincount(bucket[which],minlength=12)
        return ''.join('0123456789AB'[i] for i in np.argsort(-cnt) if cnt[i]>=max(16,.075*cnt.sum()))
    # Coarse RGB centres kept only for tracing example swatches, not reuse as brand colours.
    def three():
        v=vals.astype(int)
        idx=(v[:,0]//32)*64+(v[:,1]//32)*8+v[:,2]//32
        cnt=np.bincount(idx,minlength=512);out=[];hues=set()
        for i in np.argsort(-cnt)[:24]:
            if cnt[i]<16:break
            j=(idx==i);h=int(np.bincount(bucket[j]).argmax())
            if h in hues: continue
            hues.add(h)
            out.append('%02x%02x%02x'%tuple(np.rint(v[j].mean(axis=0)).astype(int)))
            if len(out)==3:break
        return ','.join(out)
    return [code,bands(nearby>=3),bands(nearby==0),three()]

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('folders',nargs='+',type=Path)
    a.add_argument('--out',required=True,type=Path)
    args=a.parse_args(); jobs=[]
    for r in atlas.gallery():
        fn=next((d/(r['id']+ext) for d in args.folders for ext in ('.jpg','.webp','.png') if (d/(r['id']+ext)).is_file()),None)
        if fn: jobs.append((r['id'],fn))
    if not jobs:raise SystemExit("No named previews in folder")
    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as pool, args.out.open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['id','fine','solid','swatches'])
        w.writerows(pool.map(channels,jobs,chunksize=20))
    print(len(jobs),'rows')
