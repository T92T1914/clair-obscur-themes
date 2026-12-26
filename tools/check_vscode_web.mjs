#!/usr/bin/env node
// Open the sample workspace in VS Code for the Web, headless, and compare the surfaces
// both themes draw and the text styles they set with the black and white tokens.
//
// node tools/check_vscode_web.mjs --host FOLDER --output NEW_FOLDER [--commit HASH] [--extension FOLDER]
//
// --host       where `npm install --ignore-scripts @vscode/test-web` ran. The stable web
//              build goes in its `builds` folder, downloaded if it is missing
// --commit     the build to open, VS Code 1.151.1 by default
// --extension  the unpacked extension, dist/vscode by default
//
// The expected colors come from tokens-monochrome.json and the table below, never
// from the theme files. Exit 1 if a color is wrong or a surface never appears.
import { createHash } from 'node:crypto';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { createServer } from 'node:net';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { chromium } from 'playwright';

const root = fileURLToPath(new URL('../', import.meta.url));
const { values: options } = parseArgs({ options: {
  host: { type: 'string' }, commit: { type: 'string', default: '5333c1dd678257d8b3d71cbd683e0923ad2d3d0d' }, output: { type: 'string' },
  extension: { type: 'string', default: path.join(root, 'dist', 'vscode') },
} });
for (const name of ['host', 'output']) if (!options[name]) throw new Error(`Missing --${name}`);
if (!/^[0-9a-f]{40}$/.test(options.commit)) throw new Error('--commit needs a complete commit hash');
const host = path.resolve(options.host), extension = path.resolve(options.extension);
// test-web empties the folder it downloads to, so each commit gets a folder of its own.
const builds = path.join(host, 'builds', options.commit);
const output = path.resolve(options.output);

const tokens = JSON.parse(await readFile(path.join(root, 'tokens-monochrome.json'), 'utf8')).themes;
const manifest = JSON.parse(await readFile(path.join(extension, 'package.json'), 'utf8'));

// Each surface is [name, selector, box, layers, place]. The box picks part of the element
// as fractions of its width and height. The layers are roles blended over an opaque one at
// an alpha out of 255. The place counts matches from the top of the page.
const LINE = {
  inserted: [['code'], ['text', 0x0d]], insertedText: [['code'], ['text', 0x0d], ['text', 0x0d]],
  removed: [['code'], ['divider', 0x26]], removedText: [['code'], ['divider', 0x26], ['divider', 0x26]],
};
const FILE_SURFACES = [
  ['editor', '.editor-instance .monaco-editor', [0.2, 0.6, 0.6, 0.9], [['code']]],
  ['tab strip', '.part.editor .tabs-and-actions-container', [0.4, 0.2, 0.7, 0.8], [['panel']]],
  ['active tab', '.part.editor .tab.active', [0, 0.1, 1, 0.9], [['code']]],
  ['side bar', '.part.sidebar', [0.1, 0.4, 0.9, 0.8], [['panel']]],
  ['selected file', '.part.sidebar .monaco-list-row.selected', [0.5, 0.2, 0.9, 0.8], [['control']]],
  ['activity bar', '.part.activitybar', [0.1, 0.45, 0.9, 0.8], [['canvas']]],
  ['title bar', '.part.titlebar', [0.05, 0.2, 0.25, 0.8], [['canvas']]],
  ['status bar', '.part.statusbar', [0.2, 0.2, 0.6, 0.8], [['panel']]],
  ['remote badge', '.part.statusbar .remote-kind', [0, 0.2, 1, 0.8], [['accent']]],
  ['selection', '.editor-instance .selected-text', [0, 0.1, 1, 0.9], [['code'], ['border', 0x4d]]],
];
const CURSOR_SURFACES = [
  ['cursor line', '.editor-instance .view-overlays .current-line', [0.4, 0.2, 0.8, 0.8], [['code'], ['hover', 0x80]]],
];
// VS Code draws a wholly new or removed line with the line layer and the text layer.
const DIFF_SURFACES = [
  ['changed line, new side', '.modified .line-insert', [0.5, 0.2, 0.9, 0.8], LINE.inserted, 0],
  ['changed text, new side', '.modified .char-insert', [0, 0.1, 1, 0.9], LINE.insertedText, 0],
  ['new line', '.modified .line-insert', [0.5, 0.2, 0.9, 0.8], LINE.insertedText, 1],
  ['removed line', '.original .line-delete', [0.5, 0.2, 0.9, 0.8], LINE.removedText, 0],
  ['changed line, old side', '.original .line-delete', [0.5, 0.2, 0.9, 0.8], LINE.removed, 1],
  ['changed text, old side', '.original .char-delete', [0, 0.1, 1, 0.9], LINE.removedText, 1],
];
// Text in sample.js, with the role, weight and slant the grammar should give it.
const SYNTAX = [
  ['comment', '// A fixed sample', 'muted', '400', 'italic'], ['keyword', 'function', 'text', '700', 'normal'],
  ['name', 'describe', 'text', '400', 'normal'], ['number', '4', 'muted', '400', 'normal'],
  ['string', "'within the limit", 'muted', '400', 'normal'],
];

const channels = hex => [1, 3, 5].map(start => parseInt(hex.slice(start, start + 2), 16));
const hex = color => '#' + color.map(value => Math.round(value).toString(16).padStart(2, '0')).join('');
// VS Code writes alpha with two decimals, so the expected color uses the same value.
const stack = (palette, layers) => layers.reduce((below, [role, alpha = 255]) => {
  const share = Math.round(alpha / 2.55) / 100;
  return channels(palette[role]).map((value, index) => value * share + below[index] * (1 - share));
}, [0, 0, 0]).map(Math.round);

const port = await new Promise((resolve, reject) => {
  const probe = createServer().once('error', reject);
  probe.listen(0, 'localhost', () => { const free = probe.address().port; probe.close(() => resolve(free)); });
});
const { open } = createRequire(path.join(host, 'package.json'))('@vscode/test-web');
const server = await open({ // `none` opens no window. The only browser is the headless one below.
  browserType: 'none', quality: 'stable', commit: options.commit, testRunnerDataDir: builds,
  host: 'localhost', port, extensionPaths: [extension], folderPath: path.join(root, 'tests', 'fixtures', 'vscode-workspace'),
});

const results = [], hues = [], blocked = new Set();
let browser, engine;
try {
  browser = await chromium.launch({
    channel: process.env.THEME_BROWSER_CHANNEL || 'chrome', headless: true, chromiumSandbox: true,
    // Gray antialiasing and sRGB keep the host's own rendering from adding hue. The resolver
    // rule also covers sockets opened in workers, which the routes below do not see.
    args: ['--mute-audio', '--disable-gpu', '--disable-lcd-text', '--force-color-profile=srgb',
      '--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE localhost , EXCLUDE *.localhost'],
  });
  await mkdir(path.dirname(output), { recursive: true });
  await mkdir(output); // Refuses an existing folder, so an old capture never passes for a new one.
  engine = browser.version();
  const local = url => ['data:', 'blob:'].includes(url.protocol) ||
    (url.port === String(port) && (url.hostname === 'localhost' || url.hostname.endsWith('.localhost')));

  const checkTheme = async theme => {
    const palette = tokens[theme];
    const context = await browser.newContext({
      viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce', serviceWorkers: 'block',
    });
    await context.routeWebSocket('**', socket => { blocked.add(new URL(socket.url()).origin); socket.close(); });
    await context.route('**/*', route => {
      const url = new URL(route.request().url());
      if (local(url)) return route.continue();
      blocked.add(url.origin);
      return route.abort('blockedbyclient');
    });
    const page = await context.newPage();
    page.setDefaultTimeout(30000);
    const reader = await context.newPage();
    const active = `.monaco-workbench.${manifest.publisher}-${manifest.name}-themes-${theme.toLowerCase()}-color-theme-json`;

    // The most common color of each box, read from a capture of the page.
    const read = async surfaces => {
      const boxes = await page.evaluate(list => list.map(([, selector, [left, top, right, bottom], , place = 0]) => {
        const box = [...document.querySelectorAll(selector)].map(element => element.getBoundingClientRect())
          .filter(({ width, height }) => width > 4 && height > 4).sort((a, b) => a.y - b.y)[place];
        return box && [box.x + box.width * left, box.y + box.height * top,
          box.x + box.width * right, box.y + box.height * bottom].map(Math.round);
      }), surfaces);
      const capture = await page.screenshot();
      const colors = await reader.evaluate(async ({ png, boxes }) => {
        const image = await createImageBitmap(await (await fetch('data:image/png;base64,' + png)).blob());
        const canvas = new OffscreenCanvas(image.width, image.height);
        const context = canvas.getContext('2d', { willReadFrequently: true });
        context.drawImage(image, 0, 0);
        return boxes.map(box => {
          if (!box) return null;
          const [left, top, right, bottom] = box, counts = new Map();
          if (left < 0 || top < 0 || right > image.width || bottom > image.height) return null;
          const { data } = context.getImageData(left, top, Math.max(1, right - left), Math.max(1, bottom - top));
          for (let index = 0; index < data.length; index += 4) {
            const key = data[index] << 16 | data[index + 1] << 8 | data[index + 2];
            counts.set(key, (counts.get(key) || 0) + 1);
          }
          const [key] = [...counts].sort((a, b) => b[1] - a[1])[0];
          return [key >> 16, key >> 8 & 255, key & 255];
        });
      }, { png: capture.toString('base64'), boxes });
      return { capture, colors };
    };

    // Blending may round a channel to the next step. An opaque color has to match exactly.
    const sample = async (view, surfaces) => {
      const expected = surfaces.map(([, , , layers]) => stack(palette, layers));
      const matches = colors => colors.map((color, index) => color !== null && color.every((value, channel) =>
        Math.abs(value - expected[index][channel]) <= (surfaces[index][3].length > 1 ? 1 : 0)));
      let state, passed;
      for (let attempt = 0; attempt < 10; attempt += 1) {
        state = await read(surfaces);
        passed = matches(state.colors);
        if (passed.every(Boolean)) break;
        await page.waitForTimeout(300);
      }
      surfaces.forEach(([name, , , layers], index) => results.push({
        theme, surface: name, passed: passed[index], expected: hex(expected[index]),
        observed: state.colors[index] && hex(state.colors[index]),
        layers: layers.map(([role, alpha]) => alpha === undefined ? role : `${role} at ${alpha}/255`),
      }));
      await writeFile(path.join(output, `${theme.toLowerCase()}-${view}.png`), state.capture);
      return state.capture;
    };

    // Which elements drew hue. The theme sets none, so this names what the host drew.
    const hue = async (view, capture) => {
      const points = await reader.evaluate(async png => {
        const image = await createImageBitmap(await (await fetch('data:image/png;base64,' + png)).blob());
        const canvas = new OffscreenCanvas(image.width, image.height);
        const context = canvas.getContext('2d', { willReadFrequently: true });
        context.drawImage(image, 0, 0);
        const { data } = context.getImageData(0, 0, image.width, image.height), found = [];
        for (let index = 0; index < data.length; index += 4) {
          const [low, , high] = [data[index], data[index + 1], data[index + 2]].sort((a, b) => a - b);
          if (high - low > 6) found.push([index / 4 % image.width, Math.floor(index / 4 / image.width)]);
        }
        return found;
      }, capture.toString('base64'));
      const owners = await page.evaluate(list => {
        const counts = {};
        for (const [x, y] of list) {
          const element = document.elementFromPoint(x, y);
          // The icon belongs to the label itself. The file name sits in a child of it.
          const owner = element?.matches('.monaco-icon-label') ? 'file icon' : String(element?.className || element?.tagName);
          counts[owner] = (counts[owner] || 0) + 1;
        }
        return counts;
      }, points);
      hues.push({ theme, view, pixels: points.length, owners });
    };

    try {
      await page.goto(`http://localhost:${port}/`);
      await page.waitForSelector('.part.sidebar .monaco-list-row:has-text("sample.js")');
      // Choose the theme the way a person does, through the picker.
      await page.keyboard.press('Control+K');
      await page.keyboard.press('Control+T');
      await page.waitForSelector(`.quick-input-list .monaco-list-row:has-text("${theme}")`);
      await page.keyboard.type(theme);
      await page.waitForSelector(`.quick-input-list .monaco-list-row.focused:has-text("${theme}")`);
      await page.keyboard.press('Enter');
      await page.waitForSelector(active);

      await page.dblclick('.part.sidebar .monaco-list-row:has-text("sample.js")');
      await page.waitForFunction(() => [...document.querySelectorAll('.editor-instance .view-line')]
        .some(line => line.textContent.startsWith('function') && line.querySelectorAll('span span').length > 2));
      await page.click('.editor-instance .view-line:has-text("fixed sample")');
      await page.keyboard.press('Home');
      await page.keyboard.press('Shift+End');
      await page.waitForSelector('.editor-instance .selected-text');
      await hue('file', await sample('file', FILE_SURFACES));

      const syntax = await page.evaluate(list => list.map(([, text]) => {
        const span = [...document.querySelectorAll('.editor-instance .view-line span span')]
          .find(element => element.textContent.replaceAll('\u00a0', ' ').trim().startsWith(text));
        if (!span) return null;
        const style = getComputedStyle(span);
        return [style.color.match(/\d+/g).slice(0, 3).map(Number), style.fontWeight, style.fontStyle];
      }), SYNTAX);
      SYNTAX.forEach(([name, , role, weight, slant], index) => {
        const seen = syntax[index] && [hex(syntax[index][0]), ...syntax[index].slice(1)].join(' ');
        const expected = [palette[role], weight, slant].join(' ');
        results.push({ theme, surface: name, passed: seen === expected, expected, observed: seen, layers: [role] });
      });

      await page.keyboard.press('ArrowDown');
      await page.waitForSelector('.editor-instance .selected-text', { state: 'detached' });
      await sample('cursor', CURSOR_SURFACES);

      // A fresh load opens the diff, and shows that the saved choice comes back.
      const diff = [['diffFilePrimary', 'after.txt'], ['diffFileSecondary', 'before.txt']]
        .map(([key, name]) => [key, `vscode-test-web://mount/${name}`]);
      await page.goto(`http://localhost:${port}/?payload=${encodeURIComponent(JSON.stringify(diff))}`);
      await page.waitForSelector(active);
      await page.waitForSelector('.modified .char-insert');
      await page.waitForSelector('.original .char-delete');
      await hue('diff', await sample('diff', DIFF_SURFACES));
    } catch (error) {
      results.push({ theme, surface: 'workbench', passed: false, expected: 'every step to finish', observed: String(error).split('\n')[0], layers: [] });
      await page.screenshot({ path: path.join(output, `${theme.toLowerCase()}-failure.png`) }).catch(() => {});
    } finally {
      await context.close();
    }
  };
  await Promise.all(Object.keys(tokens).map(checkTheme));
} finally {
  await browser?.close();
  server.dispose();
}

const { version } = JSON.parse(await readFile(path.join(builds, `vscode-web-stable-${options.commit}`, 'package.json'), 'utf8'));
const digest = async name => createHash('sha256').update(await readFile(path.join(extension, name))).digest('hex');
const failed = results.filter(result => !result.passed);
const report = {
  scope: 'Headless browser captures of VS Code for the Web. Not desktop installation or native acceptance.',
  vscode: { version, commit: options.commit }, browser: engine, extension: `${manifest.publisher}.${manifest.name} ${manifest.version}`,
  themes: Object.fromEntries(await Promise.all(manifest.contributes.themes.map(async ({ label, path: file }) => [label, await digest(file)]))),
  results, hues, blocked: [...blocked].sort(),
};
await writeFile(path.join(output, 'report.json'), JSON.stringify(report, null, 2) + '\n');
for (const { theme, surface, passed, expected, observed } of results) {
  console.log(`${passed ? 'ok  ' : 'FAIL'} ${theme} ${surface}: expected ${expected}, saw ${observed ?? 'nothing'}`);
}
for (const { theme, view, pixels, owners } of hues) console.log(`hue  ${theme} ${view}: ${pixels} pixels ${JSON.stringify(owners)}`);
console.log(`${results.length - failed.length} of ${results.length} match in VS Code ${version} ${options.commit}, browser ${engine}`);
process.exitCode = failed.length || !results.length ? 1 : 0;
