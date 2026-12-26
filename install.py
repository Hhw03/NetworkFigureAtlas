"""Install exactly the bundled skill. No remote downloads, no automatic replacement."""
import argparse
from pathlib import Path
import shutil

p=argparse.ArgumentParser()
p.add_argument("--project",type=Path,help="Install only into PROJECT/.agents/skills")
args=p.parse_args()
source=Path(__file__).resolve().parent/"skills"/"network-figure-atlas"
target=(args.project or Path.home())/".agents"/"skills"/source.name
if target.exists():
    raise SystemExit(f"Existing installation left unchanged: {target}")
if not (source/"SKILL.md").is_file():
    raise SystemExit("Extract the complete NetworkFigureAtlas project first.")
target.parent.mkdir(exist_ok=True,parents=True)
shutil.copytree(source,target,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
print("Installed:",target)
print("For plotting and image review: python -m pip install -r",str(target/"scripts"/"requirements.txt"))

