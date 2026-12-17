export function element<K extends keyof HTMLElementTagNameMap>(tag: K, value?: string) {
  const node = document.createElement(tag);
  if (value !== undefined) node.textContent = value;
  return node;
}
export function withIcon<T extends HTMLElement>(node: T, name: string) {
  const icons = document.documentElement.dataset.icons;
  if (!icons) return node;
  const namespace = "http://www.w3.org/2000/svg";
  const icon = document.createElementNS(namespace, "svg");
  icon.classList.add("portal-icon");
  icon.setAttribute("aria-hidden", "true");
  icon.setAttribute("focusable", "false");
  const use = document.createElementNS(namespace, "use");
  use.setAttribute("href", `${icons}#${name}`);
  icon.append(use);
  node.classList.add("icon-label");
  node.prepend(icon);
  return node;
}
export function action(label: string, icon: string) {
  const control = element("button", label);
  control.type = "button";
  return withIcon(control, icon);
}
export function disclosure(label: string) {
  const summary = element("summary", label);
  summary.classList.add("disclosure");
  return withIcon(summary, "chevron-right");
}
export function labeled(control: HTMLElement, label: string) {
  const node = element("label", label + " ");
  control.setAttribute("aria-label", label);
  node.append(control);
  return node;
}
export function link(label: string, href: string) {
  const anchor = element("a", label);
  anchor.href = href;
  return anchor;
}
export function status() {
  const node = element("p");
  node.setAttribute("role", "status");
  return node;
}

export async function copyText(value: string, feedback: HTMLElement) {
  try {
    await navigator.clipboard.writeText(value);
    feedback.textContent = "Copied to clipboard.";
  } catch {
    const field = element("textarea");
    field.readOnly = true;
    field.value = value;
    field.setAttribute("aria-label", "Value to copy");
    feedback.replaceChildren("Select and copy the value.", field);
    field.select();
  }
}

/**
 * Individually removable labels for the selected Combine filters values (M3.7 D02). The caller owns the
 * selection and its apply path; `remove` updates the shared state, redraws and the labels are rebuilt.
 * Focus moves to the label now at the removed position, else the last one, else `fallback`.
 */
export function selectionChips(host: HTMLElement, selection: ReadonlyMap<string, readonly string[]>,
    label: (facet: string) => string, isAvailable: (facet: string, value: string) => boolean, remove: (facet: string, value: string) => void,
    fallback: HTMLElement) {
  host.replaceChildren();
  host.hidden = true;
  const items = element("ul");
  let index = 0;
  for (const [facet, values] of selection) {
    for (const value of values) {
      const position = index++;
      const text = `${label(facet)}: ${value}${isAvailable(facet, value) ? "" : " (unavailable)"}`;
      const item = element("li"), button = withIcon(element("button", text), "x");
      button.type = "button";
      button.setAttribute("aria-label", `Remove filter ${text}`);
      button.addEventListener("click", () => {
        remove(facet, value);
        const buttons = host.querySelectorAll("button");
        (buttons[Math.min(position, buttons.length - 1)] ?? fallback).focus();
      });
      item.append(button);
      items.append(item);
    }
  }
  if (index) {
    host.append(items);
    host.hidden = false;
  }
}
