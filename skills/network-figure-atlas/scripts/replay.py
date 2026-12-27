"""Portable study. Run python replay.py [A|B|C] from any directory after copying the whole folder."""
from pathlib import Path
import csv, json, sys, hashlib
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
import framework, evidence, proof


def plot(root,p,variant):
    d=Path(root)/variant
    d.mkdir(exist_ok=True,parents=True)
    path=Path(root)/p['input']
    if hashlib.sha256(path.read_bytes()).hexdigest()!=p['input_sha256']:
        raise ValueError('Input changed. Re-run compose to update all plans and labels.')
    with mpl.rc_context({'svg.fonttype':'none','svg.hashsalt':'figure-atlas-1.3','pdf.fonttype':42,
                         'text.usetex':False,'figure.facecolor':'white','savefig.facecolor':'white'}):
        if p['kind']=='framework':
            z=json.loads(path.read_text(encoding='utf8'))
            fig=framework.draw(z,p['style'],variant,framework.validate(z))
        else:
            with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
            fig=evidence.draw(p,rows,variant)
        fig._nfa_fixed=True
        warn=proof.artists(fig)
        width=round(fig.get_figwidth()*25.4,2)
        for ext in ('svg','pdf','png'):
            meta={'svg':{'Date':None},'pdf':{'CreationDate':None},'png':{}}[ext]
            fig.savefig(d/('figure.'+ext),metadata=meta,dpi=240)
        tagged=any((a.get_gid() or '').startswith('nfa-topology-') for a in fig.findobj())
        plt.close(fig)
    return proof.proof(d/'figure.pdf',width,d,warn,quiet=True,svg=d/'figure.svg' if tagged else None)


if __name__=='__main__':
    folder=Path(__file__).resolve().parent
    plan=json.loads((folder/'plan.json').read_text(encoding='utf8'))
    chosen=sys.argv[1].upper() if len(sys.argv)>1 else plan['style']['selected']
    if chosen not in ('A','B','C'):raise SystemExit('Expected a layout letter A, B or C')
    print(plot(folder,plan,chosen))
