// Independent planning oracle. Keep lexical numbers until their declared kind is known.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

function binary64(token) {
  const value = Number(token);
  if (!Number.isFinite(value)) throw Error('nonfinite number');
  if (value === 0) return Object.is(value, -0) ? '-0.0' : '0.0';
  const bits = new DataView(new ArrayBuffer(8));
  bits.setFloat64(0, Math.abs(value));
  const raw = bits.getBigUint64(0);
  const exp = Number(raw >> 52n);
  const mantissa = (raw & (2n ** 52n - 1n)) + (exp ? 2n ** 52n : 0n);
  const shift = (exp || 1) - 1075;
  let digits = (shift < 0 ? mantissa * 5n ** BigInt(-shift) : mantissa << BigInt(shift)).toString();
  const order = digits.length - 1 + Math.min(shift, 0);
  let rounded;
  let scale;
  for (let length = 1; length <= 17; length++) {
    const floor = BigInt(digits.slice(0, length).padEnd(length, '0'));
    rounded = floor;
    const tail = digits.slice(length);
    if (tail[0] > '5' || (tail[0] === '5' && (/[1-9]/.test(tail.slice(1)) || rounded % 2n))) rounded++;
    scale = order - length + 1;
    if (Number(rounded.toString() + 'e' + scale) === Math.abs(value)) break;
    // At powers of two the binary64 rounding interval can be asymmetric.
    const other = rounded === floor ? floor + 1n : floor;
    if (Number(other.toString() + 'e' + scale) === Math.abs(value)) {
      rounded = other;
      break;
    }
  }
  digits = rounded.toString().replace(/0+$/, '');
  const exponent = scale + rounded.toString().length - 1;
  let body;
  if (exponent < -4 || exponent >= 16) {
    body = digits[0] + (digits.length > 1 ? '.' + digits.slice(1) : '') + 'e'
      + (exponent < 0 ? '-' : '+') + String(Math.abs(exponent)).padStart(2, '0');
  } else {
    const point = exponent + 1;
    body = point <= 0 ? '0.' + '0'.repeat(-point) + digits
      : point >= digits.length ? digits.padEnd(point, '0') + '.0'
      : digits.slice(0, point) + '.' + digits.slice(point);
  }
  return (value < 0 ? '-' : '') + body;
}

function compareScalars(a, b) {
  const x = Array.from(a, ch => ch.codePointAt(0));
  const y = Array.from(b, ch => ch.codePointAt(0));
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    if (x[i] !== y[i]) return x[i] - y[i];
  }
  return x.length - y.length;
}

function canonical(buffer) {
  const input = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(buffer);
  let offset = 0;
  const skip = () => { while (/[ \n\t\r]/.test(input[offset] ?? '')) offset++; };
  function punctuation(ch) {
    skip();
    if (input[offset] !== ch) return false;
    offset++;
    return true;
  }
  function string() {
    skip();
    const m = /^"(?:[^"\\\u0000-\u001f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"/u.exec(input.slice(offset));
    if (!m) throw Error('invalid string');
    offset += m[0].length;
    const value = JSON.parse(m[0]); // Decode a string only.
    if (Array.from(value).some(ch => /[\uD800-\uDFFF]/u.test(ch))) throw Error('invalid scalar');
    return value;
  }
  function node() {
    if (punctuation('{')) {
      const pairs = new Map();
      if (!punctuation('}')) {
        do {
          const key = string();
          if (pairs.has(key) || !punctuation(':')) throw Error('duplicate key or missing colon');
          pairs.set(key, node());
        } while (punctuation(','));
        if (!punctuation('}')) throw Error('unclosed object');
      }
      return '{' + [...pairs.keys()].sort(compareScalars)
        .map(key => JSON.stringify(key) + ':' + pairs.get(key)).join(',') + '}';
    }
    if (punctuation('[')) {
      const items = [];
      if (!punctuation(']')) {
        do { items.push(node()); } while (punctuation(','));
        if (!punctuation(']')) throw Error('unclosed array');
      }
      return '[' + items.join(',') + ']';
    }
    if (input[offset] === '"') return JSON.stringify(string());
    const m = /^(?:true|false|null|-?(?:0|[1-9]\d*)(?:\.\d+)?(?:[Ee][+-]?\d+)?)/.exec(input.slice(offset));
    if (!m) throw Error('invalid token');
    const token = m[0];
    offset += token.length;
    return /^[tfn]/.test(token) ? token
      : /[.eE]/.test(token) ? binary64(token)
      : token === '-0' ? '0' : token;
  }
  const result = node();
  skip();
  if (offset !== input.length) throw Error('trailing token');
  return result + '\n';
}

const file = new URL('../fixtures/canonical-lexemes.json', import.meta.url);
const fixture = JSON.parse(readFileSync(file, 'utf8'));
for (const row of fixture) {
  let result;
  try { result = canonical(Buffer.from(row.input_hex, 'hex')); }
  catch (error) { if (row.expected === null) continue; throw error; }
  if (result !== row.expected) throw Error(row.id + ': ' + JSON.stringify(result));
  if (createHash('sha256').update(result).digest('hex') !== row.sha256) throw Error(row.id + ': digest');
}
console.log(fixture.length + ' canonical lexeme, UTF-8 and rejection observations matched');
