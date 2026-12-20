/**
 * Classic head script for every portal page (M3.6). It applies the stored navigation mode before
 * the body is painted, wires the navigation toggle and reveals anchor targets inside closed
 * disclosure sections, and adds the Print / PDF action. It needs no portal data and makes no request.
 */

import { action } from "./controls.ts";
import { documentsMode, navigationMode, setDocumentsMode, setNavigationMode } from "./preferences.ts";

const root = document.documentElement;

function apply(mode: "expanded" | "compact") {
  if (mode === "compact") root.dataset.nav = "compact";
  else delete root.dataset.nav;
  document.querySelectorAll<HTMLButtonElement>(".nav-toggle").forEach(toggle => {
    toggle.setAttribute("aria-pressed", String(mode === "compact"));
  });
}

function updateDocumentsNavigation() {
  const mode = documentsMode();
  const current = document.querySelector<HTMLElement>("[data-document-mode][aria-current=page]");
  document.querySelectorAll<HTMLAnchorElement>("a[data-documents-list]").forEach(link => {
    const target = mode === "tree" ? link.dataset.documentsTree : link.dataset.documentsList;
    if (target) link.href = target;
    if (current) link.setAttribute("aria-current", current.dataset.documentMode === mode ? "page" : "location");
  });
}

/** Open every closed disclosure containing the fragment target; return the target if one was opened. */
function reveal(hash: string): Element | null {
  if (hash.length < 2) return null;
  let id: string;
  try {
    id = decodeURIComponent(hash.slice(1));
  } catch {
    return null;
  }
  const target = document.getElementById(id);
  let node: Element | null = target, opened = false;
  while (node) {
    const details: HTMLDetailsElement | null = node.closest("details");
    if (!details) break;
    opened ||= !details.open;
    details.open = true;
    node = details.parentElement;
  }
  return opened ? target : null;
}

apply(navigationMode());

document.addEventListener("DOMContentLoaded", () => {
  apply(navigationMode());
  updateDocumentsNavigation();
  // M3.7 D03: one shared native Print / PDF action; it only opens the browser print dialog (print CSS does the rest).
  const header = document.querySelector<HTMLElement>(".portal-header");
  if (header) {
    const print = action("Print / PDF", "file-text");
    print.classList.add("print-action");
    print.addEventListener("click", async () => {
      // Let lazily drawn content (diagrams) finish before the print dialog opens.
      const pending: Promise<unknown>[] = [];
      document.dispatchEvent(new CustomEvent("portal-prepare-print", {detail: pending}));
      await Promise.allSettled(pending);
      window.print();
    });
    header.append(print);
  }
  document.querySelectorAll<HTMLButtonElement>(".nav-toggle").forEach(toggle => {
    toggle.addEventListener("click", () => {
      const mode = root.dataset.nav === "compact" ? "expanded" : "compact";
      setNavigationMode(mode);
      apply(mode);
    });
  });
  reveal(location.hash)?.scrollIntoView();
});
window.addEventListener("hashchange", () => reveal(location.hash));
// A page restored from the back/forward cache keeps its old DOM: apply the current preference (M3.6 F-01).
window.addEventListener("pageshow", event => {
  if (event.persisted) {
    apply(navigationMode());
    updateDocumentsNavigation();
  }
});
document.addEventListener("click", event => {
  const view = event.target instanceof Element
    ? event.target.closest<HTMLAnchorElement>("a[data-document-mode]") : null;
  const mode = view?.dataset.documentMode;
  if (mode === "list" || mode === "tree") {
    setDocumentsMode(mode);
    updateDocumentsNavigation();
  }
  const target = event.target instanceof Element ? event.target.closest<HTMLAnchorElement>("a[href^='#']") : null;
  if (target) reveal(target.hash);
});
