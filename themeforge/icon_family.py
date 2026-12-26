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
    """One capital or numeral in the family lettering: straight lines and circular arcs in a box."""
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
        "Q": f"M{right} {y + r} A{r} {r} 0 0 0 {x} {y + r} V{foot - r} A{r} {r} 0 0 0 {right} {foot - r} Z "
             f"M{centre + r * .25} {foot - r * .75} L{right} {foot}",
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
        "1": f"M{x} {y + w * .5} L{centre} {y} V{foot} M{x} {foot} H{right}",
    }[name]
    return " ".join(part[0] + f"{float(part[1:]):g}" if part[0].isalpha() and len(part) > 1
                    else part if part.isalpha() else f"{float(part):g}" for part in data.split())


def _capitals(text: str, *, width: float = 112, height: float = 176, gap: float = 40, x: float | None = None,
              y: float | None = None, **attributes: str):
    """At most two characters, capitals and numerals together, centred unless a corner is given."""
    if not 1 <= len(text) <= 2:
        raise ValueError("The family lettering allows one or two capitals or numerals")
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


def _ellipse(x: float, y: float, rx: float, ry: float, **attributes: str):
    return "ellipse", {"cx": f"{x:g}", "cy": f"{y:g}", "rx": f"{rx:g}", "ry": f"{ry:g}", **attributes}


def _turned(data: str, count: int, x: float = 256, y: float = 256):
    """One path repeated around a point, the centre of the tile unless one is given."""
    return [_path(data, transform=f"rotate({360 * index / count:g} {x:g} {y:g})") for index in range(count)]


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
    "facebook": [_capitals("F", width=136, height=232)],
    # A masked face with two eyes.
    "discord": [_path("M184 164 Q256 148 328 164 L348 168 Q400 240 400 320 Q368 352 328 360 L308 328 Q256 340 204 328 L184 360 Q144 352 112 320 Q112 240 164 168 Z"),
                _circle(212, 256, 20), _circle(300, 256, 20)],
    "google-meet": [_rect(112, 168, 192, 176, 28), _path("M304 232 L400 176 V336 L304 280")],
    # An arrow from the initial to a page of text.
    "google-translate": [_rect(112, 112, 152, 152, 24), _capitals("G", width=60, height=84, x=158, y=146),
                         _path("M312 144 H336 Q360 144 360 168 V232 M328 200 L360 232 L392 200"),
                         _rect(232, 288, 168, 112, 20), _path("M272 328 H360 M272 360 H328")],
    # A smiling message bubble on wheels.
    "waze": [_path("M144 264 C144 180 196 128 268 128 C344 128 392 180 392 244 C392 312 336 352 268 352 H180 Q132 352 120 316 Q144 308 144 264 Z"),
             _dot(232, 216, 14), _dot(312, 216, 14), _path("M224 264 Q272 308 320 264"), _dot(208, 372, 20), _dot(320, 372, 20)],
    # A cat with a raised tail.
    "github": [_path("M152 136 L208 168 Q256 156 304 168 L360 136 V216 Q384 320 304 336 H208 Q128 320 152 216 Z"),
               _path("M216 336 V392 M296 336 V392 M216 372 Q160 384 136 344"), _dot(216, 244, 14), _dot(296, 244, 14)],
    # A wave inside a globe.
    "microsoft-edge": [_circle(256, 256, 140), _path("M120 288 Q144 184 248 184 Q336 184 336 240 Q336 276 288 276 H232 Q232 344 344 364")],
    # A lion's head in a pointed mane.
    "brave": [_path("M256 114 L285 148 L327 133 L335 177 L379 185 L364 227 L398 256 L364 285 L379 327 L335 335 L327 379 L285 364 L256 398 L227 364 L185 379 L177 335 L133 327 L148 285 L114 256 L148 227 L133 185 L177 177 L185 133 L227 148 Z"),
              _dot(212, 232, 16), _dot(300, 232, 16), _path("M232 276 H280 L256 300 Z M212 324 Q256 344 256 300 Q256 344 300 324")],
    # A padlock with an account holder.
    "microsoft-authenticator": [_rect(144, 216, 224, 176, 32), _path("M184 216 V184 A72 72 0 0 1 328 184 V216"),
                                _circle(256, 276, 20), _path("M212 348 Q212 320 256 320 Q300 320 300 348")],
    # A code field with a cursor.
    "google-authenticator": [_rect(112, 176, 288, 160, 36), _dot(176, 256, 18), _dot(232, 256, 18), _dot(288, 256, 18), _path("M344 224 V288")],
    # Four modules, one of them round.
    "good-lock": [_rect(124, 124, 112, 112, 28), _rect(276, 276, 112, 112, 28), _rect(124, 276, 112, 112, 28), _circle(332, 180, 56)],
    # A crank between two wheels.
    "steam": [_circle(316, 200, 72), _circle(316, 200, 28), _circle(168, 332, 40), _path("M256 244 L198 304")],
    "patreon": [_path("M152 384 V216 C152 152 200 128 264 128 C336 128 384 168 384 224 C384 288 336 312 288 320 C240 328 248 384 200 384 Z")],
    # A record with a play arrow.
    "youtube-music": [_circle(256, 256, 140), _circle(256, 256, 92), _path("M236 216 L296 256 L236 296 Z")],
    # A round target with an arrow in it.
    "target": [_path("M283 171 A120 120 0 1 0 341 229 M250 231 A52 52 0 1 0 281 262"),
               _path("M232 280 L336 176 M336 176 V136 L368 104 V144 H408 L376 176 Z")],
    # A bed.
    "airbnb": [_path("M112 160 V376 M112 320 H400 V376 M400 320 V272 Q400 232 360 232 H240 V320"), _circle(176, 264, 28)],
    # The sign that names a channel.
    "slack": [_path("M216 128 L200 384 M312 128 L296 384 M128 208 H384 M128 304 H384")],
    # A tray with a file dropping in.
    "dropbox": [_path("M168 232 H144 Q120 232 120 256 V368 Q120 392 144 392 H368 Q392 392 392 368 V256 Q392 232 368 232 H344 M120 312 H200 L220 344 H292 L312 312 H392 M256 120 V272 M208 224 L256 272 L304 224")],
    # An envelope with a padlock.
    "proton-mail": [_path("M248 352 H136 Q112 352 112 328 V160 Q112 136 136 136 H376 Q400 136 400 160 V208 M120 152 L240 244 Q256 256 272 244 L392 152"),
                    _rect(296, 300, 104, 84, 16), _path("M320 300 V276 A28 28 0 0 1 376 276 V300")],
    # A shield in two halves.
    "bitwarden": [_path("M256 120 L376 152 V256 C376 320 328 368 256 400 C184 368 136 320 136 256 V152 Z M256 120 V400")],
    # A media server of two units.
    "plex": [_rect(120, 128, 272, 112, 24), _rect(120, 272, 272, 112, 24), _dot(176, 184, 16), _dot(176, 328, 16),
             _path("M240 184 H336 M240 328 H336")],
    # A bicycle.
    "strava": [_circle(168, 320, 56), _circle(344, 320, 56),
               _path("M168 320 L212 224 H316 L260 320 Z M212 224 L260 320 M344 320 L304 176 H344 M184 184 H228")],
    # A ball crossed by two curves.
    "xbox": [_circle(256, 256, 140), _path("M160 356 Q192 248 256 200 Q320 248 352 356 M176 144 Q224 152 256 200 Q288 152 336 144")],
    # A phone playing a video.
    "tiktok": [_rect(164, 112, 184, 288, 36), _path("M224 204 L304 256 L224 308 Z")],
    # A delivery van.
    "amazon-shopping": [_path("M144 344 H128 Q112 344 112 328 V176 Q112 160 128 160 H288 V344 H224 M288 216 H344 L400 280 V328 Q400 344 384 344 H376 M296 344 H288"),
                        _circle(184, 344, 36), _circle(336, 344, 36)],
    # A clapperboard.
    "capcut": [_rect(120, 224, 272, 160, 20), _path("M128 224 L116 180 L372 116 L384 160 Z M192 161 L220 201 M272 141 L300 181")],
    # A paint palette.
    "canva": [_path("M256 120 A136 136 0 1 0 256 392 C296 392 296 356 284 336 C268 304 296 284 328 284 H352 C380 284 392 268 392 244 C388 172 328 120 256 120 Z"),
              _dot(192, 236, 16), _dot(240, 184, 16), _dot(312, 196, 16), _dot(200, 304, 16)],
    # Three cartons in a stack.
    "costco": [_rect(196, 120, 120, 120, 16), _rect(120, 264, 120, 120, 16), _rect(272, 264, 120, 120, 16),
               _path("M256 120 V152 M180 264 V296 M332 264 V296")],
    # A gift with a bow.
    "etsy": [_rect(112, 184, 288, 64, 12), _path("M136 248 V392 H376 V248 M256 184 V392 M256 184 C184 184 176 112 220 112 C248 112 256 152 256 184 C256 152 264 112 292 112 C336 112 328 184 256 184")],
    # A suitcase.
    "expedia": [_rect(120, 184, 272, 200, 28), _path("M208 184 V152 Q208 128 232 128 H280 Q304 128 304 152 V184 M176 184 V384 M336 184 V384")],
    # A folder with a download arrow.
    "files-by-google": [_path("M112 176 Q112 152 136 152 H208 L240 184 H376 Q400 184 400 208 V344 Q400 368 376 368 H136 Q112 368 112 344 Z M256 228 V316 M220 280 L256 316 L292 280")],
    # A magnifier over two lines of text.
    "google-lens": [_circle(228, 228, 104), _path("M304 304 L384 384 M180 208 H276 M180 252 H244")],
    # A toy brick with two studs.
    "roblox": [_rect(120, 208, 272, 160, 16), _path("M168 208 V160 H232 V208 M280 208 V160 H344 V208")],
    # A pickaxe.
    "minecraft": [_path("M184 136 C296 112 400 216 376 328 C344 256 256 168 184 136 Z M295 217 L136 376")],
    # A radio with its aerial out.
    "pandora": [_rect(112, 200, 288, 184, 28), _path("M168 200 L344 128 M280 256 H352 M280 304 H352"), _circle(200, 292, 44)],
    # A wand with sparks.
    "picsart": [_path("M136 376 L288 224 M328 120 V168 M328 232 V280 M248 200 H296 M360 200 H408 M384 144 L364 164 M272 144 L292 164 M384 256 L364 236")],
    # An activity band on the diagonal.
    "fitbit": [_rect(188, 172, 136, 168, 36, transform="rotate(45 256 256)"),
               _path("M212 172 L220 112 H292 L300 172 M212 340 L220 400 H292 L300 340 M236 256 H276", transform="rotate(45 256 256)")],
    # An eye.
    "blink": [_path("M112 256 Q256 112 400 256 Q256 400 112 256 Z"), _circle(256, 256, 40)],
    # A yard sign on its post.
    "zillow": [_path("M152 120 V392 M152 160 H392 M224 160 V208 M352 160 V208"), _rect(184, 208, 208, 136, 16),
               _path("M240 308 V276 L288 244 L336 276 V308 Z")],
    # A house with a key.
    "zillow-rentals": [_path("M120 232 L256 120 L392 232 V392 H120 Z"), _circle(208, 304, 32), _path("M240 304 H328 V336 M288 304 V328")],
    # A wind chime with its ring and clapper.
    "chime": [_circle(256, 136, 24), _path("M256 160 V304 M144 192 H368 M160 192 V320 M208 192 V376 M304 192 V376 M352 192 V320"), _circle(256, 328, 24)],
    # A certificate with a seal.
    "coursera": [_path("M256 344 H136 Q112 344 112 320 V160 Q112 136 136 136 H376 Q400 136 400 160 V320 Q400 340 384 344 M168 200 H328 M168 256 H240"),
                 _circle(320, 296, 40), _path("M296 332 V400 L320 380 L344 400 V332")],
    # Two coins, the front one with a rim.
    "coinbase": [_circle(216, 208, 96), _circle(216, 208, 48), _path("M334 227 A88 88 0 1 1 225 328")],
    # A message bubble with three dots.
    "google-chat": [_path("M152 136 H360 Q400 136 400 176 V296 Q400 336 360 336 V392 L296 336 H152 Q112 336 112 296 V176 Q112 136 152 136 Z"),
                    _dot(192, 236, 18), _dot(256, 236, 18), _dot(320, 236, 18)],
    # A slice of pizza.
    "pizza-hut": [_path("M128 176 Q256 112 384 176 L256 400 Z M152 218 Q256 168 360 218"), _dot(224, 256, 18), _dot(292, 264, 18), _dot(256, 320, 18)],
    # A coffee cup in its sleeve.
    "starbucks": [_path("M144 184 H368 M176 184 L188 128 H324 L336 184 M168 184 L192 392 H320 L344 184 M177 248 H335 M185 320 H327")],
    # A list with three ticks.
    "todoist": [_path("M120 160 L144 184 L184 136 M232 160 H392 M120 256 L144 280 L184 232 M232 256 H392 M120 352 L144 376 L184 328 M232 352 H392")],
    # A ring broken on both sides under a slanted bar.
    "garmin-connect": [_path("M128 176 L384 112"), _path("M339 240 A96 96 0 0 0 166 255 M166 321 A96 96 0 0 0 339 336")],
    # Six linked arms around an opening.
    "chatgpt": _turned("M256 216 L214 240 V182 L282 144 C334 124 374 164 366 212", 6),
    # A tail of flame around a globe.
    "firefox": [_path("M300 112 C280 160 312 180 340 212 C392 252 400 316 364 360 C320 408 216 408 164 352 "
                      "C120 300 132 220 176 168 C188 204 240 172 288 204 C272 168 280 136 300 112 Z"),
                _circle(256, 288, 64), _path("M256 224 C226 258 226 318 256 352 M192 288 H320")],
    # An owl's face.
    "duolingo": [_path("M144 148 C176 192 216 196 256 180 C296 196 336 192 368 148 V288 C368 408 144 408 144 288 Z"),
                 _circle(204, 256, 28), _circle(308, 256, 28), _path("M232 304 L256 348 L280 304 Z")],
    "connect-iq-store": [_capitals("IQ", width=152, height=232, gap=56)],
    # Sound waves over an open book.
    "audible": [_path("M136 304 L256 380 L376 304 M136 232 Q256 100 376 232 M172 256 Q256 156 340 256 M208 280 Q256 220 304 280")],
    # A closed book with a ribbon.
    "amazon-kindle": [_path("M144 344 V160 Q144 112 192 112 H368 V384 H184 Q144 384 144 344 Q144 304 184 304 H368"),
                      _path("M240 112 V216 L272 192 L304 216 V112")],
    # Two open rings, one inside the other.
    "pocket-casts": [_path("M384 256 A128 128 0 1 0 256 384 M320 256 A64 64 0 1 0 256 320")],
    # Two hooks that link.
    "shazam": _turned("M248 128 L160 216 C112 264 160 312 208 264 L264 208", 2),
    # A parcel.
    "aliexpress": [_path("M256 120 L376 188 V324 L256 392 L136 324 V188 Z M136 188 L256 256 L376 188 M256 256 V392")],
    # A globe crossed by two currents.
    "google-earth": [_circle(256, 256, 132), _path("M136 204 C184 144 228 192 264 240 C296 280 344 300 384 268"),
                     _path("M126 272 C176 216 212 244 248 292 C284 340 320 352 372 316")],
    # A stack of newspapers with the initial.
    "google-news": [_rect(144, 136, 208, 128, 16, fill="panel", transform="rotate(-10 248 248)"),
                    _rect(160, 148, 200, 128, 16, fill="panel", transform="rotate(9 272 264)"),
                    _rect(128, 184, 256, 192, 16, fill="panel"), _capitals("G", width=72, height=88, x=168, y=236),
                    _path("M280 248 H352 M280 280 H352 M280 312 H336")],
    # A page of text behind the initial.
    "microsoft-word": [_rect(176, 128, 208, 240, 32, fill="panel"), _path("M224 168 H336"),
                       _rect(112, 208, 208, 176, 16, fill="panel"), _capitals("W", width=136, height=96, x=144, y=248)],
    # A pie chart behind the initial.
    "microsoft-powerpoint": [_circle(296, 240, 108, fill="panel"), _path("M296 132 V240 H404"),
                             _rect(112, 208, 200, 176, 16, fill="panel"), _capitals("P", width=72, height=96, x=176, y=248)],
    "google-one": [_capitals("1", width=120, height=232)],
    # Two folded ribbons.
    "microsoft-copilot": _turned("M128 312 L196 152 Q208 128 240 128 H320 L256 240 H216 L172 352 H152 Q112 352 128 312 Z", 2),
    # Twelve unequal rays around an open centre.
    "claude": [_path("M252 212 L243 129 M273 215 L301 145 M291 229 L360 175 M300 250 L379 239 M297 273 L382 307 M283 291 L331 352 "
                     "M262 300 L274 385 M239 297 L211 367 M221 283 L149 340 M212 262 L133 273 M215 240 L134 207 M229 221 L182 161")],
    # The initial beside a column of dots.
    "peacock": [_capitals("P", width=152, height=240, x=128, y=136), _dot(376, 144), _dot(376, 184), _dot(376, 224),
                _dot(376, 264), _dot(376, 304), _dot(376, 344)],
    # An open ring around a disc.
    "crunchyroll": [_path("M318 144 A128 128 0 1 0 376 300"), _dot(288, 256, 24)],
    # A figure jumping.
    "myfitnesspal": [_circle(262, 156, 24), _path("M256 208 L248 288 M256 216 L192 184 L152 128 M256 216 L320 192 L360 160 "
                                                  "M248 288 L128 352 M248 288 L384 352")],
    # A signpost with two arms.
    "komoot": [_path("M176 152 H336 L368 184 L336 216 H176 Z M336 248 H176 L144 280 L176 312 H336 Z M256 112 V152 M256 216 V248 M256 312 V400")],
    # Four blades turning around a square.
    "chase": [_path("M224 128 H320 L384 192 H224 Z M384 224 V320 L320 384 V224 Z M288 384 H192 L128 320 H288 Z "
                    "M128 288 V192 L192 128 V288 Z")],
    "capital-one": [_capitals("C1", width=112, height=232, gap=48)],
    # A chili pepper.
    "chipotle": [_path("M232 180 C280 184 304 216 288 264 C280 292 296 332 336 360 C300 392 240 380 208 332 "
                       "C176 284 168 220 196 192 Q212 176 232 180 Z M232 180 C240 152 260 132 292 128 L316 148 "
                       "M228 216 C212 244 220 288 252 324")],
    # A hen's head with its comb and beak.
    "chick-fil-a": [_path("M304 224 C296 168 216 160 176 208 C136 256 152 328 200 352 C240 376 288 360 312 328"),
                    _path("M300 244 L348 270 L300 296"), _dot(264, 236),
                    _path("M172 196 Q152 156 192 160 Q192 120 236 136 Q252 108 284 140")],
    # Two arrows joined in a double bend.
    "subway": [_path("M352 176 H208 C144 176 144 256 208 256 H304 C368 256 368 336 304 336 H160"),
               _path("M312 136 L352 176 L312 216 M200 296 L160 336 L200 376")],
    # A loaf of bread with three cuts.
    "panera-bread": [_path("M120 300 C120 228 184 188 256 188 C328 188 392 228 392 300 Q392 340 352 340 H160 Q120 340 120 300 Z"),
                     _path("M196 236 L220 284 M248 228 L272 276 M300 236 L324 284")],
    # Three facets that meet at one point.
    "fly-delta": [_path("M128 152 H384 L264 384 H236 L128 312 Z M128 152 L236 270 L384 152 M236 270 L250 384")],
    # Three tracks that meet in the distance.
    "amtrak": [_path("M136 224 Q240 160 376 176 M196 284 Q272 200 400 160 M284 336 Q340 240 408 152")],
    # A route with two stops.
    "transit": [_path("M152 144 V280 C152 368 256 368 256 280 V208 C256 120 360 120 360 208 V368"),
                _circle(152, 224, 24, fill="panel"), _circle(360, 288, 24, fill="panel")],
    # An arrow from one point to the next.
    "citymapper": [_path("M184 224 H280 V184 L352 256 L280 328 V288 H184 Z"), _dot(128, 256, 16), _dot(392, 256, 16)],
    # A trip of four stops around a hub.
    "tripit": [_path("M184 272 V144 M184 272 L288 208 M184 272 H384 M184 272 L288 360"), _circle(184, 144, 28, fill="panel"),
               _circle(288, 208, 22, fill="panel"), _circle(384, 272, 32, fill="panel"), _circle(288, 360, 22, fill="panel"),
               _circle(184, 272, 40, fill="panel")],
    # A rabbit's head.
    "hopper": [_circle(256, 308, 76), _path("M210 248 C176 196 172 132 200 120 C232 124 244 188 240 236"),
               _path("M302 248 C336 196 340 132 312 120 C280 124 268 188 272 236"), _dot(228, 300, 10), _dot(284, 300, 10)],
    # A striped flag on a pole.
    "bank-of-america": [_path("M152 112 V400 M152 136 C200 104 248 104 288 132 C320 152 352 152 384 136 V288 "
                              "C352 304 320 304 288 284 C248 256 200 256 152 288 "
                              "M152 187 C200 155 248 155 288 183 C320 203 352 203 384 187 "
                              "M152 238 C200 206 248 206 288 234 C320 254 352 254 384 238")],
    # A bank building with three columns.
    "pnc": [_path("M128 208 L256 128 L384 208 Z M176 208 V336 M256 208 V336 M336 208 V336 M128 336 H384 M112 384 H400")],
    # A pyramid with rays above it.
    "fidelity-investments": [_path("M256 224 L352 384 H160 Z M256 176 V128 M212 192 L184 152 M300 192 L328 152 M176 232 L132 212 M336 232 L380 212")],
    # Nine dots, three of them open.
    "sofi": [_dot(160, 160, 24), _dot(256, 160, 24), _circle(352, 160, 24), _dot(160, 256, 24), _circle(256, 256, 24),
             _dot(352, 256, 24), _circle(160, 352, 24), _dot(256, 352, 24), _dot(352, 352, 24)],
    # A feather with a notched vane on its quill.
    "robinhood": [_path("M208 320 C172 256 212 176 288 144 L376 136 C372 176 364 200 352 220 L312 228 L332 252 "
                        "C320 268 304 280 288 288 L260 276 L268 300 C252 308 232 316 208 320 Z M144 392 L320 194")],
    # An umbrella.
    "weather-channel": [_path("M124 264 A132 132 0 0 1 388 264 M124 264 A44 44 0 0 1 212 264 A44 44 0 0 1 300 264 A44 44 0 0 1 388 264 "
                              "M256 132 V108 M256 220 V364 A26 26 0 0 0 308 364")],
    # The initials under a drop.
    "weather-underground": [_capitals("WU", width=120, height=144, gap=32, y=240),
                            _path("M332 112 C316 136 308 148 308 162 A24 24 0 0 0 356 162 C356 148 348 136 332 112 Z")],
    # Two streams of wind.
    "windy-com": [_path("M136 152 C152 328 172 408 256 340 C320 296 372 208 392 136 "
                        "M212 152 C212 280 212 388 256 340 C280 312 304 256 320 208")],
    # A cloud with rain.
    "one-weather": [_path("M152 320 C96 320 104 272 144 256 C144 144 224 96 288 160 C312 176 328 200 328 224 "
                          "C384 192 416 256 384 296 Q368 320 344 320 Z M192 360 L176 392 M256 360 L240 392 M320 360 L304 392")],
    # Two curls that link.
    "clime": _turned("M240 272 C144 288 112 192 176 144 C256 80 384 144 376 248", 2),
    # A sail with a small propeller.
    "windfinder": [_path("M120 384 L400 132 L372 372 Z"), *_turned("M300 300 Q324 276 316 260", 3, 300, 300)],
    # Two drops, one in front.
    "rainviewer": [_path("M204 144 C164 184 112 252 112 312 C112 404 296 404 296 312 C296 252 244 184 204 144 Z"),
                   _path("M324 120 C286 166 248 212 248 258 C248 342 400 342 400 258 C400 212 362 166 324 120 Z", fill="panel")],
    # Three rising stripes.
    "adidas-running": [_path("M144 288 L188 352 M216 240 L284 352 M288 192 L388 352")],
    # A runner in mid stride.
    "asics-runkeeper": [_circle(288, 160, 24), _path("M264 208 L232 272 L280 312 L264 376 M260 216 L304 240 L328 208 "
                                                     "M260 216 L208 224 L200 264 M232 272 L192 328 L152 312")],
    # A runner at full stretch.
    "map-my-run": [_circle(312, 168, 24), _path("M272 208 L232 264 L304 312 L376 304 M272 208 L204 212 L160 252 "
                                                "M232 264 L200 328 L112 360 M272 208 L320 248 L376 224")],
    # Four slanted bars of different heights.
    "trainingpeaks": [_path("M140 256 L172 192 M188 320 L276 144 M236 384 L340 176 M340 280 L396 168")],
    # The initial with a signal.
    "zwift-companion": [_capitals("Z", width=168, height=136, x=196, y=212), _path("M104 144 Q144 104 184 144 M128 168 Q144 144 160 168")],
    "relive": [_capitals("RE", width=104, height=200, gap=40)],
    # A class of three, the middle one in front.
    "google-classroom": [_circle(256, 188, 36), _circle(156, 240, 24), _circle(356, 240, 24),
                         _path("M184 364 C184 272 328 272 328 364 M116 348 C116 300 172 288 184 316 M396 348 C396 300 340 288 328 316")],
    # A figure with open arms.
    "khan-academy": [_dot(256, 148, 24),
                     _path("M256 392 C184 350 136 290 148 224 C208 236 244 266 256 308 C268 266 304 236 364 224 C376 290 328 350 256 392 Z")],
    # The initial under a roof.
    "udemy": [_capitals("U", width=160, height=168, y=216), _path("M168 168 L256 120 L344 168")],
    # The initial on a tilted flash card.
    "quizlet": [_rect(120, 152, 272, 208, 24, transform="rotate(-8 256 256)"), _capitals("Q", width=88, height=120)],
    # A sum on a page with two gaps in its edge.
    "photomath": [_path("M224 144 H368 V232 M368 320 V368 H144 V144 H176 M184 216 L264 296 M264 216 L184 296 M312 264 H392 M312 304 H392")],
    # A play button with a bookmark.
    "google-play-books": [_path("M152 128 Q128 128 128 160 V352 Q128 384 152 384 H192 L384 256 L192 128 Z"),
                          _path("M216 144 V280 L244 256 L272 280 V181")],
    # A reader's head over an open book, with a flag.
    "libby": [_path("M112 248 Q184 208 256 248 Q328 208 400 248 V384 Q328 344 256 384 Q184 344 112 384 Z M256 248 V384"),
              _path("M188 228 A56 56 0 1 1 288 236 M344 220 V144 H392 V184 H344")],
    "goodreads": [_capitals("G", width=168, height=232)],
    "wattpad": [_capitals("WA", width=128, height=176, gap=32)],
    # An open book with a bookmark.
    "readera": [_path("M112 200 Q184 160 256 200 Q328 160 400 200 V368 Q328 336 256 368 Q184 336 112 368 Z M256 200 V368 M152 232 H208 M152 272 H208"),
                _path("M304 128 H368 V408 L336 376 L304 408 Z", fill="panel")],
    # A flame.
    "ai-dungeon": [_path("M240 112 C248 184 136 208 144 296 C152 360 208 400 264 392 C336 384 384 320 360 248 "
                         "C344 216 328 200 328 168 C320 216 296 248 272 248 C288 208 288 152 240 112 Z")],
    # Three rings and a cross, as on a game pad.
    "gaming-hub": [_circle(168, 192, 40), _path("M296 160 L360 224 M360 160 L296 224"), _circle(168, 328, 40), _circle(328, 328, 40)],
    # A shopping cart.
    "kroger": [_path("M112 144 C152 144 156 192 176 248 C204 324 348 324 384 212 M176 208 H376 M200 208 L244 284 L284 208 L324 284 L360 208"),
               _dot(212, 364, 16), _dot(340, 364, 16)],
    # The initial under an arch.
    "affirm": [_path("M148 300 C116 216 172 136 256 136 C340 136 396 216 364 300"), _capitals("A", width=112, height=136, y=232)],
    # Six feathers on a spine.
    "usaa": [_path("M256 136 V376 M136 180 L220 220 M136 228 L220 268 M136 276 L220 316 M292 220 L376 260 M292 268 L376 308 M292 316 L376 356")],
    # A keyhole inside a ring that is open at the left.
    "proton-authenticator": [_path("M152 316 A120 120 0 1 0 152 196 M256 258 V312"), _circle(256, 232, 26)],
    "wikipedia": [_capitals("W", width=232, height=176)],
    # A flame with a heart in it.
    "fandom": [_path("M146 168 L204 205 L300 116 V175 L374 234 V308 L256 404 L138 308 V227 Z"),
               _path("M256 284 C234 248 194 270 205 303 L256 350 L307 303 C318 270 278 248 256 284 Z")],
    # Two arrows that turn into each other.
    "smart-switch": _turned("M256 224 C176 224 152 184 176 144 C200 104 280 104 312 144 C328 164 336 184 336 216 M300 184 L336 220 L372 184", 2),
    # A lever in a speech bubble.
    "steam-chat": [_path("M176 136 H336 Q384 136 384 184 V304 Q384 352 336 352 H216 L152 400 V344 Q128 328 128 304 V184 Q128 136 176 136 Z"),
                   _path("M216 280 L280 232"), _circle(200, 296, 22, fill="panel"), _circle(304, 216, 32, fill="panel")],
    # A desk globe on its stand.
    "samsung-global-goals": [_circle(248, 232, 96), _path("M152 232 H344 M248 136 C208 180 208 284 248 328"),
                             _path("M312 121 A128 128 0 0 1 248 360 V392 M184 392 H312")],
    # A map pin over a ring on the ground.
    "samsung-find": [_path("M256 336 C224 304 168 252 168 200 A88 88 0 1 1 344 200 C344 252 288 304 256 336 Z"), _circle(256, 200, 32),
                     _ellipse(256, 384, 104, 20)],
    # A note whose flag is a play button.
    "sound-connect": [_circle(224, 312, 72), _path("M208 242 V128 L384 224 L286 275")],
    # Two orbits around a core.
    "battle-net": [_ellipse(256, 256, 152, 64, transform="rotate(45 256 256)"), _ellipse(256, 256, 152, 64, transform="rotate(135 256 256)"),
                   _dot(256, 256, 20)],
    "samsung-members": [_capitals("M", width=192, height=232)],
    # The initial inside a rounded triangle, point down.
    "proton-vpn": [_path("M144 160 H368 Q392 160 380 184 L276 376 Q256 408 236 376 L132 184 Q120 160 144 160 Z"),
                   _capitals("V", width=112, height=104, y=212)],
    # The initial between two dots.
    "t-life": [_capitals("T", width=160, height=224), _dot(120, 256, 16), _dot(392, 256, 16)],
    # Two screens that lock into each other, on a stand.
    "samsung-tv-plus": [_path("M320 152 H160 Q128 152 128 184 V288 H320 M192 208 H352 Q384 208 384 240 V352 H192 M240 352 V376 H288 V352")],
    # A gear on the front of two wallpapers.
    "wallpaper-engine": [_rect(120, 120, 208, 208, 36), _rect(184, 184, 208, 208, 36, fill="panel"), _circle(288, 288, 40),
                         *_turned("M288 236 V228", 8, 288, 288)],
    "mochi-health": [_capitals("MH", width=112, height=176, gap=40)],
    # The initial over a keyboard.
    "gboard": [_capitals("G", width=88, height=152, y=108), _rect(128, 308, 256, 96, 16), _path("M168 356 H200 M240 356 H272 M312 356 H344")],
    # A lens inside a crop mark.
    "inshot": [_path("M176 108 V336 H404 M108 176 H336 V404"), _circle(256, 256, 40)],
    # The initial inside five dots, as on a film reel.
    "kinemaster": [_capitals("K", width=80, height=120), _dot(256, 128, 16), _dot(378, 216, 16), _dot(331, 360, 16),
                   _dot(181, 360, 16), _dot(134, 216, 16)],
    # A flag with a notch, a triangle that points into the notch and two bars.
    "powerdirector": [_path("M112 144 H328 L224 256 L328 368 H112 Z M256 256 L312 220 V292 Z M356 200 V312 M404 176 V336")],
    # Two tilted blocks.
    "filmora": [_path("M150 172 L226 96 L286 157 L210 233 Z M180 316 L309 187 L385 263 L256 392 Z")],
    # A star inside a frame that is open at the left, with a play mark in the opening.
    "vivavideo": [_path("M184 136 H320 A80 80 0 0 1 400 216 V296 A80 80 0 0 1 320 376 H184 M112 208 L192 256 L112 304 Z"),
                  _path("M296 192 L315 230 L357 236 L326 266 L334 308 L296 288 L258 308 L266 266 L235 236 L277 230 Z")],
    # A star over a wavy line.
    "videoshow": [_path("M256 108 L283 183 L363 185 L300 234 L322 311 L256 266 L190 311 L212 234 L149 185 L229 183 Z"),
                  _path("M136 388 A52 52 0 0 1 216 388 A52 52 0 0 0 296 388 A52 52 0 0 1 376 388")],
    # Three arcs around one centre. Each turns further than the one outside it.
    "alight-motion": [_path("M139.6 158.3 A152 152 0 0 1 408 256 M189.2 176.3 A104 104 0 1 1 291.6 353.7 M236.8 203.4 A56 56 0 1 1 223.9 301.9")],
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
