"""Small end-to-end review vector for immutable M4 proof and stage qualification."""
from copy import deepcopy
from hashlib import sha256
import json

from contracts import RULE
from oracles import aggregate, canonical, exercise, ratio, semantic

LANES = ("records", "requirement", "verifies", "allocates", "scopes", "descendants")
LIMIT = 16 * 1024 * 1024
A, B, C = (f"DEMO-REQ-{i:03d}" for i in range(1, 4))
T, K, U, ACT = ("DEMO-TST-001", "DEMO-CMP-001", "DEMO-UC-001", "DEMO-ACT-001")
GRAPH_FIELDS = ("mode", "graph", "catalogue", "settings", "waivers", "results", "diagnostics",
                "diagnostic_scope", "waiver_usage", "coverage", "coverage_policy", "traceability_facts")

def digest(raw):
    return sha256(raw).hexdigest()

def graph_records(graph):
    if graph is None:
        return {}
    rows=graph["artifacts"]
    ids=[entry["record"]["id"] for entry in rows]
    assert ids == sorted(set(ids))
    records=dict(zip(ids,(row["record"] for row in rows),strict=True))
    incoming=dict((i,[]) for i in ids)
    for i,rec in records.items():
        edges=[(e["type"],e["target"]) for e in rec.get("relationships",[])]
        assert edges == sorted(set(edges))
        for index,(_,target) in enumerate(edges):
            incoming[target].append(dict(source=i,edge_index=index))
    assert incoming == graph["incoming"]
    return records

def set_graph(normal, records):
    rows=[dict(location=dict(source="demo",path="docs/mixed.yaml"),record=r) for _,r in sorted(records.items())]
    incoming=dict((i,[]) for i in sorted(records))
    for i,r in sorted(records.items()):
        r["relationships"]=sorted(r.get("relationships",[]),key=lambda e:(e["type"],e["target"]))
        for index,e in enumerate(r["relationships"]):
            incoming[e["target"]].append(dict(source=i,edge_index=index))
    normal["graph"]=dict(artifacts=rows,incoming=incoming)

def make_proof(template, normal):
    proof=deepcopy(template)
    published=proof["input"]
    for field in GRAPH_FIELDS:
        published[field]=deepcopy(normal[field])
    published["facts"].update(validation=deepcopy(normal["evaluation"]),provenance=deepcopy(normal["provenance"]),
                              diagnostics_visible=len(normal["diagnostics"]))
    return proof

def bind_selection(normal,population,cut):
    selected=sorted(population,key=lambda d: (2 if d.get("outcome")=="waived" else {"error":0,"warning":1}[d["severity"]],d["artifact_id"] or ""))[:cut]
    normal["diagnostics"]=selected
    normal["diagnostic_scope"]=[
        dict(ordinal=i,record_sha256=digest(canonical(d)),fact={"availability":"unavailable"})
        for i,d in enumerate(selected)
    ]
    n=len(population)
    normal["evaluation"]["restitution"]=dict(diagnostics_complete=n==len(selected),
        diagnostic_counts=dict(detected=n,exported=len(selected),omitted=n-len(selected)))
    # Separate producer receipt. This is a fixture of the already selected authoritative prefix.
    return deepcopy((selected,normal["diagnostic_scope"],normal["evaluation"]["restitution"]))

def qualification(normal, receipt, retained_used):
    mode=normal["mode"]
    evaluation=normal["evaluation"]
    assert mode in {"engineering","diagnostic_only"}
    full=mode=="engineering"
    assert (evaluation["evaluation_complete"],evaluation["graph_available"]) == (full,full)
    assert (evaluation["integrity"]=="valid") == full
    assert all((normal[field] is not None)==full for field in (
        "graph","results","coverage","coverage_policy","traceability_facts"))
    summary=evaluation["summary"]
    if full:
        errors=summary["errors"]
        terminal=("invalid",1) if errors else ("success",0)
        noncompliant=any(summary[k] for k in ("errors","warnings","infos"))
        compliance="non_compliant" if noncompliant else (
            "compliant_with_waivers" if summary["waived"] else "compliant")
        records=graph_records(normal["graph"])
        ledger={row["requirement_id"]:row for row in normal["coverage_policy"]}
        semantic(normal,records)
        assert summary["artifacts"]==len(records)
        # Policy findings feed the same-run summary before clipping. At a minimum
        # every established unwaived policy finding must be included at its severity.
        for severity,count in (("error","errors"),("warning","warnings"),("info","infos")):
            assert sum(r["violations_by_severity"][severity] for r in normal["results"])<=summary[count], "policy severity vs summary"
    else:
        terminal=("invalid",1)
        compliance="not_evaluated"
        records,ledger={},{}
        assert summary["errors"]>0
    assert (evaluation["status"],evaluation["exit_code"])==terminal, "terminal outcome"
    assert evaluation["policy_compliance"]==compliance, "policy compliance"
    diagnostics=normal["diagnostics"]
    scopes=normal["diagnostic_scope"]
    restitution=evaluation["restitution"]
    counts=restitution["diagnostic_counts"]
    assert counts["detected"]==counts["omitted"]+counts["exported"]
    assert counts["detected"]==sum(evaluation["summary"][k] for k in ("errors","warnings","infos","waived"))
    assert counts["exported"]==len(diagnostics)==len(scopes)
    assert restitution["diagnostics_complete"]==(counts["omitted"]==0)
    for i,(diagnostic,scope) in enumerate(zip(diagnostics,scopes,strict=True)):
        assert scope["ordinal"]==i and scope["record_sha256"]==digest(canonical(diagnostic))
        fact=scope["fact"]
        if fact["availability"]=="established":
            candidate=diagnostic["identity"]
            assert candidate==fact["candidate"] and candidate["rule"]==diagnostic["code"]
            if fact["kind"]=="lifecycle_policy":
                identity=candidate["artifact"]
                assert diagnostic["outcome"] in {"waived","violated"}
                assert fact["original_lifecycle"]==fact["context_key"], "lifecycle context"
                if identity in records:
                    assert fact["context_key"]==records[identity]["status"], "graph lifecycle context"
                    if "relationship" in candidate:
                        assert candidate["relationship"] in records[identity].get("relationships",[])
                if candidate["rule"]==RULE and full:
                    row=ledger[identity]
                    assert row["outcome"]==diagnostic["outcome"] and row["severity"]==diagnostic["severity"], "diagnostic coverage candidate"
                    if row["outcome"]=="waived":
                        assert row["waiver_identity"]==candidate
            else:
                assert fact["kind"]=="waiver_hygiene" and candidate["rule"]=="WAIVER_UNUSED"
                declaration={k:v for k,v in candidate.items() if k not in {"rule","waiver_rule"}}
                declaration["rule"]=candidate["waiver_rule"]
                matching=[r for r in normal["waiver_usage"] or () if r["key"]==declaration]
                assert len(matching)==1
                if full:
                    assert matching[0]["usage"]=="unused"
                    if declaration["rule"]==RULE:
                        assert matching[0]["unused_reason"]==diagnostic["reason"]
    assert (diagnostics,scopes,restitution)==receipt
    declarations=normal["waivers"]
    usage=normal["waiver_usage"]
    assert (declarations is None)==(usage is None)
    if declarations is not None:
        def key(row):
            return canonical({k:v for k,v in row.items() if k!="rationale"})
        keys=[key(row) for row in declarations]
        assert len(keys)==len(set(keys))
        assert keys==[key(row["key"]) for row in usage]
        for row in usage:
            if full:
                assert row["usage"]!="unknown"
            else:
                assert row["usage"]==("used" if key(row["key"]) in retained_used else "unknown")
                assert row.get("unused_reason") is None

def rows_for(normal, artifact):
    graph=normal["graph"]
    records=graph_records(graph)
    positions={id:i for i,id in enumerate(records)}
    lanes=dict((lane,[]) for lane in LANES)
    allocates=set()
    verifies=set()
    descendants=set()
    scopes=set()
    for i,r in records.items():
        if r["type"]=="requirement":
            scopes.add((i,i))
        for e in r.get("relationships",[]):
            target=e["target"]
            match e["type"]:
                case "allocated_to" if r["type"]=="requirement":
                    allocates.add((i,target))
                    scopes.add((target,i))
                case "verifies":
                    verifies.add((target,i))
                    scopes.add((i,target))
                case "derives_from":
                    descendants.add((target,i))
                case "addresses":
                    scopes.add((target,i))
                case "involves":
                    scopes.add((target,i))
                case "mitigates" if r["type"]=="requirement":
                    scopes.add((target,i))
                case "documents" if records[target]["type"]=="requirement":
                    scopes.add((i,target))
    trace=normal["traceability_facts"]
    flags={(r["requirement_id"],e["test_id"]):e["eligible"] for r in trace for e in r["verifies"]}
    assert verifies==flags.keys()
    for i in range(len(records)):
        lanes["records"].append(dict(ordinal=i,slot=i,artifact=artifact))
    for f,p,r in zip(normal["coverage"]["requirements"],normal["coverage_policy"],trace,strict=True):
        i=positions[f["requirement_id"]]
        fact={k:v for k,v in f.items() if k!="requirement_id"}
        policy={k:v for k,v in p.items() if k!="requirement_id"}
        policy["waiver_identity"]=None if p["waiver_identity"] is None else positions[p["waiver_identity"]["artifact"]]
        lanes["requirement"].append(dict(ordinal=i,fact=fact,policy=policy,method_mask=r["method_mask"]))
    for (first,second),flag in sorted(flags.items()):
        lanes["verifies"].append(dict(requirement=positions[first],test=positions[second],eligible=flag))
    for (lane,pairs,fields) in [
        ("allocates",allocates,("requirement","target")),("scopes",scopes,("artifact","seed")),
        ("descendants",descendants,("parent","child")),
    ]:
        lanes[lane]=[dict(zip(fields,(positions[x],positions[y]),strict=True)) for x,y in sorted(pairs)]
    return lanes

def key(lane,row):
    fields={"records":("ordinal",),"requirement":("ordinal",),"verifies":("requirement","test"),
            "allocates":("requirement","target"),"scopes":("artifact","seed"),"descendants":("parent","child")}[lane]
    return [row[f] for f in fields]+([0] if len(fields)==1 else [])

def package(proof, normal, patch=lambda name,doc:None):
    """Emit hierarchy bottom-up so every mutation can receive freshly correct hashes."""
    proof_bytes=canonical(proof)
    generation=digest(proof_bytes)
    files={"generation.json":proof_bytes}
    inventory=[]
    def shard(name, kind, **body):
        doc=dict(schema_version="0.2",generation_id=generation,kind=kind,**deepcopy(body))
        patch(name,doc)
        raw=canonical(doc)
        hash_=digest(raw)
        path="portal.json" if kind=="bootstrap" else (
            "trace/" if kind.startswith("traceability") else "data/")+hash_+".json"
        files[path]=raw
        pointer=dict(path=path,size=len(raw),sha256=hash_)
        inventory.append(pointer)
        return pointer
    engineering=normal["mode"]=="engineering"
    directory=[]
    root=None
    if engineering:
        artifact=shard("artifact","artifact",records=normal["graph"]["artifacts"])
        directory.append(dict(artifact,kind="artifact"))
        children=[]
        for lane,rows in rows_for(normal,dict(artifact,kind="artifact")).items():
            if not rows:
                continue
            parts=[]
            for i,row in enumerate(rows):
                leaf=shard(f"{lane}:{i}","traceability",lane=lane,rows=[row])
                parts.append(dict(leaf,lane=lane,first=key(lane,row),last=key(lane,row)))
            middle=shard(lane,"traceability-index",partitions=parts,children=[])
            children.append(dict(middle,lane=lane,first=parts[0]["first"],last=parts[-1]["last"]))
        root=shard("root","traceability-index",partitions=[],children=children)
    if normal["waivers"] is not None:
        waiver=shard("waiver","waiver",declarations=normal["waivers"],usage=normal["waiver_usage"])
        directory.append(dict(waiver,kind="waiver"))
    for i,(d,s) in enumerate(zip(normal["diagnostics"],normal["diagnostic_scope"],strict=True)):
        pointer=shard(f"diagnostic:{i}","diagnostic",records=[dict(ordinal=i,record=d,scope=s)])
        directory.append(dict(pointer,kind="diagnostic"))
    directory.append(dict(shard("rule","rule",catalogue=normal["catalogue"],settings=normal["settings"],
                                results=normal["results"]),kind="rule"))
    nested=shard("directory","directory",children=sorted(directory,key=lambda d:d["path"]))
    coverage=normal["coverage"]
    shard("bootstrap","bootstrap",mode=normal["mode"],facts=proof["input"]["facts"],
          directory=[dict(nested,kind="directory")],traceability_index=root,
          global_coverage=coverage["global"] if engineering else None)
    inventory.append(dict(path="generation.json",size=len(proof_bytes),sha256=generation))
    inventory.sort(key=lambda i:i["path"])
    fingerprint=digest(canonical(dict(domain="reqspindle-content-v1",inventory=inventory)))
    provenance=normal["provenance"]
    manifest=dict(manifest_version="0.1",kind="reqspindle_portal",generation_id=generation,
        content_fingerprint=fingerprint,inventory=inventory,generator_version=proof["input"]["generator_version"],
        generation_proof="generation.json",provenance=provenance,resources=proof["input"]["resources"],
        ownership={"project_id":provenance["project_id"]})
    return manifest,files

def resolve_locator(locator, slot, representation):
    """Use a decoded artifact only after the stage authenticates its representation kind."""
    actual_kind, document=representation
    assert locator["kind"]==actual_kind, "locator kind"
    assert document["kind"]=="artifact", "locator row kind"
    records=document["records"]
    if actual_kind=="assembly":
        assert slot==0 and len(records)==1, "assembled locator slot"
    assert 0<=slot<len(records), "locator slot"
    return records[slot]

def read_stage(manifest, files, normal, receipt, retained_used, check, *, authorized):
    """Validate bytes and rebuild proof-bound populations, without trusting writer traversal."""
    check("portal-manifest-0.1",manifest,legacy=True)
    entries={row["path"]:row for row in manifest["inventory"]}
    assert len(entries)==len(manifest["inventory"])
    assert sorted(entries)==list(entries)
    assert set(entries)==set(files)
    assert manifest["content_fingerprint"]==digest(canonical(
        dict(domain="reqspindle-content-v1",inventory=list(entries.values()))))
    seen=set()
    def pull(path, pointer=None):
        assert path not in seen
        raw=files[path]
        expected=dict(path=path,size=len(raw),sha256=digest(raw))
        assert entries[path]==expected and (pointer is None or all(pointer[k]==v for k,v in expected.items()))
        seen.add(path)
        value=json.loads(raw)
        assert canonical(value)==raw
        return value
    proof=pull("generation.json")
    check("identities-2",proof)
    assert manifest["generation_id"]==entries["generation.json"]["sha256"]
    source=proof["input"]
    reconstructed={field:source[field] for field in GRAPH_FIELDS}
    reconstructed["evaluation"]=source["facts"]["validation"]
    qualification(reconstructed,receipt,retained_used)
    for field in (*GRAPH_FIELDS,"evaluation"):
        assert reconstructed[field]==normal[field]
    provenance=normal["provenance"]
    ownership={"project_id":provenance["project_id"]}
    if ownership["project_id"] is None:
        project,sources=provenance["project"],provenance["sources"]
        ownership["project_key"]={"project":project,"source":sources[0]["key"]} if project and sources else None
    assert manifest["generation_proof"]=="generation.json"
    assert source["facts"]["provenance"]==manifest["provenance"]==provenance, "manifest provenance"
    assert manifest["ownership"]==ownership, "manifest ownership"
    for field in ("generator_version","resources"):
        assert manifest[field]==source[field]==authorized[field], f"manifest {field}"

    def shard(path,pointer=None,kind=None):
        value=pull(path,pointer)
        cap=8*1024*1024 if kind=="bootstrap" else LIMIT
        assert entries[path]["size"]<=cap
        assert value["generation_id"]==manifest["generation_id"]
        assert kind is None or value["kind"]==kind
        check("portal-data-0.2",value)
        return value
    bootstrap=shard("portal.json",kind="bootstrap")
    assert bootstrap["facts"]==source["facts"]
    assert bootstrap["mode"]==normal["mode"]
    assert bootstrap["global_coverage"]==(source["coverage"] or {}).get("global")
    assert source["facts"]["diagnostics_visible"]==len(receipt[0])
    artifact_shards={}
    stage_diagnostics=[]
    stage_waivers=[]
    stage_rules=[]
    def visit_directory(pointers):
        for pointer in pointers:
            doc=shard(pointer["path"],pointer,pointer["kind"])
            match doc["kind"]:
                case "directory":
                    visit_directory(doc["children"])
                case "artifact":
                    artifact_shards[pointer["path"]]=("artifact",doc)
                case "diagnostic":
                    stage_diagnostics.extend(doc["records"])
                case "waiver":
                    stage_waivers.append((doc["declarations"],doc["usage"]))
                case "rule":
                    stage_rules.append((doc["catalogue"],doc["settings"],doc["results"]))
                case _:
                    raise AssertionError("Unexpected ordinary shard in fixture")
    visit_directory(bootstrap["directory"])
    assert stage_rules==[(normal["catalogue"],normal["settings"],normal["results"])]
    assert stage_waivers==([] if normal["waivers"] is None else [(normal["waivers"],normal["waiver_usage"])])
    assert sorted(stage_diagnostics,key=lambda r:r["ordinal"])==[
        dict(ordinal=i,record=d,scope=s) for i,(d,s) in enumerate(zip(*receipt[:2],strict=True))]
    lanes={l:[] for l in LANES}
    def visit_index(pointer, inherited=None):
        node=shard(pointer["path"],pointer,"traceability-index")
        previous={}
        spans={}
        pointers=node["children"] or node["partitions"]
        assert pointers==sorted(pointers,key=lambda p:(LANES.index(p["lane"]),p["first"])), "pointer order"
        for p in pointers:
            lane=p["lane"]
            assert inherited is None or inherited==lane
            assert p["first"]<=p["last"] and (lane not in previous or previous[lane]<p["first"])
            previous[lane]=p["last"]
            if node["children"]:
                assert visit_index(p,lane)=={lane:(p["first"],p["last"])}
            else:
                leaf=shard(p["path"],p,"traceability")
                assert leaf["lane"]==lane
                keys=[key(lane,row) for row in leaf["rows"]]
                assert keys==[list(k) for k in sorted(set(map(tuple,keys)))]
                assert keys[0]==p["first"] and keys[-1]==p["last"]
                lanes[lane].extend(leaf["rows"])
            spans[lane]=(spans.get(lane,(p["first"],None))[0],p["last"])
        return spans
    if bootstrap["traceability_index"] is not None:
        visit_index(bootstrap["traceability_index"])
        population=[]
        for i,row in enumerate(lanes["records"]):
            locator=row["artifact"]
            assert row["ordinal"]==i and all(entries[locator["path"]][k]==locator[k] for k in ("size","sha256"))
            population.append(resolve_locator(locator,row["slot"],artifact_shards[locator["path"]]))
        assert population==source["graph"]["artifacts"]
        ids=[r["record"]["id"] for r in population]
        complete=bool(ids)
        assert [(ids[r["requirement"]],ids[r["target"]]) for r in lanes["allocates"]]==([(A,K)] if complete else [])
        assert [(ids[r["parent"]],ids[r["child"]]) for r in lanes["descendants"]]==([(A,B)] if complete else [])
        seeds={(ACT,U),(K,A),(A,A),(B,B),(C,C),(T,A),(U,A)}
        assert [(ids[r["artifact"]],ids[r["seed"]]) for r in lanes["scopes"]]==(sorted(seeds) if complete else [])
        assert [(ids[r["requirement"]],ids[r["test"]],r["eligible"]) for r in lanes["verifies"]]==([(A,T,True)] if complete else [])
        assert [dict(r["fact"],requirement_id=ids[r["ordinal"]]) for r in lanes["requirement"]]==source["coverage"]["requirements"]
        policies=[]
        for r in lanes["requirement"]:
            policy=dict(r["policy"],requirement_id=ids[r["ordinal"]])
            ordinal=policy["waiver_identity"]
            if ordinal is not None:
                policy["waiver_identity"]=dict(rule=RULE,artifact=ids[ordinal])
            policies.append(policy)
        assert policies==source["coverage_policy"]
        assert [r["method_mask"] for r in lanes["requirement"]]==[t["method_mask"] for t in source["traceability_facts"]]
    else:
        assert bootstrap["mode"]=="diagnostic_only" and not artifact_shards
    assert seen==set(files)
    return lanes

def cases():
    normal,template,active,check=exercise()
    authored={r["record"]["id"]:r["record"] for r in normal["graph"]["artifacts"]}
    components=[(K,"component"),(U,"use_case"),(ACT,"actor")]
    for i,typ in components:
        authored[i]=dict(id=i,type=typ,status="approved",title=i,description="Fixture.")
    authored[U]["relationships"]=[dict(type="involves",target=ACT)]
    authored[A]["relationships"]=[dict(type="allocated_to",target=K),dict(type="addresses",target=U)]
    authored[C]=dict(id=C,type="requirement",status="approved",title=C,description="Fixture.")
    set_graph(normal,authored)
    facts=normal["coverage"]["requirements"]
    facts.append(dict(facts[-1],requirement_id=C,descendant_coverage=ratio(0,0)))
    masks={A:1,B:0,C:0}
    normal["coverage"]["global"]=aggregate({r["requirement_id"]:r for r in facts},masks,dict.fromkeys(masks,"approved"))
    normal["traceability_facts"].append(dict(requirement_id=C,method_mask=0,verifies=[]))
    for row in normal["coverage_policy"]:
        row.update(severity="error",origin="status")
    normal["coverage_policy"].append(dict(normal["coverage_policy"][0],requirement_id=C,outcome="violated"))
    settings=next(r for r in normal["settings"] if r["rule"]==RULE)
    settings["settings"]=[dict(settings["settings"][0],severity="error",origin="status",bypass_context=True)]
    result=next(r for r in normal["results"] if r["rule"]==RULE)
    result["summary"]["violated"]=1
    result["violations_by_severity"]["error"]=1
    normal["evaluation"].update(status="invalid",exit_code=1,policy_compliance="non_compliant")
    normal["evaluation"]["summary"].update(artifacts=len(authored),errors=1,waived=1)
    waived=dict(active["diagnostics"][0],severity="error")
    violation={k:v for k,v in waived.items() if k!="rationale"}
    violation.update(severity="error",artifact_id=C,identity=dict(rule=RULE,artifact=C),outcome="violated")
    # Both are severity error. The fixture ranks the unwaived error ahead of the waiver.
    bind_selection(normal,[waived,violation],1)
    normal["diagnostic_scope"][0]["fact"]=dict(availability="established",kind="lifecycle_policy",
        origin="same_run_policy_adjudicator",candidate=dict(rule=RULE,artifact=C),
        context_key="approved",original_lifecycle="approved")
    full_receipt=deepcopy((normal["diagnostics"],normal["diagnostic_scope"],normal["evaluation"]["restitution"]))
    check("normalized-input-2",normal)

    empty=deepcopy(normal)
    set_graph(empty,{})
    empty.update(waivers=[],waiver_usage=[],traceability_facts=[],coverage_policy=[],
                 coverage={"global":None,"requirements":[]})
    empty["coverage"]["global"]=aggregate({}, {}, {})
    empty["evaluation"].update(status="success",exit_code=0,policy_compliance="compliant")
    empty["evaluation"]["summary"].update(artifacts=0,files=0,errors=0,waived=0)
    for row in empty["results"]:
        row["summary"]=dict.fromkeys(row["summary"],0)
        row["violations_by_severity"]=dict.fromkeys(row["violations_by_severity"],0)
    empty_receipt=bind_selection(empty,[],0)
    diagnostic=deepcopy(normal)
    invalid=dict(code="YAML_INVALID",severity="error",message="Malformed YAML.",
                 artifact_id=None,location=dict(source="demo",path="docs/bad.yaml"),related_locations=[],
                 related_location_count=0,details_complete=True)
    diagnostic.update(mode="diagnostic_only",graph=None,results=None,coverage=None,
                      coverage_policy=None,traceability_facts=None)
    diagnostic["evaluation"].update(integrity="invalid",graph_available=False,evaluation_complete=False,
                                    policy_compliance="not_evaluated")
    diagnostic["evaluation"]["summary"].update(artifacts=0,waived=0)
    diagnostic["waivers"].append(dict(rule=RULE,artifact=C,rationale="Synthetic incomplete vector."))
    diagnostic["waiver_usage"].append(dict(key=dict(rule=RULE,artifact=C),usage="unknown",unused_reason=None))
    retained={canonical(diagnostic["waiver_usage"][0]["key"])}
    diagnostic_receipt=bind_selection(diagnostic,[invalid],1)
    states=[(normal,full_receipt,set()),(empty,empty_receipt,set()),(diagnostic,diagnostic_receipt,retained)]
    return states,template,check,active

def bounded_units(check):
    n=100*1024*1024
    token="f"*64
    artifact=dict(path="data/"+token+".json",sha256=token,size=LIMIT,kind="assembly")
    fact=dict(assessed=True,direct_covered=True,eligible_test_count=n,missing_reason=None,
              descendant_coverage=ratio(n,n))
    policy=dict(outcome="waived",reason=None,severity="warning",origin="built_in",waiver_identity=n)
    widths=[]
    for lane,row in [
        ("records",dict(ordinal=n,slot=n,artifact=artifact)),
        ("requirement",dict(ordinal=n,fact=fact,policy=policy,method_mask=3)),
        ("verifies",dict(requirement=n,test=n,eligible=False)),
        ("allocates",dict(requirement=n,target=n)),
        ("scopes",dict(artifact=n,seed=n)),
        ("descendants",dict(parent=n,child=n)),
    ]:
        page=dict(schema_version="0.2",generation_id=token,kind="traceability",lane=lane,rows=[row])
        pointer=dict(lane=lane,first=key(lane,row),last=key(lane,row),path="trace/"+token+".json",
                     size=LIMIT,sha256=token)
        index=dict(schema_version="0.2",generation_id=token,kind="traceability-index",
                   partitions=[pointer],children=[])
        check("portal-data-0.2",page)
        check("portal-data-0.2",index)
        check("portal-data-0.2",dict(index,partitions=[dict(pointer,size=LIMIT+1)]),False)
        widths.append((lane,len(canonical(page)),len(canonical(index))))
    assert all(max(a,b)<2048 for _,a,b in widths)
    print("Maximum-count sample singleton shard / pointer-page bytes:",widths)

def run():
    states,template,check,active=cases()
    bounded_units(check)
    for normal,receipt,retained in states:
        check("normalized-input-2",normal)
        read_stage(*package(make_proof(template,normal),normal),normal,receipt,retained,check,authorized=template["input"])
    normal,receipt,retained=states[0]
    proof=make_proof(template,normal)
    def refusals(patches, proof_level=False):
        for name,mutation in patches:
            p=deepcopy(proof)
            if proof_level:
                mutation(p["input"])
            def patch(key,value):
                if not proof_level and key==name:
                    mutation(value)
            try:
                read_stage(*package(p,normal,patch),normal,receipt,retained,check,authorized=template["input"])
            except AssertionError:
                continue
            raise AssertionError("Contradiction survived rehashing: "+name)
    refusals([
        ("allocates:0",lambda d:d["rows"][0].update(target=0)),
        ("scopes:6",lambda d:d["rows"][0].update(seed=4)),
        ("descendants:0",lambda d:d["rows"][0].update(child=4)),
        ("root",lambda d:d["children"][-1].update(last=[8,8])),
        ("requirement:2",lambda d:d["rows"][0].update(method_mask=3)),
        ("waiver",lambda d:d["usage"][0].update(usage="unknown")),
        ("diagnostic:0",lambda d:d["records"][0]["record"].update(message="Substitution")),
    ])
    def reject(expected, operation):
        try:
            operation()
        except AssertionError as error:
            assert expected in str(error),(expected,str(error))
        else:
            raise AssertionError("Contradiction survived rehashing: "+expected)

    def verify(case, selected_receipt=receipt, *, proof=None, patch=lambda name,doc:None, manifest_patch=lambda m:None):
        proof=make_proof(template,case) if proof is None else proof
        manifest,files=package(proof,case,patch)
        manifest_patch(manifest)
        read_stage(manifest,files,case,selected_receipt,retained,check,authorized=template["input"])

    # Non-compliance can be nonblocking. Prove warning-only exit 0.
    warning=deepcopy(normal)
    warning["evaluation"].update(status="success",exit_code=0)
    warning["evaluation"]["summary"].update(errors=0,warnings=1)
    next(r for r in warning["settings"] if r["rule"]==RULE)["settings"][0]["severity"]="warning"
    for row in warning["coverage_policy"]:
        row["severity"]="warning"
    next(r for r in warning["results"] if r["rule"]==RULE)["violations_by_severity"].update(error=0,warning=1)
    diagnostic=warning["diagnostics"][0]
    diagnostic["severity"]="warning"
    warning["diagnostic_scope"][0]["record_sha256"]=digest(canonical(diagnostic))
    warning_receipt=(warning["diagnostics"],warning["diagnostic_scope"],receipt[2])
    verify(warning,warning_receipt)
    wrong_compliance=deepcopy(warning)
    wrong_compliance["evaluation"]["policy_compliance"]="compliant_with_waivers"
    check("normalized-input-2",wrong_compliance,False)
    reject("policy compliance",lambda:qualification(wrong_compliance,warning_receipt,retained))

    false_success=deepcopy(normal)
    false_success["evaluation"].update(status="success",exit_code=0)
    check("normalized-input-2",false_success,False)
    check("identities-2",make_proof(template,false_success),False)
    reject("terminal outcome",lambda:qualification(false_success,receipt,retained))

    dropped_blocking=deepcopy(false_success)
    dropped_blocking["evaluation"].update(policy_compliance="compliant_with_waivers")
    dropped_blocking["evaluation"]["summary"]["errors"]=0
    dropped_blocking["evaluation"]["restitution"]["diagnostic_counts"].update(detected=1,exported=0,omitted=1)
    dropped_blocking["diagnostics"],dropped_blocking["diagnostic_scope"]=[],[]
    fake_receipt=([],[],dropped_blocking["evaluation"]["restitution"])
    # The producer, selected-prefix receipt, proof, manifest and stage hashes
    # agree, but a surviving authoritative error outcome still blocks success.
    check("normalized-input-2",dropped_blocking)
    reject("policy severity vs summary",lambda:verify(dropped_blocking,fake_receipt))

    reject("manifest generator_version",lambda:verify(normal,manifest_patch=lambda m:m.update(generator_version="99.0.0")))
    changed_proof=make_proof(template,normal)
    changed_proof["input"]["generator_version"]="99.0.0"
    reject("manifest generator_version",lambda:verify(normal,proof=changed_proof))
    reject("manifest ownership",lambda:verify(normal,manifest_patch=lambda m:m["ownership"].update(
        project_id="87654321-0000-4000-8000-000000000001")))

    unavailable=deepcopy(normal)
    unavailable["diagnostic_scope"][0]["fact"]={"availability":"unavailable"}
    verify(unavailable,(unavailable["diagnostics"],unavailable["diagnostic_scope"],receipt[2]))

    wrong_lifecycle=deepcopy(normal)
    wrong_lifecycle["diagnostic_scope"][0]["fact"].update(context_key="draft",original_lifecycle="draft")
    wrong_receipt=(wrong_lifecycle["diagnostics"],wrong_lifecycle["diagnostic_scope"],receipt[2])
    reject("graph lifecycle context",lambda:verify(wrong_lifecycle,wrong_receipt))
    wrong_buckets=deepcopy(normal)
    next(r for r in wrong_buckets["results"] if r["rule"]==RULE)["violations_by_severity"].update(error=0,warning=1)
    reject("coverage severity buckets",lambda:verify(wrong_buckets))

    def patch_locator(name,doc):
        if name=="records:0":
            doc["rows"][0]["artifact"]["kind"]="assembly"
    reject("locator kind",lambda:verify(normal,patch=patch_locator))
    def reverse_pointers(name,doc,*, wanted, field):
        if name==wanted:
            doc[field].reverse()
    reject("pointer order",lambda:verify(normal,patch=lambda n,d:reverse_pointers(n,d,wanted="root",field="children")))
    reject("pointer order",lambda:verify(normal,patch=lambda n,d:reverse_pointers(n,d,wanted="scopes",field="partitions")))

    # Equivalent locator-unit vector. Upstream authentication/reassembly supplies
    # its outer kind independently of the already decoded one-row artifact payload.
    # No large or artificial split payload is needed to exercise this join.
    one={"kind":"artifact","records":[normal["graph"]["artifacts"][0]]}
    for actual_kind in ("artifact","assembly"):
        locator={"kind":actual_kind}
        assert resolve_locator(locator,0,(actual_kind,one))==one["records"][0]
        other="assembly" if actual_kind=="artifact" else "artifact"
        reject("locator kind",lambda:resolve_locator(dict(kind=other),0,(actual_kind,one)))
    print("Round 3 semantic, manifest, locator and pointer-order contradictions refused")
    def substituted_prefix(source):
        source["diagnostics"][0].update(artifact_id=B,identity=dict(rule=RULE,artifact=B))
        source["diagnostic_scope"][0]["record_sha256"]=digest(canonical(source["diagnostics"][0]))
    counts=lambda d:d["facts"]["validation"]["restitution"]["diagnostic_counts"]
    refusals([
        ("incomplete",lambda d:d["facts"]["validation"].update(evaluation_complete=False)),
        ("unknown",lambda d:d["waiver_usage"][0].update(usage="unknown")),
        ("detected",lambda d:counts(d).update(detected=3)),
        ("exported",lambda d:counts(d).update(exported=0)),
        ("omitted",lambda d:counts(d).update(omitted=0)),
        ("wrong selected prefix",substituted_prefix),
        ("contradictory retained fact",lambda d:d["diagnostic_scope"][0]["fact"].update(
            availability="established",candidate=dict(rule=RULE,artifact=B),kind="lifecycle_policy",
            origin="same_run_policy_adjudicator",context_key="approved",
            original_lifecycle="approved")),
    ],proof_level=True)
    incomplete, selected, matched=states[-1]
    for usage,reason in [("unused","artifact_missing"),("used",None)]:
        bogus=deepcopy(incomplete)
        bogus["waiver_usage"][-1].update(usage=usage,unused_reason=reason)
        try:
            read_stage(*package(make_proof(template,bogus),bogus),incomplete,selected,matched,check,authorized=template["input"])
        except AssertionError:
            pass
        else:
            raise AssertionError("Incomplete waiver fabricated a definitive outcome")
    # Exercise arithmetic independently even if the alleged producer receipt is changed.
    for field in ("detected","exported","omitted"):
        forged=deepcopy(normal)
        restitution=forged["evaluation"]["restitution"]
        restitution["diagnostic_counts"][field]+=1
        try:
            qualification(forged,(receipt[0],receipt[1],restitution),retained)
        except AssertionError:
            pass
        else:
            raise AssertionError("Diagnostic arithmetic admitted changed "+field)
    # Recovery retains completed evaluation facts but suppresses graph and M4 projections.
    recovery=deepcopy(active)
    diag=dict(code="INTERNAL_FAILURE",severity="error",message="Report restitution failed.",artifact_id=None,
              location=None,related_locations=[],details_complete=True,related_location_count=0)
    recovery.update(status="failure",graph=None,coverage=None,coverage_policy=None,diagnostics=[diag],
        policy_compliance="non_compliant", diagnostics_complete=False,
        diagnostic_counts=dict(detected=3,exported=1,omitted=2))
    recovery["summary"]=dict(normal["evaluation"]["summary"],errors=2)
    check("report-0.3",recovery)
    recovery_handoff=deepcopy(normal)
    recovery_handoff.update(graph=None,coverage=None,coverage_policy=None,traceability_facts=None)
    recovery_handoff["evaluation"].update(status="failure",exit_code=2,graph_available=False)
    check("normalized-input-2",recovery_handoff,False)
    check("identities-2",make_proof(template,recovery_handoff),False)
    print("Three proof/stage modes reconstructed; 16 rehashed and three arithmetic contradictions refused; recovery kept outside portal")
    return package(proof,normal)

if __name__=="__main__":
    run()
