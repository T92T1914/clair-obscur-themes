from pathlib import Path
import shutil
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import audit_family  # noqa: E402


def tile(body, name="planted", stroke="16", appearance="Obscur"):
    panel, ink = ("#000000", "#ffffff") if appearance == "Obscur" else ("#ffffff", "#000000")
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">'
           f'<rect x="32" y="32" width="448" height="448" rx="104" fill="{panel}"/>'
           f'<g fill="none" stroke="{ink}" stroke-width="{stroke}" stroke-linecap="round" '
           f'stroke-linejoin="round">{body.replace("INK", ink)}</g></svg>')
    return {"name": name, "appearance": appearance, "svg": svg}


GOOD = '<rect x="120" y="120" width="272" height="272" rx="48"/>'
PASSING = {"reach": 180, "width": 288, "height": 288, "coverage": 0.12, "filled": 0}


def fixed(**changes):
    return lambda tiles, sheets: {"measured": [{**PASSING, **changes} for _ in tiles], "images": []}


class FamilyRuleTests(unittest.TestCase):
    def test_a_tile_that_keeps_every_rule_passes(self):
        findings, _ = audit_family.audit([tile(GOOD)], {}, renderer=fixed())
        self.assertEqual(findings, {})

    def test_a_planted_thin_stroke_fails(self):
        findings, _ = audit_family.audit([tile(GOOD, stroke="12")], {}, renderer=fixed())
        self.assertEqual(list(findings["planted"]), ["stroke"])

    def test_stroke_is_measured_after_scaling(self):
        for transform in ("scale(0.6)", "scale(1 0.5)", "rotate(14) scale(1.5)", "skewX(-20)"):
            with self.subTest(transform):
                body = f'<path d="M160 200 H300" transform="{transform}"/>'
                self.assertIn("stroke", audit_family.source_findings(tile(body)["svg"]))
        kept = '<path d="M160 200 H300" transform="rotate(30) translate(4 4)"/>'
        self.assertEqual(audit_family.source_findings(tile(kept)["svg"]), {})

    def test_square_ends_fail(self):
        body = '<path d="M160 200 H300" stroke-linecap="butt"/>'
        self.assertIn("ends", audit_family.source_findings(tile(body)["svg"]))

    def test_a_stroke_outside_the_group_is_still_measured(self):
        planted = tile(GOOD)["svg"].replace("</svg>", '<path d="M160 200 H300" stroke="#fff" stroke-width="2"/></svg>')
        self.assertIn("stroke", audit_family.source_findings(planted))

    def test_each_rendered_limit_fails_one_past_it(self):
        for rule, changes in (("safe", {"reach": 206}), ("size", {"width": 321}),
                              ("size", {"width": 239, "height": 239}),
                              ("coverage", {"coverage": 0.241}), ("fill", {"filled": 49})):
            with self.subTest(changes):
                self.assertEqual(list(audit_family.measured_findings({**PASSING, **changes})), [rule])

    def test_a_listed_exception_covers_only_its_own_rule(self):
        document = ("### Listed exceptions\n\n| Tile | Rule | Reason |\n| --- | --- | --- |\n"
                    "| `planted` | fill | The mark is a solid disc. |\n")
        listed = audit_family.exceptions(document)
        findings, _ = audit_family.audit([tile(GOOD, stroke="12")], listed, renderer=fixed(filled=200))
        self.assertEqual(list(findings["planted"]), ["stroke"])

    def test_an_exception_without_a_reason_is_refused(self):
        with self.assertRaises(ValueError):
            audit_family.exceptions("### Listed exceptions\n| `planted` | fill |  |\n")

    def test_the_maintained_exception_table_reads(self):
        audit_family.exceptions((ROOT / "docs/art-direction.md").read_text(encoding="utf-8"))


@unittest.skipUnless(shutil.which("node") and (ROOT / "node_modules/playwright").is_dir(),
                     "needs npm ci and an installed Chrome")
class RenderedMeasureTests(unittest.TestCase):
    def test_the_renderer_fails_planted_tiles_in_both_appearances(self):
        tiles = []
        for appearance in ("Clair", "Obscur"):
            tiles += [
                tile(GOOD, f"good-{appearance}", appearance=appearance),
                tile('<circle cx="256" cy="256" r="120" fill="INK"/>', f"solid-{appearance}",
                     appearance=appearance),
                tile('<path d="M48 256 H464"/>', f"wide-{appearance}", appearance=appearance),
                tile(GOOD + "".join(f'<rect x="{x}" y="{y}" width="40" height="40" fill="INK" stroke="none"/>'
                                    for x in (216, 256) for y in (216, 256)),
                     f"pieced-{appearance}", appearance=appearance),
                tile(GOOD + '<path d="M180 200 h1 M330 300 h1" stroke-width="16"/>'
                     '<circle cx="256" cy="256" r="12" fill="INK"/>', f"dots-{appearance}",
                     appearance=appearance),
            ]
        findings, _ = audit_family.audit(tiles, {})
        for appearance in ("Clair", "Obscur"):
            self.assertNotIn(f"good-{appearance}", findings)
            self.assertEqual(set(findings[f"solid-{appearance}"]), {"coverage", "fill"})
            self.assertEqual(set(findings[f"wide-{appearance}"]), {"safe", "size"})
            self.assertEqual(set(findings[f"pieced-{appearance}"]), {"fill"})
            self.assertNotIn(f"dots-{appearance}", findings)


if __name__ == "__main__":
    unittest.main()
