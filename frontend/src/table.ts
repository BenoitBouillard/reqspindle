import { action, element } from "./controls.ts";

export function compactTable(label: string) {
  const scroll = element("div");
  scroll.className = "catalogue-scroll";
  scroll.tabIndex = 0;
  scroll.setAttribute("role", "region");
  scroll.setAttribute("aria-label", label + " table");
  const table = element("table");
  table.className = "catalogue-table";
  table.setAttribute("aria-label", label);
  const headers = table.createTHead().insertRow();
  const body = table.createTBody();
  scroll.append(table);
  return {scroll, headers, body};
}

export function compactPagination(label: string, move: (step: number) => void) {
  const pagination = element("nav");
  pagination.className = "catalogue-pagination";
  pagination.setAttribute("aria-label", label + " pagination");
  const previous = action("Previous", "chevron-left"), next = action("Next", "chevron-right");
  const position = element("span");
  pagination.append(previous, position, next);
  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  return {pagination, update(page: number, pages: number) {
    position.textContent = `Page ${page} of ${pages}`;
    previous.disabled = page === 1;
    next.disabled = page === pages;
    pagination.hidden = pages === 1;
  }};
}
