/** Preserve the released Python number kind and canonical token. */
export class JsonNumber {
  readonly token: string;

  private constructor(token: string) {
    this.token = token;
    Object.freeze(this);
  }

  static fromToken(token: string): JsonNumber {
    if (!/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?(?![\s\S])/u.test(token)) {
      throw new SyntaxError("Invalid JSON number");
    }
    const normalized = /[.eE]/u.test(token)
      ? formatFloat(Number(token))
      : token === "-0" ? "0" : token;
    return new JsonNumber(normalized);
  }
}

export interface JsonObject {
  readonly [key: string]: JsonValue;
}

export type JsonValue = null | boolean | string | JsonNumber | JsonObject | readonly JsonValue[];

function formatFloat(value: number): string {
  if (!Number.isFinite(value)) throw new SyntaxError("Nonfinite JSON number");
  if (value === 0) return Object.is(value, -0) ? "-0.0" : "0.0";

  // Express the exact binary64 value as a decimal integer times a power of ten.
  const absolute = Math.abs(value);
  const buffer = new DataView(new ArrayBuffer(8));
  buffer.setFloat64(0, absolute);
  const bits = buffer.getBigUint64(0);
  const biasedExponent = Number(bits >> 52n);
  const hiddenBit = 1n << 52n;
  const mantissa = (bits & (hiddenBit - 1n)) + (biasedExponent ? hiddenBit : 0n);
  const shift = (biasedExponent || 1) - 1075;
  const exact = (shift < 0 ? mantissa * 5n ** BigInt(-shift) : mantissa << BigInt(shift)).toString();
  const order = exact.length - 1 + Math.min(shift, 0);

  for (let precision = 1; precision <= 17; precision++) {
    const floor = BigInt(exact.slice(0, precision).padEnd(precision, "0"));
    const tail = exact.slice(precision);
    const first = tail[0] ?? "0";
    const roundUp = first > "5" ||
      (first === "5" && (/[1-9]/u.test(tail.slice(1)) || floor % 2n === 1n));
    const scale = order - precision + 1;
    const preferred = roundUp ? floor + 1n : floor;
    const alternate = roundUp ? floor : floor + 1n;

    // At powers of two the rounding interval can be asymmetric.
    for (const candidate of [preferred, alternate]) {
      const decimal = candidate.toString();
      if (Number(decimal + "e" + scale) === absolute) {
        const digits = decimal.replace(/0+$/u, "");
        const exponent = scale + decimal.length - 1;
        return (value < 0 ? "-" : "") + formatDecimal(digits, exponent);
      }
    }
  }
  throw new RangeError("Cannot represent binary64 number");
}

function formatDecimal(digits: string, exponent: number): string {
  if (exponent < -4 || exponent >= 16) {
    const mantissa = digits.length === 1 ? digits : digits.slice(0, 1) + "." + digits.slice(1);
    const sign = exponent < 0 ? "-" : "+";
    return mantissa + "e" + sign + String(Math.abs(exponent)).padStart(2, "0");
  }
  const point = exponent + 1;
  if (point <= 0) return "0." + "0".repeat(-point) + digits;
  if (point >= digits.length) return digits.padEnd(point, "0") + ".0";
  return digits.slice(0, point) + "." + digits.slice(point);
}

function scalarString(value: string): string {
  if (/[\uD800-\uDFFF]/u.test(value)) throw new SyntaxError("Unpaired JSON surrogate");
  return value;
}

export interface JsonLimits {
  readonly bytes: number;
  readonly tokens: number;
  readonly depth: number;
  readonly keys: number;
  readonly entries: number;
  readonly textBytes: number;
}

const FORBIDDEN_KEYS = new Set(["__proto__", "prototype", "constructor"]);

/** Decode immutable values, applying personal-input limits before admission if supplied. */
export function readJson(raw: Uint8Array, limits?: JsonLimits): JsonValue {
  if (limits && raw.byteLength > limits.bytes) throw new RangeError("JSON byte budget exceeded");
  const input = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(raw);
  const token = /true|false|null|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?/uy;
  let offset = 0;
  let tokens = 0;
  const encoder = limits ? new TextEncoder() : null;

  function chargeToken(): void {
    if (limits && ++tokens > limits.tokens) throw new RangeError("JSON token budget exceeded");
  }

  function string(text: string): string {
    const decoded = scalarString(JSON.parse(text));
    if (limits && encoder && encoder.encode(decoded).byteLength > limits.textBytes) {
      throw new RangeError("JSON string budget exceeded");
    }
    return decoded;
  }

  function depthOf(parent: number): number {
    const depth = parent + 1;
    if (limits && depth > limits.depth) throw new RangeError("JSON depth budget exceeded");
    return depth;
  }

  function skipWhitespace(): void {
    while (/[ \t\r\n]/u.test(input[offset] ?? "")) offset++;
  }

  function consume(character: string): boolean {
    skipWhitespace();
    if (input[offset] !== character) return false;
    chargeToken();
    offset++;
    return true;
  }

  function readToken(): string {
    skipWhitespace();
    if (input[offset] === '"') {
      // The released assembly budget allows individual strings large enough to
      // exhaust a regexp stack. Find the end iteratively and let JSON.parse
      // validate the exact string lexeme and its escapes.
      const start = offset++;
      while (offset < input.length) {
        const character = input[offset++];
        if (character === '"') {
          chargeToken();
          return input.slice(start, offset);
        }
        if (character === "\\") offset++;
      }
      throw new SyntaxError("Unterminated JSON string");
    }
    token.lastIndex = offset;
    const match = token.exec(input);
    if (!match) throw new SyntaxError("Expected JSON token");
    chargeToken();
    offset = token.lastIndex;
    return match[0];
  }

  function object(depth: number): JsonObject {
    const result: Record<string, JsonValue> = Object.create(null);
    let members = 0;
    if (!consume("}")) {
      do {
        if (limits && ++members > limits.keys) throw new RangeError("JSON member budget exceeded");
        const keyToken = readToken();
        if (!keyToken.startsWith('"')) throw new SyntaxError("Expected JSON member name");
        const key = string(keyToken);
        if (limits && FORBIDDEN_KEYS.has(key)) throw new SyntaxError("Unsafe personal JSON key");
        if (Object.hasOwn(result, key)) throw new SyntaxError("Duplicate JSON member");
        if (!consume(":")) throw new SyntaxError("Expected colon after JSON member name");
        result[key] = value(depth);
      } while (consume(","));
      if (!consume("}")) throw new SyntaxError("Expected closing JSON brace");
    }
    return Object.freeze(result);
  }

  function array(depth: number): readonly JsonValue[] {
    const items: JsonValue[] = [];
    if (!consume("]")) {
      do {
        if (limits && items.length >= limits.entries) throw new RangeError("JSON entry budget exceeded");
        items.push(value(depth));
      } while (consume(","));
      if (!consume("]")) throw new SyntaxError("Expected closing JSON bracket");
    }
    return Object.freeze(items);
  }

  function value(depth: number): JsonValue {
    if (consume("{")) return object(depthOf(depth));
    if (consume("[")) return array(depthOf(depth));
    const text = readToken();
    if (text.startsWith('"')) return string(text);
    if (text === "null") return null;
    if (text === "true" || text === "false") return text === "true";
    return JsonNumber.fromToken(text);
  }

  const result = value(0);
  skipWhitespace();
  if (offset !== input.length) throw new SyntaxError("Trailing input after JSON value");
  return result;
}

function compareScalars(left: string, right: string): number {
  const rightScalars = right[Symbol.iterator]();
  for (const scalar of left) {
    const next = rightScalars.next();
    if (next.done) return 1;
    const difference = (scalar.codePointAt(0) ?? 0) - (next.value.codePointAt(0) ?? 0);
    if (difference) return difference;
  }
  return rightScalars.next().done ? 0 : -1;
}

function isArray(value: JsonValue): value is readonly JsonValue[] {
  return Array.isArray(value);
}

function encode(value: JsonValue): string {
  if (value === null || typeof value === "boolean") return JSON.stringify(value);
  if (typeof value === "string") return JSON.stringify(scalarString(value));
  if (value instanceof JsonNumber) return value.token;
  if (isArray(value)) return "[" + Array.from(value, encode).join(",") + "]";
  return "{" + Object.keys(value).sort(compareScalars).map(key => {
    const child = value[key];
    if (child === undefined) throw new TypeError("Expected JSON member value");
    return JSON.stringify(scalarString(key)) + ":" + encode(child);
  }).join(",") + "}";
}

export function canonicalJson(value: JsonValue): Uint8Array {
  return new TextEncoder().encode(encode(value) + "\n");
}
