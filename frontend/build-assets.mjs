import { build } from "esbuild";
import { fileURLToPath } from "node:url";
import { readFile, writeFile } from "node:fs/promises";

const source = new URL("./node_modules/lucide-static/", import.meta.url);
const target = new URL("../src/reqspindle/portal/templates/", import.meta.url);
const read = name => readFile(new URL(name, source), "utf8");
const nodes = JSON.parse(await read("icon-nodes.json"));
const {version} = JSON.parse(await read("package.json"));
const icons = [
  "activity", "arrow-down", "arrow-right", "arrow-up", "arrow-up-down", "boxes", "chevron-left",
  "chevron-down", "chevron-right", "circle-check", "circle-question-mark", "circle-x", "clipboard-check", "columns-3",
  "copy", "crosshair", "download", "external-link", "file-code",
  "flask-conical", "git-pull-request", "info", "layout-dashboard", "library-big", "list-checks",
  "list-filter", "list-tree", "maximize", "menu", "minus", "network", "plug", "plus", "rotate-ccw", "search",
  "shield-check", "shield-off", "tag", "triangle-exclamation-point", "users", "workflow", "x", "zoom-in",
];
const shapes = new Set(["circle", "ellipse", "line", "path", "polygon", "polyline", "rect"]);
const geometry = new Set(["cx", "cy", "d", "height", "points", "r", "rx", "ry", "width", "x", "x1", "x2",
  "y", "y1", "y2"]);

function shape([tag, attributes]) {
  if (!shapes.has(tag)) throw new Error(`Unexpected Lucide shape: ${tag}`);
  const pairs = [];
  for (const [name, value] of Object.entries(attributes)) {
    const shapeValue = geometry.has(name) && /^[0-9A-Za-z.,\s+-]+$/.test(value);
    const fillValue = name === "fill" && (value === "currentColor" || value === "none");
    if (!shapeValue && !fillValue) {
      throw new Error(`Unexpected Lucide geometry: ${name}`);
    }
    pairs.push(`${name}="${value}"`);
  }
  return `    <${tag} ${pairs.join(" ")}/>`;
}

const symbols = icons.map(name => [
  `  <symbol id="${name}" viewBox="0 0 24 24">`,
  ...nodes[name].map(shape),
  "  </symbol>",
].join("\n"));
const sprite = [
  `<!-- Generated from lucide-static ${version}. See the bundled third-party notices. -->`,
  '<svg xmlns="http://www.w3.org/2000/svg">',
  ...symbols,
  "</svg>",
  "",
].join("\n");

await writeFile(new URL("icons.svg", target), sprite);
await writeFile(new URL("LUCIDE_LICENSE_NOTICE.txt", target), `lucide-static ${version}\n\n${await read("LICENSE")}`);

const cytoscape = new URL("./node_modules/cytoscape/", import.meta.url);
const graphPackage = JSON.parse(await readFile(new URL("package.json", cytoscape), "utf8"));
const graphLicense = await readFile(new URL("LICENSE", cytoscape), "utf8");
await writeFile(new URL("CYTOSCAPE_LICENSE_NOTICE.txt", target), `Cytoscape.js ${graphPackage.version}\n\n${graphLicense}\n`);

await build({
  absWorkingDir: fileURLToPath(new URL(".", import.meta.url)),
  entryPoints: { portal: "src/app.ts", "graph-canvas": "src/graph-canvas.ts" },
  outdir: fileURLToPath(target),
  bundle: true,
  platform: "browser",
  target: "es2022",
  format: "esm",
  minify: true,
  legalComments: "inline",
});
