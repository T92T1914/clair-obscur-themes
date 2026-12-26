import hashlib
from html.parser import HTMLParser
import io
import json
import os
import re
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from preview import PORTABLE_ARCHIVE, PORTABLE_CHECKSUMS, ROOT, build_preview, preview_files, source_files, source_identity
from themeforge.build import build_release
from themeforge.guides import GUIDE_HEADINGS, JOURNEY_HEADINGS, guide_anchor, render_guides


class PageLinks(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = [], []
        self.code, self.named_pre = [], []
        self.select_options, self._select = {}, None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a':
            self.links.append(attrs)
        if tag == 'code':
            self.code.append(attrs)
        if tag == 'pre' and 'aria-label' in attrs:
            self.named_pre.append(attrs)
        if tag == 'select':
            self._select = attrs.get('id')
            self.select_options[self._select] = []
        if tag == 'option' and self._select is not None:
            self.select_options[self._select].append(attrs)

    def handle_endtag(self, tag):
        if tag == 'select':
            self._select = None


class PreviewTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.artifacts = self.base / 'artifacts'
        build_release(ROOT / 'tokens.json', self.artifacts)

    def test_mapping_labels_and_routes_survive_hosted_and_portable_static_output(self):
        files = preview_files(ROOT, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'], archive.read('index.html'))
        for payload in pages:
            page = payload.decode()
            cards = dict(re.findall(
                r'<article class="icon-card" data-icon-function="([^"]+)" (.*?)</article>',
                page, re.DOTALL))
            self.assertEqual(len(cards), 300)
            self.assertEqual(sum('data-icon-mapping="included"' in card for card in cards.values()), 277)
            self.assertEqual(sum('data-icon-mapping="manual"' in card for card in cards.values()), 23)
            for identifier, included in (('google-chrome', True), ('us-bank', False),
                                         ('phone', True), ('browser', False), ('calendar', False)):
                card = cards[identifier]
                self.assertIn('Mapping included' if included else 'No exact mapping recorded', card)
                self.assertIn('href="#icon-pack-instructions"' if included else
                              'href="#icon-manual-instructions"', card)
                self.assertEqual(card.count('<img '), 2)
            parsed = PageLinks(page)
            self.assertEqual([item['value'] for item in parsed.select_options['icon-mapping']],
                             ['all', 'included', 'manual'])
            self.assertIn('264 of 276 named app packages', page)
            self.assertIn('does not prove that an installed app', page)
            self.assertIn('Signed APK delivery is private', page)
            # Both short routes must be ordinary visible content, not depend on
            # JavaScript opening a disclosure or on a PNG acting as an installer.
            for anchor in ('icon-pack-instructions', 'icon-manual-instructions'):
                before = page[:page.index('id="' + anchor + '"')]
                self.assertEqual(before.count('<details'), before.count('</details>'))
                self.assertEqual(parsed.ids.count(anchor), 1)

    def test_site_and_downloads_are_repeatable_and_all_hashes_match(self):
        first = preview_files(ROOT, self.artifacts)
        self.assertEqual(first, preview_files(ROOT, self.artifacts))
        manifest = json.loads(first['site-manifest.json'])
        for path, digest in manifest['files'].items():
            self.assertEqual(hashlib.sha256(first[path]).hexdigest(), digest)
        release = json.loads(first['downloads/artifact-manifest.json'])
        for entry in release['files']:
            self.assertEqual(hashlib.sha256(first['downloads/' + entry['path']]).hexdigest(), entry['sha256'])

    def test_code_literals_are_protected_in_hosted_and_portable_preview(self):
        files = preview_files(ROOT, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'], archive.read('index.html'))
        for page in pages:
            parsed = PageLinks(page.decode())
            self.assertTrue(parsed.code)
            self.assertTrue(all(node.get('translate') == 'no' for node in parsed.code))
            self.assertTrue(parsed.named_pre)
            self.assertTrue(all(node.get('translate') != 'no' for node in parsed.named_pre))

    def test_clair_equicord_chooser_uses_corrected_package_without_replacing_original(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        corrected = 'equicord/Clair-Equicord-0.1.2.theme.css'
        original = 'equicord/Clair.theme.css'
        record = next(item for item in manifest['downloads']
                      if item['platform'] == 'equicord' and item['name'] == 'Clair')
        self.assertEqual(record['path'], corrected)
        self.assertEqual(record['version'], '0.1.2')
        self.assertEqual(len(manifest['downloads']), 17)
        self.assertEqual(len({item['path'] for item in manifest['downloads']}), 13)
        self.assertEqual(len(manifest['files']), 35)
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            for delivery in (files, {path: archive.read(path) for path in archive.namelist()}):
                page = delivery['index.html'].decode()
                card = re.search(r'<article id="equicord-clair".*?</article>', page, re.DOTALL).group()
                self.assertIn('Preview 0.1.2', card)
                self.assertIn(f'href="downloads/{corrected}"', card)
                self.assertNotIn(f'href="downloads/{original}"', card)
                guide = re.search(r'<div[^>]+id="guide-equicord-clair".*?</div>', page, re.DOTALL).group()
                self.assertIn('Package 0.1.2.', guide)
                self.assertIn(f'href="downloads/{corrected}"', guide)
                self.assertEqual(hashlib.sha256(delivery['downloads/' + original]).hexdigest(),
                                 '0f3337db8fc9ea35ff52e36e0d1028d242f1af30e2c1edd144af11939173f847')
                self.assertIn('@version 0.1.2', delivery['downloads/' + corrected].decode())
                release = 'https://github.com/T92T1914/clair-obscur-themes/releases/download/v0.1.1'
                self.assertIn(f'id="released-source" href="{release}/source.zip"', page)
                self.assertIn(f'id="released-checksums" href="{release}/release-SHA256SUMS"', page)

    def test_corrected_clair_package_retains_source_license_snapshot(self):
        snapshot = {path.relative_to(self.artifacts).as_posix(): path.read_bytes()
                    for path in self.artifacts.rglob('*') if path.is_file()}
        corrected = 'equicord/Clair-Equicord-0.1.2.theme.css'
        snapshot[corrected] = snapshot[corrected].replace(
            b'Permission is hereby granted', b'Permission was omitted')
        with patch('preview._verify_owned', return_value=snapshot):
            with self.assertRaisesRegex(ValueError, 'Source license differs.*Clair focus'):
                preview_files(ROOT, self.artifacts)

    def test_chooser_has_explicit_target_and_independent_package_appearance_in_both_deliveries(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        targets = {item['platform'] for item in manifest['downloads']}
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'], archive.read('index.html'))
        for page_bytes in pages:
            page = page_bytes.decode()
            parsed = PageLinks(page)
            options = parsed.select_options['package-target']
            self.assertEqual(options[0]['value'], '')
            self.assertIn('selected', options[0])
            self.assertEqual({option['value'] for option in options[1:]}, targets)
            self.assertEqual(len(options), len(targets) + 1)
            self.assertEqual([option['value'] for option in options if 'selected' in option], [''])
            appearances = parsed.select_options['package-appearance']
            self.assertEqual({option['value'] for option in appearances}, {'Clair', 'Obscur'})
            self.assertEqual([option['value'] for option in appearances if 'selected' in option], ['Obscur'])
            chooser = re.search(r'<div id="package-chooser"[^>]+>', page).group()
            self.assertIn(' hidden', chooser)
            self.assertIn('Package appearance stays independent', page)
            self.assertEqual(page.count('class="download-card"'), 17)
            self.assertEqual(len([link for link in parsed.links if link.get('class') == 'guide-link']), 18)
            self.assertNotIn('{{', page)

    def test_chooser_catalog_preserves_alias_and_paired_routes_from_the_verified_manifest(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        routes = {}
        for item in manifest['downloads']:
            for appearance in ('Clair', 'Obscur') if item['platform'] == 'opera-gx' else (item['name'],):
                anchor = f'guide-{item["platform"]}-{appearance.lower()}'
                routes[item['platform'], appearance] = item['path'], anchor
        self.assertEqual(len(routes), 18)
        self.assertEqual(len({value[0] for value in routes.values()}), 13)
        for appearance in ('Clair', 'Obscur'):
            for alias in ('edge', 'brave'):
                self.assertEqual(routes[alias, appearance][0], routes['chrome', appearance][0])
                self.assertNotEqual(routes[alias, appearance][1], routes['chrome', appearance][1])
        self.assertEqual(routes['opera-gx', 'Clair'][0], routes['opera-gx', 'Obscur'][0])
        self.assertNotEqual(routes['opera-gx', 'Clair'][1], routes['opera-gx', 'Obscur'][1])
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'].decode(), archive.read('index.html').decode())
        for page in pages:
            for (platform, appearance), (path, anchor) in routes.items():
                card_id = f'{platform}-paired' if platform == 'opera-gx' else f'{platform}-{appearance.lower()}'
                card = re.search(rf'<article id="{card_id}".*?</article>', page, re.DOTALL).group()
                self.assertIn(f'href="downloads/{path}"', card)
                self.assertIn(f'class="guide-link" href="#{anchor}"', card)
                package = re.search(rf'<div[^>]+id="{anchor}".*?</div>', page, re.DOTALL).group()
                record = next(entry for entry in manifest['files'] if entry['path'] == path)
                self.assertIn(record['sha256'], package)

    def test_local_package_checker_uses_only_verified_card_sizes_and_existing_guide_hashes(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        records = {item['path']: item for item in manifest['files']}
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'].decode(), archive.read('index.html').decode())
        for page in pages:
            cards = re.findall(r'<article id="([^"]+)" class="download-card" data-package-bytes="(\d+)".*?</article>',
                               page, re.DOTALL)
            self.assertEqual(len(cards), len(manifest['downloads']))
            route_hashes = {}
            sizes = []
            for item in manifest['downloads']:
                card_id = f'{item["platform"]}-paired' if item['platform'] == 'opera-gx' else f'{item["platform"]}-{item["name"].lower()}'
                record = records[item['path']]
                self.assertIn((card_id, str(record['bytes'])), cards)
                sizes.append(record['bytes'])
                for appearance in ('Clair', 'Obscur') if item['platform'] == 'opera-gx' else (item['name'],):
                    anchor = guide_anchor(item['platform'], appearance)
                    guide = re.search(rf'<div[^>]+id="{anchor}".*?</div>', page, re.DOTALL).group()
                    self.assertIn(f'href="downloads/{item["path"]}"', guide)
                    self.assertIn(f'<code translate="no">{record["sha256"]}</code>', guide)
                    route_hashes[anchor] = record['sha256']
            self.assertEqual(max(sizes), 14037)
            self.assertEqual(len(route_hashes), 18)
            self.assertEqual(len(set(route_hashes.values())), 13)
            self.assertEqual({anchor for anchor, digest in route_hashes.items()
                              if digest == route_hashes['guide-chrome-clair']},
                             {'guide-chrome-clair', 'guide-edge-clair', 'guide-brave-clair'})
            self.assertEqual({anchor for anchor, digest in route_hashes.items()
                              if digest == route_hashes['guide-opera-gx-clair']},
                             {'guide-opera-gx-clair', 'guide-opera-gx-obscur'})

    def test_local_package_checker_is_hidden_until_initialized_with_static_manual_fallback(self):
        files = preview_files(ROOT, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            pages = (files['index.html'].decode(), archive.read('index.html').decode())
        for page in pages:
            checker = re.search(r'<div id="local-package-checker"[^>]+>', page).group()
            self.assertIn(' hidden', checker)
            control = re.search(r'<input id="local-package-file"[^>]+>', page).group()
            self.assertIn('type="file"', control)
            self.assertNotIn('multiple', control)
            self.assertNotIn('accept=', control)
            self.assertIn('role="status"', re.search(r'<p id="local-package-status"[^>]+>', page).group())
            self.assertIn('does not authenticate the reference or file origin', page)
            self.assertEqual(page.count('class="download-card"'), 17)
            self.assertEqual(page.count('class="package-hash"'), 18)
            self.assertIn('downloads/SHA256SUMS', page)
            self.assertIn('<noscript>', page)

    def test_source_archive_contains_rebuild_inputs_without_runtime_state(self):
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            names = set(archive.namelist())
            self.assertTrue({'README.md', 'tokens.json', 'build.py', 'preview.py', 'LICENSE'} <= names)
            self.assertEqual(archive.read('README.md'), (ROOT / 'README.md').read_bytes())
            self.assertFalse(any(n.startswith(('node_modules/', '.git/', 'outputs/', 'dist/')) for n in names))
            self.assertFalse(any(n.endswith(('.ttf', '.woff2', '.icc', '.icm')) for n in names))

    def test_portable_archive_has_safe_deterministic_members_and_complete_hash_coverage(self):
        files = preview_files(ROOT, self.artifacts)
        public = json.loads(files['site-manifest.json'])
        archive_bytes = files[PORTABLE_ARCHIVE]
        digest = hashlib.sha256(archive_bytes).hexdigest()
        self.assertEqual(files[PORTABLE_CHECKSUMS], f'{digest}  {PORTABLE_ARCHIVE}\n'.encode())
        self.assertEqual(public['distribution']['portable_kit'], {
            'archive': PORTABLE_ARCHIVE, 'checksums': PORTABLE_CHECKSUMS,
            'sha256': digest, 'bytes': len(archive_bytes),
        })
        self.assertEqual(set(public['files']), set(files) - {'site-manifest.json'})
        with zipfile.ZipFile(io.BytesIO(archive_bytes)) as archive:
            names = archive.namelist()
            self.assertEqual(names, sorted(set(names)))
            self.assertEqual(set(names), set(files) - {PORTABLE_ARCHIVE, PORTABLE_CHECKSUMS})
            self.assertIsNone(archive.testzip())
            for info in archive.infolist():
                member = PurePosixPath(info.filename)
                self.assertFalse(member.is_absolute())
                self.assertNotIn('..', member.parts)
                self.assertNotIn('\\', info.filename)
                self.assertEqual(info.date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(info.create_system, 3)
                self.assertEqual(info.external_attr >> 16, 0o100644)
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
            inner = json.loads(archive.read('site-manifest.json'))
            self.assertEqual(inner['distribution'], {'kind': 'portable-kit'})
            self.assertEqual(inner['source'], public['source'])
            self.assertEqual(inner['release'], public['release'])
            self.assertEqual(set(inner['files']), set(names) - {'site-manifest.json'})
            for name, expected in inner['files'].items():
                self.assertEqual(hashlib.sha256(archive.read(name)).hexdigest(), expected)
                if name != 'index.html':
                    self.assertEqual(archive.read(name), files[name])

    def test_downloaded_kit_relocates_with_resolvable_local_links_and_distinct_delivery_text(self):
        files = preview_files(ROOT, self.artifacts)
        extracted = self.base / 'extracted'
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as archive:
            archive.extractall(extracted)
        relocated = self.base / 'moved' / 'preview'
        relocated.parent.mkdir()
        extracted.rename(relocated)
        page = (relocated / 'index.html').read_text(encoding='utf-8')
        parsed = PageLinks(page)
        self.assertIn('This is the extracted portable preview', page)
        self.assertNotIn('id="portable-preview"', page)
        self.assertNotIn(PORTABLE_ARCHIVE, page)
        self.assertNotIn(PORTABLE_CHECKSUMS, page)
        self.assertIn('id="portable-preview"', files['index.html'].decode())
        self.assertIn('id="portable-checksums"', files['index.html'].decode())
        self.assertIn('display a CSS file instead of downloading another copy', page)
        self.assertIn('Open included Clair for Google Chrome', page)
        for link in parsed.links:
            href = link.get('href', '')
            if href.startswith('#'):
                self.assertIn(href[1:], parsed.ids)
            elif not href.startswith('https://'):
                target = (relocated / href).resolve()
                self.assertTrue(target.is_relative_to(relocated.resolve()), href)
                self.assertTrue(target.is_file(), href)
        release = json.loads((relocated / 'downloads/artifact-manifest.json').read_bytes())
        self.assertEqual(len(release['downloads']), 17)
        self.assertEqual(len({item['path'] for item in release['downloads']}), 13)
        for item in release['downloads']:
            self.assertIn(f'<code translate="no">downloads/{item["path"]}</code>', page)
        self.assertEqual(len([anchor for anchor in parsed.ids
                              if any(anchor == guide_anchor(item['platform'], name)
                                     for item in release['downloads']
                                     for name in (('Clair', 'Obscur') if item['platform'] == 'opera-gx'
                                                  else (item['name'],)))]), 18)
        self.assertNotIn('{{', page)

    def test_preview_refuses_to_overwrite_foreign_or_changed_files(self):
        output = self.base / 'site'
        build_preview(ROOT, self.artifacts, output)
        build_preview(ROOT, self.artifacts, output)
        (output / 'index.html').write_text('user change')
        with self.assertRaisesRegex(ValueError, 'fresh output'):
            build_preview(ROOT, self.artifacts, output)
        self.assertEqual((output / 'index.html').read_text(), 'user change')

    def test_changed_artifact_is_not_published(self):
        (self.artifacts / 'equicord' / 'Clair.theme.css').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'changed'):
            preview_files(ROOT, self.artifacts)

    def test_all_download_appearances_have_complete_local_guides_and_exact_packages(self):
        files = preview_files(ROOT, self.artifacts)
        page = files['index.html'].decode()
        parsed = PageLinks(page)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        records = {item['path']: item for item in manifest['files']}
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)), 'Duplicate page anchors')
        for platform, heading in GUIDE_HEADINGS.items():
            body = re.search(rf'<article[^>]+id="guide-{platform}".*?</article>', page, re.DOTALL).group()
            self.assertIn(heading.replace('&', '&amp;'), body)
            for required in JOURNEY_HEADINGS:
                self.assertIn(f'<h4>{required}</h4>', body)
        for item in manifest['downloads']:
            appearances = ('Clair', 'Obscur') if item['platform'] == 'opera-gx' else (item['name'],)
            for appearance in appearances:
                anchor = guide_anchor(item['platform'], appearance)
                self.assertIn(anchor, parsed.ids)
                self.assertTrue(any(link.get('class') == 'guide-link' and link['href'] == '#' + anchor
                                    for link in parsed.links))
                package = re.search(rf'<div[^>]+id="{anchor}".*?</div>', page, re.DOTALL).group()
                self.assertIn(f'Package {item["version"]}.', package)
                self.assertIn(f'href="downloads/{item["path"]}"', package)
                self.assertIn(records[item['path']]['sha256'], package)
        self.assertIn('installation-only native evidence', page)
        self.assertIn('Full client coverage', page)
        self.assertIn('unsigned static-theme candidates', page)
        self.assertIn('Upload Theme', page)
        self.assertIn('userscript does not support Themes', page)
        self.assertIn('one paired candidate', page)

    def test_relocated_static_guides_have_resolvable_local_links_without_script(self):
        generated, relocated = self.base / 'generated', self.base / 'relocated' / 'preview'
        build_preview(ROOT, self.artifacts, generated)
        relocated.parent.mkdir()
        generated.rename(relocated)
        page = (relocated / 'index.html').read_text(encoding='utf-8')
        parsed = PageLinks(page)
        self.assertIn('instructions remain available below', page)
        self.assertIn('without JavaScript or a network connection', page)
        for link in parsed.links:
            href = link.get('href', '')
            if href.startswith('#'):
                self.assertIn(href[1:], parsed.ids)
            elif not href.startswith('https://'):
                target = (relocated / href).resolve()
                self.assertTrue(target.is_relative_to(relocated.resolve()), href)
                self.assertTrue(target.is_file(), href)
        self.assertIn('id="guide-client-fonts"', page)
        self.assertNotIn('{{', page)

    def test_guide_renderer_escapes_text_and_refuses_active_or_file_links(self):
        source = (ROOT / 'docs/installation.md').read_bytes()
        manifest = json.loads((self.artifacts / 'artifact-manifest.json').read_bytes())
        marker = b'Use standard desktop Google Chrome.'
        escaped = render_guides(source.replace(marker, b'Use <script>alert(1)</script> as plain text.'), manifest)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', escaped)
        self.assertNotIn('<script>', escaped)
        for scheme in (b'javascript:alert', b'file:///private', b'data:text/plain,test'):
            with self.subTest(scheme=scheme):
                changed = source.replace(marker, b'Use [an unsupported link](' + scheme + b').')
                with self.assertRaisesRegex(ValueError, 'Unsupported installation-guide link'):
                    render_guides(changed, manifest)
        self.assertEqual(render_guides(source, manifest), render_guides(source.replace(b'\n', b'\r\n'), manifest))

    def test_source_download_rebuilds_identical_themes_in_an_isolated_directory(self):
        isolated = self.base / 'source'
        isolated.mkdir()
        source = preview_files(ROOT, self.artifacts)['source.zip']
        with zipfile.ZipFile(io.BytesIO(source)) as archive:
            for name in archive.namelist():
                self.assertTrue((isolated / name).resolve().is_relative_to(isolated.resolve()))
            archive.extractall(isolated)
        for arguments in (['build.py'], ['build.py', '--check']):
            result = subprocess.run([sys.executable, *arguments], cwd=isolated, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for path in self.artifacts.rglob('*'):
            if path.is_file():
                self.assertEqual(path.read_bytes(), (isolated / 'dist' / path.relative_to(self.artifacts)).read_bytes())

    def test_change_between_initial_check_and_snapshot_is_rejected(self):
        def changed_after_check(*args, **kwargs):
            result = build_release(*args, **kwargs)
            (self.artifacts / 'equicord' / 'Clair.theme.css').write_text('intervening edit')
            return result
        with patch('preview.build_release', side_effect=changed_after_check):
            with self.assertRaisesRegex(ValueError, 'changed'):
                preview_files(ROOT, self.artifacts)

    def test_newer_complete_build_cannot_replace_the_verified_snapshot(self):
        document = json.loads((ROOT / 'tokens.json').read_text())
        major, minor, micro = map(int, document['version'].split('.'))
        document['version'] = f'{major}.{minor}.{micro + 1}'
        alternative = self.base / 'other-tokens.json'
        alternative.write_text(json.dumps(document))
        def changed_after_check(*args, **kwargs):
            result = build_release(*args, **kwargs)
            build_release(alternative, self.artifacts)
            return result
        with patch('preview.build_release', side_effect=changed_after_check):
            with self.assertRaisesRegex(ValueError, 'snapshot changed'):
                preview_files(ROOT, self.artifacts)

    def test_unreviewed_web_files_cannot_enter_the_preview(self):
        # Substitute the directory listing without adding files to the source tree.
        original = Path.iterdir
        def extra_entry(path):
            values = list(original(path))
            return iter(values + [path / 'private-notes.txt']) if path == ROOT / 'web' else iter(values)
        with patch.object(Path, 'iterdir', extra_entry):
            with self.assertRaisesRegex(ValueError, 'Unreviewed web'):
                preview_files(ROOT, self.artifacts)

    def test_linked_source_directory_is_rejected_before_traversal(self):
        with patch('preview._linked', side_effect=lambda path: path == ROOT / 'docs'):
            with self.assertRaisesRegex(ValueError, 'Linked source directories'):
                source_files(ROOT)

    def test_watch_source_export_is_complete_and_excludes_private_build_inputs(self):
        captured = source_files(ROOT)
        required = {
            'garmin/build.py', 'garmin/watchface/manifest.xml', 'garmin/watchface/monkey.jungle',
            'garmin/generate_clock_font.py',
            'garmin/generate_dial_art.py',
            'garmin/watchface/resources/configs/watchface.xml',
            'garmin/watchface/resources/dial/clair.png',
            'garmin/watchface/resources/dial/obscur.png',
            'garmin/watchface/resources/dial/provenance.json',
            'garmin/watchface/resources/fonts/clair-obscur-clock-108.fnt',
            'garmin/watchface/resources/fonts/clair-obscur-clock-108.png',
            'garmin/watchface/resources/fonts/fonts.xml',
            'garmin/watchface/resources/fonts/LICENSE.txt',
            'garmin/watchface/resources/fonts/provenance.json',
            'garmin/watchface/resources/settings/properties.xml',
            'garmin/watchface/resources/settings/settings.xml',
            'garmin/watchface/resources/strings/strings.xml',
            'garmin/watchface/resources/drawables/drawables.xml',
            'garmin/watchface/resources/drawables/launcher.svg',
            'garmin/watchface/source/ClairObscurApp.mc',
            'garmin/watchface/source/ClairObscurView.mc',
            'garmin/watchface/source/FaceData.mc',
            'garmin/watchface/source/FaceModel.mc', 'garmin/watchface/source/FaceSettings.mc',
            'garmin/watchface/source/GeneratedPalette.mc',
            'garmin/watchface/tests/FaceDataTests.mc',
            'garmin/watchface/tests/FaceLayoutTests.mc',
            'garmin/watchface/tests/FaceModelTests.mc',
        }
        self.assertEqual({name for name in captured if name.startswith('garmin/')}, required)
        # A new authored Monkey C module must receive an explicit packaging
        # review. The production allowlist never broadens to SDK or key files.
        compiler_sources = {
            path.relative_to(ROOT).as_posix()
            for directory in ('source', 'tests')
            for path in (ROOT / 'garmin/watchface' / directory).glob('*.mc')
            if path.is_file()
        }
        self.assertEqual({name for name in captured if name.startswith('garmin/') and name.endswith('.mc')},
                         compiler_sources)
        extracted = self.base / 'watch-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
            for name in required:
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
        # The acquired source must satisfy the same ordinary-build preflight
        # without a private SDK, signing key or Pillow installation.
        from garmin.build import verify_dial_resources
        verify_dial_resources(extracted)
        for name in ('garmin/developer_key.der', 'garmin/watchface/bin/watch.prg',
                     'garmin/watchface/bin/watch.prg.debug.xml', 'garmin/sdk/private.xml'):
            path = extracted / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'private fixture, never publish')
        repackaged = source_files(extracted)
        self.assertEqual(repackaged, captured)
        result = subprocess.run(
            [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_garmin.py', '-v'],
            cwd=extracted, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_watch_comparison_source_export_preserves_reviewed_images_and_local_links(self):
        captured = source_files(ROOT)
        directory = 'docs/images/garmin-redesign-012/'
        required = {directory + name for name in (
            'baseline-011-obscur-1010.png', 'candidate-012-obscur-1010.png', 'provenance.json')}
        self.assertEqual({name for name in captured if name.startswith('docs/images/')}, required)
        extracted = self.base / 'watch-comparison-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
            for name in required:
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
        record = json.loads(captured[directory + 'provenance.json'])
        self.assertEqual({directory + image['file'] for image in record['images']},
                         required - {directory + 'provenance.json'})
        for image in record['images']:
            data = captured[directory + image['file']]
            self.assertEqual(len(data), image['bytes'])
            self.assertEqual(hashlib.sha256(data).hexdigest(), image['sha256'])
        guide = (extracted / 'docs/garmin-redesign.md').read_text(encoding='utf-8')
        links = set(re.findall(r'!?\[[^\]]*\]\(([^)]+)\)', guide))
        self.assertTrue({name.removeprefix('docs/') for name in required} <= links)
        for link in links:
            if link.startswith(('https://', '#')):
                continue
            target = (extracted / 'docs' / link.split('#', 1)[0]).resolve()
            self.assertTrue(target.is_relative_to(extracted.resolve()), link)
            self.assertTrue(target.is_file(), link)
        # Exact reviewed evidence must not broaden docs to arbitrary native
        # screenshots or JSON records placed beside the public comparison.
        for name in ('private-desktop.png', 'private-device.json'):
            (extracted / directory / name).write_bytes(b'private fixture, never publish')
        self.assertEqual(source_files(extracted), captured)
        for name in required:
            path = extracted / name
            original = path.read_bytes()
            path.unlink()
            with self.assertRaises(FileNotFoundError):
                source_files(extracted)
            path.write_bytes(original)
            with patch('preview._linked', side_effect=lambda candidate, linked=path: candidate == linked):
                with self.assertRaisesRegex(ValueError, 'Linked source'):
                    source_files(extracted)

    def test_android_source_snapshot_excludes_toolchains_keys_and_binaries(self):
        captured = source_files(ROOT)
        required = {
            'android/build.py', 'android/iconpack/components.json',
            'android/app/AndroidManifest.xml',
            'android/app/res/values/strings.xml', 'android/app/res/values/styles.xml',
            'android/app/res/values/colors.xml',
            'android/app/src/io/github/t92t1914/obscuricons/IconPackActivity.java',
            'android/app/assets/NOTICE.txt',
            'android/app/assets/licenses/Lawnicons-Apache-2.0.txt',
            'android/app/assets/licenses/Clair-Obscur-MIT.txt',
        }
        self.assertEqual({name for name in captured if name.startswith('android/')}, required)
        extracted = self.base / 'android-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
            for name in required:
                self.assertEqual(archive.read(name), (ROOT / name).read_bytes())
        for name in ('android/signing/private.jks', 'android/sdk/private.xml',
                     'android/app/build/candidate.apk', 'android/app/local.properties'):
            path = extracted / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b'private fixture, never publish')
        self.assertEqual(source_files(extracted), captured)

    def test_keyboard_assets_source_and_portable_routes_use_the_same_qualified_bytes(self):
        captured = source_files(ROOT)
        assets = {'assets/keyboard/Clair-Gboard-Background.png', 'assets/keyboard/Obscur-Gboard-Background.png'}
        self.assertEqual({name for name in captured if name.startswith('assets/')}, assets)
        files = preview_files(ROOT, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files[PORTABLE_ARCHIVE])) as portable, \
                zipfile.ZipFile(io.BytesIO(files['source.zip'])) as source:
            for path in assets:
                output = 'keyboard/backgrounds/' + Path(path).name
                self.assertEqual(files[output], captured[path])
                self.assertEqual(portable.read(output), captured[path])
                self.assertEqual(source.read(path), captured[path])
            for path in ('themeforge/keyboard.py', 'docs/keyboard-companion.md'):
                self.assertEqual(source.read(path), captured[path])
            for path in files:
                if path.startswith('keyboard/'):
                    self.assertEqual(portable.read(path), files[path])
        extracted = self.base / 'keyboard-source'
        for name, payload in captured.items():
            target = extracted / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(payload)
        (extracted / 'assets/keyboard/private-font.ttf').write_bytes(b'not a public asset')
        (extracted / 'assets/keyboard/private-phone.png').write_bytes(b'not a public asset')
        self.assertEqual(source_files(extracted), captured)
        with patch('preview._linked', side_effect=lambda path: path == ROOT / 'assets/keyboard'):
            with self.assertRaisesRegex(ValueError, 'Linked source input'):
                source_files(ROOT)

    def test_icon_export_command_is_in_the_source_snapshot(self):
        captured = source_files(ROOT)
        name = 'tools/export-icons.mjs'
        self.assertEqual(captured[name], (ROOT / name).read_bytes())
        extracted = self.base / 'icon-export-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
            self.assertEqual(archive.read(name), captured[name])
        # Tools remain explicitly selected. A neighboring private helper must
        # not become public merely because the directory now exists.
        (extracted / 'tools/private-helper.mjs').write_bytes(b'private fixture')
        self.assertEqual(source_files(extracted), captured)
        result = subprocess.run(
            [sys.executable, '-m', 'themeforge.icons', '--output', str(self.base / 'extracted-icons')],
            cwd=extracted, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        exported = json.loads((self.base / 'extracted-icons/manifest.json').read_bytes())
        self.assertEqual(exported['version'], '0.33.0')
        self.assertEqual(len(exported['functions']), 300)
        self.assertEqual(len(exported['files']), 600)
        self.assertEqual([entry['id'] for entry in exported['catalog']][233:241],
                         ['google-play-books', 'libby', 'kobo-books', 'goodreads',
                          'wattpad', 'webtoon', 'readera', 'moon-reader'])
        self.assertEqual([entry['id'] for entry in exported['catalog']][241:], [
            'ace-hardware', 'ai-dungeon', 'gaming-hub', 'kroger', 'affirm', 'usaa',
            'proton-authenticator', 'wikipedia', 'xbox', 'shop', 'fandom', 'shonen-jump',
            'smart-switch', 'steam-chat', 'sonic', 'samsung-global-goals', 'theme-park',
            'zillow-rentals', 'samsung-find', 'dollar-general', 'sound-connect',
            'samsung-pass', 'va', 'battle-net', 'coinbase', 'credit-one', 'samsung-members',
            'proton-vpn', 't-life', 'my-spectrum', 'g2a', 'samsung-tv-plus', 'ap-news',
            'link-to-windows', 'tips', 'proton-pass', 'shop-samsung', 'wallpaper-engine',
            'asus-router', 'mochi-health', 'gboard',
            'inshot', 'youcut', 'vn-video-editor', 'kinemaster', 'powerdirector',
            'filmora', 'vivavideo', 'gopro-quik', 'videoshow', 'alight-motion',
            'line', 'viber', 'wechat', 'kakaotalk',
            'imo', 'zalo', 'bip', 'google-chat',
        ])

    def test_vscode_candidate_builds_from_the_actual_source_snapshot(self):
        extracted = self.base / 'vscode-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
            self.assertEqual(archive.read('themeforge/vscode.py'), (ROOT / 'themeforge/vscode.py').read_bytes())
        output = self.base / 'extracted-vscode'
        result = subprocess.run(
            [sys.executable, '-m', 'themeforge.vscode', '--output', str(output)],
            cwd=extracted, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        package = json.loads((output / 'extension/package.json').read_bytes())
        self.assertEqual(package['version'], '0.2.1')
        self.assertEqual([item['label'] for item in package['contributes']['themes']], ['Clair', 'Obscur'])
        with zipfile.ZipFile(output / 'Clair-Obscur-VSCode-0.2.1.vsix') as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(archive.read('extension/package.json'), (output / 'extension/package.json').read_bytes())
        # The source snapshot rebuilds the exact VSIX that the managed build serves.
        self.assertEqual((output / 'Clair-Obscur-VSCode-0.2.1.vsix').read_bytes(),
                         (self.artifacts / 'artifacts/Clair-Obscur-VSCode-0.2.1.vsix').read_bytes())

    def test_source_snapshot_holds_the_tools_its_icon_tests_need(self):
        extracted = self.base / 'audit-source'
        with zipfile.ZipFile(io.BytesIO(preview_files(ROOT, self.artifacts)['source.zip'])) as archive:
            archive.extractall(extracted)
        self.assertTrue((extracted / 'tools/render_family.mjs').is_file())
        result = subprocess.run(
            [sys.executable, '-c', 'import runpy\n'
             'runpy.run_path("tests/test_family_audit.py")\n'
             'runpy.run_path("tests/test_icon_family.py")'],
            cwd=extracted, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_release_checksums_verify_flat_downloads_including_source(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['downloads/artifact-manifest.json'])
        expected = {Path(item['path']).name: files['downloads/' + item['path']]
                    for item in manifest['downloads']}
        self.assertEqual(len(expected), len({item['path'] for item in manifest['downloads']}))
        expected['source.zip'] = files['source.zip']
        expected['artifact-manifest.json'] = files['downloads/artifact-manifest.json']
        actual = {}
        for line in files['release-SHA256SUMS'].decode().splitlines():
            digest, name = line.split('  ', 1)
            self.assertNotIn(name, actual)
            self.assertEqual(Path(name).name, name)
            actual[name] = digest
        self.assertEqual(set(actual), set(expected))
        for name, payload in expected.items():
            self.assertEqual(actual[name], hashlib.sha256(payload).hexdigest())

    def test_released_source_and_current_snapshot_have_separate_identity(self):
        files = preview_files(ROOT, self.artifacts)
        manifest = json.loads(files['site-manifest.json'])
        version = json.loads((ROOT / 'tokens.json').read_text())['version']
        release_url = f'https://github.com/T92T1914/clair-obscur-themes/releases/download/v{version}'
        page = files['index.html'].decode()
        self.assertIn(f'id="released-source" href="{release_url}/source.zip"', page)
        self.assertIn(f'id="released-checksums" href="{release_url}/release-SHA256SUMS"', page)
        self.assertIn('id="current-source" href="source.zip"', page)
        self.assertNotIn(f'>Source {version}</a>', page)
        digest = hashlib.sha256(files['source.zip']).hexdigest()
        self.assertEqual(manifest['source']['sha256'], digest)
        self.assertEqual(files['source-SHA256SUMS'], f'{digest}  source.zip\n'.encode())
        self.assertEqual(manifest['release']['source_url'], release_url + '/source.zip')
        self.assertNotIn('{{', page)


class PreviewTokenSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.root = self.base / 'source'
        for name, data in source_files(ROOT).items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        self.tokens = self.root / 'tokens.json'
        self.original = json.loads(self.tokens.read_bytes())
        major, minor, patch_version = map(int, self.original['version'].split('.'))
        self.changed = dict(self.original, version=f'{major}.{minor}.{patch_version + 1}')
        self.artifacts = self.base / 'artifacts'
        self.output = self.base / 'preview'
        build_release(self.tokens, self.artifacts)

    def test_mapping_bytes_changed_after_capture_cannot_publish_different_status_source(self):
        path = self.root / 'android/iconpack/components.json'
        captured = path.read_bytes()

        def change_after_capture(root):
            sources = source_files(root)
            # Whitespace preserves the valid canonical declarations. The build
            # must still bind labels to the exact bytes in its source archive.
            path.write_bytes(captured + b'\n')
            return sources

        with patch('preview.source_files', side_effect=change_after_capture):
            with self.assertRaisesRegex(ValueError, 'captured source snapshot'):
                build_preview(self.root, self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def test_changed_monochrome_tokens_cannot_replace_the_captured_identity(self):
        build_release(self.tokens, self.artifacts)
        original_source_files = source_files

        def change_before_capture(root):
            path = root / 'tokens-monochrome.json'
            changed = json.loads(path.read_bytes())
            changed['themes']['Clair']['border'] = '#555555'
            path.write_text(json.dumps(changed), encoding='utf-8')
            return original_source_files(root)

        with patch('preview.source_files', side_effect=change_before_capture):
            with self.assertRaisesRegex(ValueError, 'Source monochrome tokens differ'):
                preview_files(self.root, self.artifacts)
    def test_token_change_during_artifact_check_cannot_mix_preview_versions(self):
        # The display read sees old tokens, but the artifact check sees the
        # newer complete build. Both inputs are individually valid.
        self.tokens.write_text(json.dumps(self.changed), encoding='utf-8')
        build_release(self.tokens, self.artifacts)
        self.tokens.write_text(json.dumps(self.original), encoding='utf-8')

        def change_after_display_read(path):
            document = json.loads(path.read_bytes())
            self.tokens.write_text(json.dumps(self.changed), encoding='utf-8')
            return document

        with patch('preview.load', side_effect=change_after_display_read):
            with self.assertRaisesRegex(ValueError, 'Token snapshot'):
                build_preview(self.root, self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def test_guide_and_source_archive_use_one_captured_document_even_after_live_edit(self):
        path = self.root / 'docs' / 'installation.md'
        captured = path.read_bytes().replace(b'Use standard desktop Google Chrome.', b'Captured Chrome prerequisite.')
        path.write_bytes(captured)

        def change_after_capture(root):
            sources = source_files(root)
            path.write_bytes(captured.replace(b'Captured Chrome prerequisite.', b'Later live Chrome prerequisite.'))
            return sources

        with patch('preview.source_files', side_effect=change_after_capture):
            files = preview_files(self.root, self.artifacts)
        self.assertIn(b'Captured Chrome prerequisite.', files['index.html'])
        self.assertNotIn(b'Later live Chrome prerequisite.', files['index.html'])
        with zipfile.ZipFile(io.BytesIO(files['source.zip'])) as archive:
            self.assertEqual(archive.read('docs/installation.md'), captured)

    def test_missing_or_incomplete_guide_is_refused_before_output(self):
        path = self.root / 'docs' / 'installation.md'
        original = path.read_bytes()
        for changed in (original.replace(b'## Brave\n', b'## Removed Brave\n'),
                        original.replace(b'### Troubleshooting\n', b'### Details\n', 1)):
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, 'Missing installation guide|Incomplete installation guide'):
                build_preview(self.root, self.artifacts, self.output)
            self.assertFalse(self.output.exists())

    def test_token_change_during_source_capture_cannot_publish_unmatched_source(self):
        def change_before_capture(root):
            self.tokens.write_text(json.dumps(self.changed), encoding='utf-8')
            return source_files(root)

        with patch('preview.source_files', side_effect=change_before_capture):
            with self.assertRaisesRegex(ValueError, 'Source tokens'):
                build_preview(self.root, self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def test_rejected_token_change_preserves_an_existing_preview(self):
        build_preview(self.root, self.artifacts, self.output)
        before = {path.relative_to(self.output): path.read_bytes()
                  for path in self.output.rglob('*') if path.is_file()}

        def change_before_capture(root):
            self.tokens.write_text(json.dumps(self.changed), encoding='utf-8')
            return source_files(root)

        with patch('preview.source_files', side_effect=change_before_capture):
            with self.assertRaisesRegex(ValueError, 'Source tokens'):
                build_preview(self.root, self.artifacts, self.output)
        after = {path.relative_to(self.output): path.read_bytes()
                 for path in self.output.rglob('*') if path.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(list(self.base.glob('.preview-stage-*')))

    def test_equivalent_token_formatting_preserves_downloads_and_exact_source_bytes(self):
        formatted = (json.dumps(self.original, indent=4) + '\n').encode()

        def reformat_before_capture(root):
            self.tokens.write_bytes(formatted)
            return source_files(root)

        with patch('preview.source_files', side_effect=reformat_before_capture):
            files = preview_files(self.root, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files['source.zip'])) as archive:
            self.assertEqual(archive.read('tokens.json'), formatted)
        self.assertEqual(files['downloads/artifact-manifest.json'],
                         (self.artifacts / 'artifact-manifest.json').read_bytes())

    def test_captured_source_tokens_must_keep_the_loader_utf8_encoding(self):
        def change_encoding_before_capture(root):
            self.tokens.write_bytes(json.dumps(self.original).encode('utf-16'))
            return source_files(root)

        with patch('preview.source_files', side_effect=change_encoding_before_capture):
            with self.assertRaises(UnicodeDecodeError):
                build_preview(self.root, self.artifacts, self.output)
        self.assertFalse(self.output.exists())

    def test_license_download_and_source_archive_use_the_same_captured_bytes(self):
        license_path = self.root / 'LICENSE'
        captured = license_path.read_bytes()

        def change_after_capture(root):
            sources = source_files(root)
            license_path.write_bytes(captured.replace(b'2026 T92T1914', b'2027 Other author'))
            return sources

        with patch('preview.source_files', side_effect=change_after_capture):
            files = preview_files(self.root, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files['source.zip'])) as archive:
            self.assertEqual(archive.read('LICENSE'), captured)
        self.assertEqual(files['LICENSE'], captured)
        self.assertNotEqual(license_path.read_bytes(), captured)

    def test_source_license_change_after_artifact_verification_is_rejected(self):
        license_path = self.root / 'LICENSE'
        changed = license_path.read_bytes().replace(b'2026 T92T1914', b'2027 Other author')

        def change_before_capture(root):
            license_path.write_bytes(changed)
            return source_files(root)

        with patch('preview.source_files', side_effect=change_before_capture):
            with self.assertRaisesRegex(ValueError, 'Source license'):
                build_preview(self.root, self.artifacts, self.output)
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.base.glob('.preview-stage-*')))

    def test_rejected_source_license_change_preserves_an_existing_preview(self):
        build_preview(self.root, self.artifacts, self.output)
        before = {path.relative_to(self.output): path.read_bytes()
                  for path in self.output.rglob('*') if path.is_file()}
        license_path = self.root / 'LICENSE'
        changed = license_path.read_bytes().replace(b'2026 T92T1914', b'2027 Other author')

        def change_before_capture(root):
            license_path.write_bytes(changed)
            return source_files(root)

        with patch('preview.source_files', side_effect=change_before_capture):
            with self.assertRaisesRegex(ValueError, 'Source license'):
                build_preview(self.root, self.artifacts, self.output)
        after = {path.relative_to(self.output): path.read_bytes()
                 for path in self.output.rglob('*') if path.is_file()}
        self.assertEqual(before, after)
        self.assertFalse(list(self.base.glob('.preview-stage-*')))

    def test_equivalent_license_line_endings_keep_exact_source_and_download_bytes(self):
        license_path = self.root / 'LICENSE'
        formatted = license_path.read_bytes().replace(b'\n', b'\r\n') + b'\r\n'

        def reformat_before_capture(root):
            license_path.write_bytes(formatted)
            return source_files(root)

        with patch('preview.source_files', side_effect=reformat_before_capture):
            files = preview_files(self.root, self.artifacts)
        with zipfile.ZipFile(io.BytesIO(files['source.zip'])) as archive:
            self.assertEqual(archive.read('LICENSE'), formatted)
        self.assertEqual(files['LICENSE'], formatted)
        self.assertEqual(files['downloads/artifact-manifest.json'],
                         (self.artifacts / 'artifact-manifest.json').read_bytes())

    def test_invalid_captured_license_is_rejected_before_preview_output(self):
        license_path = self.root / 'LICENSE'
        for payload in (b'not MIT text', b'MIT License\n/* grant */',
                        b'MIT License\n\x00', b'MIT License\nremaining\r',
                        b'MIT License\n' + b'x' * 65536, b'MIT License\n\xff'):
            with self.subTest(payload_length=len(payload)):
                license_path.write_bytes(payload)
                with self.assertRaises(ValueError):
                    build_preview(self.root, self.artifacts, self.output)
                self.assertFalse(self.output.exists())
                self.assertFalse(list(self.base.glob('.preview-stage-*')))


class SourceIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.sources = {'README.md': b'Original public source\n'}
        (self.root / 'README.md').write_bytes(self.sources['README.md'])

    def checkout(self):
        if shutil.which('git') is None:
            self.skipTest('Git is unavailable for the repository identity fixture')
        commands = [
            ['init', '--quiet'],
            ['-c', 'core.autocrlf=false', 'add', 'README.md'],
            ['-c', 'user.name=Preview fixture', '-c', 'user.email=preview@example.invalid',
             '-c', f'core.hooksPath={self.root / "unused-hooks"}', 'commit', '--quiet', '--no-gpg-sign', '-m', 'Fixture'],
        ]
        for arguments in commands:
            result = subprocess.run(['git', '-C', str(self.root), *arguments], capture_output=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr.decode())
        return subprocess.check_output(['git', '-C', str(self.root), 'rev-parse', 'HEAD'], timeout=15).decode().strip()

    def test_unpacked_source_has_no_claimed_revision(self):
        self.assertEqual(source_identity(self.root, self.sources), {'revision': None, 'state': 'unavailable'})
        with self.assertRaisesRegex(ValueError, 'requires a Git checkout'):
            source_identity(self.root, self.sources, 'a' * 40)

    def test_committed_source_identifies_exact_revision(self):
        revision = self.checkout()
        self.assertEqual(source_identity(self.root, self.sources, revision), {'revision': revision, 'state': 'clean'})

    def test_modified_source_is_labeled_and_rejected_for_deployment(self):
        revision = self.checkout()
        self.sources['README.md'] = b'Changed public source\n'
        (self.root / 'README.md').write_bytes(self.sources['README.md'])
        self.assertEqual(source_identity(self.root, self.sources)['state'], 'modified')
        with self.assertRaisesRegex(ValueError, 'unchanged committed source'):
            source_identity(self.root, self.sources, revision)

    def test_captured_changed_bytes_cannot_claim_clean_even_after_file_restoration(self):
        revision = self.checkout()
        captured = {'README.md': b'Captured before restoration\n'}
        self.assertEqual(source_identity(self.root, captured)['state'], 'modified')
        with self.assertRaisesRegex(ValueError, 'unchanged committed source'):
            source_identity(self.root, captured, revision)

    def test_untracked_public_source_cannot_claim_clean_revision(self):
        revision = self.checkout()
        self.sources['new-source.py'] = b'print("new source")\n'
        self.assertEqual(source_identity(self.root, self.sources)['state'], 'modified')
        with self.assertRaisesRegex(ValueError, 'unchanged committed source'):
            source_identity(self.root, self.sources, revision)

    def test_wrong_expected_revision_is_rejected(self):
        self.checkout()
        with self.assertRaisesRegex(ValueError, 'differs from the expected'):
            source_identity(self.root, self.sources, 'a' * 40)

    def test_git_failure_cannot_be_reported_as_clean_or_unavailable(self):
        self.checkout()
        with patch('preview.subprocess.run', return_value=subprocess.CompletedProcess([], 1, b'', b'failed')):
            with self.assertRaisesRegex(ValueError, 'Cannot inspect'):
                source_identity(self.root, self.sources)

    def test_expected_revision_cannot_be_a_floating_ref(self):
        with self.assertRaisesRegex(ValueError, 'complete lowercase Git commit ID'):
            source_identity(self.root, self.sources, 'main')

    def context_checkout(self, root, message):
        if shutil.which('git') is None:
            self.skipTest('Git is unavailable for the source context fixture')
        root.mkdir()
        (root / 'README.md').write_bytes(self.sources['README.md'])
        environment = {
            key: value for key, value in os.environ.items()
            if not key.upper().startswith('GIT_')
        }
        environment.update(GIT_TERMINAL_PROMPT='0', GCM_INTERACTIVE='Never')
        hooks = root / 'unused-hooks'
        prefix = [
            'git', '--no-optional-locks', '--no-replace-objects',
            '-c', 'core.fsmonitor=false', '-c', 'core.untrackedCache=false',
            '-c', f'core.hooksPath={hooks}', '-c', 'core.autocrlf=false',
            '-c', f'core.attributesFile={os.devnull}',
            '-c', 'user.name=Preview fixture',
            '-c', 'user.email=preview@example.invalid', '-C', str(root),
        ]
        commands = [
            ['init', '--quiet', '--template='],
            ['config', '--local', 'core.fsmonitor', 'false'],
            ['config', '--local', 'core.untrackedCache', 'false'],
            ['config', '--local', 'core.hooksPath', str(hooks)],
            ['add', 'README.md'],
            ['commit', '--quiet', '--no-gpg-sign', '-m', message],
            ['rev-parse', '--verify', 'HEAD'],
        ]
        for arguments in commands:
            result = subprocess.run(
                [*prefix, *arguments], capture_output=True, timeout=15,
                env=environment,
                creationflags=(subprocess.CREATE_NO_WINDOW
                               if sys.platform == 'win32' else 0),
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode())
        return result.stdout.decode('ascii').strip()

    def context_snapshot(self, roots):
        return {
            (str(root), name): (
                (root / name).read_bytes(), (root / name).stat().st_mtime_ns,
            )
            for root in roots for name in ('README.md', '.git/config')
        }

    def test_foreign_git_context_cannot_replace_selected_source_identity(self):
        selected, foreign = self.root / 'selected', self.root / 'foreign'
        selected_revision = self.context_checkout(selected, 'Selected fixture')
        foreign_revision = self.context_checkout(foreign, 'Foreign fixture')
        self.assertNotEqual(selected_revision, foreign_revision)
        self.assertEqual((selected / 'README.md').read_bytes(),
                         (foreign / 'README.md').read_bytes())
        before = self.context_snapshot((selected, foreign))
        parent_environment = dict(os.environ)
        routing = {
            'GIT_DIR': str(foreign / '.git'), 'GIT_WORK_TREE': str(foreign),
            'GIT_INDEX_FILE': str(foreign / '.git/index'),
            'GIT_CONFIG_COUNT': '2',
            'GIT_CONFIG_KEY_0': 'core.fsmonitor', 'GIT_CONFIG_VALUE_0': 'false',
            'GIT_CONFIG_KEY_1': 'core.untrackedCache',
            'GIT_CONFIG_VALUE_1': 'false',
        }
        expected = {'revision': selected_revision, 'state': 'clean'}
        run_git = subprocess.run

        def hidden_git(*arguments, **keywords):
            if sys.platform == 'win32':
                keywords['creationflags'] = (
                    keywords.get('creationflags', 0) | subprocess.CREATE_NO_WINDOW
                )
            return run_git(*arguments, **keywords)

        with (
            patch.dict(os.environ, routing),
            patch('preview.subprocess.run', side_effect=hidden_git),
        ):
            injected_environment = dict(os.environ)
            with self.subTest(expectation='selected identity without constraint'):
                self.assertEqual(source_identity(selected, self.sources), expected)
            with self.subTest(expectation='selected expected revision succeeds'):
                self.assertEqual(
                    source_identity(selected, self.sources, selected_revision),
                    expected,
                )
            with self.subTest(expectation='foreign expected revision is refused'):
                with self.assertRaisesRegex(ValueError, 'differs from the expected'):
                    source_identity(selected, self.sources, foreign_revision)
            self.assertTrue(dict(os.environ) == injected_environment,
                            'Source identity mutated the calling environment')
        self.assertTrue(dict(os.environ) == parent_environment,
                        'Fixture did not restore the calling environment')
        self.assertEqual(self.context_snapshot((selected, foreign)), before)

    def test_git_child_has_scoped_environment_and_noninteractive_arguments(self):
        (self.root / '.git').mkdir()
        revision = 'a' * 40
        data = self.sources['README.md']
        digest = hashlib.sha1(b'blob ' + str(len(data)).encode() + b'\0' + data)
        tree = f'100644 blob {digest.hexdigest()}\tREADME.md\0'.encode()
        replies = [
            subprocess.CompletedProcess([], 0, stdout, b'')
            for stdout in (revision.encode(), tree, b'', revision.encode())
        ]
        overrides = {
            'GIT_DIR': 'foreign-context', 'GIT_WORK_TREE': 'foreign-worktree',
            'GIT_INDEX_FILE': 'foreign-index', 'GIT_CONFIG_COUNT': '1',
            'GIT_CONFIG_KEY_0': 'core.fsmonitor',
            'GIT_CONFIG_VALUE_0': 'monitor-must-not-run',
            'GIT_TRACE': 'trace-must-not-open',
            'gIt_TrAcE2': 'trace2-must-not-open',
            'GIT_EXEC_PATH': 'foreign-executables', 'GIT_OPTIONAL_LOCKS': '1',
            'THEMES_SOURCE_CONTEXT_FIXTURE': 'preserved',
        }
        parent_environment = dict(os.environ)
        with patch.dict(os.environ, overrides):
            injected_environment = dict(os.environ)
            with patch('preview.subprocess.run', side_effect=replies) as run:
                self.assertEqual(source_identity(self.root, self.sources, revision),
                                 {'revision': revision, 'state': 'clean'})
            self.assertTrue(dict(os.environ) == injected_environment,
                            'Source identity mutated the calling environment')
        self.assertTrue(dict(os.environ) == parent_environment,
                        'Fixture did not restore the calling environment')
        self.assertEqual(run.call_count, 4)
        prefix = [
            'git', '--no-optional-locks', '--no-replace-objects',
            '-c', 'core.fsmonitor=false', '-c', 'core.untrackedCache=false',
            '-C', str(self.root),
        ]
        reads = [
            ['rev-parse', '--verify', 'HEAD'], ['ls-tree', '-rz', revision],
            ['status', '--porcelain', '--untracked-files=no'],
            ['rev-parse', '--verify', 'HEAD'],
        ]
        for call, arguments in zip(run.call_args_list, reads):
            with self.subTest(read=arguments[0]):
                self.assertEqual(call.args[0], [*prefix, *arguments])
                self.assertTrue(call.kwargs.get('capture_output'))
                self.assertEqual(call.kwargs.get('timeout'), 15)
                self.assertEqual(
                    call.kwargs.get('creationflags', 0),
                    subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0,
                )
                environment = call.kwargs.get('env')
                self.assertTrue(isinstance(environment, dict),
                                'Git child lacks a copied scoped environment')
                self.assertEqual(
                    {key.upper() for key in environment
                     if key.upper().startswith('GIT_')},
                    {'GIT_TERMINAL_PROMPT'},
                )
                self.assertTrue(environment.get('GIT_TERMINAL_PROMPT') == '0',
                                'Git child may prompt for credentials')
                self.assertTrue(environment.get('GCM_INTERACTIVE') == 'Never',
                                'Git credential manager may prompt')
                self.assertTrue(
                    environment.get('THEMES_SOURCE_CONTEXT_FIXTURE') == 'preserved',
                    'Ordinary caller environment was discarded',
                )
