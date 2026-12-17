/** Mermaid consultation; source stays inert until visible. No build-time rendering. */
import {action, copyText, element, status} from "./controls.ts";

export const SOURCE_LIMIT = 50000; // JavaScript length counts UTF-16 code units, including comments.
export function checkSource(source: string) {
  if (source.length > SOURCE_LIMIT) throw new Error("Diagram exceeds the 50,000 UTF-16 code-unit source limit.");
}
export function checkOutput(svg: SVGSVGElement) {
  // The pinned engine's text-limit replacement is an ordinary flowchart, not an error-class SVG.
  const textLimit = Array.from(svg.querySelectorAll(".node")).some(node =>
    node.textContent?.replace(/\s+/g, "") === "Maximumtextsizeindiagramexceeded");
  if (textLimit || svg.querySelector(".error-icon, .error-text") || svg.getAttribute("aria-roledescription") === "error") {
    throw new Error("Mermaid reported a rendering error or native limit violation.");
  }
  if (svg.querySelector("image, feImage, img")) {
    throw new Error("Image references in diagrams are unsupported. SVG and PNG export are unavailable.");
  }
}
export function diagrams() {
  const blocks = document.querySelectorAll<HTMLElement>(".mermaid-diagram");
  if (!blocks.length) return;
  const asset = document.documentElement.dataset.mermaidAsset;
  const media = matchMedia("(prefers-color-scheme: dark)");
  const dark = () => document.documentElement.dataset.theme === "dark" ||
    (document.documentElement.dataset.theme !== "light" && media.matches);
  let engine: Promise<typeof import("./mermaid.ts")> | undefined;
  let queue = Promise.resolve(), serial = 0;
  const refresh: (() => void)[] = [], prepare: (() => void)[] = [];
  for (const block of Array.from(blocks)) {
    const source = block.querySelector("code")?.textContent ?? "";
    const controls = element("div"), viewport = element("div"), drawing = element("div"), feedback = status();
    controls.className = "diagram-controls"; viewport.className = "diagram-viewport";
    drawing.className = "diagram-drawing"; viewport.append(drawing);
    viewport.tabIndex = 0; viewport.setAttribute("role", "region");
    viewport.setAttribute("aria-label", "Diagram. Scroll or pinch to zoom. Arrow keys pan; plus and minus zoom; zero resets.");
    const more = element("details"), toggle = element("summary", "…"), menu = element("div");
    more.className = "diagram-actions"; menu.className = "diagram-actions-panel";
    toggle.setAttribute("aria-label", "Diagram actions"); toggle.title = "Diagram actions";
    menu.setAttribute("role", "group"); menu.setAttribute("aria-label", "Diagram actions");
    more.append(toggle, menu);
    more.addEventListener("keydown", event => {
      if (event.key === "Escape" && more.open) {
        more.open = false; toggle.focus(); event.preventDefault(); event.stopPropagation();
      }
    });
    document.addEventListener("click", event => {
      if (event.target instanceof Node && !more.contains(event.target)) more.open = false;
    });
    more.addEventListener("focusout", event => {
      if (event.relatedTarget instanceof Node && !more.contains(event.relatedTarget)) more.open = false;
    });
    const copy = action("Copy source", "copy");
    copy.addEventListener("click", () => {
      more.open = false; toggle.focus(); void copyText(source, feedback);
    });
    function cameraAction(label: string, icon: string) {
      const button = action("", icon), text = element("span", label);
      text.className = "diagram-button-label"; button.append(text);
      button.setAttribute("aria-label", label); button.title = label;
      return button;
    }
    const enlarge = cameraAction("Enlarge diagram", "maximize");
    enlarge.addEventListener("click", () => {
      const marker = document.createComment("diagram location"), dialog = element("dialog");
      dialog.className = "diagram-dialog"; dialog.setAttribute("aria-label", "Enlarged diagram");
      const close = action("Close diagram", "x");
      close.addEventListener("click", () => dialog.close());
      block.before(marker); dialog.append(close, block); document.body.append(dialog);
      dialog.addEventListener("close", () => { marker.replaceWith(block); dialog.remove(); enlarge.focus(); }, {once: true});
      dialog.showModal();
    });
    let zoom = 1, x = 0, y = 0;
    function position() { drawing.style.transform = `translate(${x}px, ${y}px) scale(${zoom})`; }
    function reset() { zoom = 1; x = y = 0; position(); }
    function scale(factor: number, anchor?: {x: number; y: number}) {
      const next = Math.max(.1, Math.min(8, zoom * factor));
      if (anchor) {
        const bounds = drawing.getBoundingClientRect(), ratio = next / zoom;
        x += (anchor.x - (bounds.left + bounds.width / 2)) * (1 - ratio);
        y += (anchor.y - (bounds.top + bounds.height / 2)) * (1 - ratio);
      }
      zoom = next; position();
    }
    viewport.addEventListener("wheel", event => {
      if (!rendered || suspended || event.deltaY === 0) return;
      event.preventDefault();
      const unit = event.deltaMode === 1 ? 16 : event.deltaMode === 2 ? viewport.clientHeight : 1;
      const delta = Math.max(-1000, Math.min(1000, event.deltaY * unit));
      scale(Math.exp(-delta * .002), {x: event.clientX, y: event.clientY});
    }, {passive: false});
    controls.append(enlarge);
    for (const [label, icon, run] of [
      ["Zoom in", "plus", () => scale(1.25)], ["Zoom out", "minus", () => scale(.8)],
      ["Reset diagram", "crosshair", reset],
    ] as const) { const button = cameraAction(label, icon); button.addEventListener("click", run); controls.append(button); }
    viewport.addEventListener("keydown", event => {
      if (event.target !== viewport) return;
      switch (event.key) {
        case "ArrowLeft": x += 50; break; case "ArrowRight": x -= 50; break;
        case "ArrowUp": y += 50; break; case "ArrowDown": y -= 50; break;
        case "+": case "=": scale(1.25); break; case "-": scale(.8); break;
        case "0": reset(); break; default: return;
      }
      event.preventDefault(); position();
    });
    let pointer: {id: number; x: number; y: number} | undefined;
    viewport.addEventListener("pointerdown", event => {
      if (event.button !== 0 || (event.target as Element).closest("a")) return;
      pointer = {id: event.pointerId, x: event.clientX, y: event.clientY}; viewport.setPointerCapture(event.pointerId);
    });
    viewport.addEventListener("pointermove", event => {
      if (!pointer || pointer.id !== event.pointerId) return;
      x += event.clientX - pointer.x; y += event.clientY - pointer.y;
      pointer.x = event.clientX; pointer.y = event.clientY; position();
    });
    viewport.addEventListener("lostpointercapture", () => { pointer = undefined; });
    viewport.addEventListener("pointerup", event => {
      if (viewport.hasPointerCapture(event.pointerId)) viewport.releasePointerCapture(event.pointerId);
    });
    const downloads = element("span"), svgButton = action("Export SVG", "download"), pngButton = action("Export PNG", "download");
    menu.append(copy, svgButton, pngButton, downloads);
    controls.append(more);
    block.prepend(controls, feedback, viewport);
    let revision = 0, rendered: SVGSVGElement | undefined, visible = false, suspended = false;
    const urls = new Set<string>();
    let cancelExport: (() => void) | undefined;
    function url(blob: Blob) { const value = URL.createObjectURL(blob); urls.add(value); return value; }
    function revoke(value: string) { URL.revokeObjectURL(value); urls.delete(value); }
    function clearDownloads() { for (const value of urls) URL.revokeObjectURL(value); urls.clear(); downloads.replaceChildren(); }
    function invalidate() {
      more.open = false;
      revision++; cancelExport?.(); cancelExport = undefined; rendered = undefined; drawing.replaceChildren(); clearDownloads();
      svgButton.disabled = pngButton.disabled = true;
    }
    async function exportImage(png: boolean) {
      clearDownloads();
      const current = revision, original = rendered;
      if (!original) return;
      let image: HTMLImageElement | undefined, canvas: HTMLCanvasElement | undefined, input: string | undefined;
      svgButton.disabled = pngButton.disabled = true;
      cancelExport = () => {
        if (image) { image.src = ""; image = undefined; }
        if (canvas) { canvas.width = canvas.height = 0; canvas = undefined; }
      };
      try {
        const svg = original.cloneNode(true) as SVGSVGElement;
        const box = svg.viewBox.baseVal;
        if (!(box.width > 0 && box.height > 0)) throw new Error("Diagram dimensions are unavailable.");
        svg.setAttribute("width", String(Math.ceil(box.width))); svg.setAttribute("height", String(Math.ceil(box.height)));
        svg.style.maxWidth = "none";
        let blob = new Blob([new XMLSerializer().serializeToString(svg)], {type: "image/svg+xml"});
        if (png) {
          image = new Image(); input = url(blob); image.src = input;
          await image.decode();
          if (current !== revision) return;
          canvas = element("canvas"); canvas.width = image.naturalWidth; canvas.height = image.naturalHeight;
          const context = canvas.getContext("2d");
          if (!context) throw new Error("PNG conversion unavailable.");
          context.drawImage(image, 0, 0);
          blob = await new Promise<Blob>((resolve, reject) => canvas!.toBlob(value => value ? resolve(value) : reject(new Error("PNG conversion failed.")), "image/png"));
        }
        if (current !== revision) return;
        const link = element("a", `Download ${png ? "PNG" : "SVG"}`);
        link.href = url(blob); link.download = `diagram.${png ? "png" : "svg"}`;
        downloads.append(link); feedback.textContent = "Download ready.";
      } catch {
        if (current === revision) { clearDownloads(); feedback.textContent = "Diagram export failed. Source remains available."; }
      } finally {
        if (input) revoke(input);
        if (image) { image.src = ""; image = undefined; }
        if (canvas) { canvas.width = canvas.height = 0; canvas = undefined; }
        if (current === revision) { cancelExport = undefined; svgButton.disabled = pngButton.disabled = !rendered; }
      }
    }
    svgButton.addEventListener("click", () => { void exportImage(false); });
    pngButton.addEventListener("click", () => { void exportImage(true); });
    function schedule() {
      invalidate();
      if (!visible || suspended) return;
      const current = revision;
      feedback.textContent = "Rendering diagram…";
      queue = queue.then(async () => {
        if (current !== revision) return;
        try {
          checkSource(source);
          if (!asset) throw new Error("Diagram renderer is unavailable.");
          engine ??= import(new URL(asset, location.href).href);
          const renderer = await engine;
          const output = await renderer.renderDiagram(`rsp-diagram-${++serial}`, source, dark());
          if (current !== revision) return;
          drawing.innerHTML = output; // Native strict Mermaid output only; authored source is never inserted as HTML.
          const svg = drawing.querySelector("svg");
          if (!svg) throw new Error("Mermaid returned no diagram.");
          checkOutput(svg);
          rendered = svg; reset(); feedback.textContent = "";
          svgButton.disabled = pngButton.disabled = false;
        } catch (error) {
          if (current !== revision) return;
          drawing.replaceChildren(); rendered = undefined; clearDownloads();
          feedback.textContent = error instanceof Error ? `Diagram unavailable: ${error.message}` : "Diagram rendering failed.";
          block.querySelector(".diagram-source")?.setAttribute("open", "");
        }
      });
    }
    svgButton.disabled = pngButton.disabled = true;
    refresh.push(schedule);
    const observer = new IntersectionObserver(entries => {
      if (!suspended && entries.some(entry => entry.isIntersecting)) { visible = true; observer.disconnect(); schedule(); }
    });
    observer.observe(block);
    // Printing needs every diagram drawn, including those not yet scrolled into view (M3.7 D03).
    prepare.push(() => { if (!visible && !suspended) { visible = true; observer.disconnect(); schedule(); } });
    window.addEventListener("pagehide", () => {
      suspended = true; visible = false; observer.disconnect(); invalidate();
    });
    window.addEventListener("pageshow", event => {
      if (event.persisted) { suspended = false; observer.observe(block); }
    });
  }
  const drawAll = () => { prepare.forEach(run => run()); return queue; };
  // The Print / PDF action waits for these promises; ordinary browser printing can only start the drawing.
  document.addEventListener("portal-prepare-print", event => (event as CustomEvent<Promise<unknown>[]>).detail.push(drawAll()));
  window.addEventListener("beforeprint", () => { void drawAll(); });
  const update = () => refresh.forEach(run => run());
  media.addEventListener("change", update);
  new MutationObserver(update).observe(document.documentElement, {attributes: true, attributeFilter: ["data-theme"]});
}
