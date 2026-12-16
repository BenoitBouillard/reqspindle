/**
 * Classic head script for every portal page (M3.6). It applies the stored navigation mode before
 * the body is painted, wires the navigation toggle and reveals anchor targets inside closed
 * disclosure sections. It needs no portal data and makes no request.
 */

import { navigationMode, setNavigationMode } from "./preferences.ts";

const root = document.documentElement;

function apply(mode: "expanded" | "compact") {
  if (mode === "compact") root.dataset.nav = "compact";
  else delete root.dataset.nav;
  document.querySelectorAll<HTMLButtonElement>(".nav-toggle").forEach(toggle => {
    toggle.setAttribute("aria-pressed", String(mode === "compact"));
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
  if (event.persisted) apply(navigationMode());
});
document.addEventListener("click", event => {
  const target = event.target instanceof Element ? event.target.closest<HTMLAnchorElement>("a[href^='#']") : null;
  if (target) reveal(target.hash);
});
