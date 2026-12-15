/** Lazy engine entry. Only the trusted application supplies configuration. */
import mermaid from "mermaid";

export async function renderDiagram(id: string, source: string, dark: boolean) {
  mermaid.initialize({
    startOnLoad: false, securityLevel: "strict", maxTextSize: 50000, maxEdges: 500,
    htmlLabels: false, flowchart: {htmlLabels: false},
    journey: {textPlacement: "tspan"}, timeline: {textPlacement: "tspan"}, fontFamily: "Arial, sans-serif",
    suppressErrorRendering: true, arrowMarkerAbsolute: false, theme: dark ? "dark" : "default",
    secure: ["secure", "securityLevel", "startOnLoad", "maxTextSize", "maxEdges",
      "suppressErrorRendering", "htmlLabels", "flowchart", "journey", "timeline", "dompurifyConfig", "theme",
      "themeCSS", "themeVariables", "fontFamily", "altFontFamily", "arrowMarkerAbsolute"],
  });
  const result = await mermaid.render(id, source);
  return result.svg;
}
