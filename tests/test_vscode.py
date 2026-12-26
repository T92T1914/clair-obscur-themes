"""Declarative VS Code packaging and color contracts, not native editor acceptance."""

import copy
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET
import zipfile

from themeforge import vscode
from themeforge.tokens import contrast


ROOT = Path(__file__).resolve().parents[1]
EXTENSION_FILES = {
    "extension/package.json", "extension/LICENSE.txt",
    "extension/themes/clair-color-theme.json", "extension/themes/obscur-color-theme.json",
}
ARCHIVE = "Clair-Obscur-VSCode-0.2.1.vsix"
VSIX_NS = "{http://schemas.microsoft.com/developer/vsx-schema/2011}"
CONTENT_NS = "{http://schemas.openxmlformats.org/package/2006/content-types}"
TEXT_FLOOR = 4.5
GRAPHIC_FLOOR = 3.0

# Where each foreground actually sits. Text holds 4.5:1 and non-text marks
# such as icons, squiggles, gutter bars, rulers and focus lines hold 3:1.
# A surface is one key or a stack of keys, bottom first. Translucent layers
# composite over whatever lies below, starting from the editor background.
INSERTED = ("diffEditor.insertedLineBackground", "diffEditor.insertedTextBackground")
REMOVED = ("diffEditor.removedLineBackground", "diffEditor.removedTextBackground")
DIFFS = ((), INSERTED[:1], INSERTED, REMOVED[:1], REMOVED)
SELECTIONS = ("editor.selectionBackground", "editor.inactiveSelectionBackground")
FINDS = ("editor.findMatchBackground", "editor.findMatchHighlightBackground")
CURSOR_LINE_MARKS = ("editorBracketMatch.background", "editor.wordHighlightBackground",
                     "editor.wordHighlightStrongBackground", "editor.wordHighlightTextBackground",
                     "editor.findMatchHighlightBackground", "editor.hoverHighlightBackground",
                     "editor.symbolHighlightBackground")
RANGES = ("editor.rangeHighlightBackground", "editor.findRangeHighlightBackground",
          "editor.stackFrameHighlightBackground", "editor.focusedStackFrameHighlightBackground")
# Every layer VS Code can draw under one character of code, alone and in the
# stacks it produces: marks on the cursor line and a selection, inside inserted
# or removed diff text too, and a selection inside a highlighted range or a
# debug frame in an ordinary editor.
CODE = (
    ("editor.background",),
    *((key,) for key in vscode.OVERLAY_TOKENS if not key.startswith("peekViewResult") and key not in FINDS),
    *(diff + (layer,) for diff in DIFFS[1:]
      for layer in SELECTIONS + ("editor.lineHighlightBackground", "editor.selectionHighlightBackground",
                                 "editor.wordHighlightStrongBackground", "editorBracketMatch.background")),
    *(diff + ("editor.lineHighlightBackground", mark) for diff in DIFFS
      for mark in CURSOR_LINE_MARKS if mark not in FINDS),
    # Double clicking a name selects it over its own occurrence highlight.
    *(diff + (mark, selection) for diff in DIFFS
      for mark in CURSOR_LINE_MARKS if mark not in FINDS for selection in SELECTIONS),
    *((span, selection) for span in RANGES for selection in SELECTIONS),
)
# Search hits draw their code in the find foregrounds, so these stacks carry
# full ink only: a hit alone, under a selection, on the cursor line, in a
# highlighted range or a debug frame, and inside inserted or removed diff text.
FIND_STACKS = (
    *(diff + (find,) for diff in DIFFS for find in FINDS),
    *(diff + (under, find) for diff in DIFFS
      for under in SELECTIONS + ("editor.selectionHighlightBackground", "editor.lineHighlightBackground") + RANGES
      for find in FINDS),
)
EDITOR = CODE + FIND_STACKS
LIST = ("sideBar.background", "list.activeSelectionBackground", "list.inactiveSelectionBackground",
        "list.focusBackground", "list.hoverBackground")
SUGGEST = ("editorSuggestWidget.background", "editorSuggestWidget.selectedBackground")
TEXT_SURFACES = {
    "foreground": ("sideBar.background", "panel.background", "editorWidget.background"),
    "descriptionForeground": ("sideBar.background", "editorWidget.background", "notifications.background"),
    "disabledForeground": ("sideBar.background", "panel.background"),
    "errorForeground": ("sideBar.background", "editorWidget.background"),
    "textLink.foreground": ("sideBar.background", "editorWidget.background", "notifications.background"),
    "textLink.activeForeground": ("sideBar.background", "editorWidget.background", "notifications.background"),
    "textPreformat.foreground": ("editorWidget.background", "sideBar.background", "notifications.background"),
    "activityBar.foreground": ("activityBar.background",),
    "activityBar.inactiveForeground": ("activityBar.background",),
    "activityBarBadge.foreground": ("activityBarBadge.background",),
    "sideBar.foreground": ("sideBar.background",),
    "sideBarTitle.foreground": ("sideBar.background",),
    "sideBarSectionHeader.foreground": ("sideBarSectionHeader.background",),
    "titleBar.activeForeground": ("titleBar.activeBackground",),
    "titleBar.inactiveForeground": ("titleBar.inactiveBackground",),
    "statusBar.foreground": ("statusBar.background",),
    "statusBar.noFolderForeground": ("statusBar.noFolderBackground",),
    "statusBar.debuggingForeground": ("statusBar.debuggingBackground",),
    "statusBarItem.remoteForeground": ("statusBarItem.remoteBackground",),
    "statusBarItem.errorForeground": ("statusBarItem.errorBackground",),
    "statusBarItem.warningForeground": ("statusBarItem.warningBackground",),
    "tab.activeForeground": ("tab.activeBackground",),
    "tab.inactiveForeground": ("tab.inactiveBackground",),
    "editor.foreground": EDITOR,
    "editorLineNumber.foreground": ("editorGutter.background",),
    "editorLineNumber.activeForeground": ("editorGutter.background",),
    "editorLink.activeForeground": EDITOR,
    "editorWidget.foreground": ("editorWidget.background",),
    "editorSuggestWidget.foreground": SUGGEST,
    "editorSuggestWidget.highlightForeground": SUGGEST,
    "list.activeSelectionForeground": ("list.activeSelectionBackground",),
    "list.inactiveSelectionForeground": ("list.inactiveSelectionBackground",),
    "list.focusForeground": ("list.focusBackground",),
    "list.hoverForeground": ("list.hoverBackground",),
    "list.highlightForeground": LIST + SUGGEST,
    "list.errorForeground": LIST,
    "list.warningForeground": LIST,
    "input.foreground": ("input.background",),
    "input.placeholderForeground": ("input.background",),
    "inputOption.activeForeground": ("inputOption.activeBackground",),
    "inputValidation.errorForeground": ("inputValidation.errorBackground",),
    "inputValidation.warningForeground": ("inputValidation.warningBackground",),
    "inputValidation.infoForeground": ("inputValidation.infoBackground",),
    "dropdown.foreground": ("dropdown.background",),
    "button.foreground": ("button.background", "button.hoverBackground"),
    "button.secondaryForeground": ("button.secondaryBackground", "button.secondaryHoverBackground"),
    "badge.foreground": ("badge.background",),
    "panelTitle.activeForeground": ("panel.background",),
    "panelTitle.inactiveForeground": ("panel.background",),
    "notifications.foreground": ("notifications.background",),
    "quickInput.foreground": ("quickInput.background", "quickInputList.focusBackground"),
    "quickInputList.focusForeground": ("quickInputList.focusBackground",),
    "pickerGroup.foreground": ("quickInput.background", "quickInputList.focusBackground"),
    **{f"gitDecoration.{state}ResourceForeground": LIST for state in (
        "added", "modified", "renamed", "untracked", "stageModified", "conflicting",
        "deleted", "stageDeleted", "ignored", "submodule")},
    **{f"editorBracketHighlight.foreground{level}": CODE for level in range(1, 7)},
    "editorBracketHighlight.unexpectedBracket.foreground": CODE,
    "editor.findMatchForeground": FIND_STACKS,
    "editor.findMatchHighlightForeground": FIND_STACKS,
    "peekViewResult.fileForeground": ("peekViewResult.background", "peekViewResult.selectionBackground"),
    "peekViewResult.lineForeground": (
        "peekViewResult.background", "peekViewResult.selectionBackground",
        ("peekViewResult.background", "peekViewResult.matchHighlightBackground"),
        ("peekViewResult.selectionBackground", "peekViewResult.matchHighlightBackground")),
    "peekViewResult.selectionForeground": (
        "peekViewResult.selectionBackground",
        ("peekViewResult.selectionBackground", "peekViewResult.matchHighlightBackground")),
    "peekViewTitleLabel.foreground": ("peekViewTitle.background",),
    "peekViewTitleDescription.foreground": ("peekViewTitle.background",),
}
GRAPHIC_SURFACES = {
    "focusBorder": ("sideBar.background", "editor.background", "input.background", "list.activeSelectionBackground"),
    "editorCursor.foreground": EDITOR,
    "editor.findMatchBorder": ("editor.background",),
    "editor.findMatchHighlightBorder": ("editor.background",),
    **{f"editor.wordHighlight{kind}Border": ("editor.background",) for kind in ("", "Strong", "Text")},
    "editorUnicodeHighlight.border": ("editor.background",),
    **{f"minimap.{kind}Highlight": ("editor.background",)
       for kind in ("findMatch", "selection", "selectionOccurrence")},
    "editorBracketMatch.border": ("editor.background",),
    "peekView.border": ("editor.background", "peekViewResult.background"),
    **{f"debugIcon.breakpoint{kind}Foreground": ("editorGutter.background",)
       for kind in ("", "Disabled", "Unverified", "CurrentStackframe", "Stackframe")},
    "activityBar.activeBorder": ("activityBar.background",),
    "tab.activeBorderTop": ("tab.activeBackground",),
    "panelTitle.activeBorder": ("panel.background",),
    "inputOption.activeBorder": ("input.background",),
    "list.focusOutline": ("list.focusBackground", "sideBar.background"),
    "progressBar.background": ("sideBar.background", "panel.background"),
    "inputValidation.errorBorder": ("inputValidation.errorBackground", "input.background"),
    "inputValidation.warningBorder": ("inputValidation.warningBackground", "input.background"),
    "inputValidation.infoBorder": ("inputValidation.infoBackground", "input.background"),
    "editorLightBulb.foreground": ("editor.background",),
    "editorLightBulbAutoFix.foreground": ("editor.background",),
    **{f"editor{kind}.foreground": ("editor.background",) for kind in ("Error", "Warning", "Info", "Hint")},
    **{f"problems{kind}Icon.foreground": ("panel.background",) + LIST for kind in ("Error", "Warning", "Info")},
    **{f"notifications{kind}Icon.foreground": ("notifications.background",) for kind in ("Error", "Warning", "Info")},
    **{f"editorOverviewRuler.{kind}Foreground": ("editor.background",)
       for kind in ("error", "warning", "info", "added", "modified", "deleted", "findMatch",
                    "selectionHighlight", "wordHighlight", "wordHighlightStrong", "bracketMatch",
                    "rangeHighlight")},
    **{f"minimap.{kind}Highlight": ("editor.background",) for kind in ("error", "warning", "info")},
    **{f"editorMarkerNavigation{kind}.background": ("editor.background",) for kind in ("Error", "Warning", "Info")},
    **{f"editorGutter.{kind}Background": ("editorGutter.background",) for kind in ("added", "modified", "deleted")},
    **{f"minimapGutter.{kind}Background": ("editor.background",) for kind in ("added", "modified", "deleted")},
    **{f"diffEditorOverview.{kind}Foreground": ("editor.background",) for kind in ("inserted", "removed")},
    **{f"symbolIcon.{kind}Foreground": SUGGEST + LIST for kind in vscode.SYMBOL_KINDS},
}
# Separators and whitespace marks are deliberately faint decoration, not content.
DECORATIVE_FOREGROUNDS = {"textSeparator.foreground", "editorWhitespace.foreground"}
OVERLAY_ALPHAS = {"0d", "14", "1a", "26", "40", "4d", "80"}


def snapshot(root):
    return {path.relative_to(root).as_posix(): path.read_bytes()
            for path in root.rglob("*") if path.is_file()}


def composite(color, background):
    if len(color) == 7:
        return color
    alpha = int(color[7:9], 16) / 255
    rgb = [round(int(color[index:index + 2], 16) * alpha +
                 int(background[index:index + 2], 16) * (1 - alpha)) for index in (1, 3, 5)]
    return "#" + "".join(f"{value:02x}" for value in rgb)


def surface(colors, layers):
    """Composite one key or a stack of keys, bottom first, over the editor background."""
    color = colors["editor.background"]
    for key in (layers,) if isinstance(layers, str) else layers:
        color = composite(colors[key], color)
    return color


def text_foregrounds(theme):
    """Every foreground drawn as editor text: base text, TextMate and semantic rules."""
    semantic = [value if isinstance(value, str) else value["foreground"]
                for value in theme["semanticTokenColors"].values()]
    return {theme["colors"]["editor.foreground"], *semantic,
            *(entry["settings"]["foreground"] for entry in theme["tokenColors"])}


class VSCodeThemeTests(unittest.TestCase):
    def setUp(self):
        self.document = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))

    def test_paired_extension_has_only_declarative_theme_capabilities(self):
        package = json.loads(vscode.render_vscode(self.document)["extension/package.json"])
        self.assertEqual(set(package), {"name", "displayName", "publisher", "version", "description",
                                       "engines", "categories", "license", "contributes"})
        self.assertEqual(package["name"], "clair-obscur")
        self.assertEqual(package["publisher"], "T92T1914")
        self.assertEqual(package["version"], "0.2.1")
        self.assertEqual(package["engines"], {"vscode": "^1.100.0"})
        self.assertEqual(package["categories"], ["Themes"])
        self.assertEqual(package["license"], "MIT")
        self.assertEqual(package["contributes"], {"themes": [
            {"id": "clair-obscur-clair", "label": "Clair", "uiTheme": "vs", "path": "./themes/clair-color-theme.json"},
            {"id": "clair-obscur-obscur", "label": "Obscur", "uiTheme": "vs-dark", "path": "./themes/obscur-color-theme.json"},
        ]})
        # A theme must not become an extension-host program or an installation policy.
        for forbidden in ("main", "browser", "activationEvents", "dependencies", "extensionDependencies",
                          "extensionPack", "scripts", "enabledApiProposals"):
            self.assertNotIn(forbidden, package)

    def test_workbench_uses_exact_semantic_roles_in_important_user_surfaces(self):
        expected = {
            "foreground": "text", "focusBorder": "focus", "activityBar.background": "canvas",
            "sideBar.background": "panel", "sideBar.foreground": "text", "sideBar.border": "divider",
            "titleBar.activeBackground": "canvas", "titleBar.inactiveBackground": "control",
            "statusBar.background": "panel", "statusBar.foreground": "text",
            "editor.background": "code", "editor.foreground": "text",
            "editorCursor.foreground": "accent", "editorLineNumber.foreground": "muted",
            "editorError.foreground": "error", "editorWarning.foreground": "muted",
            "editorInfo.foreground": "disabled", "editorHint.foreground": "border",
            "editorSuggestWidget.background": "panel",
            "tab.activeBackground": "code", "tab.activeForeground": "text",
            "tab.inactiveBackground": "panel", "tab.inactiveForeground": "muted",
            "list.activeSelectionBackground": "selected", "list.activeSelectionForeground": "text",
            "list.hoverBackground": "hover", "list.hoverForeground": "text",
            "input.background": "control", "input.foreground": "text", "input.border": "border",
            "input.placeholderForeground": "muted", "button.background": "accent",
            "button.foreground": "on_accent", "button.secondaryBackground": "control",
            "button.secondaryForeground": "text", "panel.background": "canvas",
            "notifications.background": "panel", "notifications.foreground": "text",
        }
        for name in ("Clair", "Obscur"):
            theme = vscode.color_theme(name, self.document)
            self.assertEqual(set(theme), {"name", "colors", "tokenColors", "semanticHighlighting", "semanticTokenColors"})
            self.assertEqual(theme["name"], name)
            self.assertTrue(theme["semanticHighlighting"])
            for key, role in expected.items():
                self.assertEqual(theme["colors"][key], self.document["themes"][name][role], (name, key))
            self.assertGreaterEqual(len(theme["colors"]), len(expected))
            for color in theme["colors"].values():
                self.assertRegex(color, r"^#[0-9a-f]{6}(?:[0-9a-f]{2})?$")
            # Color data never changes the user's code font, size, geometry or settings.
            text = json.dumps(theme).lower()
            self.assertNotRegex(text, r"fontfamily|fontweight|fontsize|lineheight|letterspacing|configurationdefaults")

    def test_syntax_and_semantic_grammars_have_independent_expected_examples(self):
        for name in ("Clair", "Obscur"):
            palette = self.document["themes"][name]
            theme = vscode.color_theme(name, self.document)
            scopes = {scope: entry["settings"] for entry in theme["tokenColors"] for scope in entry["scope"]}
            # Lightness and font style carry the grammar: bold keywords, italic
            # muted comments, muted literals, underlined invalid code and links.
            for scope, role, style in (
                    ("comment", "muted", "italic"), ("keyword", "text", "bold"), ("storage", "text", "bold"),
                    ("keyword.operator", "text", ""), ("string", "muted", ""), ("constant.numeric", "muted", ""),
                    ("entity.name.function", "text", ""), ("entity.name.class", "text", ""),
                    ("variable", "text", ""), ("entity.name.tag", "text", "bold"), ("invalid", "error", "underline"),
                    ("invalid.deprecated", "muted", "strikethrough"), ("markup.heading", "text", "bold"),
                    ("markup.italic", "text", "italic"), ("markup.underline.link", "text", "underline"),
                    ("markup.quote", "muted", "italic"), ("markup.inserted", "text", ""),
                    ("markup.deleted", "muted", "")):
                self.assertEqual(scopes[scope], {"foreground": palette[role], "fontStyle": style}, (name, scope))
            semantic = theme["semanticTokenColors"]
            self.assertEqual(semantic["comment"], {"foreground": palette["muted"], "fontStyle": "italic"})
            self.assertEqual(semantic["keyword"], {"foreground": palette["text"], "fontStyle": "bold"})
            for selector, role in (("string", "muted"), ("number", "muted"), ("enumMember", "muted"),
                                   ("variable", "text"), ("class", "text"), ("method", "text"), ("parameter", "text")):
                self.assertEqual(semantic[selector], palette[role])
            self.assertEqual(len(scopes), sum(len(entry["scope"]) for entry in theme["tokenColors"]))
            for style in [entry["settings"]["fontStyle"] for entry in theme["tokenColors"]] + [
                    value["fontStyle"] for value in semantic.values() if isinstance(value, dict)]:
                self.assertIn(style, vscode.FONT_STYLES)

    def test_every_color_is_a_token_value_with_a_fixed_overlay_alpha(self):
        for name in ("Clair", "Obscur"):
            palette = {value.lower() for value in self.document["themes"][name].values()}
            theme = vscode.color_theme(name, self.document)
            colors = list(theme["colors"].items())
            colors += [(entry["name"], entry["settings"]["foreground"]) for entry in theme["tokenColors"]]
            colors += [(selector, value if isinstance(value, str) else value["foreground"])
                       for selector, value in theme["semanticTokenColors"].items()]
            for key, color in colors:
                with self.subTest(appearance=name, key=key):
                    self.assertIn(color[:7], palette)
                    if len(color) == 9:
                        self.assertIn(key, vscode.OVERLAY_TOKENS)
                        self.assertIn(color[7:], OVERLAY_ALPHAS)
                    else:
                        self.assertEqual(len(color), 7)
            for key in vscode.OVERLAY_TOKENS:
                self.assertEqual(len(theme["colors"][key]), 9, "Editor overlays preserve underlying decorations")

    def test_black_and_white_identity_has_no_hue_in_either_theme(self):
        for name in ("Clair", "Obscur"):
            theme = json.dumps(vscode.color_theme(name, self.document))
            for color in set(re.findall(r'"(#[0-9a-f]{6})(?:[0-9a-f]{2})?"', theme)):
                self.assertTrue(color[1:3] == color[3:5] == color[5:7], (name, color))

    def test_every_foreground_holds_its_floor_over_every_surface_it_sits_on(self):
        for name in ("Clair", "Obscur"):
            theme = vscode.color_theme(name, self.document)
            colors = theme["colors"]
            named = {key for key in colors if "foreground" in key.lower()} - DECORATIVE_FOREGROUNDS
            self.assertEqual(named - set(TEXT_SURFACES) - set(GRAPHIC_SURFACES), set(),
                             "Every foreground needs a recorded surface")
            for table, floor in ((TEXT_SURFACES, TEXT_FLOOR), (GRAPHIC_SURFACES, GRAPHIC_FLOOR)):
                for foreground, surfaces in table.items():
                    for background in surfaces:
                        with self.subTest(appearance=name, foreground=foreground, background=background):
                            ratio = contrast(colors[foreground], surface(colors, background))
                            self.assertGreaterEqual(ratio, floor)
            for foreground in text_foregrounds(theme):
                for background in CODE:
                    with self.subTest(appearance=name, syntax=foreground, background=background):
                        self.assertGreaterEqual(contrast(foreground, surface(colors, background)), TEXT_FLOOR)

    def test_lightness_orders_severity_change_and_selection(self):
        for name in ("Clair", "Obscur"):
            colors = vscode.color_theme(name, self.document)["colors"]
            base = colors["editor.background"]
            def strength(layers):
                return contrast(surface(colors, layers), base)
            # Errors carry the most ink. Clair's border and disabled grays are equal,
            # so info and hints differ only by the marks VS Code draws there.
            self.assertGreater(strength("editorError.foreground"), strength("editorWarning.foreground"))
            self.assertGreater(strength("editorWarning.foreground"), strength("editorInfo.foreground"))
            self.assertGreaterEqual(strength("editorInfo.foreground"), strength("editorHint.foreground"))
            self.assertGreater(strength(INSERTED[:1]), strength(REMOVED[:1]))
            self.assertGreater(strength(INSERTED), strength(INSERTED[:1]))
            self.assertGreater(strength(REMOVED), strength(REMOVED[:1]))
            # VS Code draws a wholly new or removed line with both layers.
            self.assertGreaterEqual(strength(INSERTED), strength(REMOVED), name)
            # The ruler and the minimap draw every change with one mark, so the
            # three kinds need three strengths.
            for added, deleted, modified in (
                    ("editorGutter.addedBackground", "editorGutter.deletedBackground", "editorGutter.modifiedBackground"),
                    ("editorOverviewRuler.addedForeground", "editorOverviewRuler.deletedForeground",
                     "editorOverviewRuler.modifiedForeground"),
                    ("minimapGutter.addedBackground", "minimapGutter.deletedBackground", "minimapGutter.modifiedBackground")):
                self.assertGreater(strength(added), strength(deleted), (name, added))
                self.assertGreater(strength(deleted), strength(modified), (name, deleted))
            # The selection is the strongest fill the stacks allow, and the
            # inactive selection stays as faint as an unfocused editor needs.
            self.assertGreaterEqual(strength("editor.selectionBackground"), 1.5, "Selection stays visible without hue")
            self.assertGreaterEqual(strength("editor.inactiveSelectionBackground"), 1.2)
            self.assertGreater(strength("editor.selectionBackground"), strength("editor.inactiveSelectionBackground"))
            self.assertGreater(strength("editor.findMatchBackground"), strength("editor.findMatchHighlightBackground"))
            # The current match is marked by its outline and full ink, not by a heavy fill.
            self.assertEqual(colors["editor.findMatchBorder"], colors["editorCursor.foreground"])
            self.assertEqual(colors["editor.findMatchForeground"], colors["editor.foreground"])
            self.assertEqual(colors["editor.findMatchHighlightForeground"], colors["editor.foreground"])

    def test_scope_resolution_keeps_punctuation_with_its_parent_and_word_operators_bold(self):
        def resolve(theme, scopes):
            # VS Code ranks a TextMate rule by the depth of the scope it matches,
            # then by the number of segments in its selector.
            best = None
            for entry in theme["tokenColors"]:
                for selector in entry["scope"]:
                    for depth in range(len(scopes) - 1, -1, -1):
                        if scopes[depth] == selector or scopes[depth].startswith(selector + "."):
                            rank = (depth, selector.count("."))
                            if best is None or rank > best[0]:
                                best = (rank, entry["settings"])
                            break
            return None if best is None else best[1]
        for name in ("Clair", "Obscur"):
            palette = self.document["themes"][name]
            theme = vscode.color_theme(name, self.document)
            for scopes, expected in (
                    (("source.js", "string.quoted.double.js", "punctuation.definition.string.begin.js"), ("muted", "")),
                    (("source.js", "comment.line.double-slash.js", "punctuation.definition.comment.js"),
                     ("muted", "italic")),
                    (("text.html.markdown", "markup.heading.markdown", "punctuation.definition.heading.markdown"),
                     ("text", "bold")),
                    (("text.html.markdown", "markup.bold.markdown", "punctuation.definition.bold.markdown"),
                     ("text", "bold")),
                    (("source.ts", "keyword.operator.new.ts"), ("text", "bold")),
                    (("source.ts", "keyword.operator.expression.typeof.ts"), ("text", "bold")),
                    (("source.python", "keyword.operator.logical.python"), ("text", "bold")),
                    (("source.ts", "keyword.control.flow.ts"), ("text", "bold")),
                    (("source.ts", "keyword.operator.arithmetic.ts"), ("text", "")),
                    (("source.ts", "meta.brace.round.ts"), None)):
                with self.subTest(appearance=name, scope=scopes[-1]):
                    settings = resolve(theme, scopes)
                    if expected is None:
                        self.assertIsNone(settings, "Plain punctuation takes editor.foreground")
                    else:
                        self.assertEqual(settings, {"foreground": palette[expected[0]], "fontStyle": expected[1]})

    def test_terminal_ansi_slots_stay_with_the_host(self):
        # Whether Obscur keeps gray ANSI slots is an open family decision.
        for name in ("Clair", "Obscur"):
            colors = vscode.color_theme(name, self.document)["colors"]
            self.assertEqual([key for key in colors if key.startswith("terminal")], [])

    def test_build_release_carries_the_same_extension_and_vsix_bytes(self):
        from themeforge.build import VSCODE_ARCHIVE, build_release
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "dist"
            manifest = build_release(ROOT / "tokens.json", output)
            standalone = vscode.render_vscode(self.document)
            for path in EXTENSION_FILES:
                self.assertEqual((output / "vscode" / path.split("/", 1)[1]).read_bytes(), standalone[path])
            self.assertEqual(VSCODE_ARCHIVE, "artifacts/" + ARCHIVE)
            self.assertEqual((output / VSCODE_ARCHIVE).read_bytes(), standalone[ARCHIVE])
            self.assertEqual(manifest["vscode_version"], "0.2.1")
            self.assertEqual(manifest["identity_tokens_sha256"], json.loads(standalone["manifest.json"])["tokens_sha256"])
            self.assertNotIn("vscode", {item["platform"] for item in manifest["downloads"]})

    def test_vsix_closed_inventory_xml_identity_assets_and_packaged_license(self):
        files = vscode.render_vscode(self.document)
        self.assertEqual(set(files), EXTENSION_FILES | {ARCHIVE, "manifest.json", "SHA256SUMS"})
        with zipfile.ZipFile(io.BytesIO(files[ARCHIVE])) as archive:
            self.assertEqual(set(archive.namelist()), EXTENSION_FILES | {"extension.vsixmanifest", "[Content_Types].xml"})
            self.assertIsNone(archive.testzip())
            for path in EXTENSION_FILES:
                self.assertEqual(archive.read(path), files[path])
            for info in archive.infolist():
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                self.assertNotIn("..", info.filename.split("/"))
            manifest = ET.fromstring(archive.read("extension.vsixmanifest"))
            self.assertEqual(manifest.tag, VSIX_NS + "PackageManifest")
            self.assertEqual(manifest.attrib, {"Version": "2.0.0"})
            identity = manifest.find(f"{VSIX_NS}Metadata/{VSIX_NS}Identity")
            self.assertEqual(identity.attrib, {"Language": "en-US", "Id": "clair-obscur", "Version": "0.2.1", "Publisher": "T92T1914"})
            target = manifest.find(f"{VSIX_NS}Installation/{VSIX_NS}InstallationTarget")
            self.assertEqual(target.attrib, {"Id": "Microsoft.VisualStudio.Code"})
            self.assertEqual(list(manifest.find(VSIX_NS + "Dependencies")), [])
            properties = manifest.findall(f"{VSIX_NS}Metadata/{VSIX_NS}Properties/{VSIX_NS}Property")
            self.assertIn({"Id": "Microsoft.VisualStudio.Code.Engine", "Value": "^1.100.0"}, [item.attrib for item in properties])
            assets = {item.attrib["Type"]: item.attrib for item in manifest.find(VSIX_NS + "Assets")}
            self.assertEqual(set(assets), {"Microsoft.VisualStudio.Code.Manifest", "Microsoft.VisualStudio.Services.Content.License"})
            self.assertEqual(assets["Microsoft.VisualStudio.Code.Manifest"]["Path"], "extension/package.json")
            self.assertEqual(assets["Microsoft.VisualStudio.Services.Content.License"]["Path"], "extension/LICENSE.txt")
            for item in assets.values():
                self.assertEqual(item["Addressable"], "true")
                self.assertIn(item["Path"], archive.namelist())
            types = ET.fromstring(archive.read("[Content_Types].xml"))
            self.assertEqual(types.tag, CONTENT_NS + "Types")
            self.assertEqual({item.get("Extension"): item.get("ContentType") for item in types},
                             {"json": "application/json", "vsixmanifest": "text/xml", "txt": "text/plain"})
        self.assertEqual(files["extension/LICENSE.txt"], (ROOT / "LICENSE").read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n").encode() + b"\n")

    def test_independent_manifest_and_checksums_cover_exact_output_bytes(self):
        files = vscode.render_vscode(self.document)
        manifest = json.loads(files["manifest.json"])
        self.assertEqual(manifest["generator"], "themeforge.vscode")
        self.assertEqual(manifest["version"], "0.2.1")
        self.assertEqual(manifest["token_version"], "1.0.0")
        self.assertEqual(manifest["archive"], ARCHIVE)
        self.assertEqual(manifest["extension_id"], "T92T1914.clair-obscur")
        self.assertEqual(manifest["native_acceptance"], "unverified")
        records = manifest["files"]
        self.assertEqual({record["path"] for record in records}, EXTENSION_FILES | {ARCHIVE})
        self.assertEqual(len(records), 5)
        for record in records:
            self.assertEqual(record["bytes"], len(files[record["path"]]))
            self.assertEqual(record["sha256"], hashlib.sha256(files[record["path"]]).hexdigest())
        expected = "".join(f"{hashlib.sha256(payload).hexdigest()}  {path}\n"
                           for path, payload in sorted(files.items()) if path != "SHA256SUMS")
        self.assertEqual(files["SHA256SUMS"], expected.encode("ascii"))
        for path, payload in files.items():
            if path.endswith(".json"):
                self.assertNotRegex(payload.decode(), r"https?://|file://|[A-Za-z]:[\\/]|fontFamily|configurationDefaults")

    def test_determinism_no_input_mutation_and_shared_token_changes(self):
        before = copy.deepcopy(self.document)
        reordered = dict(reversed(list(self.document.items())))
        reordered["themes"] = {name: dict(reversed(list(values.items())))
                               for name, values in reversed(list(self.document["themes"].items()))}
        original = vscode.render_vscode(self.document)
        self.assertEqual(vscode.render_vscode(reordered), original)
        self.assertEqual(self.document, before)
        changed = copy.deepcopy(self.document)
        changed["version"] = "2.3.4"
        changed["themes"]["Clair"]["canvas"] = "#f7f6f2"
        updated = vscode.render_vscode(changed)
        self.assertEqual(json.loads(updated["extension/themes/clair-color-theme.json"])["colors"]["activityBar.background"], "#f7f6f2")
        self.assertNotEqual(updated["extension/themes/clair-color-theme.json"], original["extension/themes/clair-color-theme.json"])
        self.assertEqual(updated["extension/themes/obscur-color-theme.json"], original["extension/themes/obscur-color-theme.json"])
        self.assertEqual(json.loads(updated["extension/package.json"])["version"], "0.2.1")
        self.assertEqual(json.loads(updated["manifest.json"])["token_version"], "2.3.4")

    def test_fresh_build_and_check_do_not_replace_any_existing_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "vscode"
            result = vscode.build_vscode(self.document, output)
            self.assertEqual(result["version"], "0.2.1")
            before = snapshot(output)
            self.assertEqual(before, vscode.render_vscode(self.document))
            vscode.build_vscode(self.document, output, check=True)
            self.assertEqual(snapshot(output), before)
            with self.assertRaisesRegex(ValueError, "new output directory"):
                vscode.build_vscode(self.document, output)
            self.assertEqual(snapshot(output), before)

    def test_changed_missing_extra_and_extra_empty_directory_fail_without_repair(self):
        for mutation in ("changed", "missing", "extra-file", "extra-dir", "manifest", "checksum"):
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "vscode"
                vscode.build_vscode(self.document, output)
                theme = output / "extension/themes/clair-color-theme.json"
                if mutation == "changed": theme.write_bytes(theme.read_bytes() + b" ")
                elif mutation == "missing": theme.unlink()
                elif mutation == "extra-file": (output / "keep.txt").write_bytes(b"preserve")
                elif mutation == "extra-dir": (output / "keep").mkdir()
                elif mutation == "manifest": (output / "manifest.json").write_bytes(b"{}\n")
                else: (output / "SHA256SUMS").write_bytes(b"\n")
                before = snapshot(output)
                with self.assertRaisesRegex(ValueError, "differs"):
                    vscode.build_vscode(self.document, output, check=True)
                self.assertEqual(snapshot(output), before)
                if mutation == "extra-dir": self.assertTrue((output / "keep").is_dir())

    def test_foreign_empty_and_file_outputs_are_preserved(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            for name in ("foreign", "empty"):
                output = base / name
                output.mkdir()
                if name == "foreign": (output / "keep.txt").write_bytes(b"exact bytes")
                before = snapshot(output)
                for check in (False, True):
                    with self.assertRaises(ValueError): vscode.build_vscode(self.document, output, check=check)
                    self.assertEqual(snapshot(output), before)
            output = base / "file"
            output.write_bytes(b"unchanged")
            with self.assertRaises(ValueError): vscode.build_vscode(self.document, output)
            self.assertEqual(output.read_bytes(), b"unchanged")

    def test_invalid_tokens_fail_before_creating_output(self):
        invalid = [None, [], {**self.document, "schema_version": True}, {**self.document, "version": None},
                   {**self.document, "themes": None}]
        missing = copy.deepcopy(self.document)
        del missing["themes"]["Clair"]["focus"]
        invalid.append(missing)
        bad_color = copy.deepcopy(self.document)
        bad_color["themes"]["Clair"]["accent"] = "url(https://invalid.example/)"
        invalid.append(bad_color)
        for document in invalid:
            with self.subTest(document=document), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "vscode"
                with self.assertRaises(ValueError): vscode.build_vscode(document, output)
                self.assertFalse(output.exists())
        with self.assertRaises(ValueError): vscode.color_theme("other", self.document)

    def test_root_managed_and_linked_destinations_are_refused(self):
        with tempfile.TemporaryDirectory() as temporary, patch.object(vscode, "ROOT", Path(temporary)):
            base = Path(temporary)
            for target in (base / "dist", base / "dist/vscode", Path(base.anchor)):
                with self.subTest(target=target), self.assertRaises(ValueError):
                    vscode.build_vscode(self.document, target)
            self.assertFalse((base / "dist").exists())
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            destination = base / "target"
            destination.mkdir()
            (destination / "keep.txt").write_bytes(b"unchanged")
            link = base / "link"
            try:
                link.symlink_to(destination, target_is_directory=True)
            except OSError as error:
                self.skipTest(f"Symlink fixture unavailable: {error}")
            with self.assertRaisesRegex(ValueError, "symlinks or reparse"):
                vscode.build_vscode(self.document, link / "vscode")
            self.assertEqual(snapshot(destination), {"keep.txt": b"unchanged"})

    def test_partial_write_failure_retains_evidence_and_refuses_replacement(self):
        original_open = Path.open
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "partial"
            failure = output / "extension/themes/obscur-color-theme.json"
            def open_with_failure(path, *args, **kwargs):
                if path == failure and args and args[0] == "xb":
                    raise OSError("retained simulated write interruption")
                return original_open(path, *args, **kwargs)
            with patch.object(Path, "open", open_with_failure):
                with self.assertRaisesRegex(OSError, "write interruption"):
                    vscode.build_vscode(self.document, output)
            before = snapshot(output)
            self.assertEqual(set(before), {"extension/package.json", "extension/LICENSE.txt", "extension/themes/clair-color-theme.json"})
            with self.assertRaisesRegex(ValueError, "new output directory"):
                vscode.build_vscode(self.document, output)
            with self.assertRaisesRegex(ValueError, "differs"):
                vscode.build_vscode(self.document, output, check=True)
            self.assertEqual(snapshot(output), before)

    def test_injected_directory_link_is_refused_after_reservation_and_before_writes(self):
        original_mkdir = Path.mkdir
        for stage in ("root-reserved", "directories-reserved"):
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as temporary:
                base = Path(temporary)
                output = base / "output"
                external = base / "external"
                external.mkdir()
                (external / "keep.txt").write_bytes(b"external marker must remain exact")
                injected = False
                def mkdir_with_injection(path, *args, **kwargs):
                    nonlocal injected
                    result = original_mkdir(path, *args, **kwargs)
                    inject_here = output if stage == "root-reserved" else output / "extension/themes"
                    if path == inject_here and not injected:
                        injected = True
                        if stage == "directories-reserved":
                            (output / "extension/themes").rmdir()
                            (output / "extension").rmdir()
                        link = output / "extension"
                        if os.name == "nt":
                            import _winapi
                            _winapi.CreateJunction(str(external), str(link))
                        else:
                            link.symlink_to(external, target_is_directory=True)
                    return result
                with patch.object(Path, "mkdir", mkdir_with_injection):
                    with self.assertRaisesRegex(ValueError, "symlinks or reparse"):
                        vscode.build_vscode(self.document, output)
                self.assertTrue(injected)
                self.assertTrue(output.is_dir(), "Failed partial output remains available")
                self.assertFalse((output / "manifest.json").exists())
                self.assertEqual(snapshot(external), {"keep.txt": b"external marker must remain exact"})

    def test_cli_output_required_and_missing_check_does_not_create_output(self):
        with self.assertRaises(SystemExit) as error: vscode.main([])
        self.assertEqual(error.exception.code, 2)
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "vscode"
            self.assertEqual(vscode.main(["--output", str(output)]), 0)
            self.assertEqual(vscode.main(["--output", str(output), "--check"]), 0)
            missing = Path(temporary) / "missing"
            with self.assertRaises(SystemExit) as error: vscode.main(["--output", str(missing), "--check"])
            self.assertEqual(error.exception.code, 1)
            self.assertFalse(missing.exists())


WEB_HOST = os.environ.get("VSCODE_WEB_HOST")
# One wrong value behind each surface the workbench check samples. A changed line sits
# under changed text, and the editor sits under every overlay, so those come second.
# The connected tabs of VS Code 1.151 draw the active tab in the editor's color.
OWN_KEYS = {
    "tab strip": {"editorGroupHeader.tabsBackground": "control"},
    "side bar": {"sideBar.background": "control"}, "selected file": {"list.inactiveSelectionBackground": "hover"},
    "activity bar": {"activityBar.background": "control"}, "title bar": {"titleBar.activeBackground": "control"},
    "status bar": {"statusBar.background": "control"}, "remote badge": {"statusBarItem.remoteBackground": "muted"},
    "selection": {"editor.selectionBackground": ("border", "40")},
    "cursor line": {"editor.lineHighlightBackground": ("hover", "66")},
    "changed text, new side": {"diffEditor.insertedTextBackground": ("text", "1a")}, "new line": {},
    "changed text, old side": {"diffEditor.removedTextBackground": ("divider", "59")}, "removed line": {},
}
SHARED_KEYS = {"Obscur": {"diffEditor.insertedLineBackground": ("text", "1a"), "diffEditor.removedLineBackground": ("divider", "40")},
               "Clair": {"editor.background": "control"}}
SWAPPED_KEYS = {"diffEditor.insertedLineBackground": ("divider", "26"), "diffEditor.removedLineBackground": ("text", "0d")}
DIFF = {"changed line, new side", "changed text, new side", "new line",
        "changed line, old side", "changed text, old side", "removed line"}


@unittest.skipUnless(WEB_HOST, "Set VSCODE_WEB_HOST to a folder with @vscode/test-web installed")
class WebWorkbenchTests(unittest.TestCase):
    """Headless captures of VS Code for the Web, not native acceptance."""

    def failures(self, plant=lambda name, theme, palette: None):
        document = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            extension = Path(temporary) / "extension"
            for name, payload in vscode.extension_files(document).items():
                if name.startswith("themes/"):
                    theme = json.loads(payload)
                    plant(theme["name"], theme, document["themes"][theme["name"]])
                    payload = json.dumps(theme).encode("utf-8")
                (extension / name).parent.mkdir(parents=True, exist_ok=True)
                (extension / name).write_bytes(payload)
            result = subprocess.run(
                ["node", str(ROOT / "tools" / "check_vscode_web.mjs"), "--host", WEB_HOST,
                 "--extension", str(extension), "--output", str(Path(temporary) / "captures")],
                capture_output=True, text=True, encoding="utf-8", timeout=240, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        report = result.stdout + result.stderr
        failed = set(re.findall(r"^FAIL (\w+) (.+?): expected", report, re.M))
        self.assertEqual(len(failed) + len(re.findall(r"^ok   ", report, re.M)), 44, report)
        self.assertEqual(result.returncode, 1 if failed else 0, report)
        return failed

    @staticmethod
    def paint(theme, palette, changes):
        for key, value in changes.items():
            role, alpha = value if isinstance(value, tuple) else (value, "")
            theme["colors"][key] = palette[role] + alpha

    def test_the_workbench_draws_the_tokens(self):
        self.assertEqual(self.failures(), set())

    def test_every_surface_fails_on_its_own_wrong_value(self):
        def plant(name, theme, palette):
            for changes in OWN_KEYS.values():
                self.paint(theme, palette, changes)
            # Swap the two text tiers and drop every weight and slant.
            swap = {palette["text"]: palette["muted"], palette["muted"]: palette["text"]}
            for rule in theme["tokenColors"]:
                rule["settings"] = {"foreground": swap[rule["settings"]["foreground"]], "fontStyle": ""}
            theme["semanticHighlighting"] = False
        syntax = {"comment", "keyword", "name", "number", "string"}
        self.assertEqual(self.failures(plant), {(name, surface) for name in SHARED_KEYS for surface in (*OWN_KEYS, *syntax)})

    def test_a_wrong_layer_fails_everything_drawn_over_it(self):
        failed = self.failures(lambda name, theme, palette: self.paint(theme, palette, SHARED_KEYS[name]))
        self.assertEqual(failed, {("Obscur", surface) for surface in DIFF} |
                         {("Clair", surface) for surface in DIFF | {"editor", "active tab", "selection", "cursor line"}})

    def test_swapped_diff_lines_fail_in_both_themes(self):
        # The two line colors are one or two steps apart, so rounding decides which side shows it.
        failed = self.failures(lambda name, theme, palette: self.paint(theme, palette, SWAPPED_KEYS))
        self.assertLessEqual({("Clair", "changed line, old side"), ("Obscur", "changed line, new side")}, failed)
        self.assertLessEqual({surface for _, surface in failed}, DIFF)


if __name__ == "__main__":
    unittest.main()
