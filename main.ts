// news-image-20261205 entry (Node 22, standard library only).
//
// The entry is a finished front page held by this repository as entry.png;
// this program's whole job is to place those exact bytes at
// /output/entry.png. It then reports the picture's size and dimensions on
// stderr so a local run shows what the gate will see.
//
// Locally, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const source = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

copyFileSync(source, join(outDir, 'entry.png'));

const bytes = readFileSync(source);
console.error(`entry.png copied: ${bytes.length} bytes`);

// Read the PNG's IHDR for its pixel size and warn about each gate limit the
// picture is past (1 MiB, 1024x1024). The gate refuses the picture, never
// this program, so the copy above stands either way.
const isPng = bytes.length >= 24
  && bytes.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))
  && bytes.toString('ascii', 12, 16) === 'IHDR';
if (!isPng) {
  console.error('warning: entry.png does not start with a PNG header');
} else {
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  console.error(`entry.png dimensions: ${width}x${height}`);
  if (bytes.length > 1_048_576) console.error('warning: past the 1 MiB gate limit');
  if (width > 1024 || height > 1024) console.error('warning: past the 1024x1024 gate limit');
}
