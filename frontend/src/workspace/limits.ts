import { canonicalJson, readJson } from "../canonical.ts";
import type { JsonLimits, JsonValue } from "../canonical.ts";

export const PACKAGE_LIMITS: JsonLimits = Object.freeze({
  bytes: 16 * 1024 * 1024,
  tokens: 400_000,
  depth: 48,
  keys: 128,
  entries: 40_000,
  textBytes: 64 * 1024,
});

export const WORKSPACE_LIMITS: JsonLimits = Object.freeze({
  ...PACKAGE_LIMITS,
  bytes: 12 * 1024 * 1024,
  tokens: 399_980,
  depth: 47,
});

export function workspaceBytes(value: JsonValue): Uint8Array {
  const encoded = canonicalJson(value);
  readJson(encoded, WORKSPACE_LIMITS);
  return encoded;
}
