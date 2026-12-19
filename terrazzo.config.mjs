import { defineConfig } from '@terrazzo/cli';

// The role names come from tokens.json, so the naming rule follows them.
export default defineConfig({
  tokens: ['./design-tokens/clair-obscur.resolver.json'],
  lint: {
    rules: {
      'core/consistent-naming': ['error', { format: 'snake_case' }],
    },
  },
});
