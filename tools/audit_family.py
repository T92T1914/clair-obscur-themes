#!/usr/bin/env python3
"""Measure every icon master against the family rules in docs/art-direction.md."""

from __future__ import annotations

import argparse
import base64
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from themeforge.icon_coverage import COVERAGE_CATALOG, COVERAGE_GLYPHS, render_coverage  # noqa: E402
from themeforge.icon_coverage import VERSION as NEXT  # noqa: E402
from themeforge.icon_family import FAMILY_GLYPHS  # noqa: E402
from themeforge.icons import icon_catalog, load_icon_tokens, render_icons, VERSION  # noqa: E402

# The numbers of the "Family rules" section in docs/art-direction.md, in artboard units.
STROKE_RANGE = (15.0, 17.0)
SAFE_RADIUS = 205.0
LONG_SIDE_RANGE = (240, 320)
MAX_COVERAGE = 0.24
MAX_FILLED = 48.0
EARLIER = "0.33.0"  # The last revision drawn before the rules.
RULES = ("stroke", "ends", "safe", "size", "coverage", "fill")


def _linear(transform: str) -> tuple[float, float, float, float]:
    """Return the linear part of a transform list as (a, b, c, d), without translation."""
    result = (1.0, 0.0, 0.0, 1.0)
    for name, raw in re.findall(r"([a-zA-Z]+)\(([^)]*)\)", transform):
        values = [float(value) for value in re.split(r"[\s,]+", raw.strip())]
        if name == "translate":
            continue
        if name == "scale":
            step = (values[0], 0.0, 0.0, values[-1])
        elif name == "rotate":
            angle = math.radians(values[0])
            step = (math.cos(angle), math.sin(angle), -math.sin(angle), math.cos(angle))
        elif name == "skewX":
            step = (1.0, 0.0, math.tan(math.radians(values[0])), 1.0)
        elif name == "skewY":
            step = (1.0, math.tan(math.radians(values[0])), 0.0, 1.0)
        elif name == "matrix":
            step = tuple(values[:4])
        else:
            raise ValueError(f"Unmeasured transform: {name}")
        result = _multiply(result, step)
    return result


def _multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return (a * e + c * f, b * e + d * f, a * g + c * h, b * g + d * h)


def _stretch(matrix) -> tuple[float, float]:
    """Smallest and largest factor a linear map applies to a length (singular values)."""
    a, b, c, d = matrix
    total = a * a + b * b + c * c + d * d
    area = abs(a * d - b * c)
    spread = math.sqrt(max(total * total - 4 * area * area, 0.0))
    return math.sqrt(max(total - spread, 0.0) / 2), math.sqrt((total + spread) / 2)


def source_findings(svg: bytes | str) -> dict[str, str]:
    """Check stroke width and line ends from the drawing's own attributes."""
    root = ET.fromstring(svg)
    found: dict[str, str] = {}

    def walk(element: ET.Element, inherited: dict[str, str], matrix) -> None:
        attributes = {**inherited, **{key: value for key, value in element.attrib.items() if key != "transform"}}
        if "style" in element.attrib:
            raise ValueError("Unmeasured style attribute")
        matrix = _multiply(matrix, _linear(element.attrib.get("transform", "")))
        if len(element):
            for child in element:
                walk(child, attributes, matrix)
            return
        if attributes.get("stroke", "none") == "none":
            return
        width = float(attributes["stroke-width"])
        narrow, wide = (width * factor for factor in _stretch(matrix))
        if round(narrow, 3) < STROKE_RANGE[0] or round(wide, 3) > STROKE_RANGE[1]:
            found["stroke"] = f"stroke {narrow:.1f} to {wide:.1f}"
        if (attributes.get("stroke-linecap") != "round"
                or attributes.get("stroke-linejoin") != "round"):
            found["ends"] = "a cap or join that is not round"

    # The first child that draws is the tile itself. Everything after it is glyph.
    for element in list(root)[1:]:
        walk(element, {}, (1.0, 0.0, 0.0, 1.0))
    return found


def measured_findings(measure: dict) -> dict[str, str]:
    """Check the rendered reach, size, ink and filled shapes."""
    found: dict[str, str] = {}
    long_side = max(measure["width"], measure["height"])
    if measure["reach"] > SAFE_RADIUS:
        found["safe"] = f"reaches {measure['reach']:.0f} from the centre"
    if not LONG_SIDE_RANGE[0] <= long_side <= LONG_SIDE_RANGE[1]:
        found["size"] = f"long side {long_side}"
    if measure["coverage"] > MAX_COVERAGE:
        found["coverage"] = f"ink covers {measure['coverage']:.0%}"
    if measure["filled"] > MAX_FILLED:
        found["fill"] = f"filled shape {measure['filled']:.0f} across"
    return found


def exceptions(document: str) -> dict[tuple[str, str], str]:
    """Read the exception table: | `tile` | rule | reason |."""
    marker = "### Listed exceptions"
    if marker not in document:
        raise ValueError("docs/art-direction.md has no listed exceptions section")
    section = document.split(marker, 1)[1].split("\n## ", 1)[0]
    listed = {}
    for tile, rule, reason in re.findall(r"^\| `([^`]+)` \| (\w+) \| ([^|]*) \|$", section, re.MULTILINE):
        if rule not in RULES or not reason.strip():
            raise ValueError(f"Exception for {tile} needs a known rule and a reason")
        listed[tile, rule] = reason.strip()
    return listed


def render(tiles: list[dict], sheets: list[dict]) -> dict:
    result = subprocess.run(["node", str(ROOT / "tools/render_family.mjs")], cwd=ROOT,
                            input=json.dumps({"tiles": tiles, "sheets": sheets}).encode("utf-8"),
                            capture_output=True, timeout=600)
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip())
    return json.loads(result.stdout)


def audit(tiles: list[dict], listed: dict, sheets: list[dict] | None = None,
          renderer=render) -> tuple[dict[str, dict[str, str]], list[str]]:
    """Return findings by tile, after listed exceptions, and the sheet images."""
    result = renderer(tiles, sheets or [])
    findings: dict[str, dict[str, str]] = {}
    for tile, measure in zip(tiles, result["measured"], strict=True):
        found = {**source_findings(tile["svg"]), **measured_findings(measure)}
        for rule, detail in found.items():
            if (tile["name"], rule) not in listed:
                findings.setdefault(tile["name"], {}).setdefault(rule, detail)
    return findings, result["images"]


def pack_tiles(version: str = VERSION) -> list[dict]:
    """Every master of one artwork revision, both appearances, in pack order."""
    if version == NEXT:  # In development: the current revision with the new tiles after it.
        files, catalog = render_coverage(load_icon_tokens()), [*icon_catalog(), *COVERAGE_CATALOG]
    else:
        files, catalog = render_icons(load_icon_tokens(version), version=version), icon_catalog(version)
    return [{"name": entry["id"], "appearance": appearance,
             "svg": files[f"{appearance}/{entry['id']}.svg"].decode("utf-8")}
            for appearance in ("Clair", "Obscur") for entry in catalog]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit 1 when any tile breaks a rule")
    parser.add_argument("--artwork", choices=(EARLIER, VERSION, NEXT), default=NEXT,
                        help="the revision in development (default), the current one, or the last drawn before the rules")
    parser.add_argument("--sheets", type=Path, help="save one contact sheet per appearance here, "
                        "and a second one that marks what the revision redrew or added to the rules")
    parser.add_argument("--date", default="current", help="name part of the contact sheets")
    args = parser.parse_args(argv)
    tiles = pack_tiles(args.artwork)
    listed = exceptions((ROOT / "docs/art-direction.md").read_text(encoding="utf-8"))
    changed = {VERSION: FAMILY_GLYPHS, NEXT: COVERAGE_GLYPHS}.get(args.artwork)
    kinds = [("", [])] + ([("-changed", list(changed))] if changed else [])
    named = [(appearance.lower() + suffix,
              {"tiles": [tile for tile in tiles if tile["appearance"] == appearance],
               "dark": appearance == "Obscur", "marked": marked})
             for suffix, marked in kinds for appearance in ("Clair", "Obscur")] if args.sheets else []
    findings, images = audit(tiles, listed, [sheet for _, sheet in named])
    if args.sheets:
        args.sheets.mkdir(parents=True, exist_ok=True)
        for (name, _), image in zip(named, images, strict=True):
            (args.sheets / f"contact-sheet-{args.date}-{name}.png").write_bytes(base64.b64decode(image))
    for name, found in findings.items():
        print(f"{name}: " + "; ".join(f"{rule}, {detail}" for rule, detail in found.items()))
    totals = {rule: sum(rule in found for found in findings.values()) for rule in RULES}
    print(f"{len(findings)} of {len(tiles) // 2} tiles of artwork {args.artwork} break a rule: "
          + ", ".join(f"{rule} {count}" for rule, count in totals.items()))
    return 1 if args.check and findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
