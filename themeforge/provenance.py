"""Trace every color in the built theme packages to a design token.

The trace compares two builds of the same packages. One is the release build.
The other is built from marked token files, where every role of every identity
and appearance holds a color found nowhere else. A place that shows a mark in
the second build is fed by that role, so in the release build it must hold the
value the design token resolver gives for the same role. A place that shows the
same color in both builds is fed by no token, and it is a problem unless
``OWN_COLORS`` lists it.

The readers fail closed. A file, JSON field, color value or PNG chunk without a
rule here is a problem. Fields and CSS text that hold no color must match
between the two builds. Digest records differ between them and are only
searched for hex colors.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Callable, Iterator, Mapping
import copy
from dataclasses import dataclass, field
import io
import json
import re
import struct
import xml.etree.ElementTree as ET
import zipfile
import zlib

from . import dtcg
from .legal import license_text
from .opera_gx import hsl_hint
from .terminal import FRAGMENT
from .tokens import ROLES, rgb

Channels = tuple[int, int, int]
Origin = tuple[str, str, str]  # Identity, appearance and role.

# Places where a package sets its own color, with no token behind it. The light
# base hint of Opera GX was measured in the browser. The unit test holds its value.
OWN_COLORS = {
    "opera-gx/manifest.json": {"mod/payload/theme/light/gx_secondary_base"},
}


class Unreadable(ValueError):
    """Part of a package that no rule here covers."""


@dataclass(frozen=True)
class Entry:
    """One place in a package. Its kind says what the value holds.

    ``color`` holds channels, ``hint`` holds hue, saturation and lightness,
    ``system`` holds a CSS system color, ``mode`` holds light or dark and
    ``plain`` holds text without a color.
    """
    slot: str
    kind: str
    value: tuple
    alpha: str = ""


@dataclass
class PackageTrace:
    name: str
    identities: set[str] = field(default_factory=set)
    traced: int = 0
    translucent: int = 0
    derived: dict[str, str] = field(default_factory=dict)
    own: dict[str, str] = field(default_factory=dict)
    system: int = 0
    problems: list[str] = field(default_factory=list)

    def line(self) -> str:
        return (f"{self.name}: identity {' and '.join(sorted(self.identities)) or 'none'}, "
                f"{self.traced} traced ({self.translucent} with a fixed alpha), {len(self.derived)} derived, "
                f"{len(self.own)} own, {self.system} system, {len(self.problems)} unmapped")


def _hint(color: str) -> tuple:
    hint = hsl_hint(color)
    return hint["h"], hint["s"], hint["l"]


def marked_documents(colored: dict, monochrome: dict) -> tuple[dict[str, dict], dict[Channels, Origin]]:
    """Return both token documents with a unique color in every role, and what each mark stands for.

    Only the blue channel moves, because it adds least to luminance and the
    contrast rules of the builders still have to hold. No mark shares its Opera
    GX hint with a real token value or another mark, so no two are equal either.
    """
    documents = {"colored": copy.deepcopy(colored), "monochrome": copy.deepcopy(monochrome)}
    real = {value.lower() for document in documents.values()
            for theme in document["themes"].values() for value in theme.values()}
    hints = {_hint(value) for value in real}
    marks: dict[Channels, Origin] = {}
    for identity, document in documents.items():
        for appearance, theme in dtcg.APPEARANCES.items():
            for role in sorted(ROLES):
                red, green, blue = rgb(document["themes"][theme][role])
                for candidate in sorted(range(256), key=lambda value: (abs(value - blue), value)):
                    mark = f"#{red:02x}{green:02x}{candidate:02x}"
                    if _hint(mark) not in hints:
                        break
                else:
                    raise ValueError(f"No free mark for {identity} {appearance} {role}")
                hints.add(_hint(mark))
                marks[rgb(mark)] = (identity, appearance, role)
                document["themes"][theme][role] = mark
    return documents, marks


# Readers. Each returns the entries of one file in file order.

_COLOR_LITERAL = re.compile(r"#[0-9A-Fa-f]{3,8}(?![0-9A-Za-z])")


def _no_other_literals(text: str, expected: int) -> None:
    """Count hex colors in the raw text, comments included, as a second look at the reader."""
    found = len(_COLOR_LITERAL.findall(text))
    if found != expected:
        raise Unreadable(f"the text holds {found} hex colors and the reader found {expected}")


def _hex_entry(slot: str, value: str) -> Entry:
    if not re.fullmatch(r"#[0-9a-f]{6}", value):
        raise Unreadable(f"{slot} holds {value!r}, not a six digit hex color")
    return Entry(slot, "color", rgb(value))


def _hex_alpha_entry(slot: str, value: str) -> Entry:
    match = re.fullmatch(r"(#[0-9a-f]{6})([0-9a-f]{2})", value)
    return Entry(slot, "color", rgb(match[1]), match[2]) if match else _hex_entry(slot, value)


def _channel_entry(slot: str, value: list) -> Entry:
    if len(value) != 3 or any(type(part) is not int or not 0 <= part <= 255 for part in value):
        raise Unreadable(f"{slot} holds {value!r}, not three channels")
    return Entry(slot, "color", tuple(value))


def _hint_entry(slot: str, value: dict) -> Entry:
    if set(value) != {"h", "s", "l"} or any(type(part) is not int for part in value.values()):
        raise Unreadable(f"{slot} holds {value!r}, not a hue, saturation and lightness hint")
    return Entry(slot, "hint", (value["h"], value["s"], value["l"]))


def _json_reader(plain: str, colors: str = r"(?!)", unit: type = str,
                 entry: Callable[..., Entry] = _hex_entry) -> Callable[[bytes], list[Entry]]:
    """Read ``unit`` values at the ``colors`` paths. Every other leaf must sit at a ``plain`` path."""
    def unique(pairs: list) -> dict:
        if len({key for key, _ in pairs}) != len(pairs):
            raise Unreadable("a JSON object repeats a key")
        if any("/" in key for key, _ in pairs):
            raise Unreadable("a JSON key holds a slash and could pass for another path")
        return dict(pairs)

    def read(payload: bytes) -> list[Entry]:
        entries: list[Entry] = []

        def walk(node: object, path: str) -> None:
            if isinstance(node, unit) and re.fullmatch(colors, path):
                entries.append(entry(path, node))
            elif isinstance(node, (dict, list)) and node:
                for key, value in node.items() if isinstance(node, dict) else enumerate(node):
                    walk(value, f"{path}/{key}" if path else str(key))
            elif re.fullmatch(plain, path):
                entries.append(Entry(path, "plain", (repr(node),)))
            else:
                raise Unreadable(f"{path or 'the document'} is not a known field")

        text = payload.decode("utf-8")
        walk(json.loads(text, object_pairs_hook=unique), "")
        _no_other_literals(text, sum(entry.kind == "color" for entry in entries) if unit is str else 0)
        return entries
    return read


_FORCED_COLORS = "@media (forced-colors: active)"
_CSS_CONDITIONS = {_FORCED_COLORS, "@media (prefers-reduced-motion: reduce)"}
# These properties hold no color. Every other property must hold exactly one.
_CSS_PLAIN = re.compile(r"font-(family|weight|style|display|optical-sizing|synthesis)|src|letter-spacing"
                        r"|outline-offset|transition|color-scheme"
                        r"|--font-(primary|display|headline|weight-(normal|medium|semibold|bold))")
_SYSTEM_COLORS = frozenset({"Canvas", "CanvasText", "ButtonFace", "ButtonText", "LinkText",
                            "Highlight", "HighlightText", "GrayText"})


def _css_declarations(text: str) -> Iterator[tuple[tuple[str, ...], str, str]]:
    """Yield the enclosing rules, property and value of every declaration.

    Control characters, escapes, ``url()`` and text outside ASCII are refused.
    Some of them make a browser read quotes and comment marks in another way.
    """
    if re.search(r"[^\n\x20-\x7e]|\\|url\(", text, re.IGNORECASE):
        raise Unreadable("the style sheet holds an escape, a url or a character outside plain ASCII")
    bare = re.sub(r'/\*.*?\*/|"[^"\\\n]*"|\'[^\'\\\n]*\'',
                  lambda part: " " if part[0].startswith("/*") else "''", text, flags=re.DOTALL)
    if "/*" in bare or re.search("[\"']", bare.replace("''", "")):
        raise Unreadable("the style sheet holds an open comment or string")
    rules: list[str] = []
    end = 0
    for match in re.finditer(r"([^{};]*)([{};])", bare):
        end = match.end()
        head = " ".join(match[1].split())
        if head.count("(") != head.count(")") or head.count("[") != head.count("]"):
            raise Unreadable(f"{head!r} leaves a bracket open")
        if match[2] == "{":
            # A plain rule may sit at the top or directly inside one known condition.
            inside = len(rules) == 1 and rules[0] in _CSS_CONDITIONS and not head.startswith("@")
            top = not rules and (not head.startswith("@") or head in _CSS_CONDITIONS or head == "@font-face")
            if not (inside or top):
                raise Unreadable(f"no rule covers the block {head!r}")
            rules.append(head)
            continue
        if head:
            name, colon, value = head.partition(":")
            if not rules or rules[-1] in _CSS_CONDITIONS or not colon:
                raise Unreadable(f"no rule covers the statement {head!r}")
            yield tuple(rules), name.strip(), value.strip()
        if match[2] == "}":
            if not rules:
                raise Unreadable("a block closes that never opened")
            rules.pop()
    if rules or bare[end:].strip():
        raise Unreadable("the style sheet ends inside a block or statement")


def _css_entries(payload: bytes) -> list[Entry]:
    """Read the one color of every declaration and follow its variables inside the file."""
    text = payload.decode("utf-8")
    declarations = [(rules, name, re.sub(r"\s*!important\Z", "", value))
                    for rules, name, value in _css_declarations(text)]
    definitions: dict[str, list[str]] = defaultdict(list)
    for rules, name, value in declarations:
        if rules[0] != _FORCED_COLORS:
            definitions[name].append(value)

    def follow(slot: str, term: str, forced: bool, seen: tuple[str, ...] = ()) -> Entry:
        if term.startswith("#"):
            return _hex_entry(slot, term)
        if forced and term in _SYSTEM_COLORS:
            return Entry(slot, "system", (term,))
        reference = re.fullmatch(r"var\((--[A-Za-z0-9_-]+)\)", term)
        if reference and reference[1] not in seen and len(definitions[reference[1]]) == 1:
            return follow(slot, definitions[reference[1]][0], forced, (*seen, reference[1]))
        raise Unreadable(f"{slot} holds {term!r}, which no rule can follow to one color")

    # Quoted text and comments hold no color, but they still have to match between the builds.
    entries, literals = [Entry("text", "plain", (_COLOR_LITERAL.sub("#", text),))], 0
    for rules, name, value in declarations:
        slot = " ".join((*rules, name))
        if name == "color-scheme":
            entries.append(Entry(slot, "mode", (value,)))
        if _CSS_PLAIN.fullmatch(name):
            continue
        term = re.sub(r"\A\d+px solid ", "", value) if name == "outline" else value
        literals += term.startswith("#")
        entries.append(follow(slot, term, rules[0] == _FORCED_COLORS))
    _no_other_literals(text, literals)
    return entries


def _png_pixels(payload: bytes) -> tuple[tuple[int, int], list[bytes]]:
    """Return the size and every pixel as four bytes. Only the plain PNG form the builders write is read."""
    if not payload.startswith(b"\x89PNG\r\n\x1a\n"):
        raise Unreadable("the image is not a PNG")
    chunks, offset = [], 8
    while offset < len(payload):
        length, kind = struct.unpack_from(">I4s", payload, offset)
        chunks.append((kind, payload[offset + 8:offset + 8 + length]))
        offset += 12 + length
    kinds = [kind for kind, _ in chunks]
    if [kind for kind in kinds if kind != b"sRGB"] != [b"IHDR", b"IDAT", b"IEND"]:
        raise Unreadable(f"no rule covers the PNG chunks {kinds}")
    data = dict(chunks)
    width, height, *form = struct.unpack(">IIBBBBB", data[b"IHDR"])
    if form not in ([8, 2, 0, 0, 0], [8, 6, 0, 0, 0]):
        raise Unreadable("the PNG is not plain eight bit color")
    size = 3 if form[1] == 2 else 4
    raw, stride = zlib.decompress(data[b"IDAT"]), 1 + width * size
    if len(raw) != stride * height or any(raw[::stride]):
        raise Unreadable("the PNG rows are filtered or incomplete")
    opaque = b"\xff" if size == 3 else b""
    pixels = [raw[start:start + size] + opaque for row in range(height)
              for start in range(row * stride + 1, (row + 1) * stride, size)]
    if any(pixel[3] != 255 and pixel != bytes(4) for pixel in pixels):
        raise Unreadable("a pixel is neither opaque nor empty")
    return (width, height), pixels


def _pixel(slot: str, pixel: bytes) -> Entry:
    return Entry(slot, "color", tuple(pixel[:3])) if pixel[3] else Entry(slot, "plain", ("empty",))


def plain_archive(members: Mapping[str, bytes]) -> bytes:
    """Write the one archive form the trace accepts: stored members in order, a fixed date and no extra field."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        for name, data in members.items():
            info = zipfile.ZipInfo(name)
            info.create_system, info.external_attr = 3, 0o100644 << 16
            archive.writestr(info, data)
    return buffer.getvalue()


def _members(payload: bytes) -> dict[str, bytes]:
    """Read an archive that equals the plain archive of its members byte for byte.

    ZIP readers disagree about archives with a second directory, a prefix or
    headers that contradict each other, so a host could open other files than
    the ones read here.
    """
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        members = {info.filename: archive.read(info) for info in archive.infolist()}
    if payload != plain_archive(members):
        raise Unreadable("the archive is not the plain archive of its members")
    return members


def _ghostty_entries(payload: bytes) -> list[Entry]:
    """Read a Ghostty theme file. Every line sets one color."""
    text = payload.decode("ascii")
    entries = []
    for line in text.splitlines():
        match = re.fullmatch(r"(palette = (?:1[0-5]|\d)|background|foreground|cursor-color"
                             r"|selection-background|selection-foreground)(?: = |=)(#[0-9a-f]{6})", line)
        if not match:
            raise Unreadable(f"no rule covers the theme line {line!r}")
        entries.append(_hex_entry(match[1], match[2]))
    if not text.endswith("\n") or len({entry.slot for entry in entries}) != len(entries):
        raise Unreadable("the theme file repeats a setting or ends without a line end")
    _no_other_literals(text, len(entries))
    return entries


def _license(payload: bytes) -> list[Entry]:
    if payload != license_text().encode("utf-8"):
        raise Unreadable("the license text differs from the canonical grant")
    return []


def _record(payload: bytes) -> list[Entry]:
    """Digests and build facts that no host loads. They differ between the two builds and hold no color."""
    _no_other_literals(payload.decode("utf-8"), 0)
    return []


_THEME = "(?:clair|obscur)"
_READERS: tuple[tuple[str, Callable[[bytes], list[Entry]]], ...] = (
    (rf"chrome/{_THEME}/manifest\.json",
     _json_reader(r"manifest_version|name|version|description|icons/128",
                  r"theme/colors/[a-z_]+", list, _channel_entry)),
    (rf"firefox/{_THEME}/manifest\.json",
     _json_reader(r"manifest_version|name|version|author|description"
                  r"|browser_specific_settings/gecko/(id|strict_min_version)"
                  r"|theme/properties/(color_scheme|content_color_scheme)",
                  r"theme/colors/[a-z_]+")),
    (rf"vivaldi/{_THEME}/settings\.json", _json_reader(r"engineVersion|id|name|version", r"color[A-Za-z]+")),
    (r"opera-gx/manifest\.json",
     _json_reader(r"manifest_version|name|version|description|developer/name|icons/512|mod/(schema_version|license)",
                  r"mod/payload/theme/(light|dark)/gx_[a-z_]+", dict, _hint_entry)),
    (r"vscode/package\.json",
     _json_reader(r"name|displayName|publisher|version|description|license|engines/vscode|categories/0"
                  r"|contributes/themes/\d/(id|label|uiTheme|path)")),
    (rf"vscode/themes/{_THEME}-color-theme\.json",
     _json_reader(r"name|semanticHighlighting|tokenColors/\d+/(name|scope/\d+|settings/fontStyle)"
                  r"|semanticTokenColors/[^/]+/fontStyle",
                  r"colors/[^/]+|tokenColors/\d+/settings/foreground|semanticTokenColors/[^/]+(/foreground)?",
                  str, _hex_alpha_entry)),
    (rf"terminal/{re.escape(FRAGMENT)}", _json_reader(r"schemes/[01]/name", r"schemes/[01]/(?!name\Z)[A-Za-z]+")),
    (r"(equicord|vencord|betterdiscord)/(Clair|Obscur)[A-Za-z0-9.-]*\.theme\.css", _css_entries),
    (r"(.+/)?LICENSE\.txt", _license),
    (r"artifact-manifest\.json|terminal/manifest\.json|(terminal/)?SHA256SUMS", _record),
)
_IMAGES = re.compile(rf"chrome/{_THEME}/icon128\.png|opera-gx/icon512\.png")
_VERSION = r"\d+\.\d+\.\d+"
# Each archive must repeat one traced folder. The last value is the prefix its members take.
_ARCHIVES = (
    (rf"artifacts/(Clair|Obscur)-(Chrome|Firefox|Vivaldi)-{_VERSION}\.(zip|xpi)", r"\2/\1/", ""),
    (rf"artifacts/Clair-Obscur-OperaGX-{_VERSION}\.zip", "opera-gx/", ""),
    (rf"artifacts/Clair-Obscur-VSCode-{_VERSION}\.vsix", "vscode/", "extension/"),
    (rf"terminal/Clair-Obscur-Windows-Terminal-{_VERSION}\.zip", "terminal/", ""),
)
_VSIX_PARTS = {
    "extension.vsixmanifest": frozenset({
        "PackageManifest", "Metadata", "Identity", "DisplayName", "Description", "Categories", "Properties",
        "Property Microsoft.VisualStudio.Code.Engine", "Installation", "InstallationTarget", "Dependencies",
        "Assets", "Asset"}),
    "[Content_Types].xml": frozenset({"Types", "Default"}),
}


def _package(path: str) -> str:
    """Name the package a file belongs to. One style sheet is one package."""
    parts = path.split("/")
    if parts[0] in ("chrome", "firefox", "vivaldi") and len(parts) == 3:
        return "/".join(parts[:2])
    if parts[0] in ("opera-gx", "vscode", "terminal"):
        return parts[0]
    return path if path.endswith(".css") else "archives and records"


def _appearance(path: str, slot: str) -> str | None:
    """Name the appearance a place must take its color from, or None for an image that shows both."""
    if path.startswith("terminal/ghostty/"):
        return "clair" if path.endswith("Clair") else "obscur"
    if path.startswith(("opera-gx/", "terminal/")):
        sides = {"light": "clair", "dark": "obscur", "schemes/0": "clair", "schemes/1": "obscur"}
        return next((side for part, side in sides.items() if f"/{part}/" in f"/{slot}/"), None)
    return "clair" if "clair" in path.lower() else "obscur"


class Tracer:
    """Compare release files with the same files built from marked tokens."""

    def __init__(self, marked: Mapping[str, bytes], marks: Mapping[Channels, Origin],
                 design_tokens: Mapping[str, bytes]):
        self.marked = dict(marked)
        self.marks = dict(marks)
        self.hints = {_hint("#" + bytes(mark).hex()): origin for mark, origin in marks.items()}
        self.resolved = {(identity, appearance): dtcg.resolve(dict(design_tokens), identity, appearance)
                         for identity in dtcg.IDENTITIES for appearance in dtcg.APPEARANCES}
        self._entries: dict[str, list[Entry]] = {}

    def _marked_entries(self, path: str, read: Callable[[bytes], list[Entry]]) -> list[Entry]:
        if path not in self._entries:
            self._entries[path] = read(self.marked[path])
        return self._entries[path]

    def _value(self, origin: Origin) -> str:
        identity, appearance, role = origin
        return self.resolved[identity, appearance][role]

    def _place(self, trace: PackageTrace, path: str, shipped: Entry, marked: Entry) -> None:
        where = f"{path} {shipped.slot}"
        if (shipped.slot, shipped.kind, shipped.alpha) != (marked.slot, marked.kind, marked.alpha):
            trace.problems.append(f"{where}: differs in form from the marked build at {marked.slot}")
            return
        if shipped.kind == "mode":
            if shipped.value[0] != {"clair": "light", "obscur": "dark"}[_appearance(path, shipped.slot)]:
                trace.problems.append(f"{where}: {shipped.value[0]} is not the mode of this appearance")
            return
        if shipped.kind in ("system", "plain"):
            if shipped.value != marked.value:
                trace.problems.append(f"{where}: differs from the marked build")
            elif shipped.kind == "system":
                trace.system += 1
            return
        origin = (self.hints if shipped.kind == "hint" else self.marks).get(marked.value)
        if origin is None:
            if shipped.value == marked.value and shipped.slot in OWN_COLORS.get(path, ()):
                trace.own[shipped.slot] = " ".join(map(str, shipped.value))
            else:
                trace.problems.append(f"{where}: {shipped.value} comes from no token")
            return
        expected = self._value(origin)
        if shipped.value != (_hint(expected) if shipped.kind == "hint" else rgb(expected)):
            trace.problems.append(f"{where}: {shipped.value} is not the {' '.join(origin)} token {expected}")
            return
        if origin[1] != (_appearance(path, shipped.slot) or origin[1]):
            trace.problems.append(f"{where}: takes the {' '.join(origin)} token of the other appearance")
            return
        trace.identities.add(origin[0])
        if shipped.kind == "hint":
            trace.derived[shipped.slot] = f"{' '.join(map(str, shipped.value))} from {' '.join(origin)}"
        else:
            trace.traced += 1
            trace.translucent += bool(shipped.alpha)

    def _image(self, trace: PackageTrace, path: str, payload: bytes) -> None:
        size, pixels = _png_pixels(payload)
        marked_size, marked_pixels = _png_pixels(self.marked[path])
        if size != marked_size:
            trace.problems.append(f"{path}: the image size differs from the marked build")
            return
        # Pixels that share a mark and a color count as one place.
        for (color, mark), count in sorted(Counter(zip(pixels, marked_pixels)).items()):
            self._place(trace, path, _pixel(f"{count} pixels", color), _pixel(f"{count} pixels", mark))

    def _archive(self, trace: PackageTrace, path: str, payload: bytes, folder: str, inner: str,
                 shipped: Mapping[str, bytes]) -> None:
        members = _members(payload)
        if inner:
            marked = _members(self.marked[path])
            for name, known in _VSIX_PARTS.items():
                part = members.pop(name, b"<missing/>")
                for element in ET.fromstring(part).iter():
                    tag = element.tag.rpartition("}")[2]
                    label = f"{tag} {element.get('Id')}" if tag == "Property" else tag
                    if label not in known:
                        raise Unreadable(f"no rule covers {label!r} in {name}")
                if part != marked[name]:
                    raise Unreadable(f"{name} differs from the marked build")
        loose = {inner + name.removeprefix(folder): data for name, data in shipped.items() if name.startswith(folder)}
        if folder == "terminal/":
            loose = {name: loose.get(name) for name in (FRAGMENT, "LICENSE.txt")}
            # The Ghostty themes exist only in the archive, so they are traced here.
            marked = _members(self.marked[path])
            themes = {name for name in (*members, *marked) if name.startswith("ghostty/")}
            for name in sorted(themes):
                if name not in members or name not in marked:
                    raise Unreadable(f"{name} is not in both builds")
                entries, marks = _ghostty_entries(members.pop(name)), _ghostty_entries(marked[name])
                if len(entries) != len(marks):
                    raise Unreadable(f"{len(entries)} places in {name} and {len(marks)} in the marked build")
                for entry, mark in zip(entries, marks):
                    self._place(trace, f"terminal/{name}", entry, mark)
            if len(themes) != 2:
                trace.problems.append(f"{path}: it holds {len(themes)} Ghostty themes, not 2")
        if members != loose:
            trace.problems.append(f"{path}: its members differ from the traced files in {folder}")

    def trace_file(self, path: str, payload: bytes, shipped: Mapping[str, bytes] | None = None) -> PackageTrace:
        """Trace one release file. An archive is compared with the loose files in ``shipped``."""
        trace = PackageTrace(_package(path))
        try:
            if path not in self.marked:
                raise Unreadable("the marked build has no such file")
            archive = next(((match.expand(folder).lower(), inner) for pattern, folder, inner in _ARCHIVES
                            if (match := re.fullmatch(pattern, path))), None)
            read = next((reader for pattern, reader in _READERS if re.fullmatch(pattern, path)), None)
            if archive is not None:
                self._archive(trace, path, payload, *archive, shipped or {})
            elif _IMAGES.fullmatch(path):
                self._image(trace, path, payload)
            elif read is not None:
                entries, marked = read(payload), self._marked_entries(path, read)
                if len(entries) != len(marked):
                    raise Unreadable(f"{len(entries)} places here and {len(marked)} in the marked build")
                for entry, mark in zip(entries, marked):
                    self._place(trace, path, entry, mark)
                trace.problems.extend(f"{path} {slot}: listed as its own color but not found as one"
                                      for slot in OWN_COLORS.get(path, ()) if slot not in trace.own)
            else:
                raise Unreadable("no rule covers this file")
        except (ValueError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error, struct.error,
                ET.ParseError) as error:
            trace.problems.append(f"{path}: {error}")
        return trace

    def trace(self, shipped: Mapping[str, bytes]) -> list[PackageTrace]:
        """Trace every file of a release build and return one record for each package."""
        packages: dict[str, PackageTrace] = {}
        for path in sorted(set(shipped) | set(self.marked)):
            if path in shipped:
                part = self.trace_file(path, shipped[path], shipped)
            else:
                part = PackageTrace(_package(path), problems=[f"{path}: missing from the release build"])
            whole = packages.setdefault(part.name, PackageTrace(part.name))
            whole.identities |= part.identities
            whole.traced += part.traced
            whole.translucent += part.translucent
            whole.derived |= part.derived
            whole.own |= part.own
            whole.system += part.system
            whole.problems += part.problems
        for package in packages.values():
            if len(package.identities) > 1:
                package.problems.append(
                    f"{package.name}: mixes the {' and '.join(sorted(package.identities))} identities")
        return list(packages.values())
