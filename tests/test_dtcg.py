import contextlib
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from themeforge import build, dtcg
from themeforge.tokens import load

ROOT = Path(__file__).resolve().parent.parent
COLORED = load(ROOT / "tokens.json")
MONOCHROME = load(ROOT / "tokens-monochrome.json")


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.files = dtcg.render(COLORED, MONOCHROME)

    def test_the_export_is_reproducible_and_holds_five_files(self):
        self.assertEqual(self.files, dtcg.render(COLORED, MONOCHROME))
        self.assertEqual(set(self.files), {
            "clair-obscur.resolver.json", "identity/colored.tokens.json", "identity/monochrome.tokens.json",
            "appearance/clair.tokens.json", "appearance/obscur.tokens.json"})

    def test_every_color_has_srgb_components_and_a_matching_hex(self):
        for relative in ("identity/colored.tokens.json", "identity/monochrome.tokens.json"):
            tokens = dtcg._flatten(json.loads(self.files[relative]))
            self.assertEqual(len(tokens), 34)
            for path, token in tokens.items():
                value = token["$value"]
                self.assertEqual(token["$type"], "color", path)
                self.assertEqual(value["colorSpace"], "srgb", path)
                self.assertTrue(all(0 <= part <= 1 for part in value["components"]), path)
                self.assertEqual(dtcg._hex(value), value["hex"], path)

    def test_the_resolver_declares_the_two_modifiers_and_four_contexts(self):
        resolver = json.loads(self.files[dtcg.RESOLVER])
        self.assertEqual(resolver["version"], "2025.10")
        self.assertEqual(set(resolver["modifiers"]), {"identity", "appearance"})
        self.assertEqual(set(resolver["modifiers"]["identity"]["contexts"]), {"colored", "monochrome"})
        self.assertEqual(set(resolver["modifiers"]["appearance"]["contexts"]), {"clair", "obscur"})
        for modifier in resolver["modifiers"].values():
            self.assertIn(modifier["default"], modifier["contexts"])

    def test_the_four_contexts_give_back_both_token_files_exactly(self):
        rebuilt = dtcg.reconstruct(self.files)
        self.assertEqual(rebuilt["tokens.json"], COLORED["themes"])
        self.assertEqual(rebuilt["tokens-monochrome.json"], MONOCHROME["themes"])

    def test_a_changed_token_changes_the_resolved_context(self):
        changed = json.loads(json.dumps(COLORED))
        changed["themes"]["Clair"]["text"] = "#111111"
        rebuilt = dtcg.reconstruct(dtcg.render(changed, MONOCHROME))
        self.assertNotEqual(rebuilt["tokens.json"], COLORED["themes"])
        self.assertEqual(rebuilt["tokens.json"], changed["themes"])

    def test_a_missing_alias_target_is_refused(self):
        files = dict(self.files)
        files["appearance/clair.tokens.json"] = files["appearance/clair.tokens.json"].replace(
            b"{identity.clair.text}", b"{identity.clair.nope}")
        with self.assertRaisesRegex(ValueError, "Unresolved or circular alias"):
            dtcg.resolve(files, "colored", "clair")

    def test_a_mismatched_hex_fallback_is_refused(self):
        value = {"colorSpace": "srgb", "components": [0, 0, 0], "hex": "#010101"}
        with self.assertRaisesRegex(ValueError, "does not match"):
            dtcg._hex(value)

    def test_a_resolver_reference_cannot_leave_the_directory(self):
        for reference in ("../tokens.json", "/etc/passwd", "C:/x.json", "a\\b.json"):
            with self.assertRaises(ValueError):
                dtcg._safe_ref(reference)


class CommittedFilesTests(unittest.TestCase):
    def test_the_committed_files_are_the_current_export(self):
        dtcg.check(ROOT / "design-tokens", COLORED, MONOCHROME)

    def test_a_hand_edited_token_fails_the_check(self):
        with tempfile.TemporaryDirectory() as raw:
            copy = Path(raw) / "design-tokens"
            shutil.copytree(ROOT / "design-tokens", copy)
            target = copy / "identity" / "colored.tokens.json"
            target.write_bytes(target.read_bytes().replace(b"#365f78", b"#365f79"))
            with self.assertRaisesRegex(ValueError, "differs from the tokens"):
                dtcg.check(copy, COLORED, MONOCHROME)

    def test_a_foreign_or_missing_file_fails_the_check(self):
        with tempfile.TemporaryDirectory() as raw:
            copy = Path(raw) / "design-tokens"
            shutil.copytree(ROOT / "design-tokens", copy)
            (copy / "extra.tokens.json").write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "extra"):
                dtcg.check(copy, COLORED, MONOCHROME)
            (copy / "extra.tokens.json").unlink()
            (copy / "appearance" / "obscur.tokens.json").unlink()
            with self.assertRaisesRegex(ValueError, "missing"):
                dtcg.check(copy, COLORED, MONOCHROME)


class BuildIntegrationTests(unittest.TestCase):
    def run_main(self, *arguments):
        errors = io.StringIO()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(errors):
            try:
                return build.main(list(arguments)), errors.getvalue()
            except SystemExit as stop:
                return stop.code, errors.getvalue()

    def test_build_writes_and_check_verifies_and_rejects_an_edit(self):
        with tempfile.TemporaryDirectory() as raw:
            output, design = Path(raw) / "dist", Path(raw) / "design-tokens"
            self.assertEqual(self.run_main("--output", str(output), "--design-tokens", str(design))[0], 0)
            self.assertEqual(self.run_main("--check", "--output", str(output), "--design-tokens", str(design))[0], 0)
            target = design / "appearance" / "clair.tokens.json"
            target.write_bytes(target.read_bytes() + b" ")
            code, message = self.run_main("--check", "--output", str(output), "--design-tokens", str(design))
            self.assertEqual(code, 1)
            self.assertIn("Design token file differs", message)

    def test_no_design_token_directory_is_written_for_custom_tokens(self):
        with tempfile.TemporaryDirectory() as raw:
            output = Path(raw) / "dist"
            self.assertEqual(self.run_main("--output", str(output))[0], 0)
            self.assertFalse((Path(raw) / "design-tokens").exists())

    def test_the_design_tokens_are_not_part_of_the_managed_build_tree(self):
        with tempfile.TemporaryDirectory() as raw:
            output = Path(raw) / "dist"
            self.run_main("--output", str(output), "--design-tokens", str(Path(raw) / "dt"))
            listed = (output / build.CHECKSUMS).read_text(encoding="utf-8")
            self.assertNotIn("tokens.json", listed)
            self.assertNotIn("resolver", listed)


if __name__ == "__main__":
    unittest.main()
