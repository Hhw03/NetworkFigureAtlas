"""Rebuild the v1.5.0 snapshot and its CSV from the indexed figure records."""
import csv
from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'skills/network-figure-atlas/references'
KINDS = ('模型架构', '算法流程', '研究流程')
BASE = 'https://hhw03.github.io/NetworkFigureAtlas/'

def records(name):
    for path in sorted(REF.glob(name+'-*.jsonl')):
        with path.open(encoding='utf-8') as fh:
            for line in fh:
                yield json.loads(line)

def export(rows):
    def cell(value):
        text = str(value)
        return "'" + text if text.lstrip().startswith(('=', '+', '-', '@')) else text
    dest = ROOT / 'docs/frameworks-v1.5.0.csv'
    with dest.open('w', encoding='utf-8-sig', newline='') as fh:
        writer = csv.writer(fh, lineterminator='\n')
        writer.writerow(['图号 ID','分类','期刊或会议','年份','论文题名','插图编号','预览版本','版本标识','DOI','DOI 对应版本','论文链接','原图图注','图库链接','许可说明','许可核对链接'])
        for r in rows:
            writer.writerow(map(cell, [r['id'],r['kind'],r['venue'],r['year'],r['paper'],'Fig. '+r['fig'],
                r['version'],r['sourceID'],r['doi'],'arXiv 预印本' if r.get('proceedings') else '期刊论文',
                r['url'],r['source'],BASE+'#'+r['id'],r['license'],r['license_url']]))

def main():
    papers = {p['key']:p for p in records('papers')}
    rows = [{**papers[f['key']],**f} for f in records('figures') if f.get('batch')=='1.5']
    assert len(rows)==len({r['key'] for r in rows})==len({r['asset_sha256'] for r in rows})==1433
    totals = Counter(r['kind'] for r in rows)
    assert set(totals)==set(KINDS)
    groups = defaultdict(Counter)
    for r in rows:
        groups[('会议' if r.get('proceedings') else '期刊',r['venue'])][r['kind']] += 1
    assert len(groups)==25
    sections=[]
    for group in ['期刊','会议']:
        entries=sorted([(v,c) for (g,v),c in groups.items() if g==group],key=lambda item:(-sum(item[1].values()),item[0]))
        sections.append(f'<tr class="group"><th colspan="5" scope="rowgroup">{group} · {len(entries)} 个来源 · {sum(sum(c.values()) for _,c in entries):,} 张</th></tr>')
        for v,c in entries:
            sections.append(f'<tr><th scope="row"><a href="./#framework?venue={quote(v)}">{escape(v)}</a></th>'+
                            ''.join(f'<td>{c[k]}</td>' for k in KINDS)+f'<td>{sum(c.values())}</td></tr>')
    parts=''.join(f'<a href="./#framework?type={quote(k)}">{k}<b>{totals[k]}</b></a>' for k in KINDS)
    sums=''.join(f'<td>{totals[k]}</td>' for k in KINDS)
    template=(ROOT/'tools/updates.template').read_text(encoding='utf-8')
    page=template.replace('<!--KIND_LINKS-->', parts).replace('<!--ROWS-->', '\n'.join(sections)).replace('<!--SUMS-->', sums)
    (ROOT/'updates.html').write_text(page,encoding='utf-8')
    export(rows)

if __name__=='__main__':
    main()
