"""The project site names its own tab icon, drawn from the Obscur tokens."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from urllib.parse import unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.icons = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") == "icon":
            self.icons.append(attributes.get("href", ""))


class SiteIconTests(unittest.TestCase):
    def test_the_page_carries_one_inline_icon_in_token_colors(self):
        # Without a named icon a browser asks the host for /favicon.ico, which answers 404.
        links = Links()
        links.feed((ROOT / "web/index.html").read_text(encoding="utf-8"))
        self.assertEqual(len(links.icons), 1)
        kind, _, drawing = links.icons[0].partition(",")
        self.assertEqual(kind, "data:image/svg+xml")
        drawing = unquote(drawing)
        self.assertEqual(ET.fromstring(drawing).tag, "{http://www.w3.org/2000/svg}svg")
        palette = json.loads((ROOT / "tokens-monochrome.json").read_text(encoding="utf-8"))["themes"]["Obscur"]
        self.assertEqual(set(re.findall(r"#[0-9a-f]{6}", drawing)), {palette["canvas"], palette["text"]})


if __name__ == "__main__":
    unittest.main()
