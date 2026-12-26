"""Plot the T06_3 synthetic benchmark. Run python recall.py [T06_3.csv] [recall].
Requires Python >= 3.10, numpy and matplotlib. Input is never aggregated.
"""
import argparse, csv, hashlib, json
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.ticker import FixedLocator, FixedFormatter, NullLocator
from matplotlib.lines import Line2D

# All data come from the supplied CSV. No number inferred from a paper is plotted.
DATASETS = ["Corpus A", "Corpus B"]
METHODS = ["Index A", "Index B", "Index C", "Index D"]
STYLES = {
    "Index A": dict(color="#33669A", ls="-", marker="o", ms=4.4, mfc="none"),
    "Index B": dict(color="#252726", ls=(0,(3.3,1.65)), marker="s", ms=2.65, mfc="#252726"),
    "Index C": dict(color="#B03D58", ls=(0,(5,1.6,1,1.6)), marker="^", ms=5.2, mfc="none"),
    "Index D": dict(color="#00796F", ls="-", marker="D", ms=3.5, mfc="white"),
}
def data_from(path):
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows=list(csv.DictReader(f))
    raw={}
    for r in rows:
        ds,m,x,y=r["dataset"],r["method"],float(r["recall"]),float(r["qps"])
        if ds not in DATASETS or m not in METHODS or not (.5<=x<1 and 0<y<np.inf):
            raise ValueError("Expected the T06_3 layout, 0.5 <= recall < 1 and positive finite QPS")
        if (ds,m,x) in raw:
            raise ValueError("Duplicate dataset, method, recall")
        raw[ds,m,x]=y
    x=np.array(sorted({k[2] for k in raw}))
    if len(x)!=10 or len(raw)!=len(x)*len(DATASETS)*len(METHODS):
        raise ValueError("Expected the complete, balanced 80-row T06_3 dataset")
    return x, {(ds,m):np.array([raw[ds,m,t] for t in x]) for ds in DATASETS for m in METHODS}

def render(src,out):
    recall,y=data_from(src)
    e=1-recall
    mpl.rcParams.update({
        "font.family":"sans-serif","font.sans-serif":["Liberation Sans","Arial","DejaVu Sans"],
        "font.size":8.4,"text.color":"#202020","axes.labelcolor":"#202020","xtick.color":"#202020",
        "ytick.color":"#202020","axes.edgecolor":"#303030","axes.linewidth":.62,"axes.labelsize":9.1,
        "xtick.labelsize":8,"ytick.labelsize":8,"xtick.major.size":2.6,"ytick.major.size":2.6,
        "xtick.major.width":.6,"ytick.major.width":.6,"pdf.fonttype":42,"svg.fonttype":"none",
        "lines.linewidth":1.05,"lines.markeredgewidth":.87,"svg.hashsalt":"T06-3-demo",
        "lines.dash_capstyle":"butt","lines.solid_capstyle":"round","axes.unicode_minus":True})
    f,axes=plt.subplots(2,2,figsize=(178/25.4,100/25.4),sharex=True,sharey="row",
                        gridspec_kw={"height_ratios":[1.93,1],"hspace":.105,"wspace":.075})
    f.subplots_adjust(left=.108,right=.982,bottom=.184,top=.853)
    xs=[.1,.05,.02,.01,.005,.002,.001]
    plotted=[]
    for j,ds in enumerate(DATASETS):
        top,lower=axes[:,j]
        for a in [top,lower]:
            a.set_xscale("log")
            a.set_xlim(.116,.00086)
            a.xaxis.set_major_locator(FixedLocator(xs))
            a.xaxis.set_major_formatter(FixedFormatter(["90","95","98","99","99.5","99.8","99.9"]))
            a.xaxis.set_minor_locator(NullLocator())
            a.tick_params(direction="out",right=False,top=False,pad=3)
            a.set_axisbelow(True)
            a.axvline(.01,c="#727478",ls=(0,(3.25,2.8)),lw=.71,zorder=.3)
        top.set_yscale("log")
        top.set_ylim(74,12700)
        top.yaxis.set_major_locator(FixedLocator([100,300,1000,3000,10000]))
        top.yaxis.set_major_formatter(FixedFormatter(["100","300","1,000","3,000","10,000"]))
        top.yaxis.set_minor_locator(NullLocator())
        top.grid(axis="y",color="#d9dbdd",lw=.5)
        top.set_title(f"({chr(97+j)})  {ds}",fontsize=9.8,pad=5.2,fontfamily="Liberation Serif",fontweight="bold")
        for k,m in enumerate(METHODS):
            ln,=top.plot(e,y[ds,m],label=m,zorder=[3,6,4,5][k],**STYLES[m])
            ln.set_gid(f"raw-{ds[-1]}-{m[-1]}")
            np.testing.assert_array_equal(ln.get_ydata(),y[ds,m])
            np.testing.assert_allclose(1-ln.get_xdata(),recall,atol=1e-15,rtol=0)
            plotted+=list(zip([ds]*len(e),[m]*len(e),ln.get_xdata(),ln.get_ydata()))
        lower.set_ylim(-24,15)
        lower.set_yticks([-20,-10,0,10],labels=["−20","−10","0","+10"])
        lower.grid(axis="y",color="#e0e1e4",lw=.49)
        lower.axhline(0,lw=.8,c="#363636",ls=STYLES["Index B"]["ls"],zorder=1)
        for m in ["Index A","Index C"]:
            gain=100*(y[ds,m]/y[ds,"Index B"]-1)
            if not np.all((-24<gain)&(gain<15)):
                raise ValueError("Re-evaluate the contrast axis limits before using other data.")
            ln,=lower.plot(e,gain,**{**STYLES[m],"ms":3.35 if m=="Index A" else 5.15,"mfc":"white" if m=="Index A" else "none"})
            ln.set_gid(f"relative-{ds[-1]}-{m[-1]}")
        assert np.all([(74<q<12700 and .00086<x<.116) for d,m,x,q in plotted])
    axes[0,0].set_ylabel("Queries per second",labelpad=6)
    axes[1,0].set_ylabel("A, C vs. B (%)",labelpad=6)
    f.align_ylabels(axes[:,0])
    f.text(.546,.078,"Recall (%)",ha="center",va="center",size=9.2)
    f.text(.546,.023,"Tick spacing follows −log₁₀(1 − Recall).",ha="center",va="bottom",size=7.7,color="#3c4248")
    f.text(.108,.951,"Synthetic data",ha="left",va="center",size=8.3,fontstyle="italic",color="#3b4045")
    f.legend(handles=[Line2D([],[],label=m,**STYLES[m]) for m in METHODS],loc="center right",
             bbox_to_anchor=(.982,.951),frameon=False,ncol=4,borderaxespad=0,handlelength=2.6,
             handletextpad=.53,columnspacing=2.6,fontsize=8.65)
    assert len(plotted)==80
    out.parent.mkdir(parents=True,exist_ok=True)
    for ext in (".pdf",".svg",".png"):
        f.savefig(out.with_suffix(ext),dpi=300,facecolor="white")
    plt.close(f)
    audit=dict(input=src.name,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),kind="synthetic",
               plotted_rows=len(plotted),metric="Recall, k is unspecified in the CSV",
               x="1 - recall (descending log axis, ticks labelled as recall in percent)",
               main_y="QPS (log axis)",lower_y="100 * (QPS_method / QPS_B - 1) for A and C",
               recall=recall.tolist(),all_values_preserved=True,comparison={})
    for ds in DATASETS:
        wins=[max(METHODS,key=lambda m:y[ds,m][i]) for i in range(len(recall))]
        audit["comparison"][ds]={"D_is_first_at_all_10":all(m=="Index D" for m in wins),
          "C_vs_B_percent":[round(t,5) for t in 100*(y[ds,"Index C"]/y[ds,"Index B"]-1)]}
    out.with_suffix(".json").write_text(json.dumps(audit,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv",nargs="?",type=Path,default=Path(__file__).with_name("T06_3.csv"))
    p.add_argument("out",nargs="?",type=Path,default=Path(__file__).with_name("recall"))
    args=p.parse_args()
    render(args.csv,args.out)
