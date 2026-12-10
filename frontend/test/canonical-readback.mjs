import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

import { canonicalJson, readJson } from "../src/canonical.ts";

const digest = value => createHash("sha256").update(value).digest("hex");
const [lexemes, vectors] = process.argv.slice(2).map(path => readJson(readFileSync(path)));
const order = ['{"a":1,"z":0}', '{"z":0,"a":1}'].map(input => digest(canonicalJson(readJson(Buffer.from(input)))));
const actualLexemes = lexemes.map(row => {
  try {
    return digest(canonicalJson(readJson(Buffer.from(row.input_hex, "hex"))));
  } catch (error) {
    if (error instanceof SyntaxError || error instanceof TypeError || error instanceof RangeError) {
      return null;
    }
    throw error;
  }
});
const actualVectors = Object.fromEntries(vectors.map(row => [
  row.name, digest(row.raw_utf8 === undefined ? canonicalJson(row.value) : Buffer.from(row.raw_utf8)),
]));
process.stdout.write(JSON.stringify({ lexemes: actualLexemes, vectors: actualVectors, order }) + "\n");
