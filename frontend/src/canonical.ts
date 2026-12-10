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

/** Decode immutable values from one strict UTF-8 JSON document. */
export function readJson(raw: Uint8Array): JsonValue {
  const input = new TextDecoder("utf-8", { fatal: true, ignoreBOM: true }).decode(raw);
  const token = /"(?:[^"\\\u0000-\u001f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*"|true|false|null|-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[Ee][+-]?[0-9]+)?/uy;
  let offset = 0;

  function skipWhitespace(): void {
    while (/[ \t\r\n]/u.test(input[offset] ?? "")) offset++;
  }

  function consume(character: string): boolean {
    skipWhitespace();
    if (input[offset] !== character) return false;
    offset++;
    return true;
  }

  function readToken(): string {
    skipWhitespace();
    token.lastIndex = offset;
    const match = token.exec(input);
    if (!match) throw new SyntaxError("Expected JSON token");
    offset = token.lastIndex;
    return match[0];
  }

  function object(): JsonObject {
    const result: Record<string, JsonValue> = Object.create(null);
    if (!consume("}")) {
      do {
        const keyToken = readToken();
        if (!keyToken.startsWith('"')) throw new SyntaxError("Expected JSON member name");
        const key = scalarString(JSON.parse(keyToken));
        if (Object.hasOwn(result, key)) throw new SyntaxError("Duplicate JSON member");
        if (!consume(":")) throw new SyntaxError("Expected colon after JSON member name");
        result[key] = value();
      } while (consume(","));
      if (!consume("}")) throw new SyntaxError("Expected closing JSON brace");
    }
    return Object.freeze(result);
  }

  function array(): readonly JsonValue[] {
    const items: JsonValue[] = [];
    if (!consume("]")) {
      do {
        items.push(value());
      } while (consume(","));
      if (!consume("]")) throw new SyntaxError("Expected closing JSON bracket");
    }
    return Object.freeze(items);
  }

  function value(): JsonValue {
    if (consume("{")) return object();
    if (consume("[")) return array();
    const text = readToken();
    if (text.startsWith('"')) return scalarString(JSON.parse(text));
    if (text === "null") return null;
    if (text === "true" || text === "false") return text === "true";
    return JsonNumber.fromToken(text);
  }

  const result = value();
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
  if (isArray(value)) return "[" + value.map(encode).join(",") + "]";
  return "{" + Object.keys(value).sort(compareScalars).map(key => {
    const child = value[key];
    if (child === undefined) throw new TypeError("Expected JSON member value");
    return JSON.stringify(scalarString(key)) + ":" + encode(child);
  }).join(",") + "}";
}

export function canonicalJson(value: JsonValue): Uint8Array {
  return new TextEncoder().encode(encode(value) + "\n");
}
