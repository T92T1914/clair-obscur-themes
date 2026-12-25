"""The Neovim colorschemes, read as text and, where Neovim exists, loaded headless."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import unittest

from themeforge.neovim import ROOT, SCHEMES, build_neovim, cterm, render_neovim
from themeforge.terminal import ANSI_FIELDS, color_scheme
from themeforge.tokens import load

NVIM = os.environ.get("NVIM") or shutil.which("nvim")


class NeovimSchemeTests(unittest.TestCase):
    def setUp(self):
        self.document = load(ROOT / "tokens-monochrome.json")
        self.files = render_neovim(self.document)

    def test_every_color_is_a_token_of_its_appearance(self):
        for name, path in SCHEMES.items():
            found = set(re.findall(r"#[0-9a-fA-F]{6}", self.files[path].decode("ascii")))
            self.assertTrue(found)
            self.assertLessEqual(found, {value.lower() for value in self.document["themes"][name].values()})

    def test_terminal_colors_are_the_terminal_scheme_slots(self):
        for name, path in SCHEMES.items():
            text = self.files[path].decode("ascii")
            scheme = color_scheme(name, self.document)
            found = dict(re.findall(r"vim\.g\.terminal_color_(\d+) = '(#[0-9a-f]{6})'", text))
            self.assertEqual(found, {str(index): scheme[field] for index, field in enumerate(ANSI_FIELDS)})

    def test_cterm_fallback_uses_only_grays(self):
        self.assertEqual((cterm("#000000"), cterm("#ffffff"), cterm("#080808"), cterm("#eeeeee")),
                         (16, 231, 232, 255))
        with self.assertRaises(ValueError):
            cterm("#ff0000")
        for path in SCHEMES.values():
            for number in re.findall(r"cterm[fb]g = (\d+)", self.files[path].decode("ascii")):
                self.assertTrue(number == "16" or 231 <= int(number) <= 255, number)

    def test_hued_tokens_are_refused(self):
        with self.assertRaises(ValueError):
            render_neovim(load(ROOT / "tokens.json"))

    def test_check_refuses_a_changed_scheme_and_output_stays_outside_dist(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "neovim"
            build_neovim(self.document, output)
            build_neovim(self.document, output, check=True)
            target = output / SCHEMES["Obscur"]
            target.write_bytes(target.read_bytes() + b"-- edited\n")
            with self.assertRaises(ValueError):
                build_neovim(self.document, output, check=True)
        with self.assertRaises(ValueError):
            build_neovim(self.document, ROOT / "dist" / "neovim")


@unittest.skipUnless(NVIM, "Neovim is not installed; set NVIM to its path")
class NeovimHeadlessTests(unittest.TestCase):
    def run_check(self, fault=b""):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "neovim"
            build_neovim(load(ROOT / "tokens-monochrome.json"), output)
            target = output / SCHEMES["Obscur"]
            target.write_bytes(target.read_bytes() + fault)
            # Empty XDG folders keep the run away from the reader's own settings.
            environment = {**os.environ, **{key: temporary for key in (
                "XDG_CONFIG_HOME", "XDG_DATA_HOME", "XDG_STATE_HOME", "XDG_CACHE_HOME")}}
            return subprocess.run(
                [NVIM, "--headless", "--clean", "-l", str(ROOT / "tools" / "check_neovim.lua"), str(output)],
                capture_output=True, text=True, timeout=60, env=environment)

    def test_both_schemes_load_with_no_chroma(self):
        result = self.run_check()
        report = result.stdout + result.stderr
        self.assertEqual(result.returncode, 0, report)
        self.assertEqual(report.count(" 0 with chroma"), 2, report)

    def test_the_check_fails_on_planted_faults(self):
        for fault, message in (
                (b"vim.api.nvim_set_hl(0, 'Function', { fg = '#ff0000' })\n", "chroma Function.fg"),
                (b"vim.api.nvim_set_hl(0, 'Comment', { fg = '#333333' })\n", "lowest contrast 1."),
                (b"vim.api.nvim_set_hl(0, 'Comment', { ctermfg = 9 })\n", "cterm Comment.ctermfg"),
                (b"vim.g.terminal_color_1 = '#aa0000'\n", "15 gray terminal colors"),
                # The inverted status line that hid diagnostic counts.
                (b"vim.api.nvim_set_hl(0, 'StatusLine', { fg = '#000000', bg = '#ffffff' })\n",
                 "lowest contrast 1.000"),
                (b"vim.api.nvim_set_hl(0, 'Comment', { fg = '#aaaaaa', ctermfg = 232 })\n", "cterm)")):
            with self.subTest(fault=fault):
                result = self.run_check(fault)
                report = result.stdout + result.stderr
                self.assertEqual(result.returncode, 1, report)
                self.assertIn(message, report)


if __name__ == "__main__":
    unittest.main()
