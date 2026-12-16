import { build } from "esbuild";
import { fileURLToPath } from "node:url";
import { readFile, writeFile, readdir, mkdir } from "node:fs/promises";

const source = new URL("./node_modules/lucide-static/", import.meta.url);
const target = new URL("../src/reqspindle/portal/templates/", import.meta.url);
const read = name => readFile(new URL(name, source), "utf8");
const nodes = JSON.parse(await read("icon-nodes.json"));
const {version} = JSON.parse(await read("package.json"));
const icons = [
  "activity", "arrow-down", "arrow-right", "arrow-up", "arrow-up-down", "boxes", "chevron-left",
  "chevron-down", "chevron-right", "circle-check", "circle-question-mark", "circle-x", "clipboard-check", "columns-3",
  "copy", "crosshair", "download", "external-link", "file-code", "file-text", "folder",
  "flask-conical", "git-pull-request", "info", "layout-dashboard", "library-big", "list-checks",
  "grid-2x2-check", "list-filter", "list-tree", "maximize", "menu", "minus", "network", "panel-left-close", "panel-left-open", "plug", "plus", "rotate-ccw", "search",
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

const result = await build({
  absWorkingDir: fileURLToPath(new URL(".", import.meta.url)),
  entryPoints: { portal: "src/app.ts", "graph-canvas": "src/graph-canvas.ts", mermaid: "src/mermaid.ts" },
  outdir: fileURLToPath(target),
  metafile: true,
  bundle: true,
  platform: "browser",
  target: "es2022",
  format: "esm",
  minify: true,
  legalComments: "inline",
});

// The head script runs as a classic, non-module script before the body is parsed (M3.6).
await build({
  absWorkingDir: fileURLToPath(new URL(".", import.meta.url)),
  entryPoints: { head: "src/head.ts" },
  outdir: fileURLToPath(target),
  bundle: true,
  platform: "browser",
  target: "es2022",
  format: "iife",
  minify: true,
  legalComments: "inline",
});

// Generate notices from the packages actually included by esbuild, not the entire dev tree.
const bundled = new Set(Object.keys(result.metafile.inputs).flatMap(path => {
  const match = path.match(/^node_modules\/((?:@[^/]+\/)?[^/]+)/);
  return match ? [match[1]] : [];
}));
const notices = ["Bundled Mermaid dependency notices. Unmodified dependencies.\n" +
  "DOMPurify is used under Apache-2.0; ELK/elkjs under EPL-2.0.\n" +
  "ELK source is available at https://github.com/kieler/elkjs/tree/0.12.2 and " +
  "https://github.com/eclipse-elk/elk (see elkjs build documentation for upstream sources).\n" +
  "Recipients may obtain and modify ELK source under EPL-2.0; no additional restriction is imposed.\n"];
for (const name of [...bundled].sort()) {
  const directory = new URL(`./node_modules/${name}/`, import.meta.url);
  const pkg = JSON.parse(await readFile(new URL("package.json", directory), "utf8"));
  notices.push(`\n=== ${name} ${pkg.version} (${pkg.license ?? "see license"}) ===\n`);
  const files = (await readdir(directory)).filter(file => /^(license|licence|copying|notice)([.-]|$)/i.test(file));
  if (!files.length) throw new Error(`Missing license notice for ${name}`);
  for (const file of files.sort()) notices.push(await readFile(new URL(file, directory), "utf8"));
}
await writeFile(new URL("MERMAID_LICENSE_NOTICE.txt", target), notices.join("\n"));
await mkdir(new URL("../build/", import.meta.url), {recursive: true});
await writeFile(new URL("../build/frontend-metafile.json", import.meta.url), JSON.stringify(result.metafile));
