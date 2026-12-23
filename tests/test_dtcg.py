import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import struct
import tempfile
import unittest
from unittest.mock import patch
import zipfile
import zlib

from themeforge import build, dtcg, provenance, terminal
from themeforge.tokens import load, rgb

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


def built_packages(directory, tokens=None, identity_tokens=None):
    """Run both public generators, on their own token files unless others are given."""
    colored = [] if tokens is None else ["--tokens", str(tokens)]
    monochrome = [] if identity_tokens is None else ["--identity-tokens", str(identity_tokens)]
    with contextlib.redirect_stdout(io.StringIO()):
        build.main([*colored, *monochrome, "--output", str(directory / "dist")])
        terminal.main([*colored, "--output", str(directory / "terminal")])
    return {prefix + path.relative_to(directory / folder).as_posix(): path.read_bytes()
            for folder, prefix in (("dist", ""), ("terminal", "terminal/"))
            for path in (directory / folder).rglob("*") if path.is_file()}


def replaced(document, slot, value):
    """Return JSON bytes with the value at one slot path replaced."""
    document = json.loads(document)
    *parents, last = slot.split("/")
    node = document
    for key in parents:
        node = node[int(key) if isinstance(node, list) else key]
    node[int(last) if isinstance(node, list) else last] = value
    return json.dumps(document).encode("utf-8")


def png_with(payload, start, new):
    """Return the PNG with ``new`` written at ``start``, counted over its 13 header bytes and raw rows."""
    chunks, offset = {}, 8
    while offset < len(payload):
        length, kind = struct.unpack_from(">I4s", payload, offset)
        chunks[kind] = payload[offset + 8:offset + 8 + length]
        offset += 12 + length
    raw = bytearray(chunks[b"IHDR"] + zlib.decompress(chunks[b"IDAT"]))
    raw[start:start + len(new)] = new
    return payload[:8] + b"".join(
        struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        for kind, data in ((b"IHDR", bytes(raw[:13])), (b"IDAT", zlib.compress(bytes(raw[13:]))), (b"IEND", b"")))


class ProvenanceTests(unittest.TestCase):
    """Every color in the built packages comes from a token of the committed resolver or is listed here."""

    @classmethod
    def setUpClass(cls):
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.scratch = Path(scratch.name)
        design = ROOT / "design-tokens"
        cls.design = {path.relative_to(design).as_posix(): path.read_bytes() for path in design.rglob("*.json")}
        cls.documents, cls.marks = provenance.marked_documents(COLORED, MONOCHROME)
        cls.marked_paths = []
        for identity, document in cls.documents.items():
            cls.marked_paths.append(cls.scratch / f"{identity}.json")
            cls.marked_paths[-1].write_text(json.dumps(document), encoding="utf-8")
        cls.shipped = built_packages(cls.scratch / "shipped")
        cls.marked = built_packages(cls.scratch / "marked", *cls.marked_paths)
        cls.tracer = provenance.Tracer(cls.marked, cls.marks, cls.design)

    def problems(self, shipped, marked=None, design=None):
        tracer = provenance.Tracer(marked or self.marked, self.marks, design or self.design)
        return [problem for package in tracer.trace(shipped) for problem in package.problems]

    def test_every_shipped_color_comes_from_a_resolved_token(self):
        packages = {package.name: package for package in self.tracer.trace(self.shipped)}
        self.assertEqual([problem for package in packages.values() for problem in package.problems], [])
        rest = packages.pop("archives and records")
        self.assertEqual((rest.traced, rest.identities), (0, set()))
        print()
        for package in packages.values():
            print(package.line())
            for heading, places in (("derived", package.derived), ("own", package.own)):
                for slot, value in places.items():
                    print(f"  {heading}: {slot} {value}")
        self.assertEqual({name: package.identities for name, package in packages.items()}, {
            **{name: {"colored"} for name in (
                "chrome/clair", "chrome/obscur", "firefox/clair", "firefox/obscur", "vivaldi/clair",
                "vivaldi/obscur", "opera-gx", "terminal", "equicord/Clair.theme.css", "equicord/Obscur.theme.css",
                "equicord/Clair-Equicord-0.1.2.theme.css", "vencord/Clair-Vencord.theme.css",
                "vencord/Obscur-Vencord.theme.css", "betterdiscord/Clair-BetterDiscord.theme.css",
                "betterdiscord/Obscur-BetterDiscord.theme.css")},
            "vscode": {"monochrome"}})
        self.assertTrue(all(package.traced for package in packages.values()))
        self.assertEqual({name: package.translucent for name, package in packages.items() if package.translucent},
                         {"vscode": 44})

    def test_only_the_listed_places_carry_a_color_without_a_token(self):
        packages = {package.name: package for package in self.tracer.trace(self.shipped)}
        # The values are written out, so a new or changed color without a token is reviewed here first.
        self.assertEqual({name: package.own for name, package in packages.items() if package.own}, {
            "opera-gx": {"mod/payload/theme/light/gx_secondary_base": "48 10 98"},
            "terminal": {
                "schemes/0/purple": "116 75 136", "schemes/0/cyan": "37 105 113",
                "schemes/0/brightRed": "179 59 63", "schemes/0/brightGreen": "56 117 85",
                "schemes/0/brightYellow": "142 97 18", "schemes/0/brightBlue": "71 111 136",
                "schemes/0/brightPurple": "128 87 148", "schemes/0/brightCyan": "44 113 120",
                "schemes/1/purple": "195 164 220", "schemes/1/cyan": "138 203 208",
                "schemes/1/brightRed": "255 184 184", "schemes/1/brightGreen": "166 224 179",
                "schemes/1/brightYellow": "244 211 145", "schemes/1/brightPurple": "215 188 236",
                "schemes/1/brightCyan": "167 223 227"}})
        self.assertEqual({name: set(package.derived) for name, package in packages.items() if package.derived}, {
            "opera-gx": {"mod/payload/theme/light/gx_accent", "mod/payload/theme/dark/gx_accent",
                         "mod/payload/theme/dark/gx_secondary_base"}})

    def test_every_role_has_its_own_mark(self):
        real = {rgb(value) for document in (COLORED, MONOCHROME)
                for theme in document["themes"].values() for value in theme.values()}
        self.assertEqual(len(self.marks), 68)
        self.assertEqual(len(self.tracer.hints), 68)
        self.assertFalse(real & set(self.marks))

    def test_one_altered_color_in_any_json_place_fails(self):
        tokens = {appearance: sorted({value for identity in dtcg.IDENTITIES
                                      for value in self.tracer.resolved[identity, appearance].values()})
                  for appearance in dtcg.APPEARANCES}
        places = 0
        for path, payload in self.shipped.items():
            read = next((reader for pattern, reader in provenance._READERS if re.fullmatch(pattern, path)), None)
            if not path.endswith(".json") or read is None:
                continue
            for entry in read(payload):
                if entry.kind == "plain":
                    continue
                first, second, third = entry.value
                appearance = provenance._appearance(path, entry.slot)
                if entry.kind == "hint":
                    changes = [{"h": first, "s": second, "l": third - 1}, {"h": first + 1, "s": second, "l": third}]
                else:
                    near = (first, second, third + 1 if third < 255 else 254)
                    other = next(rgb(value) for value in tokens[appearance] if rgb(value) != entry.value)
                    changes = [list(color) if path.startswith("chrome/")
                               else "#" + bytes(color).hex() + entry.alpha for color in (near, other)]
                    if entry.alpha:
                        changes.append("#" + bytes(entry.value).hex() + "ff")
                for change in changes:
                    problems = self.tracer.trace_file(path, replaced(payload, entry.slot, change)).problems
                    self.assertTrue(any(entry.slot in problem for problem in problems), (path, entry.slot, change))
                places += 1
        self.assertGreater(places, 700)

    def test_one_altered_color_in_any_style_sheet_place_fails(self):
        place = re.compile(r"(?<=: )(?:#[0-9a-f]{6}|(?:\d+px solid )?var\(--co-[a-z-]+\)"
                           r"|(?:Canvas|Button|Link|Gray|High)\w*)")
        for path, payload in self.shipped.items():
            if not path.endswith(".css"):
                continue
            text = payload.decode("utf-8")
            matches = list(place.finditer(text))
            package = self.tracer.trace_file(path, payload)
            self.assertEqual(len(matches), package.traced + package.system, path)
            for match in matches:
                old = match[0]
                if old.startswith("#"):
                    new = f"#{int(old[1:], 16) ^ 1:06x}"
                elif "var(" in old:
                    new = old[:old.index("var(")] + ("var(--co-text)" if "code" in old else "var(--co-code)")
                else:
                    new = "Canvas" if old != "Canvas" else "CanvasText"
                altered = text[:match.start()] + new + text[match.end():]
                problems = self.tracer.trace_file(path, altered.encode("utf-8")).problems
                # The comparison of the whole text must not be the only rule that notices.
                self.assertTrue([problem for problem in problems if not problem.startswith(f"{path} text:")],
                                (path, match.start(), old))

    def test_one_color_added_to_a_release_file_fails(self):
        style, manifest = "equicord/Obscur.theme.css", "firefox/obscur/manifest.json"
        for path, payload in ((style, self.shipped[style] + b".x { color: #123456; }"),
                              (manifest, replaced(self.shipped[manifest], "theme/colors/zoom", "#123456"))):
            self.assertIn("in the marked build", self.tracer.trace_file(path, payload).problems[0])

    def test_one_altered_pixel_fails(self):
        for path, side, size in (("chrome/clair/icon128.png", 128, 4), ("chrome/obscur/icon128.png", 128, 4),
                                 ("opera-gx/icon512.png", 512, 3)):
            icon = self.shipped[path]
            center = 13 + side // 2 * (1 + side * size) + 1 + side // 2 * size
            self.assertEqual(self.tracer.trace_file(path, png_with(icon, 0, b"")).problems, [])
            self.assertIn("(18, 52, 86) is not the colored",
                          self.tracer.trace_file(path, png_with(icon, center, b"\x12\x34\x56")).problems[0])
        longer = png_with(icon, 13 + 512 * 1537, b"\0" + b"\xff\0\0" * 512)
        problems = self.tracer.trace_file(path, png_with(longer, 4, struct.pack(">I", 513))).problems
        self.assertEqual(problems, [f"{path}: the image size differs from the marked build"])

    def test_one_altered_plain_value_fails(self):
        firefox, package = "firefox/obscur/manifest.json", "vscode/package.json"
        scheme, style = f"terminal/{terminal.FRAGMENT}", "vencord/Obscur-Vencord.theme.css"
        for path, payload in (
                (firefox, replaced(self.shipped[firefox], "theme/properties/color_scheme", "light")),
                (package, replaced(self.shipped[package], "contributes/themes/0/uiTheme", "hc-black")),
                (scheme, replaced(self.shipped[scheme], "schemes/0/name", "Clair Obscur - Obscur")),
                (style, self.shipped[style].replace(b'"Inter"', b'"Outer"', 1))):
            problems = self.tracer.trace_file(path, payload).problems
            self.assertEqual(len(problems), 1, path)
            self.assertIn("differs from the marked build", problems[0])
        renamed = self.shipped[firefox].replace(b'"frame"', b'"frames"')
        self.assertIn("differs in form", self.tracer.trace_file(firefox, renamed).problems[0])

    def test_an_altered_archive_member_or_missing_file_fails(self):
        source = "artifacts/Clair-Vivaldi-0.3.0.zip"
        member = self.shipped["vivaldi/clair/settings.json"].replace(b"#242424", b"#595854")
        altered = {**self.shipped, source: build._zip_bytes({"settings.json": member})}
        self.assertEqual(len(self.problems(altered)), 1)
        extra = {**self.shipped, source: build._zip_bytes({
            "settings.json": self.shipped["vivaldi/clair/settings.json"], "more.json": b"{}"})}
        self.assertEqual(len(self.problems(extra)), 1)
        self.assertTrue(self.problems({path: data for path, data in self.shipped.items() if path != source}))
        self.assertTrue(self.problems({**self.shipped, "notes.txt": b""}, {**self.marked, "notes.txt": b""}))

    def test_one_altered_byte_in_an_archive_fails(self):
        source = "artifacts/Clair-Vivaldi-0.3.0.zip"
        payload = self.shipped[source]
        for place, byte in enumerate(payload):
            altered = payload[:place] + bytes([byte ^ 1]) + payload[place + 1:]
            self.assertTrue(self.tracer.trace_file(source, altered, self.shipped).problems, place)

    def test_an_archive_that_another_reader_could_open_differently_fails(self):
        for source in (build.VSCODE_ARCHIVE, "artifacts/Clair-Firefox-0.2.0.xpi"):
            real, other = self.shipped[source], self.marked[source]
            with zipfile.ZipFile(io.BytesIO(real)) as archive:
                start, count = archive.start_dir, len(archive.namelist())
            size, end = len(real) - 22 - start, len(real) - 22
            repeated = io.BytesIO(real)
            with self.assertWarns(UserWarning), zipfile.ZipFile(repeated, "a") as archive:
                archive.writestr(archive.namelist()[0], b"{}")
            # Python follows this second set of directory records and some other readers the first.
            records = (struct.pack("<4sQ2H2L4Q", b"PK\6\6", 44, 45, 45, 0, 0, count, count, size, start)
                       + struct.pack("<4sLQL", b"PK\6\7", 0, end, 1))
            forms = {"a prefix": other + real, "a suffix": real + other, "a note": real[:-2] + b"\2\0hi",
                     "a gap": real[:start] + other + real[start:], "a repeated member": repeated.getvalue(),
                     "a second directory record": real[:end] + records + real[end:]}
            for form, payload in forms.items():
                with self.subTest(source=source, form=form):
                    problems = self.problems({**self.shipped, source: payload})
                    self.assertEqual(len(problems), 1)
                    self.assertIn(source, problems[0])

    def test_a_change_in_the_extension_container_fails(self):
        path, name = build.VSCODE_ARCHIVE, "extension.vsixmanifest"
        with zipfile.ZipFile(io.BytesIO(self.shipped[path])) as archive:
            members = {name: archive.read(name) for name in archive.namelist()}
        manifest = members.pop(name)
        color = b'<Property Id="Microsoft.VisualStudio.Services.Branding.Color" Value="red" /></Properties>'
        for part, message in (({name: manifest.replace(b"</Properties>", color)}, "Branding.Color"), ({}, "missing"),
                              ({name: manifest.replace(b"Clair", b"Eclair")}, "differs from the marked build")):
            problems = self.problems({**self.shipped, path: provenance.plain_archive({**members, **part})})
            self.assertEqual(len(problems), 1)
            self.assertIn(message, problems[0])

    def test_an_own_color_that_a_token_feeds_is_a_stale_listing(self):
        path = f"terminal/{terminal.FRAGMENT}"
        listed = provenance.OWN_COLORS[path] | {"schemes/0/red"}
        with patch.dict(provenance.OWN_COLORS, {path: listed}):
            self.assertEqual(self.problems(self.shipped),
                             [f"{path} schemes/0/red: listed as its own color but not found as one"])

    def test_a_changed_design_token_fails_the_packages_that_use_it(self):
        changed = json.loads(json.dumps(COLORED))
        changed["themes"]["Clair"]["border"] = "#7f7d77"
        problems = self.problems(self.shipped, design=dtcg.render(changed, MONOCHROME))
        self.assertTrue(problems)
        self.assertTrue(all("colored clair border" in problem for problem in problems))

    def test_a_generator_that_leaves_the_tokens_fails(self):
        generate = build.firefox_manifest

        def generator(change):
            def manifest(name, tokens, version):
                result = generate(name, tokens, version)
                result["theme"]["colors"]["toolbar_text"] = change(name, tokens)
                return result
            return manifest

        other = {"Clair": "Obscur", "Obscur": "Clair"}
        faults = {
            "a constant equal to the token": lambda name, tokens: COLORED["themes"][name]["text"],
            "a blend of two tokens": lambda name, tokens: "#" + bytes(
                (one + two) // 2 for one, two in zip(rgb(tokens["text"]), rgb(tokens["muted"]))).hex(),
            "the other appearance": lambda name, tokens: (
                self.documents["colored"] if tokens["text"] != COLORED["themes"][name]["text"] else COLORED
            )["themes"][other[name]]["text"],
        }
        for number, (fault, change) in enumerate(faults.items()):
            with self.subTest(fault), patch("themeforge.build.firefox_manifest", generator(change)):
                shipped = built_packages(self.scratch / f"fault-{number}")
                marked = built_packages(self.scratch / f"fault-{number}-marked", *self.marked_paths)
                problems = self.problems(shipped, marked)
                self.assertEqual(len(problems), 2, problems)
                self.assertTrue(all("theme/colors/toolbar_text" in problem for problem in problems))

    def test_a_package_that_mixes_identities_fails(self):
        icon = "chrome/clair/icon128.png"
        monochrome = []
        for name, colored_path, monochrome_path in (
                ("swapped", ROOT / "tokens.json", ROOT / "tokens-monochrome.json"),
                ("swapped-marked", *self.marked_paths)):
            build.build_release(monochrome_path, self.scratch / name, identity_tokens=colored_path)
            monochrome.append((self.scratch / name / icon).read_bytes())
        shipped = {**self.shipped, icon: monochrome[0]}
        archive = "artifacts/Clair-Chrome-0.1.1.zip"
        shipped[archive] = build._zip_bytes({path.removeprefix("chrome/clair/"): data for path, data in shipped.items()
                                             if path.startswith("chrome/clair/")})
        self.assertEqual(self.problems(shipped, {**self.marked, icon: monochrome[1]}),
                         ["chrome/clair: mixes the colored and monochrome identities"])

    def test_a_color_in_a_form_no_rule_covers_fails_even_in_both_builds(self):
        style = "vencord/Clair-Vencord.theme.css"
        cases = [(style, lambda data, added=added: data + added.encode()) for added in (
            ".x { color: #123456; }", ".x { color: red; }", ".x { color: rgb(1 2 3); }", ".x { color: #123; }",
            ".x { color: var(--co-text, #242424); }", ".x { color: var(--unknown); }", ".x { color: Canvas; }",
            ".x { --co-text: var(--co-muted); }",
            ".x { color: var(--font-primary); }", ".x { --a: var(--b); --b: var(--a); }",
            ".x { box-shadow: 0 0 1px var(--co-text); }", ".x { outline: 2px solid red; }",
            ".x { color: \\72 ed; }", ".x { font-weight: \\\"; color: red; font-style: \"x\"; }",
            ".x { .y { color: var(--co-text); } }", "@import 'x.css';",
            "@supports (color: red) { .x { color: var(--co-text); } }", "/* #123456 */", "/* open", ".x { color: red",
            "--co-text: #123456;", "}",
            # A browser ends a string at a line end of any kind and reads quotes and comment marks in a url as text.
            ".x { font-family: \"a /*\n; color: red; /**/ }", ".x { font-weight: \\\"; color: red; /*\"*/ }",
            ".x { src: URL(/*); color: red; src: URL(*/); }",
            ".x { font-family: \"Inter\f; color: red; font-family: \"Inter\"/* \"*/; }",
            ".x { font-family: \"Inter\r; color: red; font-family: \"Inter\"/* \"*/; }",
            ".x { src: url(/*); color: red; src: url(*/); }", ".x { src: url(a\"); color: red; src: url(b\"); }",
            ".x { font-family: var(--font-code, Inter; }", ".x { transition: red\u00a0; }")]
        chrome, firefox = "chrome/obscur/manifest.json", "firefox/obscur/manifest.json"
        cases += [
            (style, lambda data: data.replace(b"color-scheme: light", b"color-scheme: dark")),
            ("artifact-manifest.json", lambda data: data.replace(b"{", b'{"note": "#123456",', 1)),
            ("opera-gx/manifest.json", lambda data: data.replace(b'"gx_accent": {', b'"gx_accent": {"a": 1,')),
            (chrome, lambda data: replaced(data, "theme/colors/frame", [9, 9, 9, 0.5])),
            (chrome, lambda data: replaced(data, "theme/colors/frame", "#090909")),
            (chrome, lambda data: replaced(data, "theme/tints", {"buttons": [0.5, 0.5, 0.5]})),
            (chrome, lambda data: replaced(data, "description", "Now with #123456")),
            (chrome, lambda data: data.replace(b'"theme": {', b'"theme": {"colors": {"frame": [1, 2, 3]},')),
            (chrome, lambda data: data.replace(b'"name"', b'"icons/128": "red", "name"')),
            (firefox, lambda data: replaced(data, "theme/colors/frame", [9, 9, 9])),
            (firefox, lambda data: replaced(data, "theme/colors/frame", "rgb(9, 9, 9)")),
            (firefox, lambda data: replaced(data, "theme/images", {"theme_frame": "frame.png"})),
            ("vscode/package.json", lambda data: replaced(data, "galleryBanner", {"color": "red"})),
            ("vscode/themes/obscur-color-theme.json", lambda data: replaced(data, "include", "./other.json")),
            ("opera-gx/icon512.png", lambda data: data[:33] + struct.pack(">I", 4) + b"gAMA" + bytes(8) + data[33:]),
            ("opera-gx/icon512.png", lambda data: png_with(data, 12, b"\x01")),  # The interlace field.
            ("opera-gx/icon512.png", lambda data: png_with(data, 13, b"\x01")),  # The filter of the first row.
            ("chrome/clair/icon128.png", lambda data: png_with(data, 13 + 64 * 513 + 1 + 64 * 4 + 3, b"\x28")),
            ("opera-gx/LICENSE.txt", lambda data: data + b"#123456"),
        ]
        for number, (path, change) in enumerate(cases):
            with self.subTest(path=path, case=number):
                tracer = provenance.Tracer({**self.marked, path: change(self.marked[path])}, self.marks, self.design)
                self.assertTrue(tracer.trace_file(path, change(self.shipped[path])).problems)


if __name__ == "__main__":
    unittest.main()
