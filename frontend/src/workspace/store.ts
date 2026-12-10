/** IndexedDB partition access after explicit origin-scoped activation. */

import { JsonNumber, readJson } from "../canonical.ts";
import type { JsonObject, JsonValue } from "../canonical.ts";
import { WORKSPACE_LIMITS, workspaceBytes } from "./limits.ts";

const DATABASE = "reqspindle-workspace";
const STORE = "projects";
const WATCHDOG_MS = 5_000;
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}(?![\s\S])/u;

export type WorkspaceAdmission = (value: JsonObject) => void;

export interface WorkspaceSnapshot {
  readonly revision: string;
  readonly value: JsonObject;
}

export type TransactionResult =
  | { readonly state: "committed"; readonly revision: string | null }
  | { readonly state: "stale"; readonly current: WorkspaceSnapshot | null };

function isObject(value: JsonValue): value is JsonObject {
  return typeof value === "object" && value !== null &&
    !Array.isArray(value) && !(value instanceof JsonNumber);
}

function decode(bytes: unknown, project: string, admit: WorkspaceAdmission): WorkspaceSnapshot | null {
  if (bytes === undefined) return null;
  if (!(bytes instanceof Uint8Array)) throw new TypeError("Unreadable workspace record");
  const value = readJson(bytes, WORKSPACE_LIMITS);
  if (!isObject(value) || value.schema_version !== "0.1" ||
      value.project_id !== project || typeof value.workspace_id !== "string" ||
      !UUID.test(value.workspace_id) || typeof value.workspace_revision !== "string" ||
      !UUID.test(value.workspace_revision)) {
    throw new TypeError("Workspace version, identity or revision is invalid");
  }
  admit(value);
  return Object.freeze({ revision: value.workspace_revision, value });
}

function open(factory: IDBFactory): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = factory.open(DATABASE, 1);
    let expired = false;
    const timeout = setTimeout(() => {
      expired = true;
      reject(new Error("Workspace database open remained pending"));
    }, WATCHDOG_MS);
    request.onerror = () => {
      clearTimeout(timeout);
      reject(request.error ?? new Error("Unable to open workspace database"));
    };
    request.onupgradeneeded = () => {
      if (expired) {
        request.transaction?.abort();
      } else {
        request.result.createObjectStore(STORE);
      }
    };
    request.onsuccess = () => {
      clearTimeout(timeout);
      const database = request.result;
      if (expired) {
        database.close();
      } else {
        database.onversionchange = () => database.close();
        resolve(database);
      }
    };
  });
}

function freshRevision(crypto: Crypto, occupied: ReadonlySet<string>): string {
  const values = new Uint8Array(16);
  crypto.getRandomValues(values);
  values[6] = ((values[6] ?? 0) & 0x0f) | 0x40;
  values[8] = ((values[8] ?? 0) & 0x3f) | 0x80;
  const hex = Array.from(values, byte => byte.toString(16).padStart(2, "0")).join("");
  const id = [hex.slice(0, 8), hex.slice(8, 12), hex.slice(12, 16),
              hex.slice(16, 20), hex.slice(20)].join("-");
  if (occupied.has(id)) throw new Error("Workspace transaction identity collision");
  return id;
}

export class WorkspaceStore {
  private database: IDBDatabase;
  private project: string;
  private admit: WorkspaceAdmission;
  private crypto: Crypto;

  private constructor(database: IDBDatabase, project: string, admit: WorkspaceAdmission, crypto: Crypto) {
    this.database = database;
    this.project = project;
    this.admit = admit;
    this.crypto = crypto;
  }

  static async activate(project: string, admit: WorkspaceAdmission,
                        factory: IDBFactory, crypto: Crypto): Promise<WorkspaceStore> {
    if (!UUID.test(project)) throw new TypeError("An explicit project UUID is required");
    if (typeof crypto?.getRandomValues !== "function") {
      throw new Error("Secure random generation is unavailable");
    }
    const database = await open(factory);
    return new WorkspaceStore(database, project, admit, crypto);
  }

  close(): void {
    this.database.close();
  }

  private readTransaction<T>(mode: IDBTransactionMode, apply: (
    store: IDBObjectStore, current: WorkspaceSnapshot | null,
  ) => T): Promise<T> {
    return new Promise((resolve, reject) => {
      const transaction = this.database.transaction(STORE, mode);
      const store = transaction.objectStore(STORE);
      let result: T;
      let error: unknown;
      const timeout = setTimeout(() => {
        try {
          transaction.abort();
          error = new Error("Workspace transaction remained pending before commitment");
        } catch {
          // A transaction already completing must settle through its final event.
        }
      }, WATCHDOG_MS);
      transaction.onabort = () => {
        clearTimeout(timeout);
        reject(error ?? transaction.error ?? new Error("Workspace transaction aborted"));
      };
      transaction.oncomplete = () => {
        clearTimeout(timeout);
        resolve(result);
      };
      const read = store.get(this.project);
      read.onsuccess = () => {
        try {
          result = apply(store, decode(read.result, this.project, this.admit));
        } catch (reason) {
          error = reason;
          transaction.abort();
        }
      };
    });
  }

  read(): Promise<WorkspaceSnapshot | null> {
    return this.readTransaction("readonly", (_, current) => current);
  }

  async confirm(expected: string | null, proposal: JsonObject): Promise<TransactionResult> {
    const occupied = new Set([this.project, expected ?? ""]);
    if (typeof proposal.workspace_id === "string") occupied.add(proposal.workspace_id);
    const revision = freshRevision(this.crypto, occupied);
    const bytes = workspaceBytes({ ...proposal, workspace_revision: revision });
    // Validate before opening a write transaction. Decoding the current record
    // inside it additionally protects unfamiliar versions from replacement.
    decode(bytes, this.project, this.admit);
    return this.readTransaction("readwrite", (store, current) => {
      if ((current?.revision ?? null) !== expected) return { state: "stale", current };
      store.put(bytes, this.project);
      return { state: "committed", revision };
    });
  }

  erase(expected: string): Promise<TransactionResult> {
    return this.readTransaction("readwrite", (store, current) => {
      if (current?.revision !== expected) return { state: "stale", current };
      store.delete(this.project);
      return { state: "committed", revision: null };
    });
  }
}
