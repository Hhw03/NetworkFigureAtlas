"""Check the linked figure index and regenerate the web counts and journal profiles.

Use --write after editing an index shard. Use --online to check every displayed
asset against its recorded digest and decode it in memory, without keeping copies.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import hashlib
import io
import json
from pathlib import Path
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "network-figure-atlas"
sys.path.insert(0, str(SKILL / "scripts"))
import atlas
import venue


def check_picture(r):
    from PIL import Image
    try:
        for attempt in range(4):
            try:
                with urlopen(Request(r["asset"], headers={"User-Agent": "NetworkFigureAtlas/1.2"}), timeout=35) as response:
                    mime = response.headers.get_content_type()
                    if not (mime.startswith("image/") or mime in {"binary/octet-stream", "application/octet-stream"}):
                        raise ValueError("unexpected content type")
                    raw = response.read(35_000_001)
                break
            except (URLError, TimeoutError) as exc:
                if attempt == 3 or (isinstance(exc, HTTPError) and exc.code not in (408,429,500,502,503,504)):
                    raise
                time.sleep(4 * 2**attempt)
        if hashlib.sha256(raw).hexdigest() != r["asset_sha256"]:
            raise ValueError("image changed")
        if r.get("asset_format") == "image/svg+xml":
            import fitz
            with fitz.open(stream=raw, filetype="svg") as doc:
                page = doc[0]
                scale = 512 / max(page.rect.width, page.rect.height)
                page.get_pixmap(matrix=fitz.Matrix(scale,scale), alpha=False)
        else:
            with Image.open(io.BytesIO(raw)) as img:
                img.load()
    except Exception as exc:
        return r["id"], str(exc)
    return None


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--online", action="store_true")
    args = parser.parse_args()
    path = atlas.REF / "catalog.json"
    catalog = atlas.load(path)
    rows = list(atlas.gallery())
    papers = list(atlas.records("papers"))
    visible = [r for r in rows if r.get("asset") and not r.get("excluded")]
    assert len(papers) == len({p["doi"].lower() for p in papers}) == len({p["key"] for p in papers})
    assert Counter(r["key"] for r in rows) == {p["key"]:p["figure_count"] for p in papers}
    ids = {r["id"] for r in rows}
    assert len(rows) == len(ids) == len({(r["doi"].lower(), r["fig"]) for r in rows})
    assert set(catalog["excluded"]) <= ids
    assert len(visible) == len({r["asset_sha256"] for r in visible}) == len({r["asset"] for r in visible})
    assert all(r["url"] and r["source"] and r["sourceID"] and r["bib"] and r["license_url"] for r in rows)
    for r in visible:
        u = urlsplit(r["asset"])
        assert u.scheme == "https" and u.hostname in ("pmc-oa-opendata.s3.amazonaws.com", "arxiv.org"), r["id"]
        if u.hostname == "arxiv.org":
            assert u.path.startswith("/html/" + r["sourceID"].split(":")[-1] + "/") and "#" in r["asset_page"]
    for kind in ("papers", "figures"):
        parts = sorted(atlas.REF.glob(kind+"-*.jsonl"))
        assert [p.name for p in parts] == [f"{kind}-{i+1:02}.jsonl" for i in range(len(parts))]
        catalog[kind+"Parts"] = len(parts)
    catalog.update(papers=len(papers), figures=len(rows), previews=len(visible),
                   previewPapers=len({r["key"] for r in visible}),
                   pdfOnly=sum(not r.get("asset") for r in rows))
    catalog["byVenue"] = {}
    current = catalog["version"].rsplit(".",1)[0]
    for name in catalog["featured"]:
        items = [r for r in visible if r["venue"] == name]
        assert items, name
        catalog["byVenue"][name] = dict(previews=len(items), papers=len({r["key"] for r in items}),
            added=sum(r.get("batch")==current for r in items), restored=sum(r.get("restored")==current for r in items))
    stats = venue.profiles(rows)
    def compact(value):
        return json.dumps(value, ensure_ascii=False, separators=(",",":"))
    bundle = "const profiles="+compact(stats)+";\nconst palettes="+compact(venue.PALETTES)+";\n"
    artifacts = {path:json.dumps(catalog, ensure_ascii=False, indent=2)+"\n", ROOT/"gallery"/"profiles.js":bundle}
    for filename,text in artifacts.items():
        if args.write:
            filename.write_text(text,encoding="utf-8")
        else:
            assert filename.read_text(encoding="utf-8") == text, f"Stale {filename.name}. Run with --write."
    print(f"{len(rows)} records, {len(visible)} previews from {catalog['previewPapers']} papers")
    if args.online:
        # Keep PyMuPDF in the main thread. Only raster image checks use the pool.
        vectors = [r for r in visible if r.get("asset_format") == "image/svg+xml"]
        rasters = [r for r in visible if r.get("asset_format") != "image/svg+xml"]
        with ThreadPoolExecutor(max_workers=4) as pool:
            checks = pool.map(check_picture, rasters)
            errors = [e for e in map(check_picture,vectors) if e]
            errors.extend(e for e in checks if e)
        if errors:
            for item in errors:
                print(*item)
            raise SystemExit(f"{len(errors)} assets need review")
        print(f"All {len(visible)} image hashes and decodes passed")


if __name__ == "__main__":
    run()
