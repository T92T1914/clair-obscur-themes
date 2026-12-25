import ast
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import audit_family  # noqa: E402
from themeforge import icon_family, icons  # noqa: E402


class FamilyRevisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        cls.published = icons.render_icons(cls.document, version=icon_family.BASE)
        cls.published.pop("manifest.json")
        cls.family = icon_family.render_family(cls.document)

    def test_only_the_listed_tiles_change(self):
        changed = {path for path, payload in self.family.items() if payload != self.published[path]}
        self.assertEqual(self.family.keys(), self.published.keys())
        self.assertEqual(changed, {f"{appearance}/{name}.svg" for appearance in ("Clair", "Obscur")
                                   for name in icon_family.FAMILY_GLYPHS})

    def test_a_redrawn_tile_is_what_the_icon_renderer_would_write(self):
        # So the drawings can move into a finished revision without a change of bytes.
        with patch.dict(icons.FOLD_CLEARANCE_GLYPHS, icon_family.FAMILY_GLYPHS):
            rendered = icons.render_icons(self.document, version=icon_family.BASE)
        rendered.pop("manifest.json")
        self.assertEqual(self.family, rendered)

    def test_lettering_is_at_most_two_capitals_of_lines_and_arcs(self):
        with self.assertRaises(ValueError):
            icon_family._capitals("TUB")
        module = ast.parse((ROOT / "themeforge/icon_family.py").read_text(encoding="utf-8"))
        table = next(node.value for node in module.body if isinstance(node, ast.Assign)
                     and node.targets[0].id == "FAMILY_GLYPHS")
        letters = set()
        for name, shapes in zip(table.keys, table.values, strict=True):
            calls = [node for node in ast.walk(shapes) if isinstance(node, ast.Call) and node.func.id == "_capitals"]
            self.assertLessEqual(len(calls), 1, name.value)
            letters.update(*(call.args[0].value for call in calls))
        self.assertTrue(letters)
        for name in sorted(letters):
            with self.subTest(name):
                data = icon_family._letter(name, 0, 0, 112, 176)
                self.assertLessEqual(set(re.findall("[A-Za-z]", data)), set("MLHVAZ"))
                for rx, ry in re.findall(r"A([\d.]+) ([\d.]+)", data):
                    self.assertEqual(rx, ry)

    def test_a_capital_i_takes_no_width_and_the_pair_stays_centred(self):
        _, attributes = icon_family._capitals("IM", width=100, gap=44)
        across = [float(value) for value in re.findall(r"[MLH]([\d.]+)", attributes["d"])]
        self.assertEqual((min(across), max(across)), (184, 328))

    def test_the_drawings_are_the_ones_last_looked_at(self):
        # The rules cannot see that a drawing shows the wrong thing. After a deliberate change,
        # look at the contact sheet and then record the new digest.
        drawings = json.dumps(icon_family.FAMILY_GLYPHS, sort_keys=True).encode("utf-8")
        self.assertEqual(hashlib.sha256(drawings).hexdigest(), "75d259645edd060c90faf7fb186c9fc3aa3a268fc8e724eff90f0f660d1839f9")

    @unittest.skipUnless(shutil.which("node") and (ROOT / "node_modules/playwright").is_dir(),
                         "needs npm ci and an installed Chrome")
    def test_every_redrawn_tile_keeps_every_rule_without_an_exception(self):
        tiles = [tile for tile in audit_family.pack_tiles() if tile["name"] in icon_family.FAMILY_GLYPHS]
        self.assertEqual(len(tiles), 2 * len(icon_family.FAMILY_GLYPHS))
        findings, _ = audit_family.audit(tiles, {})
        self.assertEqual(findings, {})


if __name__ == "__main__":
    unittest.main()
