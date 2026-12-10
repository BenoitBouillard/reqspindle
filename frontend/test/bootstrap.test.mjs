import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { createServer } from "node:http";
import test from "node:test";

import { openPortalData } from "../src/bootstrap.ts";
import { canonicalJson } from "../src/canonical.ts";
import { readJson } from "../src/canonical.ts";

const digest = value => createHash("sha256").update(value).digest("hex");
const bytes = value => canonicalJson(readJson(Buffer.from(JSON.stringify(value))));
const generation = "1".repeat(64);

test("nested HTTP loader admits exact shards and rejects stale or modified data", async () => {
  const fixtures = new Map();
  const server = createServer((request, response) => {
    const data = fixtures.get(request.url);
    if (data) response.writeHead(200).end(data);
    else response.writeHead(404).end();
  });
  await new Promise(resolve => server.listen(0, "127.0.0.1", resolve));
  try {
    const base = `http://127.0.0.1:${server.address().port}`;
    const page = new URL("/review/m3/diagnostics/index.html", base);
    function fixture(name, shardGeneration) {
      const shard = bytes({ schema_version: "0.1", generation_id: shardGeneration,
                            kind: "diagnostic", records: [] });
      const path = `data/${digest(shard)}.json`;
      const descriptor = { path, sha256: digest(shard), size: shard.length, kind: "diagnostic" };
      const bootstrap = bytes({
        schema_version: "0.1", generation_id: generation, kind: "bootstrap", mode: "diagnostic_only",
        facts: {}, directory: [descriptor],
      });
      fixtures.set("/review/m3/portal.json", bootstrap);
      fixtures.set("/review/m3/" + path, name === "changed" ? Buffer.alloc(shard.length) : shard);
      return { generation, path: "../portal.json", size: bootstrap.length, sha256: digest(bootstrap) };
    }
    const valid = await openPortalData(page, fixture("valid", generation));
    assert.deepEqual((await valid.shard(valid.directory[0])).records, []);
    const mixed = await openPortalData(page, fixture("mixed", "2".repeat(64)));
    await assert.rejects(mixed.shard(mixed.directory[0]), /another generation/u);
    const changed = await openPortalData(page, fixture("changed", generation));
    await assert.rejects(changed.shard(changed.directory[0]), /digest changed/u);
    await assert.rejects(openPortalData(page, { ...fixture("valid", generation),
      path: "https://example.invalid/portal.json" }), /bootstrap anchor/u);
  } finally {
    await new Promise(resolve => server.close(resolve));
  }
});
