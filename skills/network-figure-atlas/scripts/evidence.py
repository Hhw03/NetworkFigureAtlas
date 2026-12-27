"""Render the same measurements under three alternative scientific layouts."""
import math
from collections import defaultdict
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
from framework import common_font,typeset

# Reference lines and uncertainty bands belong to data plots, not graph edges.
INK, MUTED, LINE, FAINT, WHITE = "#111111", "#484848", "#979797", "#DCDCDC", "#FFFFFF"


def colors(style,n):
    a=style['colours']+['#694779','#9C6719','#525D68','#AA4466','#16775C','#17568C']
    return a[:n]


def theme(p):
    style=p['style']
    typeset(style)
    font=common_font(' '.join(p.get('groups',[])+p.get('facets',[])+p.get('datasets',[])+p['header']),style['font'])
    mpl.rcParams.update({'font.family':font,'font.size':8,'axes.labelsize':8.2,'axes.linewidth':.7,
      'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':INK,'text.color':INK,
      'axes.labelcolor':INK,'xtick.color':MUTED,'ytick.color':MUTED,'xtick.labelsize':7.25,'ytick.labelsize':7.25,
      'legend.frameon':False,'legend.fontsize':7.6,'text.parse_math':False,'axes.titleweight':'bold','axes.titlesize':8.7,
      'xtick.major.size':2.8,'ytick.major.size':2.8,'xtick.major.width':.65,'ytick.major.width':.65})


    v=style.get('calibration',{}).get('values',{})
    if v:
        mpl.rcParams.update({'axes.linewidth':v['axis_pt'],'axes.labelsize':7.6,'axes.titlesize':v['heading_pt']})
        for axis in ('xtick','ytick'):
            mpl.rcParams[axis+'.major.width']=v['axis_pt']
            mpl.rcParams[axis+'.labelsize']=v['tick_pt']


def grid(w,n,m,height=49,**kwargs):
    fig,aa=plt.subplots(n,m,figsize=(w/25.4,(n*height+9)/25.4),squeeze=False,layout='constrained',**kwargs)
    fig.set_constrained_layout_pads(h_pad=.045,w_pad=.055,hspace=.09,wspace=.06)
    return fig,aa


def series(p,rows,variant):
    f=p['mapping'];groups=p['groups'];facets=p['facets']
    base=p.get('baseline');theory=p['kind']=='theory'
    table=defaultdict(dict);bounds={}
    for r in rows:
        d=r[f['facet']] if f['facet'] else ''
        x=float(r[f['x']])
        for k in f['y']:
            g=r[f['group']] if f['group'] else k
            table[d,g][x]=float(r[k])
        if f.get('bounds'):bounds[d,x]=float(r['low']),float(r['high'])
    style=p['style'];cc=colors(style,len(groups))
    markers=[style['marker']]+[s for s in 'os^DvpXh' if s!=style['marker']]
    if theory:cc[:2]=[cc[1],INK]
    split=variant=='B' and len(groups)>1
    across=style['width_mm']>130 and len(facets)<=3
    m=len(facets) if across else 1
    bands=len(groups) if split else 1
    n=(bands+bool(base))*(1 if across else len(facets))
    fig,aa=grid(max(style['width_mm'],m*64),n,m,37 if n>2 else 50,sharex=True)
    main=[];deltas=[]
    values=[v for t in table.values() for v in t.values()]+[v for b in bounds.values() for v in b]
    lo=min(values);hi=max(values);pad=.085*(hi-lo or abs(hi) or 1)
    label=lambda k:{'qps':'Queries per second','recall':'Recall'}.get(k,k.replace('_',' '))
    for j,d in enumerate(facets):
        c=j if across else 0;a0=0 if across else j*(bands+bool(base))
        head=aa[a0,c]
        if d:head.set_title(d,loc='left')
        for i,g in enumerate(groups):
            ax=aa[a0+(i if split else 0),c]
            ax.set_ylim(lo-pad,hi+pad)
            if ax not in main:main.append(ax)
            xy=sorted(table[d,g].items())
            if not xy:
                if split:ax.text(.5,.5,'No data',transform=ax.transAxes,ha='center')
                continue
            x,y=zip(*xy)
            line_x,line_y=x,y
            if 'at' in p and p['at'] not in x and x[0]<p['at']<x[-1]:
                k=next(k for k,v in enumerate(x) if v>p['at'])
                line_x=x[:k]+(p['at'],)+x[k:]
                line_y=y[:k]+(float('nan'),)+y[k:]
            isline=theory and g=='theory'
            if bounds and g=='mean':
                low,high=zip(*(bounds[d,t] for t in x))
                ax.vlines(x,low,high,color=cc[i],lw=.75,alpha=.75)
            marker='' if isline else markers[i]
            line='-' if isline or not theory and variant!='C' else 'none'
            ax.plot(line_x,line_y,ls=line,lw=style.get("calibration",{}).get("values",{}).get("curve_pt",1.1),color=cc[i],ms=3.9,marker=marker,mew=.83,
                    mfc=cc[i] if variant=='C' and not theory else WHITE,label=g)
            if split:
                ax.set_ylabel(label(g),color=cc[i])
            elif i==0 or not ax.get_ylabel():
                ax.set_ylabel('Value' if len(f['y'])>1 else label(f['y'][0]))
            if base and g!=base:
                da=aa[a0+bands,c]
                if da not in deltas:deltas.append(da)
                common=sorted(table[d,g].keys() & table[d,base].keys())
                if common:
                    delta=[table[d,g][t]-table[d,base][t] for t in common]
                    da.plot(common,delta,ls='none',color=cc[i],ms=3.65,marker=markers[i],mew=.92,mfc=WHITE)
                    if variant=='C':da.vlines(common,0,delta,color=cc[i],lw=.65,zorder=1)
        if len(groups)==1 and variant=='B':
            xy=sorted(table[d,groups[0]].items()); u,v=zip(*xy)
            head.lines[0].set_linestyle('none')
            head.plot(line_x,line_y,color=cc[0],ls=':',lw=.75)
            head.grid(axis='x',color=FAINT,ls=':',lw=.55)
        if not split and len(groups)>1:
            head.legend(loc='upper center',bbox_to_anchor=(.5,1.01),ncol=2 if len(groups)==4 else min(3,len(groups)),handlelength=1.57,columnspacing=1)
            head.set_ylim(lo-pad,hi+pad*(3+2*(len(groups)//4)))
        if base:
            da=aa[a0+bands,c]
            da.axhline(0,lw=.72,color=MUTED,ls='--',zorder=0)
            comp=next((m for m in groups if m!=base),None) if len(groups)==2 else None
            da.set_ylabel((comp or label(f['y'][0] if len(f['y'])==1 else 'Value'))+' − '+base if not theory else 'Mean − theory')
            if len(da.lines)==1:da.text(.5,.65,'No matched points',transform=da.transAxes,ha='center')
        aa[a0+bands+bool(base)-1,c].set_xlabel(label(f['x']))
    if deltas:
        lim=max(max(abs(float(v)) for v in a.get_ylim()) for a in deltas)
        for a in deltas:a.set_ylim(-lim,lim)
    if 'at' in p:
        for a in fig.axes:a.axvline(p['at'],color=MUTED,ls=':',lw=.77,zorder=0)
    return fig


def paired(p,rows,var):
    f=p['mapping'];facets=p['facets'];s=p['style'];c,r=s['colours'][:2]
    w=max(128,s['width_mm'])
    fig,aa=grid(w,len(facets),2,47,sharey='col')
    for i,d in enumerate(facets):
        a,b=aa[i];sel=[row for row in rows if not d or row[f['facet']]==d]
        x,y=np.array([[float(row['ablated']),float(row['full'])] for row in sel]).T
        ix=np.arange(1,len(x)+1)
        a.set_title((d+'   ' if d else '')+f'n = {len(x)} pairs',loc='left')
        if var=='A':
            a.plot([0,1],np.array([x,y]),color=LINE,lw=.68,zorder=0)
            a.scatter(np.zeros(len(x)),x,s=14,ec=c,fc=WHITE);a.scatter(np.ones(len(y)),y,s=14,marker='s',color=r)
            a.set(xticks=[0,1],xticklabels=['Ablated','Full'],xlim=(-.3,1.3))
        elif var=='B':
            a.vlines(ix,x,y,color=LINE,lw=.6)
            a.scatter(ix,x,s=12,ec=c,fc=WHITE,label='Ablated')
            a.scatter(ix,y,s=12,marker='s',color=r,label='Full')
            a.set_xlabel('Pair (input order)');b.legend(*a.get_legend_handles_labels(),ncol=2,loc='lower right',bbox_to_anchor=(1,.99))
            a.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=5))
        else:
            lo=min(min(x),min(y));hi=max(max(x),max(y))
            a.plot([lo,hi],[lo,hi],ls='--',c=LINE,lw=.74)
            a.scatter(x,y,s=15,ec=c,fc=WHITE)
            a.set(xlabel='Ablated',ylabel='Full')
        b.axhline(0,ls='--',lw=.72,c=MUTED)
        b.vlines(ix,0,y-x,lw=.75,color=LINE)
        b.scatter(ix,y-x,s=14,c=np.where(y>=x,r,c))
        b.set(ylabel='Full − ablated',xlabel='Pair (input order)')
        b.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=5))
    return fig


def matrix(p,rows,var):
    groups=p['groups'];ds=p['datasets'];s=p['style'];base=p.get('baseline')
    data={(r['dataset'],r['method']):float(r['score']) for r in rows}
    values=np.array([[data.get((d,g),np.nan) for g in groups] for d in ds])
    cc=colors(s,len(groups));n=2 if base else 1
    fig,aa=grid(max(s['width_mm'],125 if n==1 else 174),n,1,max(46,7*len(ds)+21))
    for j,a in enumerate(aa[:,0]):
        V=values if not j else values-values[:,[groups.index(base)]]
        y=np.arange(len(ds))
        a.set_yticks(y,ds);a.set_ylim(len(ds)-.5,-.5)
        if var=='B' or not np.isfinite(V).any():
            if np.isfinite(V).any():
                low,high=np.nanmin(V),np.nanmax(V)
                b=max(abs(low),abs(high),1e-9)
                cm=mpl.colors.LinearSegmentedColormap.from_list('heat',[cc[0],WHITE,cc[1]] if j else [WHITE,cc[0]])
                a.pcolormesh(np.arange(len(groups)+1)-.5,np.arange(len(ds)+1)-.5,np.ma.masked_invalid(V),cmap=cm,vmin=-b if j else low,vmax=b if j else high,edgecolors='white',linewidth=.35)
            for (i,k),v in np.ndenumerate(V):
                dark=np.isfinite(v) and ((abs(v)/b if j else (v-low)/(high-low or 1))>.62)
                a.text(k,i,format(v,'.3g') if np.isfinite(v) else '—',ha='center',va='center',color=WHITE if dark else INK)
            a.set_xticks(np.arange(len(groups)),groups)
            a.spines[:].set_visible(False)
        else:
            if j:a.axvline(0,c=MUTED,lw=.7,ls='--')
            for i,g in enumerate(groups):
                a.scatter(V[:,i],y+(i-(len(groups)-1)/2)*.67/len(groups),s=18,
                          marker='os^DvPhX'[i],color=cc[i],label=g)
            if var=='C':
                for k,row in enumerate(V):
                    if np.isfinite(row).sum()>1:a.plot([np.nanmin(row),np.nanmax(row)],[k,k],color=LINE,zorder=0,lw=.8)
            if j==0:a.legend(ncol=min(4,len(groups)),loc='lower center',bbox_to_anchor=(.5,1.0))
        a.set_xlabel('Score − '+base if j else 'Score')
    return fig


def draw(p,rows,var):
    theme(p)
    fig={'paired':paired,'matrix':matrix}.get(p['kind'],series)(p,rows,var)
    import re
    for a in fig.axes:
        for lab in [*a.get_xticklabels(),*a.get_yticklabels()]:
            if re.fullmatch(r'[-+−–.,%0-9eE]+',lab.get_text()):lab.set_fontfamily(p['style']['number_font'])
    return fig
