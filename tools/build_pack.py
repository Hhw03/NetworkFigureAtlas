"""Export synthetic cases for use with the AgentFigureGallery candidate reader."""
import sys, argparse, io, csv, shutil, json, collections
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"skills"/"network-figure-atlas"/"scripts"))
import atlas

def build(dest, png_dir=None, limit=500):
    import matplotlib as mpl
    mpl.use("Agg")
    import matplotlib.pyplot as plt
    import importlib
    from PIL import Image
    dest=Path(dest)
    for sub in ("examples","data","templates"):
        (dest/sub).mkdir(exist_ok=True,parents=True)
    rows=[]
    for item in atlas.templates():
        code=item["id"]
        if len(rows)>=limit:break
        source="templates/"+code+".py"
        (dest/source).write_text(atlas.recipe(item),encoding="utf-8")
        for case in range(1,6):
            if len(rows)>=limit:break
            stem=code+"_"+str(case)
            key="NFA-"+stem
            png="examples/"+stem+".png";csvpath="examples/"+stem+".csv"
            raw=atlas.sample(item,case)
            (dest/csvpath).write_text(raw,encoding="utf-8")
            if png_dir:
                shutil.copy(Path(png_dir)/(stem+".png"),dest/png)
            else:
                module=importlib.import_module(item["module"])
                with mpl.rc_context():
                    fig=module.draw(code,list(csv.DictReader(io.StringIO(raw))))
                    fig.savefig(dest/png,dpi=148,bbox_inches="tight")
                    plt.close(fig)
            Image.open(dest/png).verify()
            summary=item["title"]+" · "+item["scenarios"][case-1]
            rows.append(dict(stable_candidate_id=key,display_id=key,reference_candidate_id=key,
                candidate_id=key,global_preference_key="reference:"+key,
                plot_type=item["plot_type"],primary_plot_type=item["plot_type"],
                source_repo="Hhw03/NetworkFigureAtlas",repo="Hhw03/NetworkFigureAtlas",
                source_role="plotting_gallery",script_kind="style_template",plot_libraries=["matplotlib"],
                quality_score=60,source_output_path_rel=png,source_output_type="png",
                script_path_rel=source,route_path_rel=source,is_selectable=True,visual_only=False,
                preview_path=png,preview_path_rel=png,why_suggested=summary+"。"+item["desc"],
                tags=item["tags"],summary=summary,what_to_borrow=["layout","style_system"],
                source_data_path=csvpath,demo_only=True))
    counts=collections.Counter(r["plot_type"] for r in rows)
    atlas.dump(dest/"data/reference_candidate_index.json",dict(
        schema_version="agentfiguregallery.reference_candidate_index.v1",
        source={"type":"network-figure-atlas-v1"},summary=dict(candidate_count=len(rows),
        selectable_by_plot_type=counts),candidates=rows))
    print(len(rows),counts)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",required=True)
    p.add_argument("--png-dir",help="Optional directory containing pregenerated T01_1.png etc.")
    p.add_argument("--limit",type=int,default=500)
    a=p.parse_args()
    build(a.out,a.png_dir,a.limit)

