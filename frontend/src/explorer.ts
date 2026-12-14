import { action, copyText, disclosure, element, labeled, link, status, withIcon } from "./controls.ts";
import { decompose, DEPTH_LIMIT, explore } from "./graph.ts";
import type { Direction, Edge, Occurrence } from "./graph.ts";
import type { GraphArtifact, graphCanvas } from "./graph-canvas.ts";
import { readCriteria, shareCriteria } from "./explorer-state.ts";
import type { Criteria } from "./explorer-state.ts";
import { indexRows, matchRows, order, relevance } from "./search.ts";

const compareEdges = (a: Edge, b: Edge) => order(a.source, b.source) || order(a.type, b.type) || order(a.target, b.target);

function options<T extends string>(choices: readonly (readonly [T, string])[]) {
  const select = element("select");
  for (const [value, label] of choices) {
    const option = element("option", label); option.value = value; select.append(option);
  }
  return select;
}

function facet(label: string, values: readonly string[], changed: (values: string[]) => void) {
  const group = element("fieldset"); group.append(element("legend", label));
  const controls = values.map(value => {
    const input = element("input"); input.type = "checkbox"; input.value = value;
    const label = element("label"); label.append(input, value);
    group.append(label);
    return input;
  });
  group.addEventListener("change", () => changed(controls.filter(input => input.checked).map(input => input.value)));
  return { group, sync: (values: string[]) => {
    const selected = new Set(values);
    for (const input of controls) input.checked = selected.has(input.value);
  } };
}

function rootPicker(nodes: GraphArtifact[], toggle: (id: string, selected: boolean) => void) {
  const box = element("details"); box.className = "graph-root-picker";
  const summary = disclosure("Roots"); box.append(summary);
  const search = element("input"); search.type = "search"; search.placeholder = "ID or title";
  const matches = element("div"); matches.className = "graph-root-results";
  const results = status(); results.className = "graph-result-note";
  const body = element("div");
  body.append(labeled(search, "Search roots"), results, matches);
  const owning = [...new Set(nodes.map(node => node.owner).filter((key): key is string => Boolean(key)))].sort(order);
  const owner = options([["", "All sources"], ...owning.map(key => [key, key] as const)]);
  if (owning.length) {
    body.prepend(labeled(owner, "Focus source"));
    owner.addEventListener("change", searchRoots);
  }
  box.append(body);
  const index = indexRows(nodes.map(row => ({ ...row, fields: [row.id, row.title], facets: {} })));
  let selected = new Set<string>();
  let checks: HTMLInputElement[] = [];

  function update() {
    summary.lastChild!.textContent = selected.size ? `Roots (${selected.size})` : "Roots";
    for (const check of checks) check.checked = selected.has(check.value);
  }
  function searchRoots() {
    if (!box.open) return;
    const found = matchRows(index, search.value, [])
      .filter(({ row }) => !owner.value || row.owner === owner.value).sort(relevance);
    matches.replaceChildren();
    checks = found.slice(0, 20).map(({ row }) => {
      const check = element("input"); check.type = "checkbox"; check.value = row.id;
      const label = element("label");
      label.append(check, element("span", `${row.id} · ${row.title}`));
      check.addEventListener("change", () => toggle(row.id, check.checked));
      matches.append(label);
      return check;
    });
    results.textContent = found.length > 20 ? `Showing 20 of ${found.length} matches. Refine the search to find other roots.` :
      found.length === 0 ? "No matching roots." : "";
    update();
  }
  box.addEventListener("toggle", () => { if (box.open) searchRoots(); });
  search.addEventListener("input", searchRoots);
  search.addEventListener("keydown", event => {
    if (event.key === "Escape") { box.open = false; summary.focus(); }
  });
  return { box, summary, sync(ids: string[]) { selected = new Set(ids); update(); },
    reset() { search.value = ""; owner.value = ""; searchRoots(); } };
}

function edgeTable(artifactLink: (id: string) => HTMLAnchorElement, metadata: (id: string) => string) {
  const box = element("details"); box.className = "graph-disclosure";
  box.append(disclosure("Exact directed edges"));
  const keys = ["source", "type", "target"] as const;
  const headings = ["Source", "Relationship type", "Target"];
  const scroll = element("div"); scroll.className = "catalogue-scroll";
  scroll.tabIndex = 0;
  scroll.setAttribute("role", "region");
  scroll.setAttribute("aria-label", "Exact directed edges table");
  const table = element("table"); table.className = "catalogue-table graph-edge-table";
  const head = table.createTHead().insertRow(), body = table.createTBody();
  let sort: keyof Edge = "source", ascending = true, edges: Edge[] = [];
  const headers = keys.map((key, index) => {
    const header = element("th"); header.scope = "col";
    const button = action(headings[index] ?? key, "arrow-up-down");
    button.addEventListener("click", () => {
      ascending = key !== sort || !ascending;
      sort = key;
      render();
    });
    header.append(button); head.append(header);
    return header;
  });
  const empty = element("p", "No directed edges in this view.");
  scroll.append(table); box.append(empty, scroll);
  function render() {
    headers.forEach((header, i) => {
      if (keys[i] === sort) header.setAttribute("aria-sort", ascending ? "ascending" : "descending");
      else header.removeAttribute("aria-sort");
    });
    empty.hidden = edges.length > 0;
    scroll.hidden = edges.length === 0;
    body.replaceChildren();
    const sorted = [...edges].sort((a, b) => (ascending ? 1 : -1) * order(a[sort], b[sort]) || compareEdges(a, b));
    for (const edge of sorted) {
      const row = body.insertRow();
      row.insertCell().append(artifactLink(edge.source), element("small", metadata(edge.source)));
      row.insertCell().textContent = edge.type;
      row.insertCell().append(artifactLink(edge.target), element("small", metadata(edge.target)));
    }
  }
  return { box, draw(current: Edge[]) { edges = current; render(); } };
}

interface Explorer {
  nodes: GraphArtifact[];
  edges: Edge[];
  page: URL;
  hierarchy: boolean;
  artifact: (id: string) => string;
  catalogue: URL;
  incomplete: boolean;
  renderGraph?: typeof graphCanvas;
}

export function graphView(parent: HTMLElement, { nodes, edges, page, hierarchy, artifact, catalogue, incomplete, renderGraph }: Explorer) {
  const box = element("section"); box.className = "graph-explorer";
  box.setAttribute("aria-label", hierarchy ? "Decomposition exploration" : "Relationship exploration");
  const metadata = new Map(nodes.map(node => [node.id, node]));
  const rootOptions = nodes.filter(node => !hierarchy || node.type === "requirement").sort((a, b) => order(a.id, b.id));
  const knownRoots = new Set(rootOptions.map(node => node.id));
  const knownIds = new Set(metadata.keys());
  const hierarchySteps = new Set<string>(), hasParent = new Set<string>();
  for (const edge of edges) {
    knownIds.add(edge.source); knownIds.add(edge.target);
    if (hierarchy) {
      hierarchySteps.add(JSON.stringify([edge.source, edge.target]));
      hasParent.add(edge.source);
    }
  }
  edges.sort(compareEdges);
  const types = [...new Set(nodes.map(node => node.type))].sort(order);
  const owners = [...new Set(nodes.map(node => node.owner).filter((key): key is string => Boolean(key)))].sort(order);
  const selectedOwners = new Set<string>();
  const relations = [...new Set(edges.map(edge => edge.type))].sort(order);
  const requested = page.searchParams.get("root");
  const entryRoot = requested && knownRoots.has(requested) ? requested : null;
  const defaultRoot = entryRoot ?? rootOptions.find(node => !hasParent.has(node.id))?.id ?? rootOptions[0]?.id;
  const defaults: Criteria = {
    roots: defaultRoot ? [defaultRoot] : [], direction: hierarchy ? "incoming" : "both",
    depth: entryRoot ? 1 : 2, types: [], relations: [], endpoint: "", closed: [], extended: [], closeByDefault: false,
  };
  const entry = readCriteria(page, defaults, hierarchy, knownRoots, knownIds, new Set(types), new Set(relations), hierarchySteps);
  let criteria = entry.criteria;
  let selected = "";
  let expandable = new Set<string>();
  let extendable = new Set<string>();

  const toolbar = element("div"); toolbar.className = "graph-toolbar";
  const picker = rootPicker(rootOptions, (id, checked) => {
    setRoots(checked ? [...criteria.roots, id] : criteria.roots.filter(root => root !== id));
  });
  const chips = element("ul"); chips.className = "graph-root-chips";
  chips.setAttribute("aria-label", "Selected roots");
  const direction = options<Direction>(hierarchy ? [["incoming", "Descendants"], ["outgoing", "Ancestors"]] :
    [["both", "Both"], ["outgoing", "Outgoing"], ["incoming", "Incoming"]]);
  direction.addEventListener("change", () => update({ direction: direction.value as Direction, closed: hierarchy ? [] : criteria.closed }));
  const depth = element("input"); depth.type = "number"; depth.min = "0"; depth.max = String(DEPTH_LIMIT);
  depth.addEventListener("change", () => {
    const next = Math.min(DEPTH_LIMIT, Math.max(0, Math.trunc(Number(depth.value) || 0)));
    update({ depth: next, closed: hierarchy ? criteria.closed.filter(key => JSON.parse(key).length <= next) : criteria.closed });
  });
  const filters = element("details"); filters.className = "graph-filters";
  const filterSummary = disclosure("Filters");
  const artifactTypes = facet("Artifact types", types, values => update({ types: values }));
  const relationshipTypes = facet("Relationship types", relations, values => update({ relations: values }));
  const sourcePopulation = facet("Source population", owners, values => {
    selectedOwners.clear();
    for (const owner of values) selectedOwners.add(owner);
    draw();
  });
  const endpoint = element("input"); endpoint.type = "text"; endpoint.placeholder = "Exact artifact ID";
  endpoint.addEventListener("change", () => update({ endpoint: endpoint.value.trim() }));
  const filterBody = element("div");
  if (!hierarchy) filterBody.append(artifactTypes.group, relationshipTypes.group, labeled(endpoint, "Edge endpoint"));
  if (owners.length) filterBody.append(sourcePopulation.group);
  filters.append(filterSummary, filterBody);
  const applied = element("p"); applied.className = "graph-result-note";
  const reset = action("Reset", "rotate-ccw");
  reset.addEventListener("click", () => {
    selectedOwners.clear();
    selected = "";
    viewNotice.hidden = true;
    feedback.replaceChildren();
    picker.reset();
    update(defaults);
  });
  const feedback = status(); feedback.className = "graph-copy-status";
  const share = action("Share view", "copy");
  share.addEventListener("click", () => void copyText(shareCriteria(page, entryRoot, criteria), feedback));
  toolbar.append(picker.box, labeled(direction, "Direction"), labeled(depth, "Depth"));
  if (!hierarchy || owners.length) toolbar.append(filters);
  toolbar.append(reset, share);
  const viewNotice = status();
  viewNotice.textContent = "Some shared criteria were invalid or unavailable. The original view could not be fully restored.";
  if (entry.unavailableEndpoint) viewNotice.append(" The shared edge endpoint is unavailable and was cleared.");
  viewNotice.hidden = !entry.invalid;

  const info = status(); info.className = "graph-count";
  const jump = withIcon(link("Open the visible related artifacts in the catalogue", catalogue.href), "arrow-right");
  const details = (id: string) => {
    const node = metadata.get(id);
    if (!node) return "Metadata unavailable";
    const ownership = node.owner ? " · " + node.owner : "";
    const boundary = node.owner && selectedOwners.size && !selectedOwners.has(node.owner) ? " · Boundary target" : "";
    return `${node.title} · ${node.type} · ${node.lifecycle}` + ownership + boundary;
  };
  const artifactLink = (id: string) => {
    const anchor = link(id, artifact(id));
    anchor.classList.add("artifact-identity");
    return anchor;
  };
  const tree = element("ul"); tree.className = "graph-tree";
  tree.setAttribute("aria-label", "Decomposition tree");
  const branchButtons = new Map<string, HTMLButtonElement>();
  const branchActions = element("div"); branchActions.className = "graph-branch-actions";
  if (hierarchy) {
    for (const [label, icon, closeByDefault] of [["Expand all", "plus", false], ["Collapse all", "minus", true]] as const) {
      const button = action(label, icon);
      button.addEventListener("click", () => update({ closeByDefault, closed: [] }));
      branchActions.append(button);
    }
  }
  const graphRegion = element("div"); graphRegion.className = "graph-region";
  const plot = element("div"); plot.className = "graph-plot";
  const context = element("aside"); context.className = "graph-context";
  context.setAttribute("aria-label", "Selected artifact");
  const textGraph = element("details"); textGraph.className = "graph-disclosure";
  textGraph.append(disclosure("Visible artifacts"));
  const textNodes = element("ul"); textNodes.className = "graph-visible-nodes";
  textGraph.append(textNodes);
  const edgeList = edgeTable(artifactLink, details);
  box.append(toolbar, chips, applied, viewNotice, feedback, info);
  if (hierarchy) box.append(branchActions, tree);
  else {
    graphRegion.append(plot);
    box.append(graphRegion, textGraph);
  }
  box.append(edgeList.box, jump);
  parent.append(box);
  const canvas = renderGraph?.(plot, id => select(id, false), id => {
    const next = new URL(page);
    next.search = new URLSearchParams({ root: id }).toString();
    next.hash = "";
    location.assign(next);
  });
  if (!hierarchy && !canvas) {
    plot.append(element("p", "The graph renderer is unavailable. Use Visible artifacts and Exact directed edges."));
  }

  if (!hierarchy) (canvas?.viewport ?? plot).append(context);

  function setRoots(roots: string[]) {
    const wanted = new Set(roots);
    update({ roots, closed: hierarchy ? criteria.closed.filter(key => wanted.has(JSON.parse(key)[0])) : criteria.closed });
  }
  function update(changes: Partial<Criteria>, expanded?: string) {
    criteria = { ...criteria, ...changes };
    draw(expanded);
  }
  function changeBranch(key: string) {
    const changed = new Set(criteria.closed);
    if (!changed.delete(key)) changed.add(key);
    update({ closed: [...changed] }, key);
  }
  function select(id: string, focus: boolean) {
    selected = id;
    showContext();
    if (focus) context.querySelector("a")?.focus();
  }
  function showContext() {
    context.replaceChildren();
    context.hidden = !selected;
    canvas?.highlight(selected);
    if (!selected) return;

    const id = selected;
    const node = metadata.get(id);
    const title = element("h3");
    title.append(artifactLink(id));
    title.tabIndex = -1;
    context.append(title, element("p", node?.title ?? "Metadata unavailable"));
    if (node) context.append(element("p", `${node.type} · ${node.lifecycle}`));
    const actions = element("div"); actions.className = "graph-context-actions";
    if (knownRoots.has(id) && (criteria.roots.length !== 1 || criteria.roots[0] !== id)) {
      const root = action("Set as root", "crosshair");
      root.addEventListener("click", () => {
        update({ roots: [id], closed: [], extended: [] });
        context.querySelector("h3")?.focus();
      });
      actions.append(root);
    }
    const closed = criteria.closed.includes(id);
    const extension = extendable.has(id);
    if (expandable.has(id) || closed || extension) {
      const open = !closed && !extension;
      const toggle = action(open ? "Collapse" : "Expand", open ? "minus" : "plus");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.addEventListener("click", () => {
        if (extension && !closed) update({ extended: [...criteria.extended, id] }, id);
        else changeBranch(id);
        (context.querySelector<HTMLElement>("button[aria-expanded]") ?? context.querySelector("h3"))?.focus();
      });
      actions.append(toggle);
    }
    const dismiss = action("", "x");
    dismiss.classList.add("graph-context-close");
    dismiss.setAttribute("aria-label", "Close selected artifact");
    dismiss.title = "Close selected artifact";
    dismiss.addEventListener("click", () => {
      select("", false);
      const trigger = textGraph.open && document.fullscreenElement !== plot && !plot.hasAttribute("data-fullscreen")
        ? Array.from(textNodes.querySelectorAll("button")).find(button => button.textContent === "Select " + id)
        : null;
      (trigger || canvas?.viewport)?.focus();
    });
    context.append(dismiss, actions);
  }
  function renderTree(list: HTMLElement, rows: Occurrence[]) {
    for (const occurrence of rows) {
      const { id, key, closed, depthLimited, children } = occurrence;
      const item = element("li");
      const row = element("div"); row.className = "graph-tree-row";
      if (children) {
        const toggle = action("", closed ? "chevron-right" : "chevron-down");
        toggle.setAttribute("aria-label", `${closed ? "Expand" : "Collapse"} ${id}`);
        toggle.setAttribute("aria-expanded", String(!closed));
        toggle.addEventListener("click", () => {
          changeBranch(key);
          branchButtons.get(key)?.focus();
        });
        row.append(toggle); branchButtons.set(key, toggle);
      } else {
        const spacer = element("span"); spacer.className = "graph-tree-spacer"; row.append(spacer);
      }
      const label = element("div");
      const title = element("span", metadata.get(id)?.title ?? "Metadata unavailable");
      label.append(artifactLink(id), title);
      row.append(label);
      if (depthLimited) {
        const warning = element("small", "Depth limit");
        warning.className = "graph-result-note";
        row.append(warning);
      }
      item.append(row); list.append(item);
      if (children?.length) {
        const nested = element("ul"); item.append(nested);
        renderTree(nested, children);
      }
    }
  }

  function draw(expanded?: string) {
    picker.sync(criteria.roots);
    direction.value = criteria.direction;
    depth.value = String(criteria.depth);
    artifactTypes.sync(criteria.types);
    relationshipTypes.sync(criteria.relations);
    sourcePopulation.sync([...selectedOwners]);
    endpoint.value = criteria.endpoint;
    const filterCount = criteria.types.length + criteria.relations.length + selectedOwners.size + Number(!!criteria.endpoint);
    filterSummary.lastChild!.textContent = filterCount ? `Filters (${filterCount})` : "Filters";
    applied.textContent = [
      criteria.types.length ? `Artifacts: ${criteria.types.join(", ")}` : "",
      criteria.relations.length ? `Relationships: ${criteria.relations.join(", ")}` : "",
      criteria.endpoint ? `Endpoint: ${criteria.endpoint}` : "",
    ].filter(Boolean).join(" · ");
    chips.replaceChildren();
    for (const id of criteria.roots) {
      const chip = element("li");
      const remove = action(id, "x");
      remove.setAttribute("aria-label", `Remove root ${id}`);
      remove.title = metadata.get(id)?.title ?? id;
      remove.addEventListener("click", () => {
        setRoots(criteria.roots.filter(root => root !== id));
        picker.summary.focus();
      });
      chip.append(remove); chips.append(chip);
    }

    const roots = new Set(criteria.roots), closed = new Set(criteria.closed);
    const types = new Set(criteria.types), relations = new Set(criteria.relations);
    const acceptsArtifact = (id: string) => !types.size || roots.has(id) || types.has(metadata.get(id)?.type ?? "");
    const explored = explore(edges, criteria.roots, criteria.direction, criteria.depth, "", hierarchy ? new Set() : closed,
      edge => (!relations.size || relations.has(edge.type)) &&
        (!criteria.endpoint || edge.source === criteria.endpoint || edge.target === criteria.endpoint) &&
        (!selectedOwners.size || selectedOwners.has(metadata.get(edge.source)?.owner ?? "") ||
          selectedOwners.has(metadata.get(edge.target)?.owner ?? "")) &&
        acceptsArtifact(edge.source) && acceptsArtifact(edge.target), new Set(criteria.extended));
    const hierarchyResult = hierarchy
      ? decompose(explored, criteria.roots, criteria.direction, criteria.depth, criteria.closeByDefault, closed) : null;
    const visible = hierarchyResult ?? explored;
    expandable = explored.expandable;
    extendable = explored.extendable;
    if (hierarchyResult) {
      tree.replaceChildren(); branchButtons.clear();
      renderTree(tree, hierarchyResult.tree);
    } else {
      canvas?.draw(visible.nodes, visible.edges, roots, metadata, expanded);
      if (!visible.nodes.includes(selected)) selected = "";
      showContext();
      textNodes.replaceChildren();
      for (const id of visible.nodes) {
        const row = element("li"), button = action("Select " + id, "crosshair");
        button.addEventListener("click", () => select(id, true));
        row.append(button, element("span", details(id)), artifactLink(id)); textNodes.append(row);
      }
    }
    edgeList.draw(visible.edges);
    const related = visible.nodes.filter(id => !roots.has(id));
    const next = new URL(catalogue);
    next.search = new URLSearchParams({ ids: JSON.stringify(related) }).toString();
    jump.href = next.href;
    jump.hidden = !related.length;
    const partial = visible.partial || incomplete;
    info.textContent = `${visible.nodes.length} unique artifacts and ${visible.edges.length} directed edges.`;
    if (!criteria.roots.length) info.append(rootOptions.length
      ? " Select one or more roots to explore." : " No artifacts are available to explore.");
    if (partial) info.append(" Some results are outside the current bounds.");
    withIcon(info, partial ? "triangle-exclamation-point" : "info");
  }
  draw();
}
