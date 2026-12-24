#!/usr/bin/env node
// Measure icon tiles in isolated headless Chrome. Reads JSON from stdin, writes JSON to stdout.
import { chromium } from 'playwright';

const chunks = [];
for await (const chunk of process.stdin) chunks.push(chunk);
const { tiles, sheets = [] } = JSON.parse(Buffer.concat(chunks).toString('utf8'));

const browser = await chromium.launch({
  channel: process.env.THEME_BROWSER_CHANNEL || 'chrome', headless: true,
  chromiumSandbox: true, args: ['--mute-audio', '--disable-gpu', '--renderer-process-limit=2'],
});
try {
  const context = await browser.newContext({ offline: true, serviceWorkers: 'block' });
  await context.route('**/*', route => route.abort('blockedbyclient'));
  const page = await context.newPage();
  await page.setContent('<!doctype html><meta charset="utf-8"><body>');

  const measured = [];
  for (const tile of tiles) {
    measured.push({ name: tile.name, appearance: tile.appearance, ...await page.evaluate(async ({ svg, dark }) => {
      const image = new Image();
      image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
      await image.decode();
      const draw = size => {
        const canvas = document.createElement('canvas');
        canvas.width = canvas.height = size;
        const context = canvas.getContext('2d', { willReadFrequently: true });
        context.drawImage(image, 0, 0, size, size);
        return context.getImageData(0, 0, size, size).data;
      };
      // Ink is how far an opaque pixel sits from the tile colour, black or white.
      const ink = (pixels, index) => pixels[index + 3] < 255 ? 0 : (dark ? pixels[index] : 255 - pixels[index]) / 255;

      // Coverage at 48 pixels, as a share of the opaque tile.
      const small = draw(48);
      let total = 0, opaque = 0;
      for (let index = 0; index < small.length; index += 4) {
        if (small[index + 3] < 255) continue;
        opaque += 1;
        total += ink(small, index);
      }

      // Box and reach at the 512 unit artboard, so one pixel is one unit.
      const large = draw(512);
      let left = 512, top = 512, right = 0, bottom = 0, reach = 0;
      for (let y = 0; y < 512; y += 1) for (let x = 0; x < 512; x += 1) {
        if (ink(large, (y * 512 + x) * 4) < 0.5) continue;
        left = Math.min(left, x); top = Math.min(top, y);
        right = Math.max(right, x + 1); bottom = Math.max(bottom, y + 1);
        reach = Math.max(reach, Math.hypot(x + 0.5 - 256, y + 0.5 - 256));
      }

      // Solid marks, from pixels: ink farther than 12 units from any edge is wider than a stroke.
      // Lines of 16 units vanish, so whatever is left is a filled area however it was built.
      const size = 512, core = 12;
      const distance = new Float32Array(size * size);
      for (let index = 0; index < distance.length; index += 1) distance[index] = ink(large, index * 4) < 0.5 ? 0 : 1e6;
      const relax = (x, y, steps) => {
        const index = y * size + x;
        for (const [dx, dy, cost] of steps) {
          const near = distance[(y + dy) * size + x + dx] + cost;
          if (near < distance[index]) distance[index] = near;
        }
      };
      const before = [[-1, 0, 1], [0, -1, 1], [-1, -1, Math.SQRT2], [1, -1, Math.SQRT2]];
      const after = before.map(([dx, dy, cost]) => [-dx, -dy, cost]);
      for (let y = 1; y < size - 1; y += 1) for (let x = 1; x < size - 1; x += 1) relax(x, y, before);
      for (let y = size - 2; y > 0; y -= 1) for (let x = size - 2; x > 0; x -= 1) relax(x, y, after);
      let filled = 0;
      const seen = new Uint8Array(size * size);
      for (let start = 0; start < distance.length; start += 1) {
        if (seen[start] || distance[start] <= core) continue;
        let west = size, east = 0, north = size, south = 0;
        const stack = [start];
        seen[start] = 1;
        while (stack.length) {
          const index = stack.pop(), x = index % size, y = (index - x) / size;
          west = Math.min(west, x); east = Math.max(east, x + 1);
          north = Math.min(north, y); south = Math.max(south, y + 1);
          for (const next of [index - 1, index + 1, index - size, index + size]) {
            if (!seen[next] && distance[next] > core) { seen[next] = 1; stack.push(next); }
          }
        }
        filled = Math.max(filled, Math.max(east - west, south - north) + 2 * core);
      }
      return { coverage: total / opaque, width: Math.max(0, right - left), height: Math.max(0, bottom - top),
        reach, filled };
    }, { svg: tile.svg, dark: tile.appearance === 'Obscur' }) });
  }

  const images = [];
  for (const sheet of sheets) {
    images.push(await page.evaluate(async ({ tiles, dark, marked }) => {
      const columns = 12, cell = 96, rows = Math.ceil(tiles.length / columns);
      const canvas = document.createElement('canvas');
      canvas.width = columns * cell;
      canvas.height = rows * cell;
      const context = canvas.getContext('2d');
      context.fillStyle = dark ? '#262626' : '#d9d9d9';
      context.fillRect(0, 0, canvas.width, canvas.height);
      context.font = '10px Inter, Arial, sans-serif';
      context.textAlign = 'center';
      for (const [index, tile] of tiles.entries()) {
        const x = (index % columns) * cell, y = Math.floor(index / columns) * cell;
        const image = new Image();
        image.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(tile.svg);
        await image.decode();
        if (marked.includes(tile.name)) {
          context.strokeStyle = dark ? '#ffffff' : '#000000';
          context.lineWidth = 2;
          context.strokeRect(x + 3, y + 3, cell - 6, cell - 6);
        }
        context.drawImage(image, x + 24, y + 12, 48, 48);
        context.fillStyle = dark ? '#ffffff' : '#000000';
        context.fillText(tile.name, x + cell / 2, y + 78, cell - 2);
      }
      return canvas.toDataURL('image/png').split(',')[1];
    }, sheet));
  }
  process.stdout.write(JSON.stringify({ measured, images }));
} finally {
  await browser.close();
}
