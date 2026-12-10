import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const vectors = JSON.parse(readFileSync(new URL('../fixtures/canonical-vectors.json', import.meta.url), 'utf8'));

function compareCodePoints(a, b) {
  const x = Array.from(a, character => character.codePointAt(0));
  const y = Array.from(b, character => character.codePointAt(0));
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    if (x[i] !== y[i]) return x[i] - y[i];
  }
  return x.length - y.length;
}

function encodeSafeVector(value) {
  if (Array.isArray(value)) return '[' + value.map(encodeSafeVector).join(',') + ']';
  if (value !== null && typeof value === 'object') {
    const keys = Object.keys(value).sort(compareCodePoints);
    return '{' + keys.map(key => JSON.stringify(key) + ':' + encodeSafeVector(value[key])).join(',') + '}';
  }
  return JSON.stringify(value);
}

for (const vector of vectors) {
  const wire = vector.canonical_utf8 ?? vector.raw_utf8;
  const digest = createHash('sha256').update(wire, 'utf8').digest('hex');
  if (digest !== vector.expected_sha256) throw Error(vector.name);
  // This planning oracle exercises the portable scalar subset. The large-number
  // vector is hashed as literal bytes because JSON.parse loses those distinctions.
  if ('value' in vector && vector.name !== 'number-large') {
    if (encodeSafeVector(vector.value) + '\n' !== wire) throw Error(vector.name);
  }
  console.log(vector.name, digest);
}
