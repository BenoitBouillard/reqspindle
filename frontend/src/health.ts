import { canonicalJson, JsonNumber } from "./canonical.ts";
import type { JsonObject, JsonValue } from "./canonical.ts";
import { element, link, withIcon } from "./controls.ts";
import { counter, exactDetails, healthTable } from "./health-table.ts";
import type { HealthRow } from "./health-table.ts";
import { order } from "./search.ts";

const decoder = new TextDecoder();
const severityIcons = new Map([
  ["error", "circle-x"], ["warning", "triangle-exclamation-point"], ["info", "info"],
]);

function severityLabel(severity: string) {
  const label = withIcon(element("span", severity), severityIcons.get(severity) ?? "info");
  label.classList.add("diagnostic-label");
  label.dataset.diagnosticTone = severity;
  return label;
}
function outcomeLabel(outcome: string) {
  if (outcome !== "waived") return outcome || "No outcome";
  const label = withIcon(element("span", outcome), "shield-off");
  label.classList.add("diagnostic-label");
  label.dataset.diagnosticTone = outcome;
  return label;
}

function obj(value: JsonValue | undefined): JsonObject {
  return value && typeof value === "object" && !Array.isArray(value) && !(value instanceof JsonNumber) ?
    value as JsonObject : {};
}
function entries(value: JsonValue | undefined) {
  return Array.isArray(value) ? value.map(obj) : [];
}
function text(value: JsonValue | undefined) { return typeof value === "string" ? value : ""; }
function exact(value: JsonValue) { return decoder.decode(canonicalJson(value)); }
function count(value: JsonValue | undefined) { return value instanceof JsonNumber ? value.token : "Unavailable"; }
function strings(value: JsonValue): string[] {
  return typeof value === "string" ? [value] :
    value && typeof value === "object" && !(value instanceof JsonNumber) ? Object.values(value).flatMap(strings) : [];
}
function fields(values: [string, Node | string][]) {
  const list = element("dl");
  list.className = "health-fields";
  for (const [label, value] of values) {
    const item = element("dd");
    item.append(value);
    list.append(element("dt", label), item);
  }
  return list;
}
function save(value: JsonValue) {
  const url = URL.createObjectURL(new Blob([exact(value)], {type: "application/json"}));
  const download = link("Download", url);
  download.download = "reqspindle-diagnostics.json";
  download.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function key(row: JsonObject, rule = row.rule) {
  return exact([rule ?? null, row.artifact ?? null, row.relationship ?? null]);
}

type View = "diagnostics" | "rules" | "waivers";

export function projectHealth(parent: HTMLElement, view: View, documents: JsonObject[], facts: JsonObject,
    address: URL, pageSize: number, ids: ReadonlySet<string>, artifact: (id: string) => string, incomplete: boolean) {
  const recordLink = (directory: View, anchor: string, ordinal: number) => new URL(
    `${directory}/${ordinal < pageSize ? "index.html" : `p/${Math.floor(ordinal / pageSize) + 1}.html`}#${anchor}`, address).href;
  function filtered(directory: View, ...criteria: [string, string][]) {
    const target = new URL(directory + "/index.html", address);
    for (const [name, value] of criteria) target.searchParams.append("f." + name, value);
    return target.href;
  }
  const ruleDoc = documents.find(row => row.kind === "rule");
  const rules = entries(ruleDoc?.catalogue);
  const ruleLinks = new Map(rules.map((row, i) => [text(row.code), recordLink("rules", "rule-" + i, i)]));
  const categories = new Map(rules.map(row => [text(row.code), text(row.category)]));
  function reference(label: string, value: string, href?: string) {
    return href ? link(label, href) : (value ? value + " (link unavailable)" : "Absent");
  }
  function artifactRef(id: string) {
    const identity = element("span", id);
    identity.className = "artifact-identity";
    if (!ids.has(id)) {
      identity.append(" (link unavailable)");
      return identity;
    }
    const anchor = link("Artifact " + id, artifact(id));
    anchor.replaceChildren("Artifact ", identity);
    return anchor;
  }
  const ruleRef = (code: string) => reference(code, code, ruleLinks.get(code));
  const declarations = documents.find(row => row.kind === "waiver");
  const waivers = entries(declarations?.declarations);
  const waiverLinks = new Map(waivers.map((row, i) => [key(row), recordLink("waivers", "waiver-" + i, i)]));
  const usage = new Map(entries(declarations?.usage).map(row => [key(obj(row.key)), text(row.usage)]));
  const usageReasons = new Map(entries(declarations?.usage)
    .filter(row => typeof row.unused_reason === "string")
    .map(row => [key(obj(row.key)), text(row.unused_reason)]));
  const validation = obj(facts.validation), restitution = obj(validation.restitution);
  const diagnosticCounts = obj(restitution.diagnostic_counts), totals = obj(validation.summary);
  const diagnostics = documents.filter(row => row.kind === "diagnostic").flatMap(row => entries(row.records))
    .map(entry => ({
      entry, ordinal: Number(count(entry.ordinal)), record: obj(entry.record),
    })).sort((a, b) => a.ordinal - b.ordinal);
  const diagnosticHref = (ordinal: number) => recordLink("diagnostics", "diagnostic-" + ordinal, ordinal);

  const context = element("div"), counters = element("ul");
  counters.className = "dashboard-headline health-counters";
  const addCounter = (label: string, total: string, icon: string, facet: string, value: string, tone?: string) => {
    const item = counter(label, total, icon, filtered(view, [facet, value]));
    if (tone) item.dataset.diagnosticTone = tone;
    counters.append(item);
  };
  if (incomplete) context.append(element("p",
    "The interactive view reached its loading limit. Counts and matches cover loaded records unless marked as aggregates. The record index below includes all projected records."));
  const notes = element("p");
  notes.className = "catalogue-scope";
  context.append(counters, notes);

  let rows: HealthRow[], columns: string[], optional: string[] = [], dimensions: string[];
  let exportRows: ((selected: ReadonlySet<string>) => void) | undefined;
  if (view === "diagnostics") {
    // The validation summary counts waived diagnostics separately from its severity totals.
    for (const [label, severity, field] of [["Errors", "error", "errors"], ["Warnings", "warning", "warnings"],
      ["Information", "info", "infos"]] as const) {
      addCounter(label, count(totals[field]), severityIcons.get(severity)!, "Severity", severity, severity);
    }
    addCounter("Waived", count(totals.waived), "shield-off", "Outcome", "waived", "waived");
    notes.textContent = `Validation severity totals exclude waived outcomes. Severity filters include available waived records of that severity. ${diagnostics.length} records loaded. Restitution: ${count(diagnosticCounts.exported)} of ${count(diagnosticCounts.detected)} available. Evaluation ${validation.evaluation_complete === true ? "complete" : "incomplete"}. Diagnostic selection ${restitution.diagnostics_complete === true ? "complete" : "incomplete"}. Projection ${facts.projection_complete === true ? "complete" : "incomplete"}.`;
    columns = ["Severity", "Message / Rule", "Artifact"];
    optional = ["Outcome", "Category", "Location"];
    dimensions = ["Code", "Category", "Severity", "Outcome", "Artifact", "Location", "Source", "Path"];
    rows = diagnostics.map(({entry, ordinal, record}) => {
      const code = text(record.code), id = text(record.artifact_id), severity = text(record.severity);
      const message = text(record.message), outcome = text(record.outcome), category = categories.get(code) ?? "";
      const location = obj(record.location), source = text(location.source), path = text(location.path);
      const place = [source, path].filter(Boolean).join("/");
      const identity = obj(record.identity), relationship = obj(identity.relationship);
      const target = text(relationship.target);
      const hygiene = code === "WAIVER_UNUSED";
      const waiver = hygiene || outcome === "waived" ?
        waiverLinks.get(key(identity, hygiene ? identity.waiver_rule : identity.rule)) : undefined;
      const anchor = "diagnostic-" + ordinal;
      return {
        id: String(ordinal).padStart(12, "0"), anchor, title: `${code} · record ${ordinal + 1}`,
        fields: [code, message, id, category, ...strings(record)],
        facets: {Code: [code], Category: [category], Severity: [severity], Outcome: [outcome || "No outcome"],
          Artifact: [id || "No artifact"], Source: [source], Path: [path], Location: [place]},
        values: {"Message / Rule": message, Outcome: outcome, Artifact: id},
        cells: {
          Severity: () => severityLabel(severity),
          "Message / Rule": () => {
            const cell = element("div");
            cell.className = "health-message";
            cell.append(element("span", message), ruleRef(code));
            return cell;
          },
          Artifact: () => id ? artifactRef(id) : "No artifact",
          Outcome: () => outcomeLabel(outcome),
          Category: () => category || "Unavailable",
          Location: () => place || "Unavailable",
        },
        details: () => {
          const details = element("div");
          const related: [string, Node | string][] = [];
          if (text(identity.artifact) && identity.artifact !== id) related.push(["Identity artifact", artifactRef(text(identity.artifact))]);
          if (target) related.push(["Relationship target", artifactRef(target)]);
          if (hygiene && text(identity.waiver_rule)) related.push(["Waiver rule", ruleRef(text(identity.waiver_rule))]);
          if (hygiene || outcome === "waived") related.push(["Waiver declaration", waiver ? link("Open waiver", waiver) : "Unavailable"]);
          details.append(element("p", message), fields([
            ["Rule", ruleRef(code)], ["Artifact", id ? artifactRef(id) : "No artifact"],
            ["Severity", severityLabel(severity)], ["Outcome", outcomeLabel(outcome)], ["Source location", place || "Unavailable"],
            ["Released detail", record.details_complete === true ? "Complete" : "Incomplete"], ...related,
            ["Record link", link("Open diagnostic", diagnosticHref(ordinal))],
          ]), exactDetails(exact(record)));
          return details;
        },
      };
    });
    exportRows = selected => {
      const exported = diagnostics.filter(({ordinal}) => selected.has(String(ordinal).padStart(12, "0")));
      save({diagnostics: exported.map(({record}) => record), scope: {
        population: "selected_released_diagnostics", records: exported.map(({entry}) => entry.scope ?? null),
      }, completeness: restitution});
    };
  } else if (view === "rules") {
    const settings = new Map(entries(ruleDoc?.settings).map(row => [text(row.rule), entries(row.settings)]));
    const evaluations = new Map(entries(ruleDoc?.results).map(row => [text(row.rule), row]));
    const memberships = ["Invariant", "Configurable policy"];
    const membership = (row: JsonObject) => row.configurable === true ? memberships[1]! : memberships[0]!;
    for (const label of memberships) {
      addCounter(label === "Invariant" ? "Installed invariants" : "Configurable policies",
        ruleDoc ? String(rules.filter(row => membership(row) === label).length) : "Unavailable",
        label === "Invariant" ? "shield-check" : "list-filter", "Membership", label);
    }
    notes.textContent = "Violations count authoritative policy outcomes. Diagnostic links open the available violated records, which may be clipped. Invariants have no policy aggregates.";
    columns = ["Rule", "Effective severity", "Violations"];
    dimensions = ["Membership", "Category", "Effective severity", "Origin", "Waivable"];
    rows = rules.map((row, i) => {
      const code = text(row.code), type = membership(row), invariant = row.configurable !== true;
      const defaults = entries(row.defaults);
      const effective = invariant ? defaults : settings.get(code);
      const levels = [...new Set(effective?.map(setting => text(setting.severity)))];
      const origins = [...new Set(effective?.map(setting => text(setting.origin)))];
      const summary = obj(evaluations.get(code)?.summary);
      const violated = count(summary.violated);
      const waiver = row.waivable === true ? "Yes" : "No";
      const describe = (setting: JsonObject) =>
        `${text(setting.status) || "All"} · ${text(setting.severity)} · ${text(setting.origin)}${setting.bypass_context === true ? " · bypasses contextual activation" : ""}`;
      const settingsList = (values: JsonObject[] | undefined) => {
        if (!values?.length) return "Unavailable";
        const list = element("ul");
        for (const setting of values) list.append(element("li", describe(setting)));
        return list;
      };
      return {
        id: code, anchor: "rule-" + i, title: code, fields: [code, text(row.title), ...strings(row), ...levels, ...origins],
        facets: {Membership: [type], Category: [text(row.category)], "Effective severity": levels, Origin: origins, Waivable: [waiver]},
        values: {Rule: code, "Effective severity": levels.join(", "), Violations: violated === "Unavailable" ? "" : Number(violated)},
        cells: {
          Rule: () => {
            const label = element("div");
            label.className = "health-message";
            label.append(element("code", code), element("small", type));
            return label;
          },
          "Effective severity": () => levels.length === 1 ? severityLabel(levels[0]!) : levels.join(", ") || "Unavailable",
          Violations: () => invariant ? "Inapplicable" : violated === "Unavailable" ? violated :
            link(violated, filtered("diagnostics", ["Code", code], ["Outcome", "violated"])),
        },
        details: () => {
          const details = element("div");
          details.append(element("p", text(row.description)), fields([
            ["Definition", text(row.title)], ["Category", text(row.category)], ["Evaluation unit", text(row.unit)],
            ["Applicability", text(row.intrinsic_applicability)], ["Contextual activation", text(row.contextual_activation)],
            ["Waivable", waiver], ["Lifecycle overrides", row.by_status === true ? "Yes" : "No"],
            ["Default severity and origin", settingsList(defaults)], ["Effective severity and origin", settingsList(effective)],
            ...["passed", "violated", "waived", "disabled", "not_applicable"].map((outcome): [string, string] =>
              [outcome, invariant ? "Inapplicable" : count(summary[outcome])]),
            ["Record link", link("Open rule", ruleLinks.get(code)!)],
          ]), exactDetails(exact({definition: row, effective_settings: settings.get(code) ?? null,
            evaluation: evaluations.get(code) ?? null})));
          return details;
        },
      };
    });
  } else {
    const byUsage = new Map<string, number>();
    for (const row of waivers) {
      const state = usage.get(key(row)) ?? "unknown";
      byUsage.set(state, (byUsage.get(state) ?? 0) + 1);
    }
    for (const [label, state, icon] of [["Used", "used", "circle-check"], ["Unused", "unused", "shield-off"],
      ["Unknown", "unknown", "info"]]) {
      addCounter(label!, declarations ? String(byUsage.get(state!) ?? 0) : "Unavailable", icon!, "Usage", state!);
    }
    notes.textContent = declarations ?
      "Counts cover available declarations. Usage comes from validation. Diagnostic links cover selected records, which may be clipped." :
      "Waiver declarations are unavailable.";
    columns = ["Rule", "Target", "Usage"];
    dimensions = ["Rule", "Usage", "Target"];
    const related = new Map<string, {label: string; ordinal: number}[]>();
    for (const {record, ordinal} of diagnostics) {
      const identity = obj(record.identity), hygiene = record.code === "WAIVER_UNUSED";
      if (!hygiene && (record.outcome !== "waived" || record.code !== identity.rule)) continue;
      const identityKey = key(identity, hygiene ? identity.waiver_rule : identity.rule);
      const matches = related.get(identityKey) ?? [];
      matches.push({label: hygiene ? "Waiver hygiene diagnostic" : "Matching diagnostic", ordinal});
      related.set(identityKey, matches);
    }
    rows = waivers.map((row, i) => {
      const id = key(row), rule = text(row.rule), target = text(row.artifact), state = usage.get(id) ?? "unknown";
      const relationship = obj(row.relationship), endpoint = text(relationship.target);
      const anchor = "waiver-" + i;
      return {
        id, anchor, title: `${rule} · ${target}`, fields: [target, ...strings(row), state],
        facets: {Rule: [rule], Target: [target], Usage: [state]},
        cells: {Rule: () => ruleRef(rule), Target: () => artifactRef(target), Usage: () => state},
        details: () => {
          const details = element("div");
          details.append(fields([
            ["Rule", ruleLinks.has(rule) ? link("Rule", ruleLinks.get(rule)!) : rule + " (link unavailable)"],
            ["Rule code", rule],
            ["Target", ids.has(target) ? link("Target", artifact(target)) : target + " (link unavailable)"],
            ["Target identity", target], ["Usage", state], ["Rationale", text(row.rationale)],
            ...(usageReasons.has(id) ? [["Unused reason", usageReasons.get(id)!.replaceAll("_", " ")] as [string, Node | string]] : []),
            ["Relationship scope", endpoint ? text(relationship.type) : "Inapplicable"],
            ...(endpoint ? [["Relationship target", artifactRef(endpoint)] as [string, Node | string]] : []),
            ["Record link", link("Open waiver", recordLink("waivers", anchor, i))],
          ]));
          const matches = related.get(id) ?? [];
          for (const label of ["Matching diagnostic", "Waiver hygiene diagnostic"]) {
            const matching = matches.filter(match => match.label === label);
            if (!matching.length) details.append(element("p", `${label}: no available record.`));
            else {
              const list = element("ul");
              for (const {ordinal} of matching) {
                const item = element("li");
                item.append(link(label, diagnosticHref(ordinal)));
                list.append(item);
              }
              details.append(list);
            }
          }
          details.append(exactDetails(exact({declaration: row, usage: state})));
          return details;
        },
      };
    });
  }
  const choices = new Map(dimensions.map(name => [name,
    [...new Set(rows.flatMap(row => row.facets[name] ?? []).filter(Boolean))].sort(order)]));
  const labels = {diagnostics: "Diagnostics", rules: "Rules and policies", waivers: "Waivers"};
  if (!incomplete) {
    const index = document.querySelector(".listing-fallback");
    index?.querySelectorAll(".records > li[id]").forEach(node => node.removeAttribute("id"));
    index?.setAttribute("data-enhanced", "");
  }
  healthTable(parent, labels[view], rows, pageSize, columns, optional, choices, context, exportRows);
}
