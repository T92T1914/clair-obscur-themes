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


FAMILY_GLYPHS = {
    # A tilted square sign.
    "home-depot": [_rect(144, 144, 224, 224, 24, transform="rotate(-12 256 256)"),
                   _capitals("HD", width=56, height=104, gap=36, transform="rotate(-12 256 256)")],
    # A ring doughnut with sprinkles.
    "dunkin": [_circle(256, 256, 140), _circle(256, 256, 44),
               _path("M208 172 L228 164 M296 156 L308 174 M344 220 L340 242 M348 304 L328 312 M272 344 L292 352 M212 324 L200 342 M160 288 L172 304 M164 220 L184 226")],
    "dollar-general": [_capitals("DG")],
    # The drive in's swept badge around its initial.
    "sonic": [_path("M112 156 Q256 188 400 156 Q380 256 400 356 Q256 324 112 356 Q132 256 112 156 Z"),
              _capitals("S", width=72, height=100)],
    "shonen-jump": [_capitals("SJ")],
    # An account holder beside a play arrow.
    "my-spectrum": [_circle(216, 192, 48), _path("M120 368 V352 C120 304 160 280 216 280 C272 280 312 304 312 352 V368 Z"),
                    _path("M336 184 L392 224 L336 264 Z")],
    "uber": [_capitals("U", width=168, height=232)],
    "uber-eats": [_capitals("U", width=112, height=240, x=136),
                  _path("M304 136 V192 A36 36 0 0 0 376 192 V136 M340 136 V376")],
    # A fingerprint.
    "samsung-pass": [_path("M136 296 V256 A120 120 0 0 1 376 256 V296"),
                     _path("M176 344 V256 A80 80 0 0 1 336 256 V304 Q336 336 324 360"),
                     _path("M216 376 Q216 320 216 256 A40 40 0 0 1 296 256 V288 Q296 344 268 384")],
    "ebay": [_capitals("EB")],
    # A game controller around the initial.
    "g2a": [_path("M184 168 H328 C376 168 392 216 400 304 C404 352 352 368 328 328 L316 312 H196 L184 328 "
                  "C160 368 108 352 112 304 C120 216 136 168 184 168 Z"),
            _capitals("G", width=64, height=88, y=196)],
    "hulu": [_rect(116, 144, 280, 192, 28), _path("M208 376 H304"), _capitals("H", width=64, height=96, y=192)],
    # A play arrow above the shop's curved arrow.
    "prime-video": [_path("M216 128 Q216 112 230 120 L322 172 Q336 180 322 188 L230 240 Q216 248 216 232 Z"),
                    _path("M128 296 Q256 392 384 296 M384 344 V296 H336")],
    # A shopping bag with the initial.
    "shop": [_path("M152 200 H360 L384 384 H128 Z M200 200 V176 A56 56 0 0 1 312 176 V200"),
             _capitals("S", width=64, height=96, y=244)],
    "temu": [_capitals("TE")],
    "lyft": [_capitals("LY", gap=32)],
    # A round watch on its band.
    "galaxy-wearable": [_circle(256, 256, 92), _path("M200 180 L212 120 H300 L312 180 M200 332 L212 392 H300 L312 332"),
                        _path("M256 208 V256 L288 276")],
    # A screen with an apple.
    "apple-tv": [_rect(112, 136, 288, 208, 28), _path("M200 384 H312"),
                 _path("M256 216 C232 200 204 212 204 248 C204 284 228 308 244 308 Q256 300 268 308 C284 308 308 284 308 248 C308 212 280 200 256 216 Q256 192 276 176")],
    "hbo-max": [_capitals("HB")],
    "tubi": [_capitals("TU")],
    # A screen with a ringed planet.
    "pluto-tv": [_rect(112, 136, 288, 208, 28), _path("M200 384 H312"), _circle(256, 240, 40),
                 _path("M220 262 C176 288 172 300 188 300 C212 300 344 216 340 192 C338 180 316 188 292 206")],
    # The speaker's light ring around the shop's curved arrow.
    "amazon-alexa": [_circle(256, 256, 140), _path("M176 264 Q256 336 336 264 M336 304 V264 H296")],
    # A video doorbell.
    "ring": [_rect(176, 112, 160, 288, 40), _path("M176 232 H336"), _circle(256, 172, 20), _circle(256, 316, 40)],
    # A payment card with the round letter of the mark.
    "discover": [_rect(112, 160, 288, 192, 28), _path("M152 224 H232 M152 288 H200"), _circle(312, 256, 48)],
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
