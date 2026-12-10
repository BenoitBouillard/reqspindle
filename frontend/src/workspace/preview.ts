/** Freeze the exact candidate and its effects before a workspace write. */

import { canonicalJson, JsonNumber, readJson } from "../canonical.ts";
import type { JsonObject, JsonValue } from "../canonical.ts";
import { WORKSPACE_LIMITS } from "./limits.ts";
import type { TransactionResult, WorkspaceAdmission, WorkspaceSnapshot } from "./store.ts";

export interface FieldChange {
  readonly field: string;
  readonly before?: JsonValue;
  readonly after?: JsonValue;
}

export interface WorkspacePreview {
  readonly expected: string | null;
  readonly project: string;
  readonly candidate: JsonObject;
  readonly changes: readonly FieldChange[];
}

export interface WorkspaceConfirmation {
  confirm(expected: string | null, proposal: JsonObject): Promise<TransactionResult>;
}

function exact(value: JsonValue | undefined): string | undefined {
  return value === undefined ? undefined : new TextDecoder().decode(canonicalJson(value));
}

function object(value: JsonValue): value is JsonObject {
  return value !== null && typeof value === "object" && !Array.isArray(value) &&
    !(value instanceof JsonNumber);
}

export function previewWorkspace(project: string, current: WorkspaceSnapshot | null,
                                 proposed: JsonObject, admit: WorkspaceAdmission): WorkspacePreview {
  const snapshot = readJson(canonicalJson(proposed), WORKSPACE_LIMITS);
  if (!object(snapshot) || snapshot.project_id !== project ||
      (current !== null && (current.value.project_id !== project ||
                            current.value.workspace_revision !== current.revision))) {
    throw new TypeError("Workspace preview is not bound to the exact project and revision");
  }
  admit(snapshot);
  const fields = new Set([...Object.keys(current?.value ?? {}), ...Object.keys(snapshot)]);
  fields.delete("workspace_revision");
  const changes = [];
  for (const field of [...fields].sort()) {
    const before = current?.value[field];
    const after = snapshot[field];
    if (exact(before) === exact(after)) continue;
    changes.push(Object.freeze({
      field,
      ...(before === undefined ? {} : { before }),
      ...(after === undefined ? {} : { after }),
    }));
  }
  return Object.freeze({ expected: current?.revision ?? null, candidate: snapshot,
                         project, changes: Object.freeze(changes) });
}

/** A stale preview never overwrites the newer snapshot. */
export async function confirmWorkspace(preview: WorkspacePreview, store: WorkspaceConfirmation,
                                       admit: WorkspaceAdmission): Promise<
  | { readonly state: "committed"; readonly revision: string | null }
  | { readonly state: "stale"; readonly refreshed: WorkspacePreview }
> {
  const result = await store.confirm(preview.expected, preview.candidate);
  if (result.state === "committed") return result;
  const refreshed = previewWorkspace(preview.project, result.current, preview.candidate, admit);
  return Object.freeze({ state: "stale", refreshed });
}
