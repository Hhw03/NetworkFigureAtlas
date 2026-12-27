"""Read audit data, pick a source per role and derive bounded print dimensions."""
import hashlib,json,math
from pathlib import Path
REF=Path(__file__).resolve().parents[1]/'references'
INPUTS='node_pt inner_pt node_font edge_pt edge_L edge_node gap_node axis_pt tick_pt tick_word line_pt line_axis method_pt'.split()

def select(venue,path=None):
    raw=Path(path or REF/'calibration.json').read_bytes()
    obj=json.loads(raw)
    if obj.get('version')!=1:raise ValueError('Expected calibration profile version 1')
    groups=obj['groups'];chosen={}
    for k in INPUTS:
        local=groups.get(venue,{}).get(k)
        g=venue if local and local['n']>=5 else 'pooled'
        src=groups[g][k];v=src['median']
        if src['n']<1 or not math.isfinite(v) or not (0<=v<=100 if k=='edge_L' else v>0):
            raise ValueError('Invalid calibration value for '+k)
        chosen[k]=dict(group=g,**src)
    return dict(sha256=hashlib.sha256(raw).hexdigest(),inputs=chosen,**derive(chosen))

def derive(chosen):
    v={k:s['median'] for k,s in chosen.items()}
    bounds={};result={}
    def use(k,raw,lo,hi):
        bounds[k]=[lo,hi]
        result[k]=round(min(hi,max(lo,raw)),4)
        return result[k]
    # Absolute values and ratios are anchors, not a fitted perceptual model.
    label=use('letter_pt',(v['inner_pt']+v['tick_pt'])/2,6.8,7.8)
    d=use('diameter_pt',label*v['node_font'],10.5,13.8)
    use('plain_pt',v['node_pt'],5,8)
    use('spacing',1+v['gap_node'],2.2,3.7)
    raw=math.sqrt(v['edge_pt']*d*v['edge_node'])
    use('edge_pt',raw*math.sqrt(1-v['edge_L']/100),.50,1.03)
    axis=use('axis_pt',math.sqrt(v['axis_pt']*v['line_pt']/v['line_axis']),.32,.75)
    use('curve_pt',math.sqrt(v['line_pt']*axis*v['line_axis']),.64,1.26)
    use('tick_pt',math.sqrt(7.6*v['tick_word']*v['tick_pt']),6.6,8)
    use('heading_pt',1.18*v['method_pt'],7.9,8.8)
    return dict(values=result,bounds=bounds)
