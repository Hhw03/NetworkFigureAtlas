"""Review a figure at final size. Geometry alerts are triage for visual inspection."""
from pathlib import Path
import argparse, json, math
import fitz
from PIL import Image, ImageDraw


def gap(p,a,b):
    dx,dy=b[0]-a[0],b[1]-a[1]
    t=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/(dx*dx+dy*dy or 1)
    return math.dist(p,(a[0]+min(1,max(t,0))*dx,a[1]+min(1,max(t,0))*dy))


def geometry(networks):
    issues=[]
    for i,net in enumerate(networks):
        nodes,edges,rad=net['nodes'],net['edges'],net['radius']
        for j,u in enumerate(nodes):
            for v in list(nodes)[j+1:]:
                if math.dist(nodes[u],nodes[v])<rad*2:issues.append(f'panel {i+1}: nodes {u}, {v} overlap')
        for u,v in edges:
            for w,p in nodes.items():
                if w not in (u,v) and gap(p,nodes[u],nodes[v])<1.05*rad:
                    issues.append(f'panel {i+1}: edge {u}–{v} crosses node {w}')
        for label,path in net.get('held',[]):
            if len(path)==3:
                a,b,c=path
                path=[tuple((1-t)**2*x+2*(1-t)*t*y+t**2*z for x,y,z in zip(a,b,c))
                      for t in (k/48 for k in range(49))]
            for w,point in nodes.items():
                if w not in label and min(gap(point,a,b) for a,b in zip(path,path[1:]))<rad+.23:
                    issues.append(f'panel {i+1}: held-out link {label} crosses node {w}')
    return issues


def artists(fig):
    """Use actual artist extents before saving. Ticks, labels and registered arrows included."""
    from matplotlib.text import Text
    from matplotlib.transforms import Bbox
    from matplotlib.colors import to_rgb
    from matplotlib.lines import Line2D
    fig.canvas.draw()
    renderer=fig.canvas.get_renderer()
    boxes=[];issues=geometry(getattr(fig,'_nfa_geometry',[]))
    hidden=set()
    # Matplotlib constructs extra tick labels beyond both view limits.
    for ax in fig.axes:
        for axis in (ax.xaxis,ax.yaxis):
            lo,hi=sorted(axis.get_view_interval())
            tol=1e-9*max(hi-lo,1e-16)
            for tick in axis.get_major_ticks()+axis.get_minor_ticks():
                if not ax.axison or not axis.get_visible() or not tick.get_visible() or not lo-tol<=tick.get_loc()<=hi+tol:
                    hidden.update((tick.label1,tick.label2))
            if not ax.axison or not axis.get_visible():hidden.update((axis.label,axis.offsetText))
    for obj in fig.findobj(Text):
        if obj in hidden:continue
        if not obj.get_visible() or not obj.get_text().strip():continue
        if obj.axes and not obj.axes.get_visible():continue
        b=obj.get_window_extent(renderer)
        if b.width<=0 or b.height<=0:continue
        label=obj.get_text()[:65]
        if getattr(obj,'_nfa_outcome',False):
            if any(b.overlaps(region) for region in fig._nfa_guards):
                issues.append('rank annotation touches point, legend or cutoff: '+label)
        if getattr(fig,'_nfa_fixed',False) and (b.xmin<-.4 or b.ymin<-.4 or b.xmax>fig.bbox.width+.4 or b.ymax>fig.bbox.height+.4):
            issues.append('text outside artboard: '+label)
        for name,other in boxes:
            cross=Bbox.intersection(b,other)
            if cross is not None and cross.width*cross.height>.15*min(b.width*b.height,other.width*other.height):
                issues.append('check text overlap: '+name+' / '+label)
        boxes.append((label,b))
    # Check ink extents rather than line height or the empty ascent above capitals.
    from matplotlib.textpath import TextPath
    nodes=getattr(fig,'_nfa_nodes',[])
    for i,(pos,rad,lw,art) in enumerate(nodes):
        prop=art.get_fontproperties()
        glyph=TextPath((0,0),art.get_text(),size=art.get_fontsize(),prop=prop)
        dx,dy=art.get_position()
        origin=((dx-pos[0])*72/25.4,(dy-pos[1])*72/25.4)
        far=max(math.hypot(x+origin[0],y+origin[1]) for x,y in glyph.vertices)
        if far>rad*72/25.4-lw/2-.16:issues.append('node label near rim: '+art.get_text())
        for q,r,b,other in nodes[i+1:]:
            if math.dist(pos,q)<rad+r+(lw+b)*25.4/144:issues.append('node rims overlap: '+art.get_text()+' / '+other.get_text())
    if hasattr(fig,'_nfa_arrows'):
        from matplotlib.path import Path as MPath
        for pts in fig._nfa_arrows:
            arrow=MPath(fig.axes[0].transData.transform(pts))
            for txt,b in boxes:
                if arrow.intersects_bbox(b.expanded(.9,.72),filled=False):issues.append('arrow crosses label: '+txt)
    for ax in fig.axes:
        series=[]
        for l in ax.get_lines():
            if not isinstance(l,Line2D) or not l.get_visible() or l.get_label().startswith('_'):continue
            r,g,b=to_rgb(l.get_color());light=.299*r+.587*g+.114*b
            signature=(l.get_linestyle(),str(l.get_marker()))
            for name,sig,val in series:
                if sig==signature and abs(light-val)<.12:issues.append('similar in grayscale: '+name+' / '+l.get_label())
            series.append((l.get_label(),signature,light))
    return list(dict.fromkeys(issues))



def check_edges(svg):
    """Read the actual, tagged strokes emitted by this renderer, not pixel colours.

    Restrict the policy to the declared roles. Unlabelled SVG/PDFs, CSS stylesheets
    and arbitrary illustrator exports need a visual review.
    """
    import xml.etree.ElementTree as ET
    from collections import Counter
    findings=[]
    counts={'topology':Counter(), 'new':Counter()}
    widths=set()
    def visit(element,parent,role,alpha):
        tag=element.get('id','').split('-')
        if len(tag)==3 and tag[0]=='nfa' and tag[1] in counts:
            role=tag[1]
        styles=parent.copy()
        local={k:v for k,v in element.attrib.items() if k in ('stroke','stroke-width','opacity','stroke-opacity')}
        for pair in element.get('style','').split(';'):
            k,sep,v=pair.partition(':')
            if sep:local[k.strip()]=v.strip()
        alpha*=float(local.pop('opacity',1))
        styles.update(local)
        if role and element.tag.rsplit('}',1)[-1]=='path':
            c=styles.get('stroke','missing').lower()
            counts[role][c]+=1
            if alpha*float(styles.get('stroke-opacity','1'))!=1.0:
                findings.append(f'non-opaque {role} edge')
            if role=='topology':
                if c not in ('#000000','#000','black'):findings.append('structural edge must be black: '+c)
                widths.add(styles.get('stroke-width','1'))
        for child in element:visit(child,styles,role,alpha)
    try:
        visit(ET.parse(svg).getroot(),{},None,1.)
    except (OSError, ET.ParseError, ValueError, RecursionError):
        return {},['Unable to verify the SVG edge styles. Inspect the exported artwork.']
    for role,colors in counts.items():
        if len(colors)>1:findings.append('inconsistent '+role+' edge colours')
    if len(widths)>1:findings.append('inconsistent widths on structural edges')
    return {role:dict(q) for role,q in counts.items() if q},list(dict.fromkeys(findings))


def proof(pdf,width_mm,out,artist_warnings=None,quiet=False,svg=None):
    if not 20<=width_mm<=500:raise ValueError('Expected 20–500 mm')
    out=Path(out);out.mkdir(exist_ok=True,parents=True)
    with fitz.open(pdf) as doc:
        if len(doc)!=1:raise ValueError('Expected a single-page figure')
        page=doc[0];scale=width_mm*72/25.4/page.rect.width
        pix=page.get_pixmap(matrix=fitz.Matrix(scale*2,scale*2),alpha=False,colorspace=fitz.csRGB)
        im=Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        preview=Image.new('RGB',(im.width,2*im.height+18),'white')
        preview.paste(im);preview.paste(im.convert('L').convert('RGB'),(0,im.height+18))
        ImageDraw.Draw(preview).line((0,im.height+9,im.width,im.height+9),fill='#ccc')
        preview.save(out/'proof.png')
        spans=[s for b in page.get_text('dict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans'] if s['text'].strip()]
        sizes=[round(s['size']*scale,2) for s in spans]
        flags=list(artist_warnings or [])
        edge_ink={}
        if svg is not None:
            edge_ink,alerts=check_edges(svg)
            flags.extend(alerts)
            if not edge_ink:flags.append('No tagged network edges in this SVG. Inspect strokes manually.')
        if not sizes:flags.append('No extractable text. Inspect manually.')
        elif min(sizes)<5.5:flags.append('Smallest text at print width is below 5.5 pt. Inspect subscripts.')
        text=[]
        for w in page.get_text('words'):
            b=fitz.Rect(w[:4])
            if not page.rect.contains(b):flags.append('check edge of page: '+w[4][:65])
            for t,box in text:
                q=box&b
                if not q.is_empty and q.get_area()>.42*min(b.get_area(),box.get_area()):
                    flags.append('check PDF word overlap: '+t+' / '+w[4][:50])
            if len(text)<1500:text.append((w[4][:50],b))
        if len(text)==1500:flags.append('Very dense page. Word-pair check limited to first 1500 reference boxes.')
        fonts=page.get_fonts()
        if any(f[1]=='n/a' for f in fonts):flags.append('Check unembedded font(s).')
        if any(f[2]=='Type3' for f in fonts):flags.append('Type 3 fonts found. Check editability.')
        if page.get_images():flags.append('Raster objects present. Verify effective resolution and intended use.')
        flags=list(dict.fromkeys(flags))
        meta=dict(fonts=sorted({f[3].split('+')[-1] for f in fonts}),
                  embedded=bool(fonts) and all(f[1]!='n/a' for f in fonts),
                  width_mm=width_mm,original_mm=round(page.rect.width*25.4/72,2),
                  smallest_text_pt=min(sizes,default=None),raster_objects=len(page.get_images()),
                  checks='PDF + source geometry' if artist_warnings is not None else 'PDF only',
                  status='inspect' if flags else 'no_automatic_flags',warnings=flags[:60],flag_count=len(flags),
                  manual_review='Check scientific meaning, edge crossings, legend association and grayscale preview.')
        if svg is not None:
            meta['edge_strokes']=edge_ink
            meta['checks']+=' + tagged SVG edges'
        (out/'proof.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        if not quiet:print(json.dumps(meta,ensure_ascii=False))
        return meta


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('pdf',type=Path)
    cmd.add_argument('--mm',type=float,required=True)
    cmd.add_argument('--out',type=Path,required=True)
    cmd.add_argument('--svg',type=Path,help='Check the matching framework SVG for solid, consistent edge strokes')
    cmd.add_argument('--strict',action='store_true',help='Exit 2 on warnings')
    args=cmd.parse_args()
    result=proof(args.pdf,args.mm,args.out,svg=args.svg)
    if args.strict and result['warnings']:raise SystemExit(2)
