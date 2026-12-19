"""Design Tokens Community Group export of the two token files.

The sets and the resolver follow the Design Tokens Format Module and the
Resolver Module, both version 2025.10, which are Community Group reports and
not W3C Standards. The tokens stay in ``tokens.json`` and
``tokens-monochrome.json``. This module only writes them in the shared format.

The resolver has two independent modifiers. ``identity`` picks the values the
colored or the monochrome token file holds, and ``appearance`` picks Clair or
Obscur. Identity files define ``identity.<appearance>.<role>`` and appearance
files define ``color.<role>`` as an alias of one of those, so the two
modifiers touch different tokens and any pair of contexts resolves.
"""

from __future__ import annotations

import json
from pathlib import Path, PurePosixPath

from .tokens import ROLES, rgb

VERSION = "2025.10"
RESOLVER = "clair-obscur.resolver.json"
SCHEMA = "https://www.designtokens.org/schemas/2025.10/resolver.json"
IDENTITIES = {"colored": "tokens.json", "monochrome": "tokens-monochrome.json"}
APPEARANCES = {"clair": "Clair", "obscur": "Obscur"}
REFERENCE_EXTENSION = "com.clair-obscur.source"


def _color(hex_color: str) -> dict:
    components = [channel / 255 for channel in rgb(hex_color)]
    return {"$type": "color",
            "$value": {"colorSpace": "srgb", "components": components, "hex": hex_color.lower()}}


def _hex(value: dict) -> str:
    if value.get("colorSpace") != "srgb" or "alpha" in value:
        raise ValueError("Expected an opaque srgb color")
    channels = [round(component * 255) for component in value["components"]]
    if len(channels) != 3 or any(not 0 <= channel <= 255 for channel in channels):
        raise ValueError("Expected three srgb components between 0 and 1")
    text = "#" + "".join(f"{channel:02x}" for channel in channels)
    if value.get("hex", text).lower() != text:
        raise ValueError(f"The hex fallback {value['hex']} does not match its components")
    return text


def _text(document: dict) -> bytes:
    return (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _identity_file(name: str, source: str, document: dict) -> dict:
    group = {"$description": f"Role colors of the {name} identity, from {source}.",
             "$extensions": {REFERENCE_EXTENSION: {"file": source, "version": document["version"]}}}
    for appearance, theme in APPEARANCES.items():
        values = document["themes"][theme]
        group[appearance] = {role: _color(values[role]) for role in sorted(ROLES)}
    return {"identity": group}


def _appearance_file(appearance: str) -> dict:
    return {"color": {"$description": f"Role colors of {APPEARANCES[appearance]}, as aliases of the identity tokens.",
                      **{role: {"$type": "color", "$value": f"{{identity.{appearance}.{role}}}"}
                         for role in sorted(ROLES)}}}


def render(colored: dict, monochrome: dict) -> dict[str, bytes]:
    """Return every design token file as bytes, keyed by its path under the output."""
    sources = {"colored": colored, "monochrome": monochrome}
    files = {}
    for name, document in sources.items():
        files[f"identity/{name}.tokens.json"] = _text(_identity_file(name, IDENTITIES[name], document))
    for appearance in APPEARANCES:
        files[f"appearance/{appearance}.tokens.json"] = _text(_appearance_file(appearance))
    resolver = {
        "$schema": SCHEMA,
        "name": "Clair and Obscur",
        "version": VERSION,
        "description": "Two identities, colored and monochrome, and two appearances, Clair and Obscur.",
        "sets": {},
        "modifiers": {
            "identity": {
                "description": "Which token file the values come from.",
                "contexts": {name: [{"$ref": f"identity/{name}.tokens.json"}] for name in IDENTITIES},
                "default": "monochrome",
            },
            "appearance": {
                "description": "Clair is the light appearance and Obscur is the dark one.",
                "contexts": {name: [{"$ref": f"appearance/{name}.tokens.json"}] for name in APPEARANCES},
                "default": "obscur",
            },
        },
        "resolutionOrder": [{"$ref": "#/modifiers/identity"}, {"$ref": "#/modifiers/appearance"}],
    }
    files[RESOLVER] = _text(resolver)
    return files


def _flatten(node: dict, prefix: str = "") -> dict[str, dict]:
    tokens = {}
    for key, value in node.items():
        if key.startswith("$"):
            continue
        path = f"{prefix}.{key}" if prefix else key
        if "$value" in value:
            tokens[path] = value
        else:
            tokens.update(_flatten(value, path))
    return tokens


def _safe_ref(reference: str) -> str:
    path = PurePosixPath(reference)
    if path.is_absolute() or ".." in path.parts or "\\" in reference or ":" in reference:
        raise ValueError(f"Unsafe resolver reference: {reference!r}")
    return reference


def resolve(files: dict[str, bytes], identity: str, appearance: str) -> dict[str, str]:
    """Apply one context of each modifier, in resolution order, and return role -> hex."""
    resolver = json.loads(files[RESOLVER])
    selection = {"identity": identity, "appearance": appearance}
    tokens: dict[str, dict] = {}
    for step in resolver["resolutionOrder"]:
        name = step["$ref"].removeprefix("#/modifiers/")
        for source in resolver["modifiers"][name]["contexts"][selection[name]]:
            tokens.update(_flatten(json.loads(files[_safe_ref(source["$ref"])])))

    def value(path: str, seen: tuple = ()) -> str:
        if path in seen or path not in tokens:
            raise ValueError(f"Unresolved or circular alias: {path}")
        raw = tokens[path]["$value"]
        if isinstance(raw, str):
            if not (raw.startswith("{") and raw.endswith("}")):
                raise ValueError(f"Expected a color object or an alias at {path}")
            return value(raw[1:-1], seen + (path,))
        return _hex(raw)

    return {path.removeprefix("color."): value(path) for path in tokens if path.startswith("color.")}


def reconstruct(files: dict[str, bytes]) -> dict[str, dict]:
    """Rebuild the ``themes`` table of each token file from the four contexts."""
    return {IDENTITIES[identity]: {theme: resolve(files, identity, appearance)
                                   for appearance, theme in APPEARANCES.items()}
            for identity in IDENTITIES}


def write(root: Path, colored: dict, monochrome: dict) -> None:
    root = Path(root)
    expected = render(colored, monochrome)
    for relative, payload in expected.items():
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)


def check(root: Path, colored: dict, monochrome: dict) -> None:
    """Raise unless ``root`` holds exactly the expected files with exact bytes."""
    root = Path(root)
    expected = render(colored, monochrome)
    if not root.is_dir():
        raise ValueError(f"The design token directory is missing: {root}")
    actual = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file()}
    if actual != set(expected):
        raise ValueError("The design token files differ from the expected set: "
                         f"missing {sorted(set(expected) - actual)}, extra {sorted(actual - set(expected))}")
    for relative, payload in expected.items():
        if (root / relative).read_bytes() != payload:
            raise ValueError(f"Design token file differs from the tokens: {relative}")
