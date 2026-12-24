"""Palette and source-derived geometry checks, not Monkey C runtime acceptance."""

import copy
import hashlib
import json
import math
from pathlib import Path
import re
import struct
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zlib

from themeforge.garmin import VERSION, main, render_palette


ROOT = Path(__file__).resolve().parents[1]

# Independent literal expectations retain the accepted desktop semantic identity.
EXPECTED_COLORS = {
    "CLAIR_CANVAS": 0xF8F7F3, "CLAIR_PANEL": 0xFDFCF8,
    "CLAIR_TEXT": 0x242424, "CLAIR_MUTED": 0x595854,
    "CLAIR_DIVIDER": 0xB8B6AE, "CLAIR_CONTROL": 0xECEBE6,
    "CLAIR_HOVER": 0xE0DED7, "CLAIR_SELECTED": 0xE7E4DA,
    "CLAIR_BORDER": 0x7F7D76, "CLAIR_ACCENT": 0x365F78,
    "CLAIR_ON_ACCENT": 0xFFFFFF, "CLAIR_FOCUS": 0x315977,
    "CLAIR_SUCCESS": 0x276548, "CLAIR_WARNING": 0x805100,
    "CLAIR_ERROR": 0xA32E32, "CLAIR_CODE": 0xEEECE5,
    "CLAIR_DISABLED": 0x686760,
    "OBSCUR_CANVAS": 0x090909, "OBSCUR_PANEL": 0x151515,
    "OBSCUR_TEXT": 0xF4F4F4, "OBSCUR_MUTED": 0xBCBCBC,
    "OBSCUR_DIVIDER": 0x494949, "OBSCUR_CONTROL": 0x252525,
    "OBSCUR_HOVER": 0x373737, "OBSCUR_SELECTED": 0x333333,
    "OBSCUR_BORDER": 0x858585, "OBSCUR_ACCENT": 0xB3C8D8,
    "OBSCUR_ON_ACCENT": 0x15212C, "OBSCUR_FOCUS": 0xC2D7E6,
    "OBSCUR_SUCCESS": 0x8ECB9B, "OBSCUR_WARNING": 0xE3BF79,
    "OBSCUR_ERROR": 0xF2A3A3, "OBSCUR_CODE": 0x111111,
    "OBSCUR_DISABLED": 0xA4A4A4,
}

EXPECTED_MONOCHROME_COLORS = {
    "CLAIR_CANVAS": 0xFFFFFF, "CLAIR_PANEL": 0xFFFFFF,
    "CLAIR_TEXT": 0x000000, "CLAIR_MUTED": 0x444444,
    "CLAIR_DIVIDER": 0xAAAAAA, "CLAIR_CONTROL": 0xF0F0F0,
    "CLAIR_HOVER": 0xE0E0E0, "CLAIR_SELECTED": 0xE8E8E8,
    "CLAIR_BORDER": 0x666666, "CLAIR_ACCENT": 0x000000,
    "CLAIR_ON_ACCENT": 0xFFFFFF, "CLAIR_FOCUS": 0x000000,
    "CLAIR_SUCCESS": 0x000000, "CLAIR_WARNING": 0x000000,
    "CLAIR_ERROR": 0x000000, "CLAIR_CODE": 0xF5F5F5,
    "CLAIR_DISABLED": 0x666666,
    "OBSCUR_CANVAS": 0x000000, "OBSCUR_PANEL": 0x000000,
    "OBSCUR_TEXT": 0xFFFFFF, "OBSCUR_MUTED": 0xCCCCCC,
    "OBSCUR_DIVIDER": 0x505050, "OBSCUR_CONTROL": 0x151515,
    "OBSCUR_HOVER": 0x252525, "OBSCUR_SELECTED": 0x202020,
    "OBSCUR_BORDER": 0x999999, "OBSCUR_ACCENT": 0xFFFFFF,
    "OBSCUR_ON_ACCENT": 0x000000, "OBSCUR_FOCUS": 0xFFFFFF,
    "OBSCUR_SUCCESS": 0xFFFFFF, "OBSCUR_WARNING": 0xFFFFFF,
    "OBSCUR_ERROR": 0xFFFFFF, "OBSCUR_CODE": 0x080808,
    "OBSCUR_DISABLED": 0xAAAAAA,
}


def colors(source):
    declarations = re.findall(r"^    const ([A-Z_]+) = 0x([0-9A-F]{6});$", source, re.MULTILINE)
    if len(declarations) != len(dict(declarations)):
        raise AssertionError("Duplicate generated color declaration")
    return {name: int(value, 16) for name, value in declarations}


class GarminPaletteTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / "tokens.json").read_text(encoding="utf-8"))

    def test_every_accepted_role_has_its_own_exact_numeric_color(self):
        source = render_palette(self.document)
        self.assertEqual(colors(source), EXPECTED_COLORS)
        self.assertIn('const TOKEN_SCHEMA = 1;', source)
        self.assertIn('const TOKEN_VERSION = "0.1.1";', source)
        self.assertIn((ROOT / "LICENSE").read_text(encoding="utf-8"), source)
        # Dark desktop gray remains gray. The renderer owns a separate black AOD.
        self.assertNotEqual(colors(source)["OBSCUR_CANVAS"], 0)

    def test_key_order_does_not_change_source_and_input_is_not_mutated(self):
        before = copy.deepcopy(self.document)
        reordered = dict(reversed(list(self.document.items())))
        reordered["themes"] = {
            name: dict(reversed(list(values.items())))
            for name, values in reversed(list(self.document["themes"].items()))
        }
        self.assertEqual(render_palette(reordered), render_palette(self.document))
        self.assertEqual(self.document, before)

    def test_mapping_consumes_valid_changes_instead_of_a_frozen_palette_copy(self):
        changed = copy.deepcopy(self.document)
        changed["themes"]["Clair"]["canvas"] = "#f7f6f2"
        changed["version"] = "2.3.4"
        source = render_palette(changed)
        expected = {**EXPECTED_COLORS, "CLAIR_CANVAS": 0xF7F6F2}
        self.assertEqual(colors(source), expected)
        self.assertIn('const TOKEN_VERSION = "2.3.4";', source)

    def test_invalid_role_color_schema_and_contrast_are_refused(self):
        invalid = []
        missing = copy.deepcopy(self.document)
        del missing["themes"]["Clair"]["focus"]
        invalid.append(missing)
        extra = copy.deepcopy(self.document)
        extra["themes"]["Clair"]["unexpected"] = "#123456"
        invalid.append(extra)
        injection = copy.deepcopy(self.document)
        injection["themes"]["Clair"]["focus"] = '#315977; System.println("injected")'
        invalid.append(injection)
        contrast = copy.deepcopy(self.document)
        contrast["themes"]["Clair"]["text"] = "#f8f7f3"
        invalid.append(contrast)
        invalid.extend([None, [], {**self.document, "schema_version": True}])
        for document in invalid:
            with self.subTest(document=document), self.assertRaises(ValueError):
                render_palette(document)

    def test_generation_and_check_use_only_the_selected_source_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            tokens = directory / "tokens.json"
            tokens.write_text(json.dumps(self.document), encoding="utf-8")
            output = directory / "source" / "GeneratedPalette.mc"
            arguments = ["--tokens", str(tokens), "--output", str(output)]
            self.assertEqual(main(arguments), 0)
            self.assertEqual(output.read_bytes(), render_palette(self.document).encode("utf-8"))
            before = {path.relative_to(directory): path.read_bytes()
                      for path in directory.rglob("*") if path.is_file()}
            self.assertEqual(main([*arguments, "--check"]), 0)
            after = {path.relative_to(directory): path.read_bytes()
                     for path in directory.rglob("*") if path.is_file()}
            self.assertEqual(after, before)
            output.write_bytes(output.read_bytes() + b"// edited\n")
            changed = output.read_bytes()
            with self.assertRaisesRegex(ValueError, "differs"):
                main([*arguments, "--check"])
            self.assertEqual(output.read_bytes(), changed)

    def test_check_does_not_create_a_missing_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "missing" / "GeneratedPalette.mc"
            with self.assertRaisesRegex(ValueError, "differs"):
                main(["--tokens", str(ROOT / "tokens.json"), "--output", str(output), "--check"])
            self.assertFalse(output.parent.exists())

    def test_committed_palette_is_the_current_generated_source(self):
        current = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        self.assertEqual((ROOT / "garmin/watchface/source/GeneratedPalette.mc").read_bytes(),
                         render_palette(current).encode("utf-8"))

    def test_current_palette_has_exact_black_white_and_neutral_roles(self):
        current = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        source = render_palette(current)
        self.assertEqual(VERSION, "0.15.0")
        self.assertEqual(colors(source), EXPECTED_MONOCHROME_COLORS)
        self.assertIn('const WATCHFACE_VERSION = "0.15.0";', source)
        # Keep the native assertion literal and independent of the menu's
        # implementation, while catching a forgotten test-version bump here.
        native = (ROOT / "garmin/watchface/tests/FaceLayoutTests.mc").read_text(encoding="utf-8")
        menu_tests = re.findall(
            r"(?ms)^function hybridSettingsPreserveLegacyFields\([^\n]*\{(.*?)^\}", native)
        self.assertEqual(len(menu_tests), 1)
        expected_labels = re.findall(
            r'Test\.assertEqual\(\(layoutItem as WatchUi\.MenuItem\)\.getSubLabel\(\),\s*"([^"]+)"\);',
            menu_tests[0])
        self.assertEqual(expected_labels, [f"Hybrid / {VERSION}"])
        self.assertIn('const TOKEN_VERSION = "1.0.0";', source)
        for color in colors(source).values():
            self.assertEqual((color >> 16) & 255, (color >> 8) & 255)
            self.assertEqual((color >> 8) & 255, color & 255)
        # The active primary text and battery accent use opposite black/white
        # endpoints: (1 + .05) / (0 + .05) = 21. Native pixels remain untested.
        for name, background, foreground in (("CLAIR", 0xFFFFFF, 0), ("OBSCUR", 0, 0xFFFFFF)):
            for role in ("CANVAS", "PANEL"):
                self.assertEqual(colors(source)[name + "_" + role], background)
            for role in ("TEXT", "ACCENT"):
                self.assertEqual(colors(source)[name + "_" + role], foreground)

    def test_default_cli_is_monochrome_and_legacy_input_remains_explicit(self):
        current = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "current.mc"
            self.assertEqual(main(["--output", str(output)]), 0)
            self.assertEqual(output.read_bytes(), render_palette(current).encode("utf-8"))
            self.assertEqual(main(["--output", str(output), "--check"]), 0)
            legacy = Path(temporary) / "legacy.mc"
            self.assertEqual(main(["--tokens", str(ROOT / "tokens.json"), "--output", str(legacy)]), 0)
            self.assertEqual(colors(legacy.read_text(encoding="utf-8")), EXPECTED_COLORS)
            self.assertEqual(main(["--tokens", str(ROOT / "tokens.json"), "--output", str(legacy), "--check"]), 0)

    def test_monochrome_update_retains_app_storage_keys_fonts_and_black_aod(self):
        face = ROOT / "garmin/watchface"
        manifest = ET.parse(face / "manifest.xml").getroot()
        namespace = {"iq": "http://www.garmin.com/xml/connectiq"}
        app = manifest.find("iq:application", namespace)
        self.assertEqual(app.get("id"), "358023fe938b4d0dafa59913baf7ceec")
        self.assertEqual([node.get("id") for node in app.findall("iq:products/iq:product", namespace)],
                         ["fenix9pro47mm"])
        properties = ET.parse(face / "resources/settings/properties.xml").getroot()
        self.assertEqual([(node.get("id"), node.get("type"), node.text) for node in properties],
                         [("appVersion", "string", "0.15.0"), ("appearance", "number", "1"),
                          ("layout", "number", "2"),
                          ("leftData", "number", "0"), ("rightData", "number", "1")])
        # 0.13.0 retires the Hybrid date order. Its property, setting and labels
        # are gone, and no source reads a value an earlier version stored.
        resources = (face / "resources/settings/settings.xml").read_text(encoding="utf-8")
        strings = (face / "resources/strings/strings.xml").read_text(encoding="utf-8")
        self.assertNotIn("hybridDateFormat", resources)
        for retired in ("HybridDateTitle", "DayMonthLabel", "MonthDayLabel", "IsoDateLabel"):
            self.assertNotIn(retired, strings)
        for source in (face / "source").glob("*.mc"):
            self.assertNotIn("hybridDateFormat", source.read_text(encoding="utf-8"))
        view = (face / "source/ClairObscurView.mc").read_text(encoding="utf-8")
        self.assertIn('(clair ? ThemePalette.CLAIR_CANVAS : ThemePalette.OBSCUR_CANVAS) : 0x000000;', view)
        self.assertIn('dc.setColor(ThemePalette.OBSCUR_MUTED, 0x000000);', view)
        for native_face in ("BionicBold", "RobotoMedium", "RobotoCondensedRegular"):
            self.assertIn('fonts("' + native_face + '"', view)

    def test_launcher_retains_geometry_with_only_black_white_and_neutral_ink(self):
        launcher = ET.parse(ROOT / "garmin/watchface/resources/drawables/launcher.svg").getroot()
        self.assertEqual((launcher.get("width"), launcher.get("height"), launcher.get("viewBox")),
                         ("65", "65", "0 0 65 65"))
        current = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        ink = [node.get(attribute) for node in launcher for attribute in ("fill", "stroke")
               if node.get(attribute) is not None]
        self.assertEqual(ink, [current["themes"]["Obscur"]["canvas"],
                               current["themes"]["Obscur"]["canvas"],
                               current["themes"]["Obscur"]["text"],
                               current["themes"]["Clair"]["canvas"],
                               current["themes"]["Clair"]["border"]])
        self.assertEqual(set(ink), {"#000000", "#ffffff", "#666666"})
        self.assertEqual([node.tag.rsplit("}", 1)[-1] for node in launcher],
                         ["rect", "circle", "path", "circle"])
        self.assertEqual(launcher[2].get("d"), "M 32.5 10.5 A 22 22 0 0 0 32.5 54.5 Z")
        self.assertEqual(launcher[3].get("r"), "5")


class GarminAodGeometryTests(unittest.TestCase):
    """Conservative declared-box bounds, without executing the Garmin renderer."""

    @classmethod
    def setUpClass(cls):
        model = (ROOT / "garmin/watchface/source/FaceModel.mc").read_text(encoding="utf-8")
        cls.constants = {name: int(value) for name, value in re.findall(
            r"^    const (DISPLAY_SIZE|AOD_MAX_WIDTH|AOD_MAX_HEIGHT|AOD_SHIFT) = (\d+);$",
            model, re.MULTILINE)}
        if set(cls.constants) != {"DISPLAY_SIZE", "AOD_MAX_WIDTH", "AOD_MAX_HEIGHT", "AOD_SHIFT"}:
            raise AssertionError("The actual model must expose all four literal geometry bounds")
        size = cls.constants["DISPLAY_SIZE"]
        # Count pixel centers inside the round screen, not its square bounding image.
        cls.round_pixels = sum(
            (2 * x + 1 - size) ** 2 + (2 * y + 1 - size) ** 2 <= size ** 2
            for y in range(size) for x in range(size))

    def test_maximum_clipped_box_bounds_lit_area_and_white_luminance(self):
        self.assertEqual(self.constants["DISPLAY_SIZE"], 454)
        maximum_lit_pixels = self.constants["AOD_MAX_WIDTH"] * self.constants["AOD_MAX_HEIGHT"]
        self.assertGreater(maximum_lit_pixels, 0)
        self.assertLess(maximum_lit_pixels * 10, self.round_pixels)
        # Even if every admitted pixel were full white, normalized luminance is
        # bounded by this same fraction. Actual font output and clipping remain
        # simulator/hardware acceptance questions, not Python rendering results.
        self.assertLess(maximum_lit_pixels / self.round_pixels, 0.10)

    def test_declared_box_and_shift_extremes_stay_inside_round_screen(self):
        size = self.constants["DISPLAY_SIZE"]
        width = self.constants["AOD_MAX_WIDTH"]
        height = self.constants["AOD_MAX_HEIGHT"]
        shift = self.constants["AOD_SHIFT"]
        for box_width, box_height in ((width, height), (width - 1, height - 1), (1, 1)):
            for dx in (-shift, 0, shift):
                for dy in (-shift, 0, shift):
                    left = (size - box_width) // 2 + dx
                    top = (size - box_height) // 2 + dy
                    for x in (left, left + box_width - 1):
                        for y in (top, top + box_height - 1):
                            with self.subTest(box=(box_width, box_height), shift=(dx, dy), corner=(x, y)):
                                self.assertLessEqual((2 * x + 1 - size) ** 2 +
                                                     (2 * y + 1 - size) ** 2, size ** 2)

    def test_control_rejects_a_box_that_square_denominator_would_admit(self):
        # A hypothetical changed 170x100 box fits a square-based 10% calculation
        # but violates the project's visible-round-pixel rule.
        wrong_box_area = 170 * 100
        size = self.constants["DISPLAY_SIZE"]
        self.assertLess(wrong_box_area * 10, size * size)
        self.assertGreaterEqual(wrong_box_area * 10, self.round_pixels)


class GarminActiveBandGeometryTests(unittest.TestCase):
    """Source geometry and requested font sizes, not measured Garmin font fit."""

    @classmethod
    def setUpClass(cls):
        source = ROOT / "garmin/watchface/source"
        model = (source / "FaceModel.mc").read_text(encoding="utf-8")
        cls.bands = {}
        for name, edge, value in re.findall(
                r"^    const ([A-Z]+)_(TOP|BOTTOM|WIDTH) = (\d+);$", model, re.MULTILINE):
            cls.bands.setdefault(name, {})[edge] = int(value)
        cls.view = (source / "ClairObscurView.mc").read_text(encoding="utf-8")
        # Keep the accepted digital font contract explicit while the analog
        # branch has its own, separately qualified candidates.
        refresh = cls.view.split("function refreshFonts(", 1)[1].split("    function pickFont(", 1)[0]
        analog, digital = refresh.split("        } else {", 1)
        # The shared detail declaration follows the layout branches and retains
        # Digital's accepted sizes. Reject an absent, duplicated or conditional
        # substitute instead of normalizing a former Hybrid-only choice.
        detail = ('_detailFonts = fonts("RobotoCondensedRegular", [16, 14, 12], '
                  'Graphics.FONT_XTINY, scale);')
        if digital.count(detail) != 1 or refresh.count("_detailFonts =") != 1:
            raise AssertionError("Missing unique shared detail-font declaration")
        cls.fonts = {}
        declarations = re.findall(
            r'_(\w+)Fonts\s*=\s*fonts\("([A-Za-z]+)",\s*\[([\d, ]+)\],\s*'
            r'Graphics\.(FONT_[A-Z_]+),\s*scale\);', digital)
        for role, face, sizes, fallback in declarations:
            if role in cls.fonts:
                raise AssertionError("Duplicate active font candidate declaration")
            cls.fonts[role] = {"face": face, "sizes": [int(size) for size in sizes.split(",")],
                               "fallback": fallback}
        cls.line_bindings = re.findall(
            r"_(\w+)Fonts,\s*FaceModel\.([A-Z]+)_WIDTH,\s*"
            r"FaceModel\.([A-Z]+)_TOP,\s*FaceModel\.([A-Z]+)_BOTTOM\);", cls.view)
        cls.slots = [(name, int(left), int(width)) for name, left, width in re.findall(
            r"drawSlot\(dc,\s*(left|right),\s*(\d+),\s*(\d+),\s*FaceModel\.DATA_TOP,\s*FaceModel\.DATA_BOTTOM,\s*text,\s*muted,\s*canvas\);",
            cls.view)]
        cls.row_caps = {role: int(height) for role, height in re.findall(
            r'pickFont\(dc,\s*data\["(label|detail)"\],\s*_\1Fonts,\s*width,\s*(\d+)\);',
            cls.view)}

    def test_four_separate_bands_fit_inside_the_round_display(self):
        order = ["CALENDAR", "TIME", "DATA", "BATTERY"]
        self.assertEqual(set(self.bands), set(order))
        previous_bottom = 0
        for name in order:
            band = self.bands[name]
            self.assertEqual(set(band), {"TOP", "BOTTOM", "WIDTH"})
            self.assertGreater(band["BOTTOM"], band["TOP"])
            self.assertGreater(band["WIDTH"], 0)
            self.assertGreaterEqual(band["TOP"], previous_bottom)
            left = (454 - band["WIDTH"]) // 2
            for x in (left, left + band["WIDTH"] - 1):
                for y in (band["TOP"], band["BOTTOM"] - 1):
                    with self.subTest(band=name, corner=(x, y)):
                        self.assertLessEqual((2 * x + 1 - 454) ** 2 +
                                             (2 * y + 1 - 454) ** 2, 454 ** 2)
            previous_bottom = band["BOTTOM"]

    def test_native_font_requests_bind_to_the_actual_single_line_bands(self):
        self.assertEqual(set(self.fonts), {"clock", "calendar", "value", "label", "detail", "battery"})
        for role, candidates in self.fonts.items():
            with self.subTest(role=role):
                self.assertIn(candidates["face"], {"BionicBold", "RobotoMedium", "RobotoCondensedRegular"})
                self.assertTrue(candidates["sizes"])
                self.assertTrue(all(size > 0 for size in candidates["sizes"]))
                self.assertEqual(candidates["sizes"], sorted(set(candidates["sizes"]), reverse=True))
                self.assertIn(candidates["fallback"], {"FONT_XTINY", "FONT_LARGE"})
        self.assertEqual(self.line_bindings, [
            ("calendar", "CALENDAR", "CALENDAR", "CALENDAR"),
            ("clock", "TIME", "TIME", "TIME"),
            ("battery", "BATTERY", "BATTERY", "BATTERY"),
        ])
        # Installed target scale limits bound the requested vector font sizes.
        # A size request does not establish actual Dc.getFontHeight or text width.
        for role, name, _, _ in self.line_bindings:
            available_height = self.bands[name]["BOTTOM"] - self.bands[name]["TOP"]
            for scale_percent in (80, 100, 135):
                with self.subTest(band=name, scale_percent=scale_percent):
                    self.assertTrue(all(math.ceil(size * scale_percent / 100) <= available_height
                                        for size in self.fonts[role]["sizes"]))

    def test_two_clipped_data_slots_have_a_gap_inside_the_actual_data_band(self):
        self.assertEqual(self.slots, [("left", 77, 140), ("right", 237, 140)])
        data = self.bands["DATA"]
        data_left = (454 - data["WIDTH"]) // 2
        previous_right = data_left
        for name, left, width in self.slots:
            with self.subTest(slot=name):
                self.assertGreater(width, 0)
                self.assertGreaterEqual(left, previous_right)
                self.assertGreaterEqual(left, data_left)
                self.assertLessEqual(left + width, data_left + data["WIDTH"])
            previous_right = left + width
        self.assertEqual(self.slots[1][1] - (self.slots[0][1] + self.slots[0][2]), 20)
        self.assertIn("var height = bottom - top;", self.view)
        self.assertIn("dc.setClip(x, top, width, height);", self.view)
        self.assertEqual(re.findall(
            r"var (left|right) = FaceData\.readSlot\(FaceSettings\.readSlot\(([01])\), moment\.value\(\)\);",
            self.view), [("left", "0"), ("right", "1")])

    def test_scaled_data_font_requests_leave_room_for_all_three_rows(self):
        self.assertEqual(self.row_caps, {"label": 34, "detail": 28})
        legacy_slot = self.view.split("    function drawSlot(", 1)[1].split("    function drawHand(", 1)[0]
        gaps = re.findall(r"y \+= dc\.getFontHeight\((label|value)\) \+ (\d+);", legacy_slot)
        self.assertEqual(gaps, [("label", "3"), ("value", "3")])
        total_gap = sum(int(gap) for _, gap in gaps)
        self.assertIn("var available = height - dc.getFontHeight(label) - dc.getFontHeight(detail) - 6;",
                      self.view)
        self.assertIn('value = pickFont(dc, data["value"], _valueFonts, width, available);',
                      self.view)
        self.assertEqual(total_gap, 6)
        available_height = self.bands["DATA"]["BOTTOM"] - self.bands["DATA"]["TOP"]
        for scale_percent in (80, 100, 135):
            # Independent arithmetic checks the largest requested size in each
            # row. Runtime metrics, font availability and fitting still require
            # actual target execution; a vector size is not a measured glyph box.
            requested = {role: math.ceil(max(self.fonts[role]["sizes"]) * scale_percent / 100)
                         for role in ("label", "value", "detail")}
            with self.subTest(scale_percent=scale_percent):
                self.assertLessEqual(requested["label"], self.row_caps["label"])
                self.assertLessEqual(requested["detail"], self.row_caps["detail"])
                self.assertLessEqual(sum(requested.values()) + total_gap, available_height)

    def test_hot_numeric_font_cannot_be_admitted_by_width_alone(self):
        time = self.bands["TIME"]
        # The initial width-only selection would accept this horizontal fit even
        # though the target's documented HOT height overlaps following content.
        plausible_width = 300
        self.assertLessEqual(plausible_width, time["WIDTH"])
        self.assertGreater(173, time["BOTTOM"] - time["TOP"])
        self.assertNotEqual("FONT_NUMBER_HOT", self.fonts["clock"]["fallback"])
        self.assertRegex(self.view,
                         r"dc\.getTextWidthInPixels\(text, candidates\[i\]\) <= width &&\s*"
                         r"dc\.getFontHeight\(candidates\[i\]\) <= height")


class GarminAnalogGeometryTests(unittest.TestCase):
    """Executable source/resource bounds, separate from Monkey C runtime tests."""

    @classmethod
    def setUpClass(cls):
        source = ROOT / "garmin/watchface/source"
        cls.model = (source / "FaceModel.mc").read_text(encoding="utf-8")
        cls.view = (source / "ClairObscurView.mc").read_text(encoding="utf-8")
        cls.constants = {name: int(value) for name, value in re.findall(
            r"^    const ([A-Z_]+) = (\d+);$", cls.model, re.MULTILINE)}

    def test_marker_track_and_distinct_hands_fit_the_round_display(self):
        c = self.constants
        self.assertEqual(c["DISPLAY_SIZE"], 454)
        self.assertEqual(c["DIAL_CENTER"], 227)
        self.assertLess(c["HOUR_HAND_LENGTH"] * 1.3, c["MINUTE_HAND_LENGTH"])
        self.assertLess(c["MINUTE_HAND_LENGTH"], c["MARKER_OUTER"])
        self.assertLess(c["TICK_INNER"], c["MARKER_OUTER"])
        self.assertLess(c["MARKER_OUTER"], c["TICK_OUTER"])
        self.assertLess(c["TICK_INNER"], c["TICK_OUTER"])
        # Include half the one-pixel track stroke and worst coordinate rounding.
        self.assertLess(c["TICK_OUTER"] + 0.5 + math.sqrt(0.5), 454 / 2)
        # Double-twelve offset and baton half-width total ten pixels.
        self.assertLess(math.hypot(c["MARKER_OUTER"], 10), c["TICK_OUTER"])

    def test_all_three_analog_text_regions_stay_inside_the_circle(self):
        c = self.constants
        rectangles = [
            ((454 - c["ANALOG_DATE_WIDTH"]) / 2, c["ANALOG_DATE_TOP"],
             c["ANALOG_DATE_WIDTH"], c["ANALOG_DATE_BOTTOM"] - c["ANALOG_DATE_TOP"]),
            (c["ANALOG_LEFT_X"], c["ANALOG_DATA_TOP"], c["ANALOG_DATA_WIDTH"],
             c["ANALOG_DATA_BOTTOM"] - c["ANALOG_DATA_TOP"]),
            (c["ANALOG_RIGHT_X"], c["ANALOG_DATA_TOP"], c["ANALOG_DATA_WIDTH"],
             c["ANALOG_DATA_BOTTOM"] - c["ANALOG_DATA_TOP"]),
            ((454 - c["ANALOG_CHARGE_WIDTH"]) / 2, c["ANALOG_CHARGE_TOP"],
             c["ANALOG_CHARGE_WIDTH"], c["ANALOG_CHARGE_BOTTOM"] - c["ANALOG_CHARGE_TOP"]),
        ]
        self.assertGreaterEqual(c["ANALOG_DATA_BOTTOM"] - c["ANALOG_DATA_TOP"], 82)
        self.assertLess(c["ANALOG_LEFT_X"] + c["ANALOG_DATA_WIDTH"], c["ANALOG_RIGHT_X"])
        self.assertLess(c["ANALOG_DATE_BOTTOM"], c["ANALOG_DATA_TOP"])
        self.assertLess(c["ANALOG_DATA_BOTTOM"], c["ANALOG_CHARGE_TOP"])
        for left, top, width, height in rectangles:
            self.assertGreater(width, 0)
            self.assertGreater(height, 0)
            for x in (left, left + width - 1):
                for y in (top, top + height - 1):
                    with self.subTest(rect=(left, top, width, height), corner=(x, y)):
                        self.assertLess((x + 0.5 - 227) ** 2 + (y + 0.5 - 227) ** 2, 227 ** 2)
        # Bind those measured regions to the actual renderer, not unused constants.
        for band in ("DATE", "CHARGE"):
            self.assertRegex(self.view, rf"FaceModel\.ANALOG_{band}_WIDTH,\s*"
                             rf"FaceModel\.ANALOG_{band}_TOP,\s*FaceModel\.ANALOG_{band}_BOTTOM")
        for side in ("LEFT", "RIGHT"):
            self.assertRegex(self.view, rf"FaceModel\.ANALOG_{side}_X,\s*FaceModel\.ANALOG_DATA_WIDTH,\s*"
                             r"FaceModel\.ANALOG_DATA_TOP,\s*FaceModel\.ANALOG_DATA_BOTTOM")

    def test_hybrid_default_preserves_numeric_analog_and_digital_choices(self):
        resources = ROOT / "garmin/watchface/resources"
        properties = ET.parse(resources / "settings/properties.xml").getroot()
        layout = properties.findall("property[@id='layout']")
        self.assertEqual(len(layout), 1)
        self.assertEqual((layout[0].get("type"), layout[0].text), ("number", "2"))
        settings = ET.parse(resources / "settings/settings.xml").getroot()
        selection = settings.findall("setting[@propertyKey='@Properties.layout']")
        self.assertEqual(len(selection), 1)
        strings = {node.get("id"): node.text for node in
                   ET.parse(resources / "strings/strings.xml").getroot().findall("string")}
        config = selection[0].find("settingConfig")
        self.assertEqual(config.get("type"), "list")
        self.assertEqual([(entry.get("value"), strings[entry.text.removeprefix("@Strings.")])
                          for entry in config], [("0", "Analog"), ("1", "Digital"), ("2", "Hybrid")])
        self.assertEqual((self.constants["LAYOUT_ANALOG"], self.constants["LAYOUT_DIGITAL"]), (0, 1))
        namespace = {"iq": "http://www.garmin.com/xml/connectiq"}
        manifest = ET.parse(ROOT / "garmin/watchface/manifest.xml").getroot()
        permissions = manifest.findall("iq:application/iq:permissions/iq:uses-permission", namespace)
        self.assertEqual([node.get("id") for node in permissions], ["ComplicationSubscriber"])

    def test_original_digital_aod_body_and_early_exit_before_active_reads(self):
        import hashlib
        start = self.view.index("    function drawAlwaysOn(")
        opening = self.view.index("{", start)
        depth = 0
        closing = None
        for index in range(opening, len(self.view)):
            if self.view[index] == "{":
                depth += 1
            elif self.view[index] == "}":
                depth -= 1
                if depth == 0:
                    closing = index + 1
                    break
        self.assertIsNotNone(closing)
        body = self.view[start:closing]
        # Independently captured accepted 0.3 method, not recomputed from current output.
        self.assertEqual(hashlib.sha256(body.encode()).hexdigest(),
                         "c6a3beb2f450153cf7ef1fb116c66d5dfd6f55ab8b66809eaf1ffc82ce0adbbd")
        self.assertEqual((self.constants["AOD_MAX_WIDTH"], self.constants["AOD_MAX_HEIGHT"]), (192, 64))
        on_update = self.view.split("function onUpdate(", 1)[1].split("function analogSlotFonts(", 1)[0]
        analog = re.search(r"if \(mode == :aod && layout == FaceModel\.LAYOUT_ANALOG\) \{\s*"
                          r"drawAnalogAlwaysOn\(dc, local\.hour, local\.min\);\s*"
                          r"clearAlwaysOnPhase\(dc, local\.min\);\s*return;\s*\}", on_update)
        digital = re.search(r"if \(mode == :aod\) \{ drawAlwaysOn\(dc, time, local\.min\); "
                            r"clearAlwaysOnPhase\(dc, local\.min\); return; \}",
                            on_update)
        self.assertIsNotNone(analog)
        self.assertIsNotNone(digital)
        self.assertLess(on_update.index("FaceSettings.readLayout()"), analog.start())
        self.assertLess(analog.end(), on_update.index("System.getDeviceSettings()"))
        self.assertLess(analog.end(), digital.start())
        for active_read in ("refreshFonts(layout)", "FaceData.readSlot(", "FaceSettings.readSlot(",
                            "System.getSystemStats()", "FaceModel.formatBattery("):
            self.assertLess(digital.end(), on_update.index(active_read), active_read)


class GarminAnalogAodGeometryTests(unittest.TestCase):
    """Source-bound host geometry and conservative budgets, not native pixels."""

    @classmethod
    def setUpClass(cls):
        source = ROOT / "garmin/watchface/source"
        cls.model = (source / "FaceModel.mc").read_text(encoding="utf-8")
        cls.view = (source / "ClairObscurView.mc").read_text(encoding="utf-8")
        cls.palette = (source / "GeneratedPalette.mc").read_text(encoding="utf-8")
        cls.constants = {name: int(value) for name, value in re.findall(
            r"^    const ([A-Z_]+) = (\d+);$", cls.model, re.MULTILINE)}
        offset = cls.function(cls.model, "aodAnalogOffset")
        cls.offsets = [tuple(map(int, pair)) for pair in re.findall(
            r"return \[(-?\d+), (-?\d+)\];", offset)]
        size = cls.constants["DISPLAY_SIZE"]
        cls.round_pixels = sum((2 * x + 1 - size) ** 2 + (2 * y + 1 - size) ** 2 <= size ** 2
                               for y in range(size) for x in range(size))

    @staticmethod
    def function(source, name):
        start = source.index("    function " + name + "(")
        opening = source.index("{", start)
        depth = 0
        for index in range(opening, len(source)):
            depth += (source[index] == "{") - (source[index] == "}")
            if depth == 0:
                return source[start:index + 1]
        raise AssertionError("Unclosed source function: " + name)

    @classmethod
    def radial(cls, turn, radius, lateral):
        angle = turn * math.tau
        center = cls.constants["DIAL_CENTER"]
        # Positive display coordinates use nearest integer, with halves upward.
        return (math.floor(center + math.sin(angle) * radius + math.cos(angle) * lateral + 0.5),
                math.floor(center - math.cos(angle) * radius + math.sin(angle) * lateral + 0.5))

    @classmethod
    def outlines(cls, hour, minute, shift):
        """Independent polar construction for the bound active marker/hand source."""
        paths = []
        for index in range(12):
            for part in range(2 if index == 0 else 1):
                offset = (-7 if part == 0 else 7) if index == 0 else 0
                half = 4 if index != 0 and index % 3 == 0 else 3
                inner = 194 if index % 3 == 0 else 200
                paths.append([cls.radial(index / 12, radius, side) for radius, side in
                              ((inner, offset - half), (cls.constants["MARKER_OUTER"], offset - half),
                               (cls.constants["MARKER_OUTER"], offset + half), (inner, offset + half))])
        for hour_hand in (True, False):
            turn = (hour % 12) / 12 + minute / 720 if hour_hand else minute / 60
            length = cls.constants["HOUR_HAND_LENGTH" if hour_hand else "MINUTE_HAND_LENGTH"]
            half, tail = (9, 6) if hour_hand else (5, 3)
            paths.append([cls.radial(turn, radius, side) for radius, side in
                          ((-18, -tail), (length - 18, -half), (length, 0),
                           (length - 18, half), (-18, tail))])
        return [[(x + shift[0], y + shift[1]) for x, y in path] for path in paths]

    @staticmethod
    def guarded_l1_bound(paths, width):
        # A width-wide L1 strip plus a square endpoint guard for every closed
        # edge. Summing overlapping strips overcounts. The circle gets its own
        # larger square, including its radius-three outline and AA allowance.
        center_square = 9 if width == 3 else 13
        return center_square ** 2 + sum(
            width * (abs(b[0] - a[0]) + abs(b[1] - a[1]) + width)
            for path in paths for a, b in zip(path, path[1:] + path[:1]))

    def assert_shifted_helper(self, source, name, active):
        body = self.function(source, name)
        self.assertIn("var shift = aodAnalogOffset(minute);", body)
        self.assertIn("if (shift.size() != 2) { return []; }" if active == "handPoints" else
                      "if (i == null || p == null || shift.size() != 2) { return []; }", body)
        self.assertIn("var points = " + active + "(", body)
        self.assertRegex(body, r"for \(var point = 0; point < points\.size\(\); point \+= 1\)")
        self.assertEqual(re.findall(r"result\.add\(([^;]+)\);", body),
                         ["[points[point][0] + shift[0], points[point][1] + shift[1]]"])
        self.assertTrue(body.rstrip().endswith("return result;\n    }"))

    def assert_outline_renderer(self, source):
        outline = self.function(source, "drawAlwaysOnOutline")
        analog = self.function(source, "drawAnalogAlwaysOn")
        self.assertIn("if (points.size() < 3) { return; }", outline)
        self.assertIn("var next = (point + 1) % points.size();", outline)
        self.assertRegex(outline, r"dc\.drawLine\(points\[point\]\[0\], points\[point\]\[1\], "
                         r"points\[next\]\[0\], points\[next\]\[1\]\);")
        self.assertEqual(re.findall(r"\bdc\.(\w+)\(", outline), ["drawLine"])
        self.assertEqual(re.findall(r"\bdc\.(\w+)\(", analog), ["setColor", "setPenWidth", "drawCircle"])
        self.assertIn("dc.setColor(ThemePalette.OBSCUR_BORDER, 0x000000);", analog)
        self.assertIn("dc.setPenWidth(1);", analog)
        self.assertIn("for (var index = 0; index < 12; index += 1)", analog)
        self.assertRegex(analog, r"drawAlwaysOnOutline\(dc, FaceModel\.aodAnalogMarker\(index, 0, minute\)\);")
        self.assertRegex(analog, r"if \(index == 0\) \{\s*drawAlwaysOnOutline\(dc, "
                         r"FaceModel\.aodAnalogMarker\(index, 1, minute\)\);\s*\}")
        for which in ("true", "false"):
            self.assertIn(f"drawAlwaysOnOutline(dc, FaceModel.aodAnalogHandPoints(hour, minute, {which}));", analog)
        self.assertIn("dc.drawCircle(FaceModel.DIAL_CENTER + shift[0], FaceModel.DIAL_CENTER + shift[1], 3);", analog)
        self.assertNotRegex(outline + analog, r"fillPolygon|fillCircle|drawText|drawHand\(|drawSlot\(|"
                            r"FaceData|System\.|Time\.|Timer|requestUpdate|refreshFonts|interClock")

    def test_geometry_is_bound_to_current_shared_shapes_and_shifted_outline_renderer(self):
        import hashlib
        # The shared marker inner radii changed in 0.7. All other function
        # bodies retain their independently captured accepted identities. The
        # current constants and literal marker vertices are checked separately.
        expected = {
            "radialPoint": "2c7a11d9fa53ab1d968ae51190a830961e9c91c1de28e3df0eee5c4317f9cb37",
            "hourTurns": "cb83ffef970693a7f8919e0174b76654b86f6b21a00ad0421518e00d391cc4e8",
            "minuteTurns": "09807ffd398176aed87deb7fc70c5f56ec875e6173aaa833631df546dee48f86",
            "minuteTick": "0a6dfe2431754d85e3fb6eb2b41539a503b4d339dc9a3064c4e36ad99716d063",
            "hourMarker": "5f5820e2ba877665020248a65ae119abd8b0fb7aff9b9032c64d2a23335924d4",
            "handPoints": "14ffd7a770ea13e1832b2bfc6c67954674311b9e50a9acfb9857edae64a7e72a",
        }
        for name, digest in expected.items():
            self.assertEqual(hashlib.sha256(self.function(self.model, name).encode()).hexdigest(), digest, name)
        self.assert_shifted_helper(self.model, "aodAnalogMarker", "hourMarker")
        self.assert_shifted_helper(self.model, "aodAnalogHandPoints", "handPoints")
        self.assert_outline_renderer(self.view)
        color = colors(self.palette)["OBSCUR_BORDER"]
        self.assertEqual(color, EXPECTED_MONOCHROME_COLORS["OBSCUR_BORDER"])
        self.assertEqual(color, 0x999999)
        self.assertTrue(0 < color < 0xFFFFFF)

    def test_four_phases_move_all_outlines_together_and_wrap_the_minute(self):
        self.assertEqual(self.offsets, [(-2, -2), (2, -2), (2, 2), (-2, 2)])
        offset = self.function(self.model, "aodAnalogOffset")
        self.assertIn("var phase = m % 4;", offset)
        self.assertIn("if (m == null || m < 0 || m >= 60) { return []; }", offset)
        self.assertEqual(re.findall(r"if \(phase == (\d)\)", offset), ["0", "1", "2"])
        for minute in range(60):
            before, after = self.offsets[minute % 4], self.offsets[((minute + 1) % 60) % 4]
            self.assertEqual(sum((a - b) ** 2 for a, b in zip(after, before)), 16)
            active = self.outlines(11, minute, (0, 0))
            shifted = self.outlines(11, minute, before)
            self.assertNotEqual(shifted, active)
            self.assertEqual([[(x - before[0], y - before[1]) for x, y in path] for path in shifted], active)

    def test_all_720_clock_positions_at_every_phase_keep_guarded_edges_in_round_display(self):
        self.assertEqual((self.constants["DISPLAY_SIZE"], self.constants["DIAL_CENTER"]), (454, 227))
        center, radius = self.constants["DIAL_CENTER"], self.constants["DISPLAY_SIZE"] / 2
        scenarios = 0
        for hour in range(12):
            for minute in range(60):
                for shift in self.offsets:
                    paths = self.outlines(hour, minute, shift)
                    self.assertEqual([len(path) for path in paths], [4] * 13 + [5, 5])
                    # The round disk is convex. Guarding every vertex also
                    # bounds each intervening closed edge and its square guard.
                    for path in paths:
                        for x, y in path:
                            for dx, dy in ((-3, -3), (-3, 3), (3, -3), (3, 3)):
                                self.assertLess((x + dx + 0.5 - center) ** 2 + (y + dy + 0.5 - center) ** 2, radius ** 2)
                    # Radius-three center outline plus a larger AA guard.
                    for dx, dy in ((-6, -6), (-6, 6), (6, -6), (6, 6)):
                        self.assertLess((shift[0] + dx + 0.5) ** 2 + (shift[1] + dy + 0.5) ** 2, radius ** 2)
                    scenarios += 1
        self.assertEqual(scenarios, 720 * 4)

    def test_closed_edge_l1_bounds_keep_even_guarded_white_luminance_below_round_ten_percent(self):
        maxima = {3: 0, 5: 0}
        for hour in range(12):
            for minute in range(60):
                for shift in self.offsets:
                    paths = self.outlines(hour, minute, shift)
                    self.assertEqual(sum(len(path) for path in paths), 62)
                    for width in maxima:
                        maxima[width] = max(maxima[width], self.guarded_l1_bound(paths, width))
        self.assertEqual(maxima, {3: 6255, 5: 11079})
        self.assertGreater(maxima[5], maxima[3])
        for bound in maxima.values():
            self.assertGreater(bound, 0)
            self.assertLess(bound * 10, self.round_pixels)
        # This is a conservative source-geometry budget, including a five-pixel
        # edge strip, overlaps counted repeatedly and a 13x13 center guard.
        # Treating all that coverage as full white also bounds normalized
        # luminance. Actual Garmin AA, pixel coverage and burn-in remain unknown.

    def test_controls_reject_filled_edges_and_an_unshifted_aod_path(self):
        filled = self.view.replace("dc.drawLine(points[point][0]", "dc.fillPolygon(points[point][0]", 1)
        self.assertNotEqual(filled, self.view)
        with self.assertRaises(AssertionError):
            self.assert_outline_renderer(filled)
        original = self.function(self.model, "aodAnalogMarker")
        altered = original.replace("points[point][0] + shift[0]", "points[point][0]", 1)
        self.assertNotEqual(altered, original)
        unshifted = self.model.replace(original, altered, 1)
        self.assertNotEqual(unshifted, self.model)
        with self.assertRaises(AssertionError):
            self.assert_shifted_helper(unshifted, "aodAnalogMarker", "hourMarker")


class GarminSharedDialExpansionTests(unittest.TestCase):
    """Shared active/AOD source geometry, without Garmin rasterizer execution."""

    @classmethod
    def setUpClass(cls):
        cls.base = GarminAnalogAodGeometryTests
        cls.base.setUpClass()
        cls.model, cls.view = cls.base.model, cls.base.view
        cls.constants = cls.base.constants

    function = staticmethod(GarminAnalogAodGeometryTests.function)

    @staticmethod
    def guarded_radius_squared(points):
        return max((x + dx + 0.5 - 227) ** 2 + (y + dy + 0.5 - 227) ** 2
                   for x, y in points for dx in (-3, 3) for dy in (-3, 3))

    def assert_shared_geometry(self, model, view):
        constants = {name: int(value) for name, value in re.findall(
            r"^    const ([A-Z_]+) = (\d+);$", model, re.MULTILINE)}
        expected = {"DISPLAY_SIZE": 454, "DIAL_CENTER": 227, "TICK_OUTER": 221,
                    "TICK_INNER": 215, "MARKER_OUTER": 218,
                    "HOUR_HAND_LENGTH": 130, "MINUTE_HAND_LENGTH": 191}
        self.assertEqual({key: constants[key] for key in expected}, expected)
        marker = self.base.function(model, "hourMarker")
        self.assertIn("var inner = index % 3 == 0 ? 194 : 200;", marker)
        self.assertNotIn("ACTIVE_DIAL_SCALE", model)
        self.assertNotIn("activeDial", model + view)
        analog = self.base.function(view, "drawAnalog")
        self.assertRegex(analog, r"for \(var tick = 0; tick < 60; tick \+= 1\) \{\s*"
                         r"if \(tick % 5 == 0\) \{ continue; \}\s*"
                         r"var ends = FaceModel\.minuteTick\(tick\);")
        for part in (0, 1):
            self.assertIn(f"dc.fillPolygon(FaceModel.hourMarker(index, {part}));", analog)
        for which in ("true", "false"):
            self.assertIn(f"drawHand(dc, FaceModel.handPoints(hour, minute, {which}), text, canvas);", analog)
        self.base.assert_shifted_helper(self, model, "aodAnalogMarker", "hourMarker")
        self.base.assert_shifted_helper(self, model, "aodAnalogHandPoints", "handPoints")

    def test_shared_geometry_is_literal_and_active_omits_hour_index_ticks(self):
        self.assert_shared_geometry(self.model, self.view)
        self.assertEqual(len([tick for tick in range(60) if tick % 5 != 0]), 48)

    def test_aod_dispatch_font_cache_data_and_hand_stroke_are_preserved(self):
        import hashlib
        # Captured from accepted 0.6 main 81a18. Shared vertices change through
        # constants and the separately bound marker body, not AOD control flow.
        model = {
            "aodAnalogOffset": "85d563a9117f7f7750e966866ab67bc01746f43b67efc1acb50da6b8cea0bd5f",
            "aodAnalogMarker": "bfd604a66fbf9ca58b611ba0166db025056d0752b2d3968de1e3ebf9a16b8d3f",
            "aodAnalogHandPoints": "bc4012354b3b22ae6b5c1039e2eef73494a671185a53071b18b6afdc08c940c8",
        }
        view = {
            "drawAnalogAlwaysOn": "31e485593c9d677908c60410ef04df23b4b4c8c68da3f55b5468fcb39db2dbec",
            "drawAlwaysOnOutline": "ec29869f5c764e72dac8fc1249c5bb2e9daf4eeb9e57a9c6f3b809bbaf7dc0cd",
            "drawAlwaysOn": "c6a3beb2f450153cf7ef1fb116c66d5dfd6f55ab8b66809eaf1ffc82ce0adbbd",
            "onUpdate": "b8c08f802824ed6300d2a8641f6d8e3ce61c152d93a7fb380750abcddecfd1b1",
            "refreshFonts": "eeab42608172383346c898c8fa4444bb11331517947381f2418573b0f71d278b",
            "drawHand": "c50dfbf87874550b97fa7712d0466407a0582ce06085d58c19b4356ba3fe563f",
        }
        for source, functions in ((self.model, model), (self.view, view)):
            for name, digest in functions.items():
                retained = self.base.function(source, name)
                # The new layout is an explicit additional branch. Remove only
                # that branch to keep the independent accepted legacy-body pins.
                if name == "refreshFonts":
                    retained, count = re.subn(
                        r"\} else if \(layout == FaceModel\.LAYOUT_HYBRID\) \{[^{}]+\} else \{",
                        "} else {", retained)
                    self.assertEqual(count, 1)
                    self.assertEqual(retained.count("            _dayFonts = [];\n"), 2)
                    retained = retained.replace("            _dayFonts = [];\n", "")
                    self.assertEqual(retained.count("            _bezelFonts = [];\n"), 2)
                    retained = retained.replace("            _bezelFonts = [];\n", "")
                    self.assertEqual(retained.count("            _periodFonts = [];\n"), 2)
                    retained = retained.replace("            _periodFonts = [];\n", "")
                    # Hybrid now uses the same detail sizes as the retained
                    # legacy branch. No legacy source substitution is needed.
                    self.assertIn('        _detailFonts = fonts("RobotoCondensedRegular", [16, 14, 12], '
                                  'Graphics.FONT_XTINY, scale);', retained)
                elif name == "onUpdate":
                    # The common final AOD clearing pass is qualified separately.
                    # Remove only its exact three call sites before comparing
                    # the independently retained active/legacy dispatch body.
                    self.assertEqual(retained.count("clearAlwaysOnPhase(dc, local.min);"), 3)
                    self.assertEqual(retained.count("            clearAlwaysOnPhase(dc, local.min);\n"), 2)
                    retained = retained.replace("            clearAlwaysOnPhase(dc, local.min);\n", "")
                    self.assertEqual(retained.count(" clearAlwaysOnPhase(dc, local.min);"), 1)
                    retained = retained.replace(" clearAlwaysOnPhase(dc, local.min);", "")
                    retained, aod_count = re.subn(
                        r"        if \(mode == :aod && layout == FaceModel\.LAYOUT_HYBRID\) \{\s*"
                        r"drawHybridAlwaysOn\(dc, local\.hour, local\.min\);\s*return;\s*\}\n",
                        "", retained)
                    self.assertEqual(aod_count, 1)
                    retained, count = re.subn(
                        r"        if \(layout == FaceModel\.LAYOUT_HYBRID\) \{[^{}]+\}\n",
                        "", retained)
                    self.assertEqual(count, 1)
                    self.assertEqual(retained.count("mode == :aod && layout == FaceModel.LAYOUT_ANALOG"), 1)
                self.assertEqual(hashlib.sha256(retained.encode()).hexdigest(), digest, name)

    def test_visible_baton_extents_are_distinct_from_outer_minute_track(self):
        paths = self.base.outlines(3, 0, (0, 0))
        self.assertEqual(paths[0], [(217, 33), (217, 9), (223, 9), (223, 33)])
        self.assertEqual(paths[1], [(231, 33), (231, 9), (237, 9), (237, 33)])
        self.assertEqual(paths[4], [(421, 223), (445, 223), (445, 231), (421, 231)])
        self.assertEqual(paths[7], [(231, 421), (231, 445), (223, 445), (223, 421)])
        self.assertEqual(paths[10], [(33, 231), (9, 231), (9, 223), (33, 223)])
        self.assertEqual((445 - 9, 2 * self.constants["TICK_OUTER"]), (436, 442))
        self.assertEqual((paths[13][2], self.base.outlines(3, 15, (0, 0))[14][2]),
                         ((357, 227), (418, 227)))
        for shift in self.base.offsets:
            shifted = self.base.outlines(3, 0, shift)
            self.assertEqual(shifted[0][1], (217 + shift[0], 9 + shift[1]))
            self.assertEqual(shifted[4][1][0] - shifted[10][1][0], 436)
        # The twelve o'clock track line is omitted by the actual renderer.
        # 442 is the nominal track-circle diameter, not a baton width or a
        # claim that a continuous 442-pixel circle is drawn on the device.

    def test_all_active_vertices_and_three_pixel_guards_fit_the_round_display(self):
        maxima = {"ticks": 0, "markers": 0, "hands": 0}
        ticks = [tick for tick in range(60) if tick % 5 != 0]
        for tick in ticks:
            ends = [self.base.radial(tick / 60, self.constants[key], 0)
                    for key in ("TICK_OUTER", "TICK_INNER")]
            maxima["ticks"] = max(maxima["ticks"], self.guarded_radius_squared(ends))
        clock_positions = 0
        for hour in range(12):
            for minute in range(60):
                paths = self.base.outlines(hour, minute, (0, 0))
                self.assertEqual([len(path) for path in paths], [4] * 13 + [5, 5])
                for index, path in enumerate(paths):
                    name = "markers" if index < 13 else "hands"
                    maxima[name] = max(maxima[name], self.guarded_radius_squared(path))
                clock_positions += 1
        self.assertEqual(clock_positions, 720)
        for radius_squared in maxima.values():
            self.assertLess(radius_squared, 227 ** 2)
        # A plausible but too-large 223-radius track exceeds the unchanged
        # three-pixel guard, even with the twelve hour-index strokes omitted.
        oversized = max(self.guarded_radius_squared(
            [self.base.radial(tick / 60, radius, 0) for radius in (223, 217)]) for tick in ticks)
        self.assertGreaterEqual(oversized, 227 ** 2)
        # The disk and square guard are convex. Guarded vertices bound each
        # straight edge, not Garmin AA, native clipping or physical readability.

    def test_controls_reject_old_inset_geometry_and_active_only_callers(self):
        old_inset = self.model.replace("const MARKER_OUTER = 218;", "const MARKER_OUTER = 196;", 1)
        self.assertNotEqual(old_inset, self.model)
        with self.assertRaises(AssertionError):
            self.assert_shared_geometry(old_inset, self.view)
        active_only = self.view.replace("var ends = FaceModel.minuteTick(tick);",
                                        "var ends = FaceModel.activeDialPoints(FaceModel.minuteTick(tick));", 1)
        self.assertNotEqual(active_only, self.view)
        with self.assertRaises(AssertionError):
            self.assert_shared_geometry(self.model, active_only)
        hour_ticks = self.view.replace("if (tick % 5 == 0) { continue; }", "", 1)
        self.assertNotEqual(hour_ticks, self.view)
        with self.assertRaises(AssertionError):
            self.assert_shared_geometry(self.model, hour_ticks)


class GarminSettingsResourcesTests(unittest.TestCase):
    def test_one_numeric_property_matches_both_labeled_choices_and_dark_default(self):
        resources = ROOT / "garmin/watchface/resources"
        properties = ET.parse(resources / "settings/properties.xml").getroot()
        appearance = properties.findall("property[@id='appearance']")
        self.assertEqual(len(appearance), 1)
        self.assertEqual(appearance[0].get("type"), "number")
        self.assertEqual(appearance[0].text.strip(), "1")
        settings = ET.parse(resources / "settings/settings.xml").getroot()
        selection = settings.findall("setting[@propertyKey='@Properties.appearance']")
        self.assertEqual(len(selection), 1)
        config = selection[0].find("settingConfig")
        self.assertIsNotNone(config)
        self.assertEqual(config.get("type"), "list")
        strings = {element.get("id"): element.text for element in
                   ET.parse(resources / "strings/strings.xml").getroot().findall("string")}
        entries = []
        for entry in config.findall("listEntry"):
            self.assertRegex(entry.get("value"), r"^[01]$")
            self.assertTrue(entry.text.startswith("@Strings."))
            entries.append((int(entry.get("value")), strings[entry.text.removeprefix("@Strings.")]))
        self.assertEqual(entries, [(0, "Clair"), (1, "Obscur")])
        # This checks the resource binding, not persistence or menu activation.
        self.assertEqual(dict(entries)[int(appearance[0].text)], "Obscur")

    def test_editor_styles_are_the_two_stored_appearance_values(self):
        resources = ROOT / "garmin/watchface/resources"
        config = ET.parse(resources / "configs/watchface.xml").getroot()
        self.assertEqual(config.tag, "watchface-config")
        # Hybrid has fixed fields and no accent, so the editor offers styles alone.
        self.assertEqual([node.tag for node in config], ["styles"])
        strings = {node.get("id"): node.text for node in ET.parse(resources / "strings/strings.xml").getroot()}
        styles = [(int(node.get("id")), strings[node.get("label").removeprefix("@Strings.")], node.get("default"))
                  for node in config.find("styles")]
        self.assertEqual(styles, [(0, "Clair", None), (1, "Obscur", "true")])
        prop = ET.parse(resources / "settings/properties.xml").getroot().find("property[@id='appearance']")
        self.assertEqual([str(value) for value, _, default in styles if default], [prop.text])

    def test_the_editor_reads_its_own_configuration_and_never_syncs(self):
        source = ROOT / "garmin/watchface/source"
        app = (source / "ClairObscurApp.mc").read_text(encoding="utf-8")
        settings = (source / "FaceSettings.mc").read_text(encoding="utf-8")
        function = GarminAnalogAodGeometryTests.function
        start = function(app, "onStart")
        self.assertIn("state[:launchedFromWatchFaceSettingsEditor] == true", start)
        self.assertRegex(start, r"if \(_editing\) \{\s*FaceSettings\.editConfig\([^;]*\[:configId\][^;]*;\s*"
                                r"\} else \{\s*FaceSettings\.syncAppearance\(\);\s*\}")
        # A phone change of another setting during an edit must not commit that edit.
        self.assertEqual(function(app, "onSettingsChanged").count("syncAppearance"), 1)
        self.assertIn("if (!_editing) { FaceSettings.syncAppearance(); }", function(app, "onSettingsChanged"))
        self.assertIn("if (_editing) { return [new ClairObscurView(), new FaceEditorDelegate()]; }",
                      function(app, "getInitialView"))
        self.assertIn("if (_editing) { return null; }", function(app, "getSettingsView"))
        delegate = settings.split("class FaceEditorDelegate")[1]
        self.assertIn("if (options[:committed] == true) { FaceSettings.commitStyle(); }", delegate)
        self.assertIn("FaceSettings.editConfig(options[:configId]", delegate)
        # These are source checks. Two Monkey C groups run the rule between style and property.

    def test_both_numeric_data_slots_resolve_unique_choices_and_distinct_defaults(self):
        resources = ROOT / "garmin/watchface/resources"
        properties = ET.parse(resources / "settings/properties.xml").getroot()
        settings = ET.parse(resources / "settings/settings.xml").getroot()
        string_elements = ET.parse(resources / "strings/strings.xml").getroot().findall("string")
        strings = {element.get("id"): element.text for element in string_elements}
        self.assertEqual(len(strings), len(string_elements), "Resource string IDs must be unique")
        for name, default, title, label in (("leftData", 0, "Left data", "Weather"),
                                            ("rightData", 1, "Right data", "Steps")):
            with self.subTest(slot=name):
                prop = properties.findall(f"property[@id='{name}']")
                self.assertEqual(len(prop), 1)
                self.assertEqual(prop[0].get("type"), "number")
                self.assertEqual(prop[0].text.strip(), str(default))
                selection = settings.findall(f"setting[@propertyKey='@Properties.{name}']")
                self.assertEqual(len(selection), 1)
                title_reference = selection[0].get("title")
                self.assertTrue(title_reference.startswith("@Strings."))
                self.assertEqual(strings[title_reference.removeprefix("@Strings.")], title)
                config = selection[0].find("settingConfig")
                self.assertIsNotNone(config)
                self.assertEqual(config.get("type"), "list")
                entries = []
                for entry in config.findall("listEntry"):
                    self.assertRegex(entry.get("value"), r"^[012]$")
                    self.assertTrue(entry.text.startswith("@Strings."))
                    entries.append((int(entry.get("value")), strings[entry.text.removeprefix("@Strings.")]))
                self.assertEqual(entries, [(0, "Weather"), (1, "Steps"), (2, "Body Battery")])
                self.assertEqual(len({value for value, _ in entries}), len(entries))
                # Resource identity and defaults only, not native menu or phone
                # activation, observed data availability or persistence.
                self.assertEqual(dict(entries)[int(prop[0].text)], label)


class GarminHybridContractsTests(unittest.TestCase):
    """Hybrid contracts supplement the retained legacy geometry and source pins."""

    @classmethod
    def setUpClass(cls):
        source = ROOT / "garmin/watchface/source"
        cls.view = (source / "ClairObscurView.mc").read_text(encoding="utf-8")
        cls.model = (source / "FaceModel.mc").read_text(encoding="utf-8")
        cls.settings = (source / "FaceSettings.mc").read_text(encoding="utf-8")
        cls.app = (source / "ClairObscurApp.mc").read_text(encoding="utf-8")
        cls.values = {name: int(value) for name, value in re.findall(
            r"^    const ([A-Z_]+) = (\d+);$", cls.model, re.MULTILINE)}

    def test_hybrid_regions_have_round_clearance_and_separate_content_bands(self):
        c = self.values
        for name in ("DAY", "CLOCK", "CHARGE"):
            left = c[f"HYBRID_{name}_LEFT"] if name in ("DAY", "CLOCK") else (454 - c[f"HYBRID_{name}_WIDTH"]) / 2
            right = left + c[f"HYBRID_{name}_WIDTH"]
            for x in (left - 1, right + 1):
                for y in (c[f"HYBRID_{name}_TOP"] - 1, c[f"HYBRID_{name}_BOTTOM"] + 1):
                    self.assertLess((x - 227) ** 2 + (y - 227) ** 2, 227 ** 2)
        # 0.13.0 prints no calendar line. The weekday joins the window at three.
        self.assertFalse({"HYBRID_DATE_TOP", "HYBRID_DATE_BOTTOM", "HYBRID_DATE_WIDTH"} & set(c))
        self.assertLess(c["HYBRID_CLOCK_BOTTOM"], c["HYBRID_DATA_TOP"])
        self.assertLess(c["HYBRID_CHARGE_BOTTOM"], c["HYBRID_CLOCK_TOP"])
        self.assertGreater(c["HYBRID_DAY_LEFT"], c["HYBRID_CLOCK_LEFT"] + c["HYBRID_CLOCK_WIDTH"])
        self.assertEqual(tuple(c[key] for key in ("HYBRID_CHARGE_TOP", "HYBRID_CHARGE_BOTTOM",
                         "HYBRID_CHARGE_WIDTH", "HYBRID_DATA_TOP", "HYBRID_DATA_BOTTOM")),
                         (176, 206, 118, 282, 338))
        self.assertGreater(c["HYBRID_RIGHT_X"] - (c["HYBRID_LEFT_X"] + c["HYBRID_DATA_WIDTH"]), 0)
        for side in ("LEFT", "RIGHT"):
            for x in (c[f"HYBRID_{side}_X"] - 1, c[f"HYBRID_{side}_X"] + c["HYBRID_DATA_WIDTH"] + 1):
                for y in (c["HYBRID_DATA_TOP"] - 1, c["HYBRID_DATA_BOTTOM"] + 1):
                    self.assertLess((x - 227) ** 2 + (y - 227) ** 2, 227 ** 2)
        self.assertEqual((c["LAYOUT_ANALOG"], c["LAYOUT_DIGITAL"], c["LAYOUT_HYBRID"]), (0, 1, 2))

    def test_fixed_live_fields_and_localized_date_use_one_clock_snapshot(self):
        update = GarminAnalogAodGeometryTests.function(self.view, "onUpdate")
        branch = re.search(r"if \(layout == FaceModel\.LAYOUT_HYBRID\) \{([^{}]+)\}", update).group(1)
        self.assertEqual(update.count("Time.now()"), 1)
        self.assertIn("Gregorian.info(moment, Time.FORMAT_SHORT)", update)
        self.assertIn("Gregorian.info(moment, Time.FORMAT_MEDIUM)", branch)
        self.assertIn("FaceModel.hybridDay(local.day, local.month as Lang.Number, local.year)", branch)
        self.assertIn("FaceModel.hybridWeekday(local.day, local.month as Lang.Number, local.year,\n"
                      "                names.day_of_week as Lang.Object)", branch)
        self.assertNotIn("hybridDate", branch)
        self.assertNotIn("names.month", branch)
        self.assertIn("FaceData.readSlot(FaceData.WEATHER, moment.value())", branch)
        self.assertIn("FaceData.readSlot(FaceData.STEPS, moment.value())", branch)
        self.assertNotIn("FaceSettings.readSlot", branch)
        self.assertIn("stats.battery as Lang.Object, stats.charging as Lang.Object", branch)
        self.assertIn("var time = FaceModel.formatTime(local.hour, local.min, is24Hour);", update)
        self.assertIn("var period = FaceModel.period(local.hour, is24Hour);", update)
        self.assertIn("drawHybrid(dc, local.hour, local.min, time, period,", branch)
        self.assertNotIn("FaceModel.formatActiveTime", branch)
        self.assertLess(update.index("if (mode == :off) { return; }"), update.index("Time.now()"))
        self.assertLess(update.index("drawAlwaysOn(dc, time, local.min); clearAlwaysOnPhase(dc, local.min); return;"), update.index("FaceData.readSlot"))

    def assert_reading_order(self, view):
        draw = GarminAnalogAodGeometryTests.function(view, "drawHybrid")
        first_hand = draw.index("drawHybridHour(dc, hour, minute, ink, facet, canvas)")
        last_hand = draw.index("dc.fillCircle(FaceModel.DIAL_CENTER - 2, FaceModel.DIAL_CENTER - 2, 1)")
        day = draw.index("drawHybridDay(dc, weekday, day")
        self.assertNotIn("hybridLine(dc, date", draw)
        for call in ("hybridSlot(dc, weather", "hybridSlot(dc, steps", "hybridLine(dc, charge",
                     "drawHybridClock(dc, time, period"):
            self.assertGreater(draw.index(call), last_hand)
            self.assertLess(draw.index(call), day)
        # 0.14.0 prints no brand line. The center column holds only readings.
        self.assertNotIn('"OBSCUR"', draw)
        self.assertNotIn('"CLAIR"', draw)
        self.assertNotIn("_labelFonts", draw)
        self.assertNotIn("canvas, false);", draw)
        self.assertLess(draw.index("drawHybridBezel(dc, ink, facet, canvas);"), first_hand)
        for call in ("hybridSlot(dc, weather, FaceModel.HYBRID_LEFT_X, ink, muted, canvas, true);",
                     "hybridSlot(dc, steps, FaceModel.HYBRID_RIGHT_X, ink, muted, canvas, true);",
                     "HYBRID_CHARGE_BOTTOM, muted, canvas, true);"):
            self.assertIn(call, draw)
        self.assertNotIn("fillRectangle", draw)
        self.assertNotIn("drawHybridReadingEdges", view)
        for method in ("hybridLine", "hybridSlot"):
            body = GarminAnalogAodGeometryTests.function(view, method)
            self.assertIn("dc.setClip(", body)
            self.assertIn("dc.clearClip()", body)
            self.assertIn('"--"', body)
            self.assertIn("protect as Lang.Boolean", body)
            self.assertIn("canvas, protect);", body)
            self.assertNotIn("fillRectangle(", body)
        self.assertNotRegex(draw, r"drawAlwaysOnOutline|new Timer|rows")

    def assert_glyph_clearance(self, view):
        body = GarminAnalogAodGeometryTests.function(view, "hybridReading")
        self.assertIn("dc.getTextWidthInPixels(text, font)", body)
        self.assertIn("dc.getFontHeight(font)", body)
        self.assertIn("if (width <= 0 || height <= 0) { return; }", body)
        self.assertRegex(body, r"if \(protect\) \{\s*dc\.setColor\(canvas, Graphics\.COLOR_TRANSPARENT\);")
        bounds = re.findall(r"for \(var (d[xy]) = (-?\d+); \1 <= (-?\d+); \1 \+= (\d+)\)", body)
        self.assertEqual(bounds, [("dy", "-1", "1", "1"), ("dx", "-1", "1", "1")])
        self.assertIn("if (dx != 0 || dy != 0)", body)
        # Independent eight-neighbor stencil, not a bitmap or glyph renderer.
        offsets = {(dx, dy) for dy in range(int(bounds[0][1]), int(bounds[0][2]) + 1)
                   for dx in range(int(bounds[1][1]), int(bounds[1][2]) + 1) if dx != 0 or dy != 0}
        self.assertEqual(offsets, {(-1, -1), (0, -1), (1, -1), (-1, 0),
                                   (1, 0), (-1, 1), (0, 1), (1, 1)})
        shadow = "dc.drawText(center + dx, top + dy, font, text, Graphics.TEXT_JUSTIFY_CENTER);"
        foreground = "dc.drawText(center, top, font, text, Graphics.TEXT_JUSTIFY_CENTER);"
        self.assertEqual(body.count("dc.drawText("), 2)
        self.assertIn(shadow, body)
        self.assertRegex(body, r"}\s*dc\.setColor\(ink, Graphics\.COLOR_TRANSPARENT\);\s*" +
                         re.escape(foreground) + r"\s*}$")
        # Native 06:30 exposed that drawText can paint a rectangle even without
        # fillRectangle. Both the clearance and final glyph need transparent backgrounds.
        self.assertEqual(re.findall(r"dc\.setColor\(([^,]+),\s*([^\)]+)\)", body),
                         [("canvas", "Graphics.COLOR_TRANSPARENT"),
                          ("ink", "Graphics.COLOR_TRANSPARENT")])
        self.assertLess(body.index("dc.setColor(canvas, Graphics.COLOR_TRANSPARENT)"), body.index(shadow))
        self.assertLess(body.index(shadow), body.index("dc.setColor(ink, Graphics.COLOR_TRANSPARENT)"))
        self.assertNotRegex(body, r"fillRectangle|fillPolygon|fillCircle|drawAlwaysOnOutline|setClip|clearClip|rows|Timer")

    def test_glyph_clearance_follows_complete_hands_before_final_day_aperture(self):
        self.assert_reading_order(self.view)
        self.assert_glyph_clearance(self.view)

    def test_glyph_guard_rejects_opaque_backgrounds_rectangles_missing_neighbors_and_foreground(self):
        body = GarminAnalogAodGeometryTests.function(self.view, "hybridReading")
        mutations = (
            body.replace("if (protect) {", "if (protect) { dc.fillRectangle(center, top, width, height);", 1),
            body.replace("if (dx != 0 || dy != 0)", "if (dx != 0 && dy != 0)", 1),
            body.replace("var dx = -1; dx <= 1;", "var dx = -2; dx <= 2;", 1),
            body.replace("dc.setColor(canvas, Graphics.COLOR_TRANSPARENT);", "dc.setColor(canvas, canvas);", 1),
            body.replace("dc.setColor(ink, Graphics.COLOR_TRANSPARENT);", "dc.setColor(ink, canvas);", 1),
            body.replace("dc.setColor(canvas, Graphics.COLOR_TRANSPARENT);",
                         "dc.setColor(ink, Graphics.COLOR_TRANSPARENT);", 1),
            body.replace("dc.drawText(center, top, font, text, Graphics.TEXT_JUSTIFY_CENTER);", "", 1),
        )
        for changed in mutations:
            self.assertNotEqual(changed, body)
            with self.assertRaises(AssertionError):
                self.assert_glyph_clearance(self.view.replace(body, changed, 1))

    def test_reading_order_regression_rejects_early_text_disabled_clearance_and_late_contours(self):
        call = "        hybridSlot(dc, weather, FaceModel.HYBRID_LEFT_X, ink, muted, canvas, true);\n"
        hand = "        drawHybridHour(dc, hour, minute, ink, facet, canvas);\n"
        old_order = self.view.replace(call, "", 1).replace(hand, call + hand, 1)
        self.assertNotEqual(old_order, self.view)
        with self.assertRaises(AssertionError):
            self.assert_reading_order(old_order)
        edges = "        drawHybridReadingEdges(dc, hour, minute, rows, facet, canvas);\n"
        day = "        drawHybridDay(dc, weekday, day, ink, facet, canvas);\n"
        late_edges = self.view.replace(day, day + edges, 1)
        unprotected = self.view.replace(call, call.replace("canvas, true", "canvas, false"), 1)
        for changed in (late_edges, unprotected):
            self.assertNotEqual(changed, self.view)
            with self.assertRaises(AssertionError):
                self.assert_reading_order(changed)

    def test_hybrid_hides_legacy_choices_and_subscribes_only_to_displayed_fields(self):
        subscription = GarminAnalogAodGeometryTests.function(self.settings, "refreshDataSubscriptions")
        self.assertRegex(subscription, r"readLayout\(\) == FaceModel\.LAYOUT_HYBRID\) \{ FaceData\.shutdown\(\); \}")
        self.assertIn("else { FaceData.refreshSubscriptions(readSlot(0), readSlot(1)); }", subscription)
        self.assertNotIn("setValue", subscription)
        self.assertIn("refreshDataSubscriptions();", GarminAnalogAodGeometryTests.function(self.settings, "saveLayout"))
        self.assertIn("refreshDataSubscriptions();", GarminAnalogAodGeometryTests.function(self.settings, "saveSlot"))
        self.assertIn("FaceSettings.refreshDataSubscriptions();", GarminAnalogAodGeometryTests.function(self.app, "onStart"))
        self.assertIn("FaceSettings.refreshDataSubscriptions();", GarminAnalogAodGeometryTests.function(self.app, "onSettingsChanged"))
        menu = GarminAnalogAodGeometryTests.function(self.settings, "makeSettingsMenu")
        self.assertRegex(menu, r'readLayout\(\) != FaceModel\.LAYOUT_HYBRID\) \{\s*'
                               r'menu\.addItem\(new WatchUi\.MenuItem\(Rez.Strings.LeftDataTitle,')
        self.assertNotRegex(self.settings, r"HybridDateTitle|DateFormat|makeDateMenu|FaceDateDelegate")
        self.assertNotIn('id.equals("date")', self.settings)

    def test_added_gregorian_tests_use_supplied_moments_without_device_clock_mutation(self):
        tests = (ROOT / "garmin/watchface/tests/FaceModelTests.mc").read_text(encoding="utf-8")
        self.assertIn("Gregorian.utcInfo(moment, Time.FORMAT_SHORT)", tests)
        self.assertIn("Gregorian.localMoment(location, new Time.Moment(epochs[index]))", tests)
        self.assertIn('"01:59", "03:00", "01:59", "01:00"', tests)
        for forbidden in ("enableLocationEvents", "setClock", "setTimeZone", "Position.getInfo"):
            self.assertNotIn(forbidden, tests)


class GarminHybridDiverContractsTests(unittest.TestCase):
    """Bind the new dial and sparse AOD to independent geometry and callers."""

    @classmethod
    def setUpClass(cls):
        source = ROOT / "garmin/watchface/source"
        cls.view = (source / "ClairObscurView.mc").read_text(encoding="utf-8")
        cls.model = (source / "FaceModel.mc").read_text(encoding="utf-8")
        cls.constants = {name: int(value) for name, value in re.findall(
            r"^    const ([A-Z_]+) = (-?\d+);$", cls.model, re.MULTILINE)}
        cls.function = staticmethod(GarminAnalogAodGeometryTests.function)

    def test_selected_shape_mass_and_actual_active_consumers(self):
        expected = {"HYBRID_MARKER_CENTER": 155, "HYBRID_CIRCLE_RADIUS": 14,
                    "HYBRID_CIRCLE_INNER": 11, "HYBRID_BATON_INNER": 137,
                    "HYBRID_BATON_OUTER": 166, "HYBRID_BATON_HALF": 8,
                    "HYBRID_TRIANGLE_INNER": 119, "HYBRID_TRIANGLE_OUTER": 164,
                    "HYBRID_TRIANGLE_HALF": 17, "HYBRID_HOUR_DISC_CENTER": 100,
                    "HYBRID_HOUR_DISC_RADIUS": 17, "HYBRID_HOUR_DISC_INNER": 14,
                    "HYBRID_HOUR_STEM_INNER": -18, "HYBRID_HOUR_STEM_OUTER": 86,
                    "HYBRID_HOUR_STEM_HALF": 6, "HYBRID_HOUR_TIP_BASE": 114,
                    "HYBRID_HOUR_TIP_HALF": 8, "HYBRID_HOUR_TIP_LENGTH": 131,
                    "HYBRID_MINUTE_LENGTH": 160, "HYBRID_MINUTE_HALF": 7,
                    "HYBRID_MINUTE_TAIL_HALF": 4}
        self.assertEqual({key: self.constants[key] for key in expected}, expected)
        active = self.function(self.view, "drawHybrid")
        hour = self.function(self.view, "drawHybridHour")
        for call in ("drawHybridBezel(dc, ink, facet, canvas)",
                     "drawHybridHour(dc, hour, minute, ink, facet, canvas)",
                     "FaceModel.hybridMinuteHand(hour, minute, false)"):
            self.assertIn(call, active)
        for fixed in ("hybridMinuteTick", "hybridCircleCenter", "hybridActiveBaton", "hybridTriangle"):
            self.assertNotIn("FaceModel." + fixed + "(", active)
        self.assertLess(active.index("drawHybridBezel("), active.index("drawHybridHour("))
        for call in ("hybridHourStem", "hybridHourTip", "hybridHourDiscCenter", "hybridHourSpoke"):
            self.assertIn("FaceModel." + call + "(", hour)
        self.assertIn("for (var part = 0; part < 3; part += 1)", hour)
        self.assertLess(hour.index("FaceModel.HYBRID_HOUR_DISC_RADIUS + 2"),
                        hour.index("FaceModel.hybridHourStem(hour, minute, false)"))
        self.assertNotRegex(active + hour, r"FaceModel\.(?:hourMarker|handPoints|handFacetPoints)\(")

    def test_static_dial_dispatch_preserves_native_readings_and_weak_references(self):
        self.assertEqual(tuple(self.constants[key] for key in
                         ("HYBRID_BEZEL_OUTER", "HYBRID_BEZEL_INNER", "HYBRID_BEZEL_RADIUS")),
                         (226, 177, 203))
        initialize = self.function(self.view, "initialize")
        for appearance in ("Clair", "Obscur"):
            self.assertIn("WatchUi.loadResource(Rez.Drawables.HybridDial" + appearance +
                          ") as Graphics.BitmapReference", initialize)
        bezel = self.function(self.view, "drawHybridBezel")
        self.assertIn("canvas == ThemePalette.CLAIR_CANVAS ? _hybridClair : _hybridObscur", bezel)
        self.assertIn("if (plate != null) { dc.drawBitmap(0, 0, plate); }", bezel)
        self.assertEqual(bezel.count("drawBitmap("), 1)
        self.assertNotRegex(bezel, r"drawText|loadResource|\.get\(|createBufferedBitmap|new Timer")
        self.assertNotIn("drawHybridBezelDigit", self.view)
        self.assertNotIn("hybridBezelDigit", self.model)
        update = self.function(self.view, "onUpdate")
        self.assertNotIn("loadResource", update)
        self.assertNotIn("drawBitmap", update)
        self.assertLess(update.index("drawHybridAlwaysOn(dc"), update.index("refreshFonts(layout)"))
        self.assertNotIn("hybridLine(dc, date", self.function(self.view, "drawHybrid"))
        for field in ("hybridSlot(dc, weather", "hybridSlot(dc, steps",
                      "hybridLine(dc, charge", "drawHybridClock(dc, time", "drawHybridDay(dc, weekday, day"):
            self.assertIn(field, self.function(self.view, "drawHybrid"))
        for name in ("drawHybridAlwaysOn", "drawAnalogAlwaysOn", "drawAlwaysOn"):
            self.assertNotRegex(self.function(self.view, name),
                                r"drawBitmap|loadResource|HybridDial|_hybridClair|_hybridObscur|FaceData")

    def test_hybrid_fit_preserves_detail_before_larger_values(self):
        fit = self.function(self.view, "hybridSlotFonts")
        self.assertLess(fit.index("d < _detailFonts.size()"), fit.index("v < _valueFonts.size()"))
        self.assertIn('dc.getTextWidthInPixels(shownDetail, detail) > width', fit)
        self.assertIn('dc.getTextWidthInPixels(data["value"], value) > width', fit)
        self.assertIn("dc.getFontHeight(value) + dc.getFontHeight(detail) + 2 <= height", fit)
        self.assertIn("return [value, detail]", fit)
        self.assertNotIn("_labelFonts", fit)
        slot = self.function(self.view, "hybridSlot")
        self.assertIn("hybridSlotFonts(dc, data, width - 2, height - 2)", slot)
        self.assertIn("FaceModel.hybridDetail(data)", slot)
        self.assertNotIn("analogSlotFonts(", slot)
        fonts = self.function(self.view, "refreshFonts")
        branch = fonts.split("layout == FaceModel.LAYOUT_HYBRID) {", 1)[1].split("} else {", 1)[0]
        self.assertIn('fonts("RobotoMedium", [26, 24, 22, 20, 18]', branch)
        self.assertIn("_calendarFonts = [];", branch)
        # With the brand line gone, Hybrid loads no label fonts it never draws.
        self.assertIn("_labelFonts = [];", branch)
        self.assertNotIn('fonts("RobotoCondensedRegular", [14, 12]', branch)

    def assert_protected_clock(self, view):
        clock = self.function(view, "drawHybridClock")
        draw = self.function(view, "drawHybrid")
        self.assertIn("var left = FaceModel.HYBRID_CLOCK_LEFT;", clock)
        self.assertIn("var top = FaceModel.HYBRID_CLOCK_TOP;", clock)
        self.assertIn("var height = FaceModel.HYBRID_CLOCK_BOTTOM - top;", clock)
        self.assertNotIn("fillRectangle(", clock)
        self.assertNotIn("dc.drawText(", clock)
        self.assertEqual(clock.count("hybridReading(dc,"), 2)
        self.assertIn("hybridReading(dc, shown, font,", clock)
        self.assertIn("hybridReading(dc, period, small,", clock)
        self.assertEqual(clock.count("ink, canvas, true);"), 2)
        self.assertNotIn("dc.setColor(ink, ink)", clock)
        self.assertIn("var mainWidth = hasPeriod ? 92 : 120;", clock)
        self.assertIn("pickFont(dc, time, _clockFonts, mainWidth, height - 4)", clock)
        self.assertIn("dc.setClip(left + 2, top + 2, mainWidth, height - 4);", clock)
        self.assertIn("pickFont(dc, period, _periodFonts, 22, height - 4)", clock)
        self.assertIn("dc.setClip(left + 98, top + 2, 22, height - 4);", clock)
        self.assertEqual(clock.count("dc.clearClip();"), 2)
        self.assertNotIn("COLOR_TRANSPARENT", clock)
        call = "drawHybridClock(dc, time, period, ink, canvas);"
        self.assertEqual(draw.count(call), 1)
        self.assertGreater(draw.index(call), draw.index("drawHybridHour(dc, hour, minute, ink, facet, canvas);"))
        self.assertGreater(draw.index(call), draw.index("FaceModel.hybridMinuteHand(hour, minute, true)"))
        self.assertGreater(draw.index(call), draw.index("dc.fillCircle(FaceModel.DIAL_CENTER - 2, FaceModel.DIAL_CENTER - 2, 1);"))
        self.assertNotIn("drawHybridReadingEdges", view)
        self.assertLess(draw.index(call), draw.index("drawHybridDay(dc, weekday, day, ink, facet, canvas);"))

    def test_glyph_protected_clock_and_light_day_have_disjoint_period_clip(self):
        self.assert_protected_clock(self.view)
        self.assertEqual(tuple(self.constants[key] for key in ("HYBRID_CLOCK_LEFT",
                         "HYBRID_CLOCK_TOP", "HYBRID_CLOCK_BOTTOM", "HYBRID_CLOCK_WIDTH")),
                         (165, 238, 280, 124))
        # Independent literal interior rectangles, not coordinates calculated
        # from the same rendering code. The clock protects individual glyphs; the
        # three-o'clock light panel is reserved for the day of the month.
        frame = (165, 238, 289, 280)
        twelve_digits = (167, 240, 259, 278)
        period = (263, 240, 285, 278)
        twenty_four_digits = (167, 240, 287, 278)
        for rectangle in (twelve_digits, period, twenty_four_digits):
            self.assertGreater(rectangle[0], frame[0])
            self.assertGreater(rectangle[1], frame[1])
            self.assertLess(rectangle[2], frame[2])
            self.assertLess(rectangle[3], frame[3])
        self.assertEqual(period[0] - twelve_digits[2], 4)
        self.assertEqual(twelve_digits[2] - twelve_digits[0], 92)
        self.assertEqual(period[2] - period[0], 22)
        self.assertEqual(twenty_four_digits[2] - twenty_four_digits[0], 120)
        font_branch = self.function(self.view, "refreshFonts").split(
            "layout == FaceModel.LAYOUT_HYBRID) {", 1)[1].split("} else {", 1)[0]
        self.assertIn('fonts("RobotoMedium", [30, 28, 26, 24, 22, 20, 18, 16]', font_branch)
        self.assertIn('fonts("RobotoMedium", [14, 12, 10]', font_branch)
        day = self.function(self.view, "drawHybridDay")
        self.assertIn("FaceModel.HYBRID_DAY_LEFT", day)
        self.assertIn("FaceModel.HYBRID_DAY_WIDTH", day)
        self.assertIn("dc.setColor(ink, ink); dc.fillRectangle(left + 2, top + 2, width - 4, height - 4);", day)
        # Weekday and day first, then the day alone, then the unavailable marker.
        fits = [day.index(text) for text in (
            'var shown = weekday.length() > 0 ? weekday + " " + day : day;',
            "var font = hybridDayFont(dc, shown, day, width - 4, height - 4);",
            "if (font == null && weekday.length() > 0) {",
            "shown = day;",
            "\n            font = hybridDayFont(dc, shown, day, width - 4, height - 4);",
            'shown = "--";',
            "font = pickFont(dc, shown, _dayFonts, width - 4, height - 4);")]
        self.assertEqual(fits, sorted(fits))
        sizing = self.function(self.view, "hybridDayFont")
        self.assertIn('var fit = number.length() == 1 ? text + "0" : text;', sizing)
        # One size through the week: the search starts at the first candidate
        # that fits MON 28, and starts at the largest when none fits it.
        self.assertIn("var start = 0;", sizing)
        self.assertIn('if (dc.getTextWidthInPixels("MON 28", _dayFonts[i]) <= width) { start = i; break; }', sizing)
        self.assertIn("for (var i = start; i < _dayFonts.size(); i += 1) {", sizing)
        self.assertIn("dc.getTextWidthInPixels(fit, _dayFonts[i]) <= width &&", sizing)
        self.assertIn("dc.getFontHeight(_dayFonts[i]) <= height) { return _dayFonts[i]; }", sizing)
        self.assertLess(sizing.index('"MON 28"'), sizing.index("var i = start"))
        self.assertIn('fonts("RobotoCondensedBold", [20, 18, 16, 15, 14, 13, 12, 11, 10]', font_branch)
        self.assertNotRegex(day, r"haloText|COLOR_TRANSPARENT")
        self.assertEqual(tuple(self.constants[key] for key in ("HYBRID_DAY_LEFT",
                         "HYBRID_DAY_TOP", "HYBRID_DAY_BOTTOM", "HYBRID_DAY_WIDTH")),
                         (346, 213, 241, 52))
        self.assertLess(52 * 28, 112 * 46 / 2)
        active = self.function(self.model, "hybridActiveBaton")
        self.assertIn("if (i == null || i == 3) { return []; }", active)
        aod = self.function(self.view, "drawHybridAlwaysOn")
        self.assertIn("FaceModel.hybridBaton(index, false)", aod)
        self.assertNotIn("drawHybridClock", aod)
        self.assertNotIn("hybridActiveBaton", aod)

    def test_both_protected_fields_clear_the_hour_head_at_all_720_positions(self):
        # Full painted day frame includes its one-pixel outer recess. The
        # new field has geometric separation, not the former two-pixel guard.
        rectangles = ((165, 238, 289, 280), (345, 212, 399, 242))
        cardinals = {0: (227, 127), 180: (327, 227),
                     360: (227, 327), 540: (127, 227)}
        for total in range(720):
            angle = total / 720 * math.tau
            x = math.floor(227 + 100 * math.sin(angle) + 0.5)
            y = math.floor(227 - 100 * math.cos(angle) + 0.5)
            if total in cardinals:
                self.assertEqual((x, y), cardinals[total])
            for left, top, right, bottom in rectangles:
                dx = max(left - x, 0, x - right)
                dy = max(top - y, 0, y - bottom)
                self.assertGreater(dx * dx + dy * dy, 17 ** 2)
        # The rejected left337 frame intersects the selected head at03:00.
        self.assertLessEqual((336 - 327) ** 2, 17 ** 2)
        # Retain the older broad-clock counterexample as historical geometry.
        old_window = (276, 204, 388, 250)
        self.assertTrue(old_window[0] < 323 - 18 and 323 + 18 < old_window[2])
        self.assertTrue(old_window[1] < 227 - 18 and 227 + 18 < old_window[3])

    def test_clock_guard_rejects_missing_reading_opaque_band_and_wrong_order(self):
        clock = self.function(self.view, "drawHybridClock")
        no_reading = clock.replace("hybridReading(dc, shown, font,", "ignoredReading(dc, shown, font,", 1)
        self.assertNotEqual(no_reading, clock)
        with self.assertRaises(AssertionError):
            self.assert_protected_clock(self.view.replace(clock, no_reading, 1))
        # Retain the visibly rejected full-width clearing band as a negative.
        opaque = clock.replace("var hasPeriod =", "dc.fillRectangle(left, top, width, height); var hasPeriod =", 1)
        with self.assertRaises(AssertionError):
            self.assert_protected_clock(self.view.replace(clock, opaque, 1))
        call = "        drawHybridClock(dc, time, period, ink, canvas);\n"
        hand = "        drawHybridHour(dc, hour, minute, ink, facet, canvas);\n"
        day = "        drawHybridDay(dc, weekday, day, ink, facet, canvas);\n"
        self.assertEqual(self.view.count(call), 1)
        self.assertEqual(self.view.count(hand), 1)
        self.assertEqual(self.view.count(day), 1)
        before_hands = self.view.replace(call, "", 1).replace(hand, call + hand, 1)
        after_day = self.view.replace(call, "", 1).replace(day, day + call, 1)
        for changed in (before_hands, after_day):
            self.assertNotEqual(changed, self.view)
            with self.assertRaises(AssertionError):
                self.assert_protected_clock(changed)

    def test_hybrid_aod_is_a_separate_shifted_outline_consumer(self):
        update = self.function(self.view, "onUpdate")
        self.assertRegex(update, r"if \(mode == :aod && layout == FaceModel\.LAYOUT_HYBRID\) \{\s*"
                         r"drawHybridAlwaysOn\(dc, local\.hour, local\.min\);\s*"
                         r"clearAlwaysOnPhase\(dc, local\.min\);\s*return;")
        self.assertLess(update.index("drawHybridAlwaysOn(dc"), update.index("refreshFonts(layout)"))
        aod = self.function(self.view, "drawHybridAlwaysOn")
        for function in ("hybridTriangle", "hybridBaton", "hybridCircleCenter", "hybridHourStem",
                         "hybridHourTip", "hybridHourDiscCenter", "hybridHourSpoke", "hybridMinuteHand"):
            self.assertIn("FaceModel." + function + "(", aod)
        self.assertIn("FaceModel.aodAnalogOffset(minute)", aod)
        self.assertIn("FaceModel.hybridShiftPoints(", aod)
        self.assertIn("dc.setPenWidth(1)", aod)
        self.assertEqual(aod.count("dc.fillCircle("), 1)
        self.assertRegex(aod, r"dc.setColor\(0x000000, 0x000000\);\s*dc.fillCircle\(")
        self.assertNotRegex(aod, r"drawText|fillPolygon|drawHybridBezel|drawBitmap|HybridDial|FaceData|Timer|System\.|Time\.|refreshFonts")

    def test_hybrid_aod_guarded_white_coverage_bound_and_round_clearance(self):
        # Literal selected geometry, independently constructed from the SDK
        # cardinal contracts above. Closed two-point spokes count twice, and
        # overlapping hand/marker strips are deliberately not subtracted.
        def point(turn, radius, lateral):
            angle = turn * math.tau
            return (math.floor(227 + math.sin(angle) * radius + math.cos(angle) * lateral + 0.5),
                    math.floor(227 - math.cos(angle) * radius + math.sin(angle) * lateral + 0.5))

        def circle_guard(radius):
            # Enlarge each one-pixel circular outline to a seven-pixel radial
            # band, including pixel-center and antialiasing headroom.
            return sum(max(0, radius - 3.5) ** 2 <= (x + 0.5) ** 2 + (y + 0.5) ** 2 <=
                       (radius + 3.5) ** 2
                       for x in range(-radius - 4, radius + 4)
                       for y in range(-radius - 4, radius + 4))

        circle_coverage = 8 * circle_guard(14) + circle_guard(17) + circle_guard(3)
        maxima = 0
        cases = 0
        for total in range(720):
            hour, minute = divmod(total, 60)
            turn, long_turn = hour / 12 + minute / 720, minute / 60
            paths = [[(210, 63), (244, 63), (227, 108)]]
            for index in (3, 6, 9):
                paths.append([point(index / 12, radius, side) for radius, side in
                              ((137, -8), (166, -8), (166, 8), (137, 8))])
            paths.append([point(turn, radius, side) for radius, side in
                          ((-18, -6), (86, -6), (86, 6), (-18, 6))])
            paths.append([point(turn, radius, side) for radius, side in
                          ((114, -8), (131, 0), (114, 8))])
            paths.append([point(long_turn, radius, side) for radius, side in
                          ((-18, -4), (142, -7), (160, 0), (142, 7), (-18, 4))])
            head = point(turn, 100, 0)
            for radial, side in ((13, 0), (-6, -11), (-6, 11)):
                paths.append([head, point(turn, 100 + radial, side)])
            bound = circle_coverage + sum(
                5 * (abs(b[0] - a[0]) + abs(b[1] - a[1]) + 5)
                for polygon in paths for a, b in zip(polygon, polygon[1:] + polygon[:1]))
            maxima = max(maxima, bound)
            for dx, dy in ((-2, -2), (2, -2), (2, 2), (-2, 2)):
                for polygon in paths:
                    for x, y in polygon:
                        for gx, gy in ((-3, -3), (-3, 3), (3, -3), (3, 3)):
                            self.assertLess((x + dx + gx - 227) ** 2 +
                                            (y + dy + gy - 227) ** 2, 227 ** 2)
                circles = [(point(index / 12, 155, 0), 14)
                           for index in (1, 2, 4, 5, 7, 8, 10, 11)] + [(head, 17), ((227, 227), 3)]
                for (x, y), radius in circles:
                    self.assertLess(math.hypot(x + dx - 227, y + dy - 227) + radius + 3.5, 227)
                cases += 1
        # The shared Hybrid shapes intentionally changed. Re-evaluate the
        # conservative round-screen criterion; no old native result is inherited.
        self.assertEqual(cases, 2880)
        round_pixels = sum((2 * x + 1 - 454) ** 2 + (2 * y + 1 - 454) ** 2 <= 454 ** 2
                           for x in range(454) for y in range(454))
        self.assertEqual(round_pixels, 161892)
        self.assertLess(maxima * 10, round_pixels)
        # This is a source-geometry bound, not native rasterized pixels,
        # luminance, firmware protection, physical persistence or power.



class GarminAodPixelRestTests(unittest.TestCase):
    """Source-bound whole-column invariant, not a native raster or power test."""

    @classmethod
    def setUpClass(cls):
        directory = ROOT / "garmin/watchface/source"
        cls.model = (directory / "FaceModel.mc").read_text(encoding="utf-8")
        cls.view = (directory / "ClairObscurView.mc").read_text(encoding="utf-8")
        cls.function = staticmethod(GarminAnalogAodGeometryTests.function)

    def assert_rest_policy(self, model, view):
        phase = self.function(model, "aodRestColumn")
        self.assertIn("var m = integerValue(minute);", phase)
        self.assertIn("if (m == null || m < 0 || m >= 60) { return null; }", phase)
        self.assertRegex(phase, r"return m % 4;\s*\}")
        clear = self.function(view, "clearAlwaysOnPhase")
        self.assertEqual(re.findall(r"\bdc\.(\w+)\(", clear),
                         ["clearClip", "setAntiAlias", "setColor", "clear", "fillRectangle"])
        self.assertIn("dc.setAntiAlias(false);", clear)
        self.assertIn("dc.setColor(0x000000, 0x000000);", clear)
        self.assertIn("var phase = FaceModel.aodRestColumn(minute);", clear)
        self.assertIn("if (phase == null) { dc.clear(); return; }", clear)
        self.assertRegex(clear, r"for \(var x = phase; x < FaceModel\.DISPLAY_SIZE; x \+= 4\) \{\s*"
                         r"dc\.fillRectangle\(x, 0, 1, FaceModel\.DISPLAY_SIZE\);\s*\}\s*\}")
        self.assertNotRegex(clear, r"new |loadResource|drawBitmap|System\.|Time\.")
        update = self.function(view, "onUpdate")
        conditions = (
            ("mode == :aod && layout == FaceModel.LAYOUT_HYBRID", "drawHybridAlwaysOn(dc, local.hour, local.min);"),
            ("mode == :aod && layout == FaceModel.LAYOUT_ANALOG", "drawAnalogAlwaysOn(dc, local.hour, local.min);"),
            ("mode == :aod", "drawAlwaysOn(dc, time, local.min);"),
        )
        for condition, painter in conditions:
            pattern = (r"if \(" + re.escape(condition) + r"\) \{\s*" + re.escape(painter) +
                       r"\s*clearAlwaysOnPhase\(dc, local\.min\);\s*return;\s*\}")
            self.assertRegex(update, pattern)
        self.assertEqual(update.count("clearAlwaysOnPhase(dc, local.min);"), 3)
        self.assertEqual(len(re.findall(r"\bclearAlwaysOnPhase\(", view)), 4)
        self.assertLess(update.rindex("clearAlwaysOnPhase(dc, local.min);"), update.index("refreshFonts(layout)"))

    def test_final_clear_is_opaque_and_reached_once_for_every_aod_layout(self):
        self.assert_rest_policy(self.model, self.view)

    def test_every_column_rests_once_in_each_four_minute_window_including_rollover(self):
        self.assert_rest_policy(self.model, self.view)
        self.assertIn("const DISPLAY_SIZE = 454;", self.model)
        columns = set(range(454))
        # Column masks are independent of any hand or glyph geometry. A white
        # column at every position is the worst-case occupancy, not a face render.
        for start in range(60):
            visits = [0] * 454
            surviving = set(columns)
            for offset in range(4):
                phase = ((start + offset) % 60) & 3
                cleared = set(range(phase, 454, 4))
                self.assertIn(len(cleared), (113, 114))
                for column in cleared:
                    visits[column] += 1
                surviving &= columns - cleared
            self.assertEqual(visits, [1] * 454)
            self.assertEqual(surviving, set())
        # Explicit boundary sample is 58,59,0,1, then 59,0,1,2.
        self.assertEqual([((58 + i) % 60) & 3 for i in range(5)], [2, 3, 0, 1, 2])

    def test_rest_regression_rejects_removal_wrong_phase_and_late_paint(self):
        call = "clearAlwaysOnPhase(dc, local.min);"
        mutations = [
            (self.model, self.view.replace(call, "", 1)),
            (self.model.replace("return m % 4;", "return 0;", 1), self.view),
            (self.model, self.view.replace("x += 4", "x += 5", 1)),
            (self.model, self.view.replace("dc.setAntiAlias(false);", "dc.setAntiAlias(true);", 1)),
            (self.model, self.view.replace("dc.fillRectangle(x, 0, 1, FaceModel.DISPLAY_SIZE);", "", 1)),
            (self.model, self.view.replace(call, call + " dc.drawPoint(227, 227);", 1)),
        ]
        for model, view in mutations:
            self.assertNotEqual((model, view), (self.model, self.view))
            with self.assertRaises(AssertionError):
                self.assert_rest_policy(model, view)


class GarminStaticDialResourceTests(unittest.TestCase):
    """Qualify the production input bytes, not Garmin bitmap/raster behavior."""

    def decode_rgb(self, data):
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        cursor, compressed, kinds = 8, bytearray(), []
        while cursor < len(data):
            self.assertGreaterEqual(len(data) - cursor, 12)
            length = struct.unpack_from(">I", data, cursor)[0]
            self.assertLessEqual(cursor + length + 12, len(data))
            kind, content = data[cursor + 4:cursor + 8], data[cursor + 8:cursor + 8 + length]
            crc = struct.unpack_from(">I", data, cursor + 8 + length)[0]
            self.assertEqual(zlib.crc32(kind + content) & 0xFFFFFFFF, crc)
            kinds.append(kind)
            if kind == b"IHDR":
                self.assertEqual(struct.unpack(">IIBBBBB", content), (454, 454, 8, 2, 0, 0, 0))
            elif kind == b"IDAT":
                compressed.extend(content)
            elif kind == b"IEND":
                self.assertEqual(content, b"")
            cursor += length + 12
        self.assertEqual(kinds[0], b"IHDR")
        self.assertEqual(kinds[-1], b"IEND")
        self.assertEqual(kinds.count(b"IHDR"), 1)
        self.assertEqual(kinds.count(b"IEND"), 1)
        decoder = zlib.decompressobj()
        expected = 454 * (454 * 3 + 1)
        raw = decoder.decompress(compressed, expected + 1)
        self.assertEqual(len(raw), expected)
        self.assertTrue(decoder.eof)
        self.assertFalse(decoder.unconsumed_tail or decoder.unused_data)
        stride, previous, rows = 454 * 3, bytearray(454 * 3), []
        for row in range(454):
            start = row * (stride + 1)
            mode, current = raw[start], bytearray(raw[start + 1:start + 1 + stride])
            self.assertIn(mode, range(5))
            for index in range(stride):
                left = current[index - 3] if index >= 3 else 0
                above = previous[index]
                corner = previous[index - 3] if index >= 3 else 0
                prediction = left + above - corner
                distances = (abs(prediction - left), abs(prediction - above), abs(prediction - corner))
                paeth = (left, above, corner)[distances.index(min(distances))]
                current[index] = (current[index] + (0, left, above, (left + above) // 2, paeth)[mode]) & 255
            rows.append(bytes(current))
            previous = current
        return rows

    def test_exact_resource_inputs_and_sdk_declarations(self):
        directory = ROOT / "garmin/watchface/resources/dial"
        record = json.loads((directory / "provenance.json").read_text(encoding="utf-8"))
        self.assertEqual(record["schema_version"], 1)
        self.assertEqual(record["kind"], "clair-obscur-original-static-dial")
        self.assertEqual(set(record["files"]), {"clair.png", "obscur.png"})
        sources = {
            "generator": "garmin/generate_dial_art.py",
            "model": "garmin/watchface/source/FaceModel.mc",
            "canvas_source": "tokens-monochrome.json",
        }
        for field, relative in sources.items():
            self.assertEqual(record[field], relative)
            self.assertEqual(record[field + "_sha256"], hashlib.sha256((ROOT / relative).read_bytes()).hexdigest())
        self.assertEqual(record["canvas_values"], {"clair": 255, "obscur": 0})
        drawables = ET.parse(ROOT / "garmin/watchface/resources/drawables/drawables.xml").getroot()
        for appearance, canvas in (("clair", 255), ("obscur", 0)):
            name = appearance + ".png"
            data = (directory / name).read_bytes()
            self.assertEqual(record["files"][name], {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()})
            node = drawables.find(f"bitmap[@id='HybridDial{appearance.title()}']")
            self.assertIsNotNone(node)
            self.assertEqual(node.attrib, {
                "id": "HybridDial" + appearance.title(), "filename": "../dial/" + name,
                "automaticPalette": "true", "dithering": "none", "packingFormat": "default",
            })
            rows = self.decode_rgb(data)
            self.assertTrue(all(row[0::3] == row[1::3] == row[2::3] for row in rows))
            # The clock and pivot area is native content, not baked-in hands or text.
            # This bounded blank input region does not qualify native compositing.
            for y in range(238, 281):
                self.assertEqual(rows[y][165 * 3:290 * 3], bytes([canvas]) * (125 * 3))
            self.assertEqual(rows[227][227 * 3:228 * 3], bytes([canvas]) * 3)
            # The minute track stops short of the day and date window at three.
            # Its painted box is x345..398, y212..241, with two clear pixels around it.
            for y in range(210, 244):
                self.assertEqual(rows[y][343 * 3:401 * 3], bytes([canvas]) * (58 * 3))
            self.assertGreater(len(set(b"".join(rows))), 2)  # Neutral edge/bevel shades survive.
        self.assertNotEqual(record["files"]["clair.png"]["sha256"], record["files"]["obscur.png"]["sha256"])


if __name__ == "__main__":
    unittest.main()
