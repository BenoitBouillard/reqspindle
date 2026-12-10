import assert from "node:assert/strict";
import test from "node:test";

import { confirmWorkspace, previewWorkspace } from "../src/workspace/preview.ts";

const project = "12345678-0000-4000-8000-000000000001";
const baseline = { project_id: project, workspace_revision: "old", annotations: [] };

test("workspace confirmation consumes the frozen preview and refreshes stale effects", async () => {
  const notes = ["requested"];
  const preview = previewWorkspace(project, { revision: "old", value: baseline },
                                   { ...baseline, annotations: notes }, () => {});
  notes.push("post-preview mutation");
  let calls = 0;
  const result = await confirmWorkspace(preview, {
    async confirm(expected, candidate) {
      calls++;
      assert.equal(expected, "old");
      assert.deepEqual(candidate.annotations, ["requested"]);
      return { state: "stale", current: { revision: "new", value: {
        ...baseline, workspace_revision: "new", annotations: ["concurrent"],
      } } };
    },
  }, () => {});
  assert.equal(calls, 1);
  assert.equal(result.state, "stale");
  assert.equal(result.refreshed.expected, "new");
  assert.deepEqual(result.refreshed.changes, [
    { field: "annotations", before: ["concurrent"], after: ["requested"] },
  ]);
});

test("cross-project and stale revision readbacks cannot become preview inputs", () => {
  assert.throws(() => previewWorkspace("another", null, baseline, () => {}), /exact project/u);
  assert.throws(() => previewWorkspace(project, { revision: "new", value: baseline },
                                       baseline, () => {}), /exact project/u);
});
