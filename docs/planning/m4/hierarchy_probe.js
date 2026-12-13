/* Targeted browser trace reader for the compact authenticated stage fixture. */
let selection;
async function hierarchicalSelection(scopeId, cancelGate) {
  selection?.abort();
  const controller = selection = new AbortController();
  const signal = controller.signal;
  const live = () => { if (signal.aborted) throw new DOMException("Aborted", "AbortError"); };
  const manifest = await (await fetch("/fixture/manifest.json", {signal})).json();
  const index = new Map(manifest.inventory.map(item => [item.path, item]));
  async function get(descriptor, stageKind) {
    live();
    const response = await fetch("/fixture/" + descriptor.path, {signal});
    need(response.ok, "stage fetch failed");
    const bytes = await response.arrayBuffer();
    need(bytes.byteLength === descriptor.size && await hash(bytes) === descriptor.sha256, "stage digest mismatch");
    const entry = index.get(descriptor.path);
    need(entry?.size === descriptor.size && entry?.sha256 === descriptor.sha256, "inventory mismatch");
    const data = JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(bytes));
    live();
    if (stageKind) need(data.kind === stageKind && data.schema_version === "0.2" &&
      data.generation_id === manifest.generation_id, "stale stage");
    return data;
  }
  need(await hash(encoder.encode(canonical({domain:"reqspindle-content-v1",inventory:manifest.inventory})+"\n")) ===
       manifest.content_fingerprint, "manifest fingerprint mismatch");
  const proofPointer = index.get(manifest.generation_proof);
  need(proofPointer.sha256 === manifest.generation_id, "generation mismatch");
  const proof = await get(proofPointer);
  need(proof.domain === "reqspindle-generation-v2", "wrong proof domain");
  need(manifest.generator_version === proof.input.generator_version &&
    canonical(manifest.resources) === canonical(proof.input.resources) &&
    canonical(manifest.provenance) === canonical(proof.input.facts.provenance), "manifest facts mismatch");
  const bootstrap = await get(index.get("portal.json"), "bootstrap");
  need(canonical(bootstrap.global_coverage) === canonical(proof.input.coverage.global), "coverage provenance mismatch");

  const lanes = {};
  const positions = {records:["ordinal"], requirement:["ordinal"], verifies:["requirement","test"],
    allocates:["requirement","target"], scopes:["artifact","seed"], descendants:["parent","child"]};
  const laneOrder = Object.keys(positions);
  const keyOf = (lane,row) => {
    const keys = positions[lane].map(k => row[k]);
    if (keys.length === 1) keys.push(0);
    return keys;
  };
  const less = (a,b) => a[0]<b[0] || a[0]===b[0] && a[1]<b[1];
  async function visit(pointer) {
    const parent = await get(pointer, "traceability-index");
    if (cancelGate && parent.partitions.some(p=>p.lane==="descendants")) await cancelGate();
    live();
    const spans = new Map();
    let previousLane = -1;
    for (const p of parent.children.length ? parent.children : parent.partitions) {
      const currentLane = laneOrder.indexOf(p.lane);
      need(currentLane >= 0 && currentLane >= previousLane, "lane order mismatch");
      previousLane = currentLane;
      const earlier = spans.get(p.lane);
      need(!earlier || less(earlier[1],p.first), "index order mismatch");
      if (parent.children.length) {
        const child = await visit(p);
        need(child.size===1 && canonical(child.get(p.lane))===canonical([p.first,p.last]),"child range mismatch");
      } else {
        const leaf = await get(p,"traceability");
        const keys = leaf.rows.map(r=>keyOf(leaf.lane,r));
        need(leaf.lane===p.lane && canonical(keys[0])===canonical(p.first) &&
          canonical(keys.at(-1))===canonical(p.last) && keys.slice(1).every((k,i)=>less(keys[i],k)), "leaf range mismatch");
        (lanes[p.lane] ??= []).push(...leaf.rows);
      }
      spans.set(p.lane,[earlier ? earlier[0] : p.first,p.last]);
    }
    return spans;
  }
  await visit(bootstrap.traceability_index);
  const records = [];
  let previousPath;
  let previousRecords;
  for (const item of lanes.records) {
    // This small browser vector supplies ordinary carriers. The standalone
    // locator vector exercises the checked assembly-reader handoff as well.
    need(item.artifact.kind === "artifact", "fixture has a nonordinary locator");
    if (item.artifact.path!==previousPath) {
      previousRecords=(await get(item.artifact,"artifact")).records;
      previousPath=item.artifact.path;
    }
    need(item.ordinal===records.length, "record order mismatch");
    records.push(previousRecords[item.slot]);
  }
  need(canonical(records)===canonical(proof.input.graph.artifacts), "record join mismatch");
  const ids = records.map(e=>e.record.id);
  const seeds = ordinal=>lanes.scopes.filter(r=>r.artifact===ordinal).map(r=>r.seed);
  const scopeOrdinal = ids.indexOf(scopeId);
  const scopeSeeds = seeds(scopeOrdinal);
  const admitted = new Set(records[scopeOrdinal].record.type==="actor" ? scopeSeeds.flatMap(seeds) : scopeSeeds);
  for (const ord of admitted) {
    for (const r of lanes.descendants) if (r.parent===ord) admitted.add(r.child);
  }
  const fixture = await (await fetch("/vectors",{signal})).json();
  const docs = {};
  for (const mode of ["test","allocation"]) {
    const req = lanes.requirement.filter(r=>admitted.has(r.ordinal)).map(entry=>{
      const r=records[entry.ordinal].record;
      const edges=(mode==="test" ? lanes.verifies : lanes.allocates).filter(e=>e.requirement===entry.ordinal);
      return {id:r.id,title:r.title,status:r.status,assessed:entry.fact.assessed,direct_covered:entry.fact.direct_covered,
        descendant_coverage:entry.fact.descendant_coverage,target_count:edges.length,targets:edges.map(e=>{
          const t=records[e.test??e.target].record;
          return {id:t.id,title:t.title,type:t.type,status:t.status,method:t.method??null,level:t.level??null,eligible:e.eligible??null};
        })};
    });
    docs["joined-"+mode]={...fixture.join_metadata[mode],requirements:req};
  }
  live();
  return docs;
}
window.runTargeted = async () => {
  let entered,release;
  const late = new Promise(resolve=>entered=resolve);
  const gate = new Promise(resolve=>release=resolve);
  const old=hierarchicalSelection("DEMO-REQ-003",async()=>{entered();await gate;})
    .then(()=>false,e=>e.name==="AbortError");
  await Promise.race([late,old.then(()=>{throw new Error("old selection exited before late gate");})]);
  const current=await hierarchicalSelection("DEMO-ACT-001");
  release();
  need(await old,"cancelled selection was published");
  need(current["joined-test"].requirements.map(r=>r.id).join(",")==="DEMO-REQ-001,DEMO-REQ-002","scope/descendant join mismatch");
  return downloadVectors(current);
};
