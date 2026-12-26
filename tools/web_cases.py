"""Build browser bundles of original synthetic demonstrations only.

Run from the project root. A prepared directory (--rendered) has code/Txx.py,
examples/Txx.{svg,pdf}, and img/Txx_{1..5}.webp created by the exporter.
"""
import argparse,base64,gzip,json,sys
from pathlib import Path
from PIL import Image
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'skills/network-figure-atlas/scripts'))
import atlas
def encode(b):return base64.b64encode(b).decode('ascii')
def write(rendered):
    g=root/'gallery'
    (g/'cases').mkdir(exist_ok=True)
    ts=atlas.templates()
    (g/'templates.js').write_text('const templates='+json.dumps(ts,ensure_ascii=False,separators=(',',':'))+';')
    pending=[];items={};files={};part=0
    def flush():
        nonlocal part
        if not pending:return
        data=b''.join(pending);fn=f'cases/d{part:02d}.bin'
        (g/fn).write_bytes(data[:780000])
        if len(data)>780000:(g/fn).with_suffix(".part").write_bytes(data[780000:])
        for key,v in items.items():files[key]=[fn,*v]
        part+=1;items.clear();pending.clear()
    for i,t in enumerate(ts):
        if not i%10:sheet=Image.new('RGB',(860,1325),'white')
        key=t['id'];payload={}
        for case in range(1,6):
            path=rendered/'img'/f'{key}_{case}.webp'
            payload[str(case)]=encode(path.read_bytes())
            if case==1:
                im=Image.open(path).convert('RGB')
                im.thumbnail((426,261))
                sheet.paste(im,((i%2)*430+(430-im.width)//2,(i%10//2)*265+(265-im.height)//2))
        for ext in ['py','svg','pdf']:
            a=rendered/('code' if ext=='py' else 'examples')/(key+'.'+ext)
            if ext=='py':assert a.read_text()==atlas.recipe(t),key
            payload[ext]=encode(a.read_bytes())
        if i%10==9:sheet.save(g/f't{i//10}.webp',quality=88,method=2)
        raw=gzip.compress(json.dumps(payload,separators=(',',':')).encode(),compresslevel=5,mtime=0)
        if len(raw)+sum(map(len,pending))>780000:flush()
        items[key]=[sum(map(len,pending)),len(raw)];pending.append(raw)
    flush()
    (g/'cases/index.json').write_text(json.dumps(files,separators=(',',':')))
    assert len(files)==100
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rendered',type=Path,required=True)
    write(parser.parse_args().rendered)
