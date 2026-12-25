"""Generate a separate declarative VS Code color-theme candidate and local VSIX."""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path, PurePosixPath
import xml.etree.ElementTree as ET
import zipfile

from .build import _checksum_bytes, _digest, _inventory, _json_bytes, _safe_destination, _zip_bytes
from .legal import license_text
from .tokens import validate, load


ROOT = Path(__file__).resolve().parents[1]
# The black and white identity drives this generator. 0.1.0 used tokens.json.
TOKENS = ROOT / "tokens-monochrome.json"
VERSION = "0.2.0"
ENGINE = "^1.100.0"
PUBLISHER = "T92T1914"
NAME = "clair-obscur"
ARCHIVE = f"Clair-Obscur-VSCode-{VERSION}.vsix"
VSIX_NAMESPACE = "http://schemas.microsoft.com/developer/vsx-schema/2011"
CONTENT_NAMESPACE = "http://schemas.openxmlformats.org/package/2006/content-types"
FONT_STYLES = frozenset({"", "bold", "italic", "underline", "strikethrough"})

# Theme colors leave layout, fonts, scaling, syntax grammars and settings with VS Code.
# With no hue, severity steps down by lightness: error at full ink, warning at
# muted, info at the disabled gray and hints at the border gray. Shapes the host
# draws, such as squiggles, badges, gutter bars and icons, carry the rest.
COLOR_TOKENS = {
    "foreground": "text", "descriptionForeground": "muted",
    "disabledForeground": "disabled", "errorForeground": "error", "focusBorder": "focus",
    "widget.border": "border", "textLink.foreground": "text", "textLink.activeForeground": "focus",
    "textCodeBlock.background": "code", "textBlockQuote.background": "panel",
    "textBlockQuote.border": "divider", "textSeparator.foreground": "divider",
    "activityBar.background": "canvas", "activityBar.foreground": "text",
    "activityBar.inactiveForeground": "muted", "activityBar.activeBorder": "accent",
    "activityBar.border": "divider", "activityBarBadge.background": "accent",
    "activityBarBadge.foreground": "on_accent",
    "sideBar.background": "panel", "sideBar.foreground": "text", "sideBar.border": "divider",
    "sideBarTitle.foreground": "text", "sideBarSectionHeader.background": "control",
    "sideBarSectionHeader.foreground": "text", "sideBarSectionHeader.border": "divider",
    "titleBar.activeBackground": "canvas", "titleBar.activeForeground": "text",
    "titleBar.inactiveBackground": "control", "titleBar.inactiveForeground": "muted",
    "titleBar.border": "divider", "statusBar.background": "panel", "statusBar.foreground": "text",
    "statusBar.border": "divider", "statusBar.noFolderBackground": "panel",
    "statusBar.noFolderForeground": "text", "statusBar.debuggingBackground": "accent",
    "statusBar.debuggingForeground": "on_accent", "statusBarItem.remoteBackground": "accent",
    "statusBarItem.remoteForeground": "on_accent", "statusBarItem.errorBackground": "error",
    "statusBarItem.errorForeground": "on_accent", "statusBarItem.warningBackground": "control",
    "statusBarItem.warningForeground": "text",
    "editorGroup.border": "divider", "editorGroupHeader.tabsBackground": "panel",
    "tab.activeBackground": "code", "tab.activeForeground": "text",
    "tab.inactiveBackground": "panel", "tab.inactiveForeground": "muted",
    "tab.border": "divider", "tab.activeBorderTop": "focus",
    "editor.background": "code", "editor.foreground": "text", "editorCursor.foreground": "accent",
    "editorLineNumber.foreground": "muted", "editorLineNumber.activeForeground": "text",
    "editorGutter.background": "code", "editorWhitespace.foreground": "divider",
    "editorIndentGuide.background1": "divider", "editorIndentGuide.activeBackground1": "border",
    "editorLink.activeForeground": "text", "editorBracketMatch.border": "border",
    # Search hits draw their code in full ink, so muted code never sits on a
    # stack of find layers. The current match also takes a solid outline.
    "editor.findMatchForeground": "text", "editor.findMatchHighlightForeground": "text",
    "editor.findMatchBorder": "focus", "editor.findMatchHighlightBorder": "border",
    # Occurrences of the word under the cursor sit under a selection, so their
    # fills stay faint and outlines mark them. Writes outline in muted ink.
    "editor.wordHighlightBorder": "border", "editor.wordHighlightStrongBorder": "muted",
    "editor.wordHighlightTextBorder": "border", "editorUnicodeHighlight.border": "border",
    "minimap.findMatchHighlight": "text", "minimap.selectionHighlight": "border",
    "minimap.selectionOccurrenceHighlight": "border", "textPreformat.foreground": "text",
    "editorOverviewRuler.findMatchForeground": "text",
    "editorOverviewRuler.selectionHighlightForeground": "border",
    "editorOverviewRuler.wordHighlightForeground": "border",
    "editorOverviewRuler.wordHighlightStrongForeground": "muted",
    "editorOverviewRuler.bracketMatchForeground": "border",
    "editorOverviewRuler.rangeHighlightForeground": "border",
    "debugIcon.breakpointForeground": "error", "debugIcon.breakpointDisabledForeground": "disabled",
    "debugIcon.breakpointUnverifiedForeground": "border",
    "debugIcon.breakpointCurrentStackframeForeground": "text",
    "debugIcon.breakpointStackframeForeground": "muted",
    "peekView.border": "border", "peekViewEditor.background": "code",
    "peekViewEditorGutter.background": "code", "peekViewResult.background": "panel",
    "peekViewResult.fileForeground": "text", "peekViewResult.lineForeground": "muted",
    "peekViewResult.selectionBackground": "selected", "peekViewResult.selectionForeground": "text",
    "peekViewTitle.background": "panel", "peekViewTitleLabel.foreground": "text",
    "peekViewTitleDescription.foreground": "muted",
    "editorError.foreground": "error", "editorWarning.foreground": "muted",
    "editorInfo.foreground": "disabled", "editorHint.foreground": "border",
    "problemsErrorIcon.foreground": "error", "problemsWarningIcon.foreground": "muted",
    "problemsInfoIcon.foreground": "disabled", "notificationsErrorIcon.foreground": "error",
    "notificationsWarningIcon.foreground": "muted", "notificationsInfoIcon.foreground": "disabled",
    "editorOverviewRuler.errorForeground": "error", "editorOverviewRuler.warningForeground": "muted",
    "editorOverviewRuler.infoForeground": "disabled", "minimap.errorHighlight": "error",
    "minimap.warningHighlight": "muted", "minimap.infoHighlight": "disabled",
    "editorMarkerNavigationError.background": "error",
    "editorMarkerNavigationWarning.background": "muted",
    "editorMarkerNavigationInfo.background": "disabled",
    "editorLightBulb.foreground": "text", "editorLightBulbAutoFix.foreground": "text",
    "editorWidget.background": "panel", "editorWidget.foreground": "text",
    "editorWidget.border": "border", "editorSuggestWidget.background": "panel",
    "editorSuggestWidget.foreground": "text", "editorSuggestWidget.border": "border",
    "editorSuggestWidget.selectedBackground": "selected", "editorSuggestWidget.highlightForeground": "accent",
    "list.activeSelectionBackground": "selected", "list.activeSelectionForeground": "text",
    "list.inactiveSelectionBackground": "control", "list.inactiveSelectionForeground": "text",
    "list.focusBackground": "selected", "list.focusForeground": "text", "list.focusOutline": "focus",
    "list.hoverBackground": "hover", "list.hoverForeground": "text", "list.highlightForeground": "accent",
    "list.errorForeground": "error", "list.warningForeground": "muted",
    "gitDecoration.addedResourceForeground": "text", "gitDecoration.modifiedResourceForeground": "text",
    "gitDecoration.renamedResourceForeground": "text", "gitDecoration.untrackedResourceForeground": "text",
    "gitDecoration.stageModifiedResourceForeground": "text",
    "gitDecoration.conflictingResourceForeground": "error",
    "gitDecoration.deletedResourceForeground": "muted", "gitDecoration.stageDeletedResourceForeground": "muted",
    "gitDecoration.ignoredResourceForeground": "muted", "gitDecoration.submoduleResourceForeground": "muted",
    # Added, deleted and modified take three distinct strengths, because the
    # overview ruler and the minimap draw all three with the same mark.
    "editorGutter.addedBackground": "text", "editorGutter.modifiedBackground": "border",
    "editorGutter.deletedBackground": "muted", "editorOverviewRuler.addedForeground": "text",
    "editorOverviewRuler.modifiedForeground": "border", "editorOverviewRuler.deletedForeground": "muted",
    "minimapGutter.addedBackground": "text", "minimapGutter.modifiedBackground": "border",
    "minimapGutter.deletedBackground": "muted", "diffEditorOverview.insertedForeground": "text",
    "diffEditorOverview.removedForeground": "border",
    "input.background": "control", "input.foreground": "text", "input.border": "border",
    "input.placeholderForeground": "muted", "inputOption.activeBackground": "selected",
    "inputOption.activeForeground": "text", "inputOption.activeBorder": "focus",
    "inputValidation.errorBackground": "panel", "inputValidation.errorForeground": "text",
    "inputValidation.errorBorder": "error", "inputValidation.warningBackground": "panel",
    "inputValidation.warningForeground": "text", "inputValidation.warningBorder": "muted",
    "inputValidation.infoBackground": "panel", "inputValidation.infoForeground": "text",
    "inputValidation.infoBorder": "disabled", "dropdown.background": "control",
    "dropdown.foreground": "text", "dropdown.border": "border",
    "button.background": "accent", "button.foreground": "on_accent", "button.hoverBackground": "focus",
    "button.secondaryBackground": "control", "button.secondaryForeground": "text",
    "button.secondaryHoverBackground": "hover", "badge.background": "accent", "badge.foreground": "on_accent",
    "panel.background": "canvas", "panel.border": "divider", "panelTitle.activeForeground": "text",
    "panelTitle.inactiveForeground": "muted", "panelTitle.activeBorder": "focus",
    "notificationCenterHeader.background": "control", "notifications.background": "panel",
    "notifications.foreground": "text", "notifications.border": "border",
    "quickInput.background": "panel", "quickInput.foreground": "text",
    "quickInputList.focusBackground": "selected", "quickInputList.focusForeground": "text",
    "pickerGroup.foreground": "muted", "pickerGroup.border": "divider",
    "progressBar.background": "accent",
}
# Nested brackets alternate full ink and muted ink instead of six hues.
COLOR_TOKENS.update({f"editorBracketHighlight.foreground{level}": ("text", "muted")[(level - 1) % 2]
                     for level in range(1, 7)})
COLOR_TOKENS["editorBracketHighlight.unexpectedBracket.foreground"] = "error"
# Symbol kinds keep their distinct icon shapes in one gray.
SYMBOL_KINDS = (
    "array", "boolean", "class", "color", "constant", "constructor", "enumerator", "enumeratorMember",
    "event", "field", "file", "folder", "function", "interface", "key", "keyword", "method", "module",
    "namespace", "null", "number", "object", "operator", "package", "property", "reference", "snippet",
    "string", "struct", "text", "typeParameter", "unit", "variable",
)
COLOR_TOKENS.update({f"symbolIcon.{kind}Foreground": "muted" for kind in SYMBOL_KINDS})

# Transparent layers retain host decorations instead of painting opaque rectangles.
# Each one is a token color with a fixed alpha. VS Code stacks them, for example
# a selection inside inserted diff text, so each stays light enough that muted
# code keeps 4.5:1 over the stacks the tests list. Outlines and full ink carry
# what a stronger fill would have. The inserted line layer carries more ink than the
# removed one. With the text layer on top the order turns, as wholly new and wholly
# removed lines show.
OVERLAY_TOKENS = {
    "editor.selectionBackground": ("border", "4d"),
    "editor.inactiveSelectionBackground": ("border", "26"),
    "editor.selectionHighlightBackground": ("border", "1a"),
    "editor.findMatchBackground": ("text", "1a"),
    "editor.findMatchHighlightBackground": ("text", "0d"),
    "editor.findRangeHighlightBackground": ("hover", "80"),
    "editor.lineHighlightBackground": ("hover", "80"),
    "editor.rangeHighlightBackground": ("hover", "80"),
    "editor.hoverHighlightBackground": ("border", "0d"),
    "editor.wordHighlightBackground": ("border", "0d"),
    "editor.wordHighlightStrongBackground": ("border", "14"),
    "editor.wordHighlightTextBackground": ("border", "0d"),
    "editor.symbolHighlightBackground": ("border", "0d"),
    "editor.stackFrameHighlightBackground": ("border", "1a"),
    "editor.focusedStackFrameHighlightBackground": ("border", "26"),
    "editorBracketMatch.background": ("border", "0d"),
    "diffEditor.insertedLineBackground": ("text", "0d"),
    "diffEditor.insertedTextBackground": ("text", "0d"),
    "diffEditor.removedLineBackground": ("divider", "26"),
    "diffEditor.removedTextBackground": ("divider", "40"),
    "peekViewEditor.matchHighlightBackground": ("text", "1a"),
    "peekViewResult.matchHighlightBackground": ("text", "1a"),
}

# Each rule names a role and a font style. Bold keywords and italic comments
# follow the convention printed code used before color.
SYNTAX_TOKENS = (
    ("Comments", ("comment", "punctuation.definition.comment"), "muted", "italic"),
    ("Keywords", ("keyword", "storage", "keyword.control"), "text", "bold"),
    # Symbolic operators drop the keyword weight. Punctuation has no rule, so
    # quote marks, comment marks and Markdown marks take their parent's style.
    ("Operators", ("keyword.operator",), "text", ""),
    ("Word operators", ("keyword.operator.new", "keyword.operator.expression", "keyword.operator.word",
                        "keyword.operator.sizeof", "keyword.operator.logical.python"), "text", "bold"),
    ("Strings", ("string", "string.regexp", "constant.character.escape"), "muted", ""),
    ("Constants", ("constant.numeric", "constant.language", "constant.character", "constant.other"), "muted", ""),
    ("Functions", ("entity.name.function", "support.function"), "text", ""),
    ("Types", ("entity.name.type", "entity.name.class", "support.type", "support.class"), "text", ""),
    ("Variables", ("variable", "variable.parameter", "support.variable"), "text", ""),
    ("Tags", ("entity.name.tag",), "text", "bold"),
    ("Attributes", ("entity.other.attribute-name",), "text", ""),
    ("Invalid", ("invalid", "invalid.illegal"), "error", "underline"),
    ("Deprecated", ("invalid.deprecated",), "muted", "strikethrough"),
    ("Headings", ("markup.heading", "entity.name.section"), "text", "bold"),
    ("Bold", ("markup.bold",), "text", "bold"),
    ("Italic", ("markup.italic",), "text", "italic"),
    ("Strikethrough", ("markup.strikethrough",), "muted", "strikethrough"),
    ("Links", ("markup.underline.link", "string.other.link"), "text", "underline"),
    ("Quotes", ("markup.quote",), "muted", "italic"),
    ("Inline code", ("markup.inline.raw",), "muted", ""),
    ("Inserted", ("markup.inserted",), "text", ""),
    ("Deleted", ("markup.deleted",), "muted", ""),
    ("Changed", ("markup.changed",), "text", "italic"),
)
SEMANTIC_TOKENS = {
    "namespace": ("text", None), "class": ("text", None), "enum": ("text", None),
    "interface": ("text", None), "struct": ("text", None), "type": ("text", None),
    "typeParameter": ("text", None), "parameter": ("text", None), "variable": ("text", None),
    "property": ("text", None), "enumMember": ("muted", None), "event": ("text", None),
    "function": ("text", None), "method": ("text", None), "macro": ("text", None),
    "label": ("text", None), "comment": ("muted", "italic"), "string": ("muted", None),
    "keyword": ("text", "bold"), "number": ("muted", None), "regexp": ("muted", None),
    "operator": ("text", None), "decorator": ("text", None),
}


def _validated(document: dict) -> None:
    if not isinstance(document, dict) or type(document.get("schema_version")) is not int:
        raise ValueError("Expected a token document with an integer schema version")
    try:
        validate(document)
    except (TypeError, AttributeError) as error:
        raise ValueError("Malformed token document") from error


def extension_manifest() -> dict:
    return {
        "name": NAME, "displayName": "Clair and Obscur", "publisher": PUBLISHER,
        "version": VERSION, "description": "Black and white light and dark colors for VS Code. Fonts and settings remain host controlled.",
        "engines": {"vscode": ENGINE}, "categories": ["Themes"], "license": "MIT",
        "contributes": {"themes": [
            {"id": "clair-obscur-clair", "label": "Clair", "uiTheme": "vs", "path": "./themes/clair-color-theme.json"},
            {"id": "clair-obscur-obscur", "label": "Obscur", "uiTheme": "vs-dark", "path": "./themes/obscur-color-theme.json"},
        ]},
    }


def color_theme(name: str, document: dict) -> dict:
    _validated(document)
    if name not in ("Clair", "Obscur"):
        raise ValueError("Theme name must be Clair or Obscur")
    palette = document["themes"][name]
    colors = {key: palette[role].lower() for key, role in COLOR_TOKENS.items()}
    colors.update({key: palette[role].lower() + alpha for key, (role, alpha) in OVERLAY_TOKENS.items()})

    def semantic(role: str, style: str | None) -> str | dict:
        color = palette[role].lower()
        return color if style is None else {"foreground": color, "fontStyle": style}

    return {
        "name": name, "colors": colors,
        "tokenColors": [{"name": label, "scope": list(scopes),
                         "settings": {"foreground": palette[role].lower(), "fontStyle": style}}
                        for label, scopes, role, style in SYNTAX_TOKENS],
        "semanticHighlighting": True,
        "semanticTokenColors": {selector: semantic(role, style) for selector, (role, style) in SEMANTIC_TOKENS.items()},
    }


def _xml(element: ET.Element) -> bytes:
    ET.indent(element, space="  ")
    return ET.tostring(element, encoding="utf-8", xml_declaration=True) + b"\n"


def _vsix_manifest() -> bytes:
    # The container follows microsoft/vscode-vsce's public package.ts format.
    package = ET.Element("PackageManifest", {"Version": "2.0.0", "xmlns": VSIX_NAMESPACE})
    metadata = ET.SubElement(package, "Metadata")
    ET.SubElement(metadata, "Identity", {"Language": "en-US", "Id": NAME, "Version": VERSION, "Publisher": PUBLISHER})
    ET.SubElement(metadata, "DisplayName").text = "Clair and Obscur"
    ET.SubElement(metadata, "Description", {"{http://www.w3.org/XML/1998/namespace}space": "preserve"}).text = extension_manifest()["description"]
    ET.SubElement(metadata, "Categories").text = "Themes"
    properties = ET.SubElement(metadata, "Properties")
    ET.SubElement(properties, "Property", {"Id": "Microsoft.VisualStudio.Code.Engine", "Value": ENGINE})
    installation = ET.SubElement(package, "Installation")
    ET.SubElement(installation, "InstallationTarget", {"Id": "Microsoft.VisualStudio.Code"})
    ET.SubElement(package, "Dependencies")
    assets = ET.SubElement(package, "Assets")
    ET.SubElement(assets, "Asset", {"Type": "Microsoft.VisualStudio.Code.Manifest", "Path": "extension/package.json", "Addressable": "true"})
    ET.SubElement(assets, "Asset", {"Type": "Microsoft.VisualStudio.Services.Content.License", "Path": "extension/LICENSE.txt", "Addressable": "true"})
    return _xml(package)


def _content_types() -> bytes:
    types = ET.Element("Types", {"xmlns": CONTENT_NAMESPACE})
    for ending, content_type in (("json", "application/json"), ("vsixmanifest", "text/xml"), ("txt", "text/plain")):
        ET.SubElement(types, "Default", {"Extension": ending, "ContentType": content_type})
    return _xml(types)


def _vsix_bytes(extension: dict[str, bytes]) -> bytes:
    # Preserve the desktop ZIP path policy. VSIX adds one fixed bracketed member
    # required by its container format, never an arbitrary caller-supplied name.
    ordinary = {**extension, "extension.vsixmanifest": _vsix_manifest()}
    buffer = io.BytesIO(_zip_bytes(ordinary))
    with zipfile.ZipFile(buffer, "a", compression=zipfile.ZIP_STORED) as archive:
        info = zipfile.ZipInfo("[Content_Types].xml", date_time=(1980, 1, 1, 0, 0, 0))
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        info.compress_type = zipfile.ZIP_STORED
        archive.writestr(info, _content_types())
    return buffer.getvalue()


def extension_files(document: dict) -> dict[str, bytes]:
    """Return the unpacked extension members, keyed by their path inside the extension."""
    _validated(document)
    files = {"package.json": _json_bytes(extension_manifest()),
             "LICENSE.txt": license_text().encode("utf-8")}
    for name in ("Clair", "Obscur"):
        files[f"themes/{name.lower()}-color-theme.json"] = _json_bytes(color_theme(name, document))
    return files


def vsix_bytes(extension: dict[str, bytes]) -> bytes:
    """Package unpacked extension members into the deterministic local VSIX."""
    return _vsix_bytes({f"extension/{path}": payload for path, payload in extension.items()})


def render_vscode(document: dict) -> dict[str, bytes]:
    """Return a paired extension, deterministic VSIX and independent identities."""
    extension = extension_files(document)
    files = {f"extension/{path}": payload for path, payload in extension.items()}
    files[ARCHIVE] = vsix_bytes(extension)
    manifest = {
        "schema_version": 1, "generator": "themeforge.vscode", "version": VERSION,
        "token_schema": document["schema_version"], "token_version": document["version"],
        "tokens_sha256": _digest(_json_bytes(document)),
        "extension_id": f"{PUBLISHER}.{NAME}", "engine": ENGINE, "archive": ARCHIVE,
        "packaging": "Deterministic local VSIX container; not a vsce execution or Marketplace submission",
        "scope": "Declarative workbench, TextMate and semantic colors and font styles. No font family, size or configuration changes",
        "native_acceptance": "unverified",
        "files": [{"path": path, "bytes": len(payload), "sha256": _digest(payload)}
                  for path, payload in sorted(files.items())],
    }
    files["manifest.json"] = _json_bytes(manifest)
    files["SHA256SUMS"] = _checksum_bytes(files)
    return files


def _safe_output(path: Path) -> Path:
    path = _safe_destination(path)
    if path == ROOT / "dist" or ROOT / "dist" in path.parents:
        raise ValueError("VS Code output must stay outside managed desktop dist")
    return path


def build_vscode(document: dict, output: Path, *, check: bool = False) -> dict:
    """Create a new independent tree, or compare exact existing output without repair."""
    files = render_vscode(document)
    output = _safe_output(Path(output))
    expected_directories = {str(parent) for name in files for parent in PurePosixPath(name).parents if str(parent) != "."}
    if check:
        if not output.is_dir():
            raise ValueError("VS Code check requires an existing generated output directory")
        actual, directories = _inventory(output)
        if actual != files or {directory.relative_to(output).as_posix() for directory in directories} != expected_directories:
            raise ValueError("VS Code output differs: changed, missing or extra entries")
    else:
        if output.exists():
            raise ValueError("VS Code generation requires a new output directory; existing entries are preserved")
        output.parent.mkdir(parents=True, exist_ok=True)
        output = _safe_output(output)
        output.mkdir(exist_ok=False)
        # Reserve every expected directory exclusively. Do not adopt a subtree
        # inserted between the root reservation and its first write.
        for name in sorted(expected_directories, key=lambda name: (len(PurePosixPath(name).parts), name)):
            directory = _safe_destination(output / name)
            directory.mkdir(exist_ok=False)
        for name, payload in files.items():
            target = _safe_destination(output / name)
            # A failed exclusive write retains the incomplete output as evidence.
            with target.open("xb") as stream:
                stream.write(payload)
    return json.loads(files["manifest.json"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokens", type=Path, default=TOKENS)
    parser.add_argument("--output", type=Path, required=True, help="A new directory outside managed desktop dist")
    parser.add_argument("--check", action="store_true", help="Compare exact generated output without writing")
    args = parser.parse_args(argv)
    try:
        manifest = build_vscode(load(args.tokens), args.output, check=args.check)
    except (OSError, ValueError, TypeError, AttributeError) as error:
        parser.exit(1, f"VS Code generation: {error}\n")
    print(f'{"Verified" if args.check else "Generated"} paired VS Code {manifest["version"]} candidate; native acceptance unverified')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
