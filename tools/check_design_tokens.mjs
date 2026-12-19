// Validates the design token resolver with Terrazzo in all four contexts and
// compares each resolved role color with the token files it came from.
// The Python round trip test checks the same thing with no outside tool.
import { readFileSync } from 'node:fs';
import { defineConfig } from '@terrazzo/cli';
import { parse } from '@terrazzo/parser';

const root = new URL('../', import.meta.url);
const file = new URL('design-tokens/clair-obscur.resolver.json', root);
const sources = { colored: 'tokens.json', monochrome: 'tokens-monochrome.json' };
const themes = { clair: 'Clair', obscur: 'Obscur' };
const config = defineConfig({
  tokens: [file.href],
  lint: { rules: { 'core/consistent-naming': ['error', { format: 'snake_case' }] } },
}, { cwd: root });
const { resolver } = await parse(
  [{ filename: file, src: JSON.parse(readFileSync(file, 'utf8')) }],
  { config },
);

const permutations = resolver.listPermutations();
if (permutations.length !== 4) throw new Error(`Expected 4 contexts, found ${permutations.length}`);
if (!resolver.orthogonal) throw new Error('The identity and appearance modifiers must touch different tokens');

let compared = 0;
for (const { identity, appearance } of permutations) {
  const expected = JSON.parse(readFileSync(new URL(sources[identity], root), 'utf8')).themes[themes[appearance]];
  const resolved = resolver.apply({ identity, appearance });
  for (const [role, hex] of Object.entries(expected)) {
    const token = resolved[`color.${role}`];
    if (!token || token.$value.hex !== hex || token.$value.colorSpace !== 'srgb') {
      throw new Error(`${identity} ${appearance} ${role}: expected ${hex}, resolved ${token && token.$value.hex}`);
    }
    compared += 1;
  }
  const extra = Object.keys(resolved).filter((id) => id.startsWith('color.') && !(id.slice(6) in expected));
  if (extra.length) throw new Error(`${identity} ${appearance}: unexpected roles ${extra}`);
}
console.log(`Terrazzo resolved ${permutations.length} contexts and ${compared} role colors, all equal to the token files`);
