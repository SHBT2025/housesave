// Locates a Blender binary and runs blender/build_all.py with it.
// Override with the BLENDER env var, e.g. BLENDER="/path/to/blender" npm run assets
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const candidates = [
  process.env.BLENDER,
  'D:/blender/blender.exe',
  'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe',
  'C:/Program Files/Blender Foundation/Blender 4.2/blender.exe',
  '/Applications/Blender.app/Contents/MacOS/Blender',
].filter(Boolean);
const bin = candidates.find((p) => existsSync(p)) || 'blender';

const extra = process.argv.slice(2);
const args = ['-b', '--factory-startup', '--python', join(root, 'blender', 'build_all.py'), ...(extra.length ? ['--', ...extra] : [])];
console.log(`[assets] blender: ${bin}`);
const r = spawnSync(bin, args, { cwd: root, stdio: 'inherit', env: { ...process.env, BLENDER: bin } });
if (r.error) {
  console.error(`[assets] cannot start Blender (${r.error.message}). Install Blender or set BLENDER=/path/to/blender`);
  process.exit(1);
}
// compress the freshly baked PNG masters (textures + menu thumbnails) into the WebP files the game loads
if (r.status === 0) {
  const py = process.platform === 'win32' ? 'python' : 'python3';
  const o = spawnSync(py, [join(root, 'scripts', 'optimize_assets.py')], { cwd: root, stdio: 'inherit' });
  if (o.error || o.status !== 0) console.warn('[assets] WebP optimisation did not complete; run "npm run assets:optimize" manually');
}
process.exit(r.status ?? 1);
