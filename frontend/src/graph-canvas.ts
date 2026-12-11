import cytoscape from "cytoscape";
import { action, element } from "./controls.ts";
import type { Edge } from "./graph.ts";

export interface GraphArtifact { id: string; title: string; type: string; lifecycle: string }

const typeColors = [
  ["requirement", "#aecbf2", "#42628b"], ["test_case", "#b9e2d4", "#2b6b5b"],
  ["component", "#f7daa9", "#866130"], ["use_case", "#ddc7f1", "#755492"],
  ["actor", "#f2c5d3", "#8d5268"], ["interface", "#b4e1ed", "#336677"],
  ["decision", "#f3d9cc", "#85503a"], ["risk", "#f3b9ab", "#8d443d"],
  ["test_execution", "#d4e4ae", "#566b2f"], ["release", "#cdd4e4", "#535d75"],
] as const;
const colors = new Map<string, readonly [string, string]>(typeColors.map(([type, light, dark]) => [type, [light, dark]]));
const typeName = (type: string) => type.replaceAll("_", " ");

export function graphCanvas(parent: HTMLElement, select: (id: string) => void, open: (id: string) => void) {
  const toolbar = element("div"); toolbar.className = "graph-camera";
  const viewport = element("div"); viewport.className = "graph-viewport";
  viewport.tabIndex = 0;
  viewport.setAttribute("role", "region");
  viewport.setAttribute("aria-label", "Relationship graph. Arrow keys pan. Plus and minus zoom. See Visible artifacts for node actions.");
  const canvas = element("div"); canvas.className = "graph-canvas";
  canvas.setAttribute("aria-hidden", "true");
  viewport.append(canvas);
  const legend = element("ul"); legend.className = "graph-legend";
  legend.setAttribute("aria-label", "Graph legend");
  parent.append(toolbar, viewport, legend);

  const theme = matchMedia("(prefers-color-scheme: dark)");
  const configuredTheme = document.documentElement.dataset.theme;
  const dark = () => configuredTheme === "dark" || (configuredTheme !== "light" && theme.matches);
  const cy = cytoscape({
    container: canvas, layout: { name: "preset" }, minZoom: 0.02, maxZoom: 2,
    autoungrabify: true, autounselectify: true, hideEdgesOnViewport: false,
  });
  function color(type: string) {
    return colors.get(type)?.[dark() ? 1 : 0] ?? (dark() ? "#485971" : "#d0dbe8");
  }
  function applyTheme() {
    const ink = dark() ? "#eaf0fa" : "#192637";
    const line = dark() ? "#b4c3d9" : "#4a5e77";
    const accent = dark() ? "#a5d6ff" : "#0d568f";
    cy.style([
      { selector: "node", style: {
        label: "data(label)", "text-wrap": "wrap", "text-max-width": "208px",
        "text-valign": "center", "text-halign": "center", "font-family": "system-ui, sans-serif",
        "font-size": 16, color: ink, shape: "round-rectangle", width: 230, height: 85,
        "background-color": node => color(node.data("type")), "border-width": 1, "border-color": line,
      } },
      { selector: "node.root", style: { "border-width": 4, "border-style": "double", "border-color": accent } },
      { selector: "node.context", style: { "underlay-color": accent, "underlay-opacity": 0.6,
        "underlay-padding": 6, "underlay-shape": "round-rectangle" } },
      { selector: "edge", style: {
        label: "data(type)", "font-family": "system-ui, sans-serif", "font-size": 13, color: ink,
        "curve-style": "bezier", "line-color": line, "target-arrow-shape": "triangle",
        "target-arrow-color": line, "arrow-scale": 1.25, width: 1.5,
        "text-background-color": dark() ? "#141b27" : "#f7f9fc",
        "text-background-opacity": 1, "text-background-padding": "3px",
      } },
    ]);
    for (const swatch of Array.from(legend.querySelectorAll<HTMLElement>("[data-graph-type]"))) {
      swatch.style.backgroundColor = color(swatch.dataset.graphType ?? "");
    }
  }
  theme.addEventListener("change", applyTheme);
  applyTheme();

  const fit = () => {
    if (!cy.nodes().length) return;
    cy.fit(undefined, 30);
    if (cy.zoom() > 1) cy.zoom(1);
    cy.center();
  };
  const zoom = (factor: number) => cy.zoom({
    level: cy.zoom() * factor, renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 },
  });
  for (const [label, icon, invoke] of [
    ["Zoom in", "plus", () => zoom(1.25)], ["Zoom out", "minus", () => zoom(0.8)], ["Fit graph", "crosshair", fit],
  ] as const) {
    const button = action(label, icon);
    button.addEventListener("click", invoke);
    toolbar.append(button);
  }
  const fullscreen = action("Fullscreen", "maximize");
  fullscreen.setAttribute("aria-pressed", "false");
  function syncFullscreen() {
    fullscreen.setAttribute("aria-pressed", String(document.fullscreenElement === parent || parent.hasAttribute("data-fullscreen")));
  }
  fullscreen.addEventListener("click", async () => {
    if (parent.hasAttribute("data-fullscreen")) {
      parent.removeAttribute("data-fullscreen");
    } else if (document.fullscreenElement === parent) {
      await document.exitFullscreen();
    } else {
      try {
        await parent.requestFullscreen();
      } catch {
        parent.setAttribute("data-fullscreen", "");
      }
    }
    syncFullscreen();
  });
  parent.addEventListener("fullscreenchange", syncFullscreen);
  parent.addEventListener("keydown", event => {
    if (event.key === "Escape" && parent.hasAttribute("data-fullscreen")) {
      parent.removeAttribute("data-fullscreen");
      syncFullscreen();
      fullscreen.focus();
    }
  });
  toolbar.append(fullscreen);
  viewport.addEventListener("keydown", event => {
    if (event.target !== viewport) return;
    const shift = 56;
    switch (event.key) {
      case "ArrowLeft": cy.panBy({ x: shift, y: 0 }); break;
      case "ArrowRight": cy.panBy({ x: -shift, y: 0 }); break;
      case "ArrowUp": cy.panBy({ x: 0, y: shift }); break;
      case "ArrowDown": cy.panBy({ x: 0, y: -shift }); break;
      case "+": case "=": zoom(1.25); break;
      case "-": zoom(0.8); break;
      default: return;
    }
    event.preventDefault();
  });
  // Wait for Cytoscape to distinguish a single tap before opening the panel and resizing the canvas.
  cy.on("onetap", "node", event => select(event.target.id()));
  cy.on("dbltap", "node", event => open(event.target.id()));
  let width = cy.width(), height = cy.height();
  function resize() {
    cy.resize();
    const nextWidth = cy.width(), nextHeight = cy.height();
    cy.panBy({ x: (nextWidth - width) / 2, y: (nextHeight - height) / 2 });
    width = nextWidth; height = nextHeight;
  }
  new ResizeObserver(resize).observe(canvas);

  return {
    viewport,
    highlight(id: string) {
      cy.nodes(".context").removeClass("context");
      cy.getElementById(id).addClass("context");
    },
    draw(ids: string[], edges: Edge[], roots: Set<string>, metadata: ReadonlyMap<string, GraphArtifact>) {
      const shownTypes = new Set<string>();
      cy.batch(() => {
        cy.elements().remove();
        cy.add(ids.map(id => {
          const node = metadata.get(id);
          const title = [...(node?.title || "Metadata unavailable")];
          const type = node?.type || "unknown";
          shownTypes.add(type);
          return {
            group: "nodes" as const, classes: roots.has(id) ? "root" : "",
            data: { id, type, label: id + "\n" + (title.length > 62 ? title.slice(0, 61).join("") + "…" : title.join("")) },
          };
        }));
        cy.add(edges.map((edge, index) => ({ group: "edges", data: { id: `edge:${index}`, ...edge } })));
      });
      if (ids.length) {
        const radial = ids.length <= 24;
        cy.layout({ name: "breadthfirst", roots: ids.filter(id => roots.has(id)), directed: false,
          circle: radial, grid: !radial, spacingFactor: 1.2, fit: false, animate: false,
          boundingBox: { x1: 0, y1: 0, w: 800, h: 500 },
          transform: (_node, point) => radial ? { x: point.x, y: point.y * 0.72 } : point,
        }).run();
        fit();
        if (cy.width() < 500 && cy.zoom() < 0.65) {
          cy.zoom(0.65);
          cy.center(cy.getElementById(ids[0] ?? ""));
        }
      } else cy.reset();
      legend.replaceChildren();
      for (const type of [...shownTypes].sort()) {
        const row = element("li");
        const chip = element("span"); chip.dataset.graphType = type;
        chip.style.backgroundColor = color(type);
        row.append(chip, typeName(type)); legend.append(row);
      }
      if (roots.size && ids.length) {
        const row = element("li"), chip = element("span"); chip.className = "graph-root-key";
        row.append(chip, "Selected root"); legend.append(row);
      }
    },
  };
}
