/* Isolated Chromium feasibility harness, served only by the Python route fixture. */
const cmp = (a, b) => {
  const x = Array.from(a, c => c.codePointAt(0));
  const y = Array.from(b, c => c.codePointAt(0));
  for (let i = 0; i < Math.min(x.length, y.length); i++) {
    if (x[i] !== y[i]) return x[i] - y[i];
  }
  return x.length - y.length;
};
const canonical = value => {
  if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
  if (value !== null && typeof value === "object") {
    return "{" + Object.keys(value).sort(cmp).map(k => JSON.stringify(k) + ":" + canonical(value[k])).join(",") + "}";
  }
  return JSON.stringify(value);
};
const guard = title => /^['\p{Cc}]/u.test(title) || /^[\p{White_Space}\p{Cc}]*[=+@-]/u.test(title) ? "'" + title : title;
const line = values => values.map(v => '"' + String(v ?? "").replaceAll('"', '""') + '"').join(",") + "\n";
const encoder = new TextEncoder();
const hash = async bytes => Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
  b => b.toString(16).padStart(2, "0")).join("");
const need = (condition, message) => { if (!condition) throw new Error(message); };

let current;
async function scan(term, pageSize, after = "", failed = -1) {
  current?.abort();
  const controller = current = new AbortController();
  const page = [];
  let matches = 0, bytes = 0, heap = 0;
  for (let i = 0; i < 72; i++) {
    const response = await fetch("/part/" + i + "?fail=" + failed, {signal: controller.signal, cache:"no-store"});
    if (!response.ok) throw new Error("unavailable");
    const text = await response.text();
    bytes += encoder.encode(text).length;
    const value = JSON.parse(text);
    need(value.generation_id === "fixture-0" && value.index === i, "stale or reordered shard");
    if (controller.signal.aborted) throw new DOMException("Aborted", "AbortError");
    for (const row of value.rows) {
      if (!row.title.includes(term)) continue;
      matches++;
      if (row.id > after && page.length < pageSize) page.push(row.id);
    }
    heap = Math.max(heap, performance.memory?.usedJSHeapSize ?? 0);
  }
  return {page, matches, bytes, heap};
}

async function downloadVectors(extra = {}) {
  const fixture = await (await fetch("/vectors")).json();
  const output = {};
  for (const [mode, doc] of Object.entries({...fixture.documents, ...extra})) {
    const {requirements, ...meta} = doc;
    const jsonChunks = ["{"];
    const keys = Object.keys(doc).sort(cmp);
    for (const [i,key] of keys.entries()) {
      if (i) jsonChunks.push(",");
      jsonChunks.push(JSON.stringify(key) + ":");
      if (key !== "requirements") jsonChunks.push(canonical(doc[key]));
      else {
        jsonChunks.push("[");
        for (const [j,row] of requirements.entries()) {
          if (j) jsonChunks.push(",");
          jsonChunks.push("{");
          for (const [k, field] of Object.keys(row).sort(cmp).entries()) {
            if (k) jsonChunks.push(",");
            jsonChunks.push(JSON.stringify(field) + ":");
            if (field !== "targets") jsonChunks.push(canonical(row[field]));
            else {
              jsonChunks.push("[");
              for (const [l, target] of row.targets.entries()) {
                if (l) jsonChunks.push(",");
                jsonChunks.push(canonical(target));
              }
              jsonChunks.push("]");
            }
          }
          jsonChunks.push("}");
        }
        jsonChunks.push("]");
      }
    }
    jsonChunks.push("}\n");
    const csvChunks = [line(fixture.header),line(["metadata",canonical(meta),...Array(17).fill("")])];
    for (const row of requirements) {
      const d = row.descendant_coverage;
      if (!row.targets.length) {
        csvChunks.push(line(["relationship","",row.id,guard(row.title),row.status,row.assessed,row.direct_covered,
          d.covered,d.assessed,d.percent,row.target_count,row.target_count ? "hidden" : "absent", ...Array(7).fill("")]));
      }
      for (const t of row.targets) {
        csvChunks.push(line(["relationship","",row.id,guard(row.title),row.status,row.assessed,row.direct_covered,
          d.covered,d.assessed,d.percent,row.target_count,"visible",t.id,guard(t.title),t.type,t.status,t.method,t.level,t.eligible]));
      }
    }
    for (const [fmt,chunks] of [["json",jsonChunks],["csv",csvChunks]]) {
      const blob = new Blob(chunks.map(x=>encoder.encode(x)));
      const url = URL.createObjectURL(blob);
      const bytes = await (await fetch(url)).arrayBuffer();
      output[mode+"-"+fmt] = {size:blob.size,sha256:await hash(bytes)};
      URL.revokeObjectURL(url);
      let revoked = false;
      try { await fetch(url); } catch { revoked = true; }
      need(revoked,"blob URL retained after revocation");
    }
  }
  const csv = fixture.titles.map(title=>line([guard(title)])).join("");
  output.title_csv = await hash(encoder.encode(csv));
  output.path = fixture.path.split("/").map(s=>encodeURIComponent(s).replace(/[!'()*]/g,
    x=>"%"+x.charCodeAt(0).toString(16).toUpperCase())).join("/");
  return output;
}

window.run = async () => {
  const begin = performance.now();
  const stale = scan("ordinary", 10).then(()=>false, err=>err.name==="AbortError");
  const late = await scan("late only", 10);
  need(await stale,"old scope completed");
  need(late.matches === 1 && late.page[0] === "REQ-071" && late.bytes > 64*1024*1024,"late match or bytes");
  const last = await scan("", 10, "REQ-069");
  need(last.matches===72 && last.page.join(",")==="REQ-070,REQ-071","final page incomplete");
  let refused = false;
  try { await scan("", 10, "", 70); } catch (e) { refused = e.message === "unavailable"; }
  need(refused,"failed shard published a partial result");
  const seeds = Array.from({length:101},(_,i)=>({id:i,title:i===100?"Z":"a",targets:i===100?[]:[i%51]}));
  function bounds(rowFilter,targetFilter) {
    const rows = seeds.filter(rowFilter).sort((a,b)=>cmp(a.title,b.title)||a.id-b.id);
    const targets = new Set(rows.flatMap(r=>r.targets.filter(targetFilter)));
    return {rows, targets, grid:rows.length<=100 && targets.size<=50};
  }
  const both = bounds(()=>true,()=>true);
  const rowsOnly = bounds(()=>true,n=>n!==50);
  const colsOnly = bounds(r=>r.id!==100,()=>true);
  const narrow = bounds(r=>r.id!==100,n=>n!==50);
  need(!both.grid && !rowsOnly.grid && !colsOnly.grid && narrow.grid &&
       narrow.rows.length===100 && narrow.targets.size===50 &&
       rowsOnly.rows.length===101 && rowsOnly.targets.size===50 &&
       colsOnly.rows.length===100 && colsOnly.targets.size===51 &&
       both.rows[0].id===100 && both.rows.at(-1).id===99, "matrix bounds, narrowing, or stable sort");
  return {late,last,elapsed_ms:performance.now()-begin,downloads:await downloadVectors()};
};
