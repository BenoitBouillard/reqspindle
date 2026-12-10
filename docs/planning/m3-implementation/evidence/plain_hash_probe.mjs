// Isolated local-module check. Native browser HTTP remains a candidate acceptance lane.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
const {sha256} = await import(pathToFileURL(process.argv[2] + '/sha2.js'));
const root = process.argv[3];
const d = JSON.parse(readFileSync(join(root, 'descriptor.json'), 'utf8'));
const asHex = b => Buffer.from(b).toString('hex');
const hash = sha256.create();
for (const part of d.parts) {
  const b = readFileSync(join(root, part.path));
  if (b.length !== part.size || asHex(sha256(b)) !== part.sha256) throw Error(part.path);
  hash.update(b);
}
if (asHex(hash.digest()) !== d.row_sha256) throw Error('row SHA mismatch');
console.log('Portable SHA-256 entry point verified', d.part_count, 'parts and the complete row digest');
