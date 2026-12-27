"""Offline checks for the public examples, numerical safeguards and preference exchange."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "network-figure-atlas" / "scripts"
sys.path.insert(0, str(SCRIPTS))
import composition
import framework
import proof


class CompositionTests(unittest.TestCase):
    def test_prediction_is_independent_of_the_holdout(self):
        sample = framework.example("links")
        actual = framework.compute(sample)
        self.assertEqual(len(actual["score"]), 21)
        self.assertAlmostEqual(actual["score"]["AB"], 1/3 + 1/2 + 1/4)
        self.assertEqual(actual["top"], ["AB", "BH", "AG", "BF", "CI"])
        self.assertEqual(actual["hit"], ["AB", "AG", "CI"])
        changed = framework.compute(dict(sample, test=["DI"]))
        self.assertEqual(actual["score"], changed["score"])
        self.assertEqual(actual["top"], changed["top"])
        self.assertEqual(changed["hit"], [])
        with self.assertRaisesRegex(ValueError, "overlaps"):
            framework.compute(dict(sample, test=["CA"]))

    def test_tied_cutoff_is_not_a_unique_prediction(self):
        z = framework.example("links")
        z.update(positions=dict(A=[0,12], B=[10,6], C=[10,-6], D=[0,-12],
                                E=[-10,-6], F=[-10,6], G=[0,0]),
                 train="AB BC CD DE EF AF AG BG DG EG".split(),
                 test="AC BD FG AE".split(), pair="BD")
        result = framework.compute(z)
        bound = result['cutoff']
        self.assertEqual((bound['first'], bound['last']), (5, 8))
        self.assertEqual(bound['hit_range'], [3, 4])
        self.assertEqual(result['score']['BD'], 0.75)
        self.assertEqual(len(result['hit']), 4)

    def test_structural_edges_on_export_and_on_colour_drift(self):
        folder = ROOT / "examples/framework/links"
        for variant in "ABC":
            strokes, warnings = proof.check_edges(folder / (variant + ".svg"))
            self.assertFalse(warnings)
            self.assertEqual(strokes['topology'], {'#000000':21 if variant == "A" else 36})
            if variant != "A":
                self.assertEqual(strokes['new'], {'#d00000':4})
        original = (folder / "B.svg").read_text(encoding="utf8")
        with TemporaryDirectory() as tmp:
            svg = Path(tmp) / "altered.svg"
            for value in ("#94a4af", "#000000; stroke-opacity: 0.75", "#000000; opacity: 0.5"):
                svg.write_text(original.replace("stroke: #000000", "stroke: "+value, 1), encoding="utf8")
                self.assertTrue(proof.check_edges(svg)[1])

    def test_labels_do_not_intersect_the_cutoff(self):
        import matplotlib.pyplot as plt
        spec = framework.example('links')
        fig = framework.draw(spec, composition.styling('KDD', {}, 'framework'), 'A', framework.compute(spec))
        self.addCleanup(plt.close, fig)
        self.assertFalse(proof.artists(fig))
        label = next(t for t in fig.axes[-1].texts if t.get_text() == 'C–I')
        label.set_position((4, -10))
        self.assertTrue(any('cutoff' in alert for alert in proof.artists(fig)))

    def test_target_requires_a_real_observation(self):
        plan = composition.plan("比较成功率", ROOT / "examples/paired_budget.csv",
                                x="work", y=["success"], group="algorithm",
                                facet="corpus", baseline="Base", at=20)
        self.assertEqual(plan["status"], "ready")
        self.assertEqual(plan["style"]["selected"], "C")
        observed = {(r["facet"], r["group"]): r["observed"] for r in plan["at_values"]}
        self.assertAlmostEqual(observed["red", "Local"] - observed["red", "Base"], .06)
        self.assertIsNone(observed["blue", "Local"])
        red, blue = plan["matching"]
        self.assertEqual(red["sign_change_brackets"], [[10, 20]])
        self.assertEqual(blue["n"], 1)
        self.assertFalse(blue["sign_change_brackets"])

    def test_ambiguous_or_incomplete_pairing_requires_attention(self):
        with TemporaryDirectory() as tmp:
            name = Path(tmp) / "test.csv"
            for rows in ("1,4,2\n1,6,3\n", "1,4,\n", "1,nan,2\n"):
                name.write_text("run,full,ablated\n" + rows, encoding="utf8")
                p = composition.plan("消融", name)
                self.assertEqual(p["status"], "needs_mapping")
            name.write_text("run,full,ablated\n1,4,2\n2,1,3\n", encoding="utf8")
            p = composition.plan("消融", name)
            self.assertEqual(p["pairs"][0]["count"], 2)
            self.assertEqual(p["pairs"][0]["positive"], 1)

    def test_votes_do_not_multiply_or_move_between_families(self):
        votes = [dict(kind="framework", set="framework-1", layout="A"),
                 dict(kind="framework", set="framework-1", layout="B"),
                 dict(kind="framework", set="framework-2", layout="C"),
                 dict(kind="series", set="series-3", layout="A")]
        prefs = dict(choices=votes)
        self.assertEqual(composition.preference(prefs, "framework"),
                         dict(votes={"B": 1, "C": 1}, recommended="C"))
        self.assertEqual(composition.styling("KDD", prefs, "framework", "A")["selected"], "A")
        del votes[2]
        self.assertEqual(composition.preference(prefs, "framework")["recommended"], "B")
        self.assertEqual(composition.preference(prefs, "series")["recommended"], "A")

    def test_edge_crossing_a_third_node(self):
        g = dict(nodes={"A": (0,0), "B": (4,0), "C": (2,0)}, edges=["AB"], radius=.2)
        self.assertIn("crosses node C", proof.geometry([g])[0])
        g["nodes"]["C"] = (2, 2)
        self.assertEqual(proof.geometry([g]), [])

    def test_site_and_cli_use_identical_examples(self):
        src = (ROOT / "gallery/studio-data.js").read_text(encoding="utf8")
        site = json.loads(src.split("const studioRules=", 1)[1].strip().removesuffix(";"))
        self.assertEqual(site["sample"], (ROOT / "examples/paired_budget.csv").read_text(encoding="utf8"))
        for k in ("variants", "venues", "default"):
            self.assertEqual(site[k], composition.POLICY[k])
        for name in ("links", "model", "control"):
            folder = ROOT / "examples/framework" / name
            src = (folder / "framework.json").read_text(encoding="utf8")
            self.assertEqual(json.loads(src), json.loads(json.dumps(framework.example(name))))
            self.assertEqual(site["ids"][name], "framework-" + composition.digest(src.encode())[:16])
            for v in "ABC":
                self.assertIn("<svg", (folder / (v + ".svg")).read_text(encoding="utf8"))
                self.assertTrue((folder / (v + ".pdf")).read_bytes().startswith(b"%PDF-"))


if __name__ == "__main__":
    unittest.main()
