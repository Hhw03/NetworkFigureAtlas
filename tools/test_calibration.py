"""Regression and sensitivity checks. Run from any directory, using the plotting dependencies."""
from pathlib import Path
import io, json, math, re, statistics, sys, tempfile, unittest
import matplotlib as mpl
mpl.use('Agg')
import fitz
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'skills/network-figure-atlas'
sys.path.insert(0,str(BASE/'scripts'))
import measure, calibrate, composition, framework, proof


def read_metrics(profile, spec):
    s=composition.styling('KDD',{},'framework')
    s['calibration']=profile
    result=framework.compute(spec)
    with mpl.rc_context({'pdf.fonttype':42,'svg.fonttype':'none'}):
        fig=framework.draw(spec,s,'A',result)
        warnings=proof.artists(fig)
        if warnings:raise AssertionError(warnings)
        stream=io.BytesIO()
        fig.savefig(stream,format='pdf')
        framework.plt.close(fig)
    with fitz.open(stream=stream.getvalue(),filetype='pdf') as doc:
        page=doc[0]
        paths=page.get_drawings()
        edges=[q for q in paths if q['type']=='s' and q['rect'].x1<250 and len(q['items'])==1 and q['items'][0][0]=='l']
        assert len(edges)==len(result['train'])+len(result['shared'])*2
        assert all(q['stroke_opacity']==1 and not any(q['color']) for q in edges)
        dots=[q['rect'] for q in paths if q['type']=='fs' and q['rect'].x1<250 and len(q['items'])==8]
        assert len(dots)==len(spec['positions'])+2+len(result['shared'])
        xy=[measure.centre(v) for v in dots[:len(spec['positions'])]]
        nn=[min(math.dist(a,b) for b in xy if b!=a) for a in xy]
        spans=[s for b in page.get_text('dict',flags=0)['blocks'] for line in b['lines'] for s in line['spans']]
        number=next(s for s in spans if s['text']=='0' and s['bbox'][0]>250)
        letter=next(s for s in spans if s['text']=='A')
        assert letter['font']!=number['font']
        out=dict(edge=edges[0]['width'],diameter=dots[0].width,clearance=statistics.median(nn)-dots[0].width,
                 tick=number['size'],letter=letter['size'])
        return {k:round(x,4) for k,x in out.items()},result


class CalibrationTests(unittest.TestCase):
    def test_rebuild_without_network(self):
        raw=measure.table(BASE/'references/sample.tsv')
        observed=measure.table(BASE/'references/measurements.tsv')
        self.assertEqual([r['id'] for r in raw],[r['id'] for r in observed])
        data=measure.aggregate([{**a,**b} for a,b in zip(raw,observed)])
        self.assertEqual(data,json.loads((BASE/'references/calibration.json').read_text(encoding='utf8')))
        self.assertEqual(len({r['doi'] for r in raw}),73)
        self.assertEqual(len(observed),200)
        self.assertEqual(sum(r['status']=='measured' for r in observed),103)
        self.assertEqual(data['groups']['pooled']['edge_pt']['n'],16)
        self.assertEqual(data['groups']['dense']['edge_pt']['n'],3)

    def test_one_vote_per_paper(self):
        rows=[dict(venue='X',role='diagram',doi=k,status='measured',edge_pt=v)
              for k,v in [('a',1),('a',2),('a',3),('b',6)]]
        self.assertEqual(measure.aggregate(rows)['groups']['pooled']['edge_pt']['median'],4)

    def test_font_identity_in_release(self):
        for path in sorted((ROOT/'examples/framework').glob('*/*.pdf')):
            with fitz.open(path) as doc:
                self.assertTrue(all(f[1]!='n/a' and f[2]!='Type3' for f in doc[0].get_fonts()))
                spans=[s for b in doc[0].get_text('dict',flags=0)['blocks'] for l in b['lines'] for s in l['spans']]
                for s in spans:
                    if re.search('[0-9]',s['text']):self.assertIn('TimesNewRoman',s['font'],(path,s))
                self.assertTrue(any('Arial' in s['font'] for s in spans))
            xml=path.with_suffix('.svg').read_text(encoding='utf8')
            self.assertIn('<text',xml)

    def test_third_node_on_a_held_out_link(self):
        g=dict(nodes={'A':(0,12),'D':(0,-12),'G':(0,0)},edges=[],radius=1.9)
        for xy in [[(0,12),(0,-12)],[(0,12),(0,0),(0,-12)]]:
            notices=proof.geometry([dict(g,held=[('AD',xy)])])
            self.assertTrue(any('AD crosses node G' in w for w in notices))
        self.assertFalse(proof.geometry([dict(g,held=[('AD',[(0,12),(12,0),(0,-12)])])]))

    def test_actual_pdf_responds_to_measurements(self):
        spec=framework.example('links')
        ref=calibrate.select('KDD')
        self.assertEqual(ref['inputs']['edge_pt']['group'],'pooled')
        self.assertEqual(ref['inputs']['line_pt']['group'],'KDD')
        before,scores=read_metrics(ref,spec)
        print('base',before)
        for key,factor,metric in [('edge_pt',1.2,'edge'),('edge_L',2,'edge'),('node_font',1.12,'diameter'),
                                  ('gap_node',1.3,'clearance'),('tick_word',.9,'tick'),('inner_pt',1.1,'letter')]:
            cfg=json.loads((BASE/'references/calibration.json').read_text(encoding='utf8'))
            cfg['groups']['pooled'][key]['median']*=factor
            with tempfile.TemporaryDirectory() as folder:
                src=Path(folder)/'profile.json'
                src.write_text(json.dumps(cfg))
                after,trial=read_metrics(calibrate.select('KDD',src),spec)
            self.assertEqual(trial,scores)
            self.assertNotEqual(before[metric],after[metric])
            print(key,metric,before[metric],after[metric])

if __name__=='__main__':unittest.main()
