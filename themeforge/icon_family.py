"""Artwork 0.34.0 in development: tiles redrawn to the family rules in docs/art-direction.md.

Nothing published reads this module. It draws over the finished 0.33.0 masters, so
`icons.py` and the qualified phone images made from it stay as they are. A tile that
is not listed here keeps its 0.33.0 bytes. Each drawing is authored from plain shapes
and uses no publisher's artwork and no font.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET

from . import icons

VERSION = "0.34.0"
BASE = "0.33.0"


def _letter(name: str, x: float, y: float, w: float, h: float) -> str:
    """One capital in the family lettering: straight lines and circular arcs in a box."""
    r, right, foot, middle, centre = w / 2, x + w, y + h, y + h / 2, x + w / 2
    quarter, bowl = h / 4, min(w, h / 2)
    data = {
        "A": f"M{x} {foot} L{centre} {y} L{right} {foot} M{x + w * .19} {y + h * .66} H{right - w * .19}",
        "B": f"M{x} {middle} H{right - quarter} A{quarter} {quarter} 0 0 1 {right - quarter} {foot} H{x} V{y} "
             f"H{right - quarter - 8} A{quarter} {quarter} 0 0 1 {right - quarter - 8} {middle}",
        "D": f"M{x} {y} V{foot} H{right - bowl} A{bowl} {bowl} 0 0 0 {right} {foot - bowl} V{y + bowl} "
             f"A{bowl} {bowl} 0 0 0 {right - bowl} {y} Z",
        "E": f"M{right} {y} H{x} V{foot} H{right} M{x} {middle} H{right - 12}",
        "G": f"M{right} {y + r} A{r} {r} 0 0 0 {x} {y + r} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} "
             f"V{middle + 8} H{centre + 4}",
        "H": f"M{x} {y} V{foot} M{right} {y} V{foot} M{x} {middle} H{right}",
        "J": f"M{right} {y} V{foot - r} A{r} {r} 0 0 1 {x} {foot - r}",
        "L": f"M{x} {y} V{foot} H{right}",
        "S": f"M{right} {y + quarter} A{quarter} {quarter} 0 0 0 {right - quarter} {y} H{x + quarter} "
             f"A{quarter} {quarter} 0 0 0 {x + quarter} {middle} H{right - quarter} "
             f"A{quarter} {quarter} 0 0 1 {right - quarter} {foot} H{x + quarter} A{quarter} {quarter} 0 0 1 {x} {foot - quarter}",
        "T": f"M{x} {y} H{right} M{centre} {y} V{foot}",
        "U": f"M{x} {y} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} V{y}",
        "Y": f"M{x} {y} L{centre} {y + h * .5} L{right} {y} M{centre} {y + h * .5} V{foot}",
    }[name]
    return " ".join(part[0] + f"{float(part[1:]):g}" if part[0].isalpha() and len(part) > 1
                    else part if part.isalpha() else f"{float(part):g}" for part in data.split())


def _capitals(text: str, *, width: float = 112, height: float = 176, gap: float = 40, x: float | None = None,
              y: float | None = None, **attributes: str):
    """At most two capitals, centred on the tile unless a corner is given."""
    if not 1 <= len(text) <= 2:
        raise ValueError("The family lettering allows one or two capitals")
    left = 256 - (len(text) * width + (len(text) - 1) * gap) / 2 if x is None else x
    top = 256 - height / 2 if y is None else y
    data = " ".join(_letter(letter, left + index * (width + gap), top, width, height)
                    for index, letter in enumerate(text))
    return "path", {"d": data, **attributes}


def _path(data: str, **attributes: str):
    return "path", {"d": data, **attributes}


def _circle(x: float, y: float, r: float, **attributes: str):
    return "circle", {"cx": f"{x:g}", "cy": f"{y:g}", "r": f"{r:g}", **attributes}


def _rect(x: float, y: float, width: float, height: float, rx: float, **attributes: str):
    return "rect", {"x": f"{x:g}", "y": f"{y:g}", "width": f"{width:g}", "height": f"{height:g}",
                    "rx": f"{rx:g}", **attributes}


def _screen(*content):
    """A television on its foot. Every streaming tile that shows a screen uses this one."""
    return [_rect(112, 136, 288, 208, 28), _path("M200 384 H312"), *content]


def _dot(x: float, y: float, r: float = 12):
    return _circle(x, y, r, fill="text", stroke="none")


FAMILY_GLYPHS = {
    # A tilted square sign.
    "home-depot": [_rect(132, 132, 248, 248, 28, transform="rotate(-12 256 256)"),
                   _capitals("HD", width=64, height=128, gap=40, transform="rotate(-12 256 256)")],
    # A ring doughnut with sprinkles.
    "dunkin": [_circle(256, 256, 140), _circle(256, 256, 44),
               _path("M208 172 L228 164 M296 156 L308 174 M344 220 L340 242 M348 304 L328 312 M272 344 L292 352 M212 324 L200 342 M160 288 L172 304 M164 220 L184 226")],
    "dollar-general": [_capitals("DG")],
    # A drive in cup with a straw and the initial.
    "sonic": [_path("M136 184 H376 M160 184 L184 392 H328 L352 184 M264 184 L280 112 H328"),
              _capitals("S", width=68, height=112, y=236)],
    "shonen-jump": [_capitals("SJ")],
    # An account holder beside a play arrow.
    "my-spectrum": [_circle(200, 216, 44), _path("M112 376 V360 C112 320 152 300 200 300 C248 300 288 320 288 360 V376 Z"),
                    _path("M304 128 L400 192 L304 256 Z")],
    "uber": [_capitals("U", width=168, height=232)],
    # The initial beside a fork.
    "uber-eats": [_capitals("U", width=104, height=240, x=120),
                  _path("M288 136 V188 A52 52 0 0 0 392 188 V136 M340 136 V376")],
    # A fingerprint.
    "samsung-pass": [_path("M136 304 V256 A120 120 0 0 1 376 256 V304"),
                     _path("M196 360 V256 A60 60 0 0 1 316 256 V312 Q316 344 300 376"), _path("M256 256 V384")],
    "ebay": [_capitals("EB")],
    # A game controller around the initial.
    "g2a": [_path("M184 168 H328 C376 168 392 216 400 304 C404 352 352 368 328 328 L316 312 H196 L184 328 "
                  "C160 368 108 352 112 304 C120 216 136 168 184 168 Z"),
            _capitals("G", width=72, height=96, y=192)],
    "hulu": _screen(_capitals("H", width=72, height=112, y=184)),
    # A play arrow above a curved delivery arrow.
    "prime-video": [_path("M216 128 Q216 112 230 120 L322 172 Q336 180 322 188 L230 240 Q216 248 216 232 Z"),
                    _path("M128 296 Q256 392 384 296 M384 344 V296 H336")],
    # A shop front under its awning.
    "shop": [_path("M144 248 V384 H368 V248 M152 136 H360 L400 216 H112 Z M216 384 V304 H296 V384"),
             _path("M112 216 A48 48 0 0 0 208 216 A48 48 0 0 0 304 216 A48 48 0 0 0 400 216")],
    "temu": [_capitals("TE")],
    "lyft": [_capitals("LY", gap=32)],
    # A round watch on its band.
    "galaxy-wearable": [_circle(256, 256, 92), _path("M200 180 L212 120 H300 L312 180 M200 332 L212 392 H300 L312 332"),
                        _path("M256 208 V256 L288 276")],
    # A screen with an apple.
    "apple-tv": _screen(_path("M256 212 C224 192 192 208 192 252 C192 292 220 316 240 316 Q256 308 272 316 "
                              "C292 316 320 292 320 252 C320 208 288 192 256 212 Q256 184 280 168")),
    # The first capital beside a ring with a dot at its centre.
    "hbo-max": [_capitals("H", width=88, height=160, x=112), _circle(320, 256, 80), _dot(320, 256, 20)],
    "tubi": [_capitals("TU")],
    # A screen with a planet behind its ring.
    "pluto-tv": _screen(_circle(256, 240, 52),
                        _path("M180 268 Q156 304 196 300 Q276 288 332 212 Q348 180 312 188")),
    # The light ring of a speaker around a curved delivery arrow.
    "amazon-alexa": [_circle(256, 256, 140), _path("M176 264 Q256 336 336 264 M336 304 V264 H296")],
    # A video doorbell with its button ringing.
    "ring": [_rect(192, 112, 128, 288, 44), _dot(256, 172, 20), _circle(256, 312, 28),
             _path("M144 256 Q120 312 144 368 M368 256 Q392 312 368 368")],
    # A payment card with a stripe and a disc.
    "discover": [_rect(112, 152, 288, 208, 28), _path("M112 216 H400 M152 304 H232"), _circle(332, 296, 28)],
    "amex": [_capitals("AE")],
}


def render_family(document: dict) -> dict[str, bytes]:
    """Return every 0.34.0 master by path: the redrawn tiles over the 0.33.0 set."""
    files = icons.render_icons(document, version=BASE)
    del files["manifest.json"]  # A manifest names a finished revision.
    for appearance, theme in document["themes"].items():
        for name, shapes in FAMILY_GLYPHS.items():
            path = f"{appearance}/{name}.svg"
            before, glyph = files[path].decode("utf-8").split("  <g ", 1)
            drawing = "".join("    " + ET.tostring(ET.Element(tag, {
                key: theme.get(value, value) for key, value in attributes.items()}), encoding="unicode") + "\n"
                for tag, attributes in shapes)
            files[path] = (before + "  <g " + glyph.split("\n", 1)[0] + "\n" + drawing + "  </g>\n</svg>\n").encode("utf-8")
    return files
