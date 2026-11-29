// The broadsheet poster is copied byte-for-byte to the grader's output.
// make.fun entrypoint: copy the committed entry.png into the output dir.
// CommonJS on Node 22 (grader runs: node /bot/main.ts).
const fs = require('node:fs');
const path = require('node:path');

const outDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
const source = path.join(__dirname, 'entry.png');
const destination = path.join(outDir, 'entry.png');

fs.mkdirSync(outDir, { recursive: true });
fs.copyFileSync(source, destination);

console.log('Source: ' + source);
console.log('Destination: ' + destination);
