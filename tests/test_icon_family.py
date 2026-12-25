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
        for name in "ABDEGHJLSTUY":
            with self.subTest(name):
                data = icon_family._letter(name, 0, 0, 112, 176)
                self.assertLessEqual(set(re.findall("[A-Za-z]", data)), set("MLHVAZ"))
                for rx, ry in re.findall(r"A([\d.]+) ([\d.]+)", data):
                    self.assertEqual(rx, ry)

    @unittest.skipUnless(shutil.which("node") and (ROOT / "node_modules/playwright").is_dir(),
                         "needs npm ci and an installed Chrome")
    def test_every_redrawn_tile_keeps_every_rule_without_an_exception(self):
        tiles = [tile for tile in audit_family.pack_tiles() if tile["name"] in icon_family.FAMILY_GLYPHS]
        self.assertEqual(len(tiles), 2 * len(icon_family.FAMILY_GLYPHS))
        findings, _ = audit_family.audit(tiles, {})
        self.assertEqual(findings, {})


if __name__ == "__main__":
    unittest.main()
