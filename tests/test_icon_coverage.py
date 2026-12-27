"""The app tiles that wait for the next artwork revision, their sources and their launcher rows."""

import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import audit_family  # noqa: E402
from themeforge import android_iconpack, icon_coverage, icons  # noqa: E402
from themeforge.icon_availability import mapping_availability  # noqa: E402


class CoverageBatchTests(unittest.TestCase):
    def setUp(self):
        self.current = icons.icon_catalog()
        self.batch = icon_coverage.COVERAGE_CATALOG
        self.ids = [row["id"] for row in self.batch]

    def test_every_app_is_new_and_has_one_drawing_and_launcher_rows(self):
        self.assertEqual(len(self.ids), 49)
        self.assertEqual(set(self.ids), set(icon_coverage.COVERAGE_GLYPHS))
        self.assertEqual(self.ids, list(icon_coverage.COVERAGE_COMPONENTS))
        for key in ("id", "android_package"):
            values = [row[key] for row in self.batch]
            self.assertEqual(len(values), len(set(values)))
            self.assertFalse(set(values) & {row.get(key) for row in self.current})
        self.assertLessEqual({row["category"] for row in self.batch}, {row.get("category") for row in self.current})

    def test_every_listing_names_its_exact_package_and_the_day_it_was_read(self):
        play = "https://play.google.com/store/apps/details?id="
        for row in self.batch:
            with self.subTest(app=row["id"]):
                package = row["android_package"]
                expected = ("https://galaxystore.samsung.com/detail/" if row["id"] == "samsung-interpreter" else play) + package
                self.assertEqual(row["store_url"], expected)
                self.assertIn(" on 2026-12-27.", row["selection_basis"])

    def test_the_sources_are_the_ones_last_compared_with_the_pages_and_the_pinned_file(self):
        # The table accepts any well formed activity name, so an invented one would pass there.
        # After a change, compare every row with the pinned upstream file and every listing with
        # its store page, and then record the new digest.
        sources = json.dumps([icon_coverage._LISTINGS, icon_coverage.COVERAGE_COMPONENTS], sort_keys=True)
        self.assertEqual(hashlib.sha256(sources.encode("utf-8")).hexdigest(), "439feec6ead34e169b828f9ab54e23e7addfc9ae4a5ea8e6d2b1b458b148debc")

    def test_the_component_table_admits_the_batch_after_its_current_rows(self):
        canonical = android_iconpack.COMPONENTS.read_bytes()
        table = json.loads(canonical)
        rows = icon_coverage.coverage_mappings()
        self.assertEqual((len(table["mappings"]), len(rows)), (1379, 183))
        current = {row["component"] for row in table["mappings"]}
        self.assertFalse(current & {row["component"] for row in rows})
        used = {line for row in table["mappings"] for line in row.get("source_lines", ())}
        self.assertFalse(used & {line for row in rows for line in row["source_lines"]})
        table["mappings"] += rows
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "components.json"
            path.write_text(json.dumps(table), encoding="utf-8")
            with patch.object(android_iconpack, "COMPONENTS", path):
                result = mapping_availability([*self.current, *self.batch], path, path.read_bytes())
        for row in self.batch:
            with self.subTest(app=row["id"]):
                self.assertTrue(result[row["id"]].included)
                self.assertEqual(result[row["id"]].packages, (row["android_package"],))
                self.assertEqual(result[row["id"]].exact_component_count, len(icon_coverage.COVERAGE_COMPONENTS[row["id"]]))
        self.assertEqual(android_iconpack.COMPONENTS.read_bytes(), canonical)

    def test_the_guide_lists_every_app_with_its_sources(self):
        guide = (ROOT / "docs/android-iconpack.md").read_text(encoding="utf-8")
        section = guide.split("## Apps drawn for the next artwork revision\n", 1)[1].split("\n## ", 1)[0]
        listed = re.findall(r"^\| ([^|]+) \| `([^`]+)` \| \[([^]]+)\]\((\S+)\) \| ([^|]+) \|$", section, re.M)
        expected = [(row["label"], row["android_package"], basis[1] if basis else "Galaxy Store", row["store_url"],
                     ", ".join(str(line) for line, _activity in icon_coverage.COVERAGE_COMPONENTS[row["id"]]))
                    for row in self.batch for basis in [re.search(r"with (\S+) cumulative", row["selection_basis"])]]
        self.assertEqual(listed, expected)
        self.assertIn(android_iconpack.COMPONENT_SOURCE["revision"], section)
        self.assertIn("December 27, 2026", section)

    def test_the_current_masters_keep_their_bytes_beside_the_new_tiles(self):
        document = icons.load_icon_tokens()
        current = icons.render_icons(document)
        files = icon_coverage.render_coverage(document)
        added = {f"{appearance}/{name}.svg" for appearance in ("Clair", "Obscur") for name in self.ids}
        self.assertEqual(set(files) - set(current), added)
        self.assertEqual(set(current) - set(files), {"manifest.json"})
        self.assertTrue(all(files[name] == current[name] for name in current if name != "manifest.json"))
        for row in self.batch:
            for appearance, theme in document["themes"].items():
                with self.subTest(app=row["id"], appearance=appearance):
                    root = ET.fromstring(files[f"{appearance}/{row['id']}.svg"])
                    self.assertEqual(root.get("aria-label"), row["label"])
                    self.assertEqual([child.tag.rsplit("}", 1)[1] for child in root], ["rect", "g"])
                    colors = {value for node in root.iter() for key, value in node.attrib.items() if key in ("fill", "stroke")}
                    self.assertLessEqual(colors, {"none", theme["panel"], theme["text"]})

    def test_the_drawings_are_the_ones_last_looked_at(self):
        # The rules cannot see that a drawing shows the wrong thing. After a deliberate change,
        # look at the contact sheet and then record the new digest.
        drawings = json.dumps(icon_coverage.COVERAGE_GLYPHS, sort_keys=True).encode("utf-8")
        self.assertEqual(hashlib.sha256(drawings).hexdigest(), "7e5f317a190a9b94372c3cd58dd40942e80b5f6bd5fc2996124f601a656e7f6b")

    def test_the_audit_measures_the_current_set_and_the_batch_by_default(self):
        with patch.object(audit_family, "audit", return_value=({}, [])) as audit, patch("builtins.print"):
            self.assertEqual(audit_family.main(["--check"]), 0)
        names = [tile["name"] for tile in audit.call_args.args[0]]
        self.assertEqual(names, 2 * ([row["id"] for row in self.current] + self.ids))

    @unittest.skipUnless(shutil.which("node") and (ROOT / "node_modules/playwright").is_dir(),
                         "needs npm ci and an installed Chrome")
    def test_every_new_tile_keeps_every_rule_without_an_exception(self):
        tiles = [tile for tile in audit_family.pack_tiles(icon_coverage.VERSION) if tile["name"] in self.ids]
        self.assertEqual(len(tiles), 2 * len(self.ids))
        findings, _ = audit_family.audit(tiles, {})
        self.assertEqual(findings, {})


if __name__ == "__main__":
    unittest.main()
