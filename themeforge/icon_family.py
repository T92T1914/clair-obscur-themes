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
        "C": f"M{right} {y + r} A{r} {r} 0 0 0 {x} {y + r} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r}",
        "D": f"M{x} {y} V{foot} H{right - bowl} A{bowl} {bowl} 0 0 0 {right} {foot - bowl} V{y + bowl} "
             f"A{bowl} {bowl} 0 0 0 {right - bowl} {y} Z",
        "E": f"M{right} {y} H{x} V{foot} H{right} M{x} {middle} H{right - 12}",
        "F": f"M{right} {y} H{x} V{foot} M{x} {middle} H{right - 12}",
        "G": f"M{right} {y + r} A{r} {r} 0 0 0 {x} {y + r} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} "
             f"V{middle + 8} H{centre + 4}",
        "H": f"M{x} {y} V{foot} M{right} {y} V{foot} M{x} {middle} H{right}",
        "I": f"M{x} {y} V{foot}",
        "J": f"M{right} {y} V{foot - r} A{r} {r} 0 0 1 {x} {foot - r}",
        "K": f"M{x} {y} V{foot} M{right} {y} L{x} {middle + 8} M{x + w * .36} {middle - h * .06} L{right} {foot}",
        "L": f"M{x} {y} V{foot} H{right}",
        "M": f"M{x} {foot} V{y} L{centre} {y + h * .6} L{right} {y} V{foot}",
        "N": f"M{x} {foot} V{y} L{right} {foot} V{y}",
        "O": f"M{right} {y + r} A{r} {r} 0 0 0 {x} {y + r} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} Z",
        "P": f"M{x} {foot} V{y} H{right - quarter} A{quarter} {quarter} 0 0 1 {right - quarter} {middle} H{x}",
        "R": f"M{x} {foot} V{y} H{right - quarter} A{quarter} {quarter} 0 0 1 {right - quarter} {middle} H{x} "
             f"M{centre} {middle} L{right} {foot}",
        "S": f"M{right} {y + quarter} A{quarter} {quarter} 0 0 0 {right - quarter} {y} H{x + quarter} "
             f"A{quarter} {quarter} 0 0 0 {x + quarter} {middle} H{right - quarter} "
             f"A{quarter} {quarter} 0 0 1 {right - quarter} {foot} H{x + quarter} A{quarter} {quarter} 0 0 1 {x} {foot - quarter}",
        "T": f"M{x} {y} H{right} M{centre} {y} V{foot}",
        "U": f"M{x} {y} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} V{y}",
        "V": f"M{x} {y} L{centre} {foot} L{right} {y}",
        "W": f"M{x} {y} L{x + w * .25} {foot} L{centre} {y + h * .45} L{right - w * .25} {foot} L{right} {y}",
        "X": f"M{x} {y} L{right} {foot} M{right} {y} L{x} {foot}",
        "Y": f"M{x} {y} L{centre} {y + h * .5} L{right} {y} M{centre} {y + h * .5} V{foot}",
        "Z": f"M{x} {y} H{right} L{x} {foot} H{right}",
    }[name]
    return " ".join(part[0] + f"{float(part[1:]):g}" if part[0].isalpha() and len(part) > 1
                    else part if part.isalpha() else f"{float(part):g}" for part in data.split())


def _capitals(text: str, *, width: float = 112, height: float = 176, gap: float = 40, x: float | None = None,
              y: float | None = None, **attributes: str):
    """At most two capitals, centred on the tile unless a corner is given."""
    if not 1 <= len(text) <= 2:
        raise ValueError("The family lettering allows one or two capitals")
    widths = [0 if letter == "I" else width for letter in text]
    left = 256 - (sum(widths) + (len(text) - 1) * gap) / 2 if x is None else x
    top = 256 - height / 2 if y is None else y
    data = " ".join(_letter(letter, left + sum(widths[:index]) + index * gap, top, widths[index], height)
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
    # A rising line on a chart.
    "schwab": [_path("M120 128 V384 H392 M168 320 L232 248 L288 296 L384 176 M320 176 H384 V240")],
    # A running shoe.
    "nike-run-club": [_path("M120 216 L152 200 Q184 240 224 224 L232 208 L320 280 L368 296 Q392 304 392 328 V344 H136 Q120 344 120 328 Z M120 304 H392"),
                      _path("M264 236 L248 256 M296 260 L280 280")],
    # A graduation cap.
    "edx": [_path("M256 152 L400 224 L256 296 L112 224 Z M176 260 V336 Q256 392 336 336 V260 M400 224 V328")],
    # An action camera with a shutter button, a square lens housing and a front screen.
    "gopro-quik": [_rect(112, 172, 288, 208, 36), _path("M152 172 V136 H224 V172"), _rect(232, 212, 128, 128, 28),
                   _circle(296, 276, 28), _path("M152 220 H184")],
    # Speech bubbles that differ in outline as well as initial.
    "line": [_path("M256 128 C176 128 120 176 120 236 C120 296 176 340 240 344 V384 C304 356 392 304 392 236 C392 176 336 128 256 128 Z"),
             _capitals("L", width=64, height=100, y=186)],
    "kakaotalk": [_path("M256 136 C176 136 112 184 112 248 C112 288 136 320 172 340 L160 392 L216 356 Q236 360 256 360 C336 360 400 312 400 248 C400 184 336 136 256 136 Z"),
                  _capitals("K", width=76, height=104, y=196)],
    # A wide bubble with its tail in the middle.
    "imo": [_path("M160 144 H352 Q400 144 400 192 V280 Q400 328 352 328 H300 L256 384 L212 328 H160 Q112 328 112 280 V192 Q112 144 160 144 Z"),
            _capitals("IM", width=100, height=96, gap=44, y=188)],
    "zalo": [_path("M168 136 H344 Q392 136 392 184 V296 Q392 344 344 344 V392 L280 344 H168 Q120 344 120 296 V184 Q120 136 168 136 Z"),
             _capitals("Z", width=88, height=104, y=188)],
    "bip": [_path("M256 120 A132 132 0 1 1 176 357 L124 376 L148 328 A132 132 0 0 1 256 120 Z"),
            _capitals("B", width=76, height=116, y=194)],
    "wells-fargo": [_capitals("WF", width=132, gap=32)],
    # A dish under its cover.
    "grubhub": [_path("M132 320 A124 124 0 0 1 380 320 Z M112 368 H400"), _circle(256, 172, 20)],
    "va": [_capitals("VA", gap=16, width=120)],
    # The mark's bar runs under the letters.
    "ap-news": [_capitals("AP", height=152, y=152), _path("M124 368 H388")],
    "vn-video-editor": [_capitals("VN")],
    "adobe-lightroom": [_rect(120, 120, 272, 272, 48), _capitals("LR", width=68, height=128, gap=40)],
    # The initials in a diamond, apart from Lightroom's square.
    "photoshop-express": [_rect(144, 144, 224, 224, 32, transform="rotate(45 256 256)"),
                          _capitals("PS", width=60, height=92, gap=32)],
    # Initials between two halves of a bun.
    "burger-king": [_path("M128 172 C128 96 384 96 384 172 Z M128 340 H384 C384 416 128 416 128 340 Z"),
                    _capitals("BK", width=72, height=80, gap=44)],
    "us-bank": [_path("M256 120 L376 152 V256 C376 320 328 368 256 400 C184 368 136 320 136 256 V152 Z"),
                _capitals("US", width=60, height=100, gap=36, y=192)],
    # An arc over the initials, as in the mark.
    "credit-one": [_capitals("CO", width=104, height=144, y=232), _path("M128 184 Q256 104 384 160")],
    "netflix": [_capitals("N", width=152, height=232)],
    # The initial with the mark's dot.
    "runna": [_capitals("R", width=144, height=232, x=148), _dot(352, 148, 20)],
    "siriusxm": [_capitals("SX")],
    "brainly": [_capitals("B", width=152, height=232)],
    # A dress with two straps.
    "shein": [_path("M208 120 V168 Q256 208 304 168 V120 M208 168 L216 256 L152 392 H360 L296 256 L304 168 M216 256 H296")],
    # A claw hammer.
    "ace-hardware": [_path("M160 136 H296 Q352 136 384 200 Q344 192 320 208 H160 Z M208 208 V392 H264 V208")],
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
