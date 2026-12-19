import { readFileSync, realpathSync } from 'node:fs';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const root = resolve(import.meta.dirname, '../..');
const vitest = createRequire(realpathSync(resolve(root, 'node_modules/vitest/package.json')));
const vite = createRequire(vitest.resolve('vite/package.json'));
const { createJiti } = await import(pathToFileURL(vite.resolve('jiti')).href);
const load = createJiti(import.meta.url, { alias: { '@': resolve(root, 'src') }, fsCache: false });
const { validateRej } = await load.import(resolve(root, 'src/domain/current-scoring/reasoned-economic-judgment.ts'));
const requests = JSON.parse(readFileSync(0, 'utf8'));
process.stdout.write(JSON.stringify(requests.map(({ judgment, review, eligible }) =>
  validateRej(judgment, review, new Set(eligible)))));
