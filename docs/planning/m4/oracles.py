"""Offline executable shape and semantic review vectors. No product imports."""
from copy import deepcopy
from hashlib import sha256
import json
import re
import unicodedata
from urllib.parse import quote, urlsplit

from jsonschema import Draft202012Validator
from referencing import Registry, Resource
import yaml

from contracts import HERE, ROOT, RULE, URI, generate, read

M3 = ROOT / "docs/planning/m3-implementation"
F = M3 / "fixtures"
E = M3 / "evidence"
SCHEMAS = sorted((HERE / "schemas").glob("*.json"))
RELEASED = sorted((ROOT / "schemas").glob("*.json"))
APPROVED = "approved"
DEVICE = re.compile(r"(?:CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:COM|LPT)[1-9¹²³])", re.I | re.ASCII)
ESCAPE = re.compile(r"%([a-fA-F0-9]{2})")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def valid_ref(path, selector=None):
    if selector is not None and (not selector.strip() or any(
        unicodedata.category(c) in {"Cc", "Cs", "Zl", "Zp"} for c in selector
    )):
        return False
    for part in path.split("/"):
        if (not part or part.endswith((" ", ".")) or part.lower() == ".git"
            or DEVICE.fullmatch(part.split(".", 1)[0].rstrip(" "))
            or any(c in '\\:[]?<>|"*' or unicodedata.category(c) in {"Cc", "Cs"} for c in part)):
            return False
        # Decode escape bytes for safety only. Preserve invalid/non-escape percent spellings.
        if any(int(h, 16) in {*range(0x20), 0x7f, 0x25, 0x2f, 0x5c} for h in ESCAPE.findall(part)):
            return False
        decoded = ESCAPE.sub(lambda m: chr(int(m[1], 16)), part)
        if decoded.lower() in {".", "..", ".git"}:
            return False
        escaped_sequences = re.findall(r"(?:%[a-fA-F0-9]{2})+", part)
        for seq in escaped_sequences:
            try:
                decoded_text = bytes.fromhex(seq.replace("%", "")).decode("utf-8")
            except UnicodeDecodeError:
                # A lone C1 escape also denotes an unsafe control byte.
                if any(0x80 <= int(h, 16) <= 0x9f for h in ESCAPE.findall(seq)):
                    return False
            else:
                if any(unicodedata.category(c) == "Cc" for c in decoded_text):
                    return False
    return True


def source_link(template, path, source, full_head):
    if template is None:
        return None
    pattern = re.compile(r"\{([a-z]+)\}")
    names = set(pattern.findall(template))
    assert {"revision","path"} <= names <= {"source","revision","path"}
    raw = urlsplit(template)
    placements = [raw.path, *(part.partition("=")[2] for part in raw.query.split("&"))]
    assert sum(len(pattern.findall(part)) for part in placements) == len(pattern.findall(template))
    values = dict(source=quote(source,safe=""),revision=quote(full_head,safe=""),path=quote(path,safe="/"))
    href = pattern.sub(lambda m: values[m[1]],template)
    split = urlsplit(href)
    assert split.scheme in {"http","https"} and split.hostname and split.username is None and split.password is None
    assert (raw.scheme,raw.netloc)==(split.scheme,split.netloc)
    assert not re.search(r"[\\\x00-\x20\x7f]|%(?:[01][0-9a-f]|7f|5c)",href,re.I)
    return href


def envelope_oracle(raw, markdown, validator):
    # This fixture seam checks precedence, with a preclassified safe parsing failure
    # for duplicate keys. Candidate verification exercises the released safe parser.
    if markdown:
        if not raw.startswith("---\n") or "\n---\n" not in raw[4:]:
            return "MARKDOWN_INVALID"
        raw=raw[4:].split("\n---\n",1)[0]
    try:
        doc=yaml.safe_load(raw)
    except yaml.YAMLError:
        return "YAML_INVALID"
    if markdown and (not isinstance(doc,dict) or not isinstance(doc.get("artifacts"),list)
                     or len(doc["artifacts"])!=1 or not isinstance(doc["artifacts"][0],dict)):
        return "MARKDOWN_INVALID"
    if not isinstance(doc,dict) or not isinstance(doc.get("schema_version"),str):
        return "ARTIFACT_SCHEMA_INVALID"
    v=doc["schema_version"]
    if v not in {"0.1","0.2"}:
        return "ARTIFACT_VERSION_UNSUPPORTED"
    return "admitted" if validator(v,doc) else "ARTIFACT_SCHEMA_INVALID"


def ratio(covered, assessed):
    if not assessed:
        return dict(state="not_applicable", covered=0, assessed=0, percent=None)
    quotient, remainder = divmod(10_000 * covered, assessed)
    rounded = quotient + (2 * remainder >= assessed)
    return dict(state="applicable", covered=covered, assessed=assessed, percent=f"{rounded//100}.{rounded%100:02d}")


def aggregate(facts, masks, statuses):
    ids = {i for i in facts if facts[i]["assessed"]}
    counts = dict.fromkeys(("manual_only", "automated_only", "both", "uncovered"), 0)
    missing = dict.fromkeys(("no_test_links", "ineligible_only"), 0)
    for i in ids:
        counts[{0: "uncovered", 1: "manual_only", 2: "automated_only", 3: "both"}[masks[i]]] += 1
        if facts[i]["missing_reason"]:
            missing[facts[i]["missing_reason"]] += 1
    return dict(**ratio(len(ids)-counts["uncovered"], len(ids)), uncovered=counts["uncovered"],
                excluded={s: sum(x == s for x in statuses.values()) for s in ("draft","in_review","obsolete")},
                missing=missing, methods=counts)


def index(rows, name):
    keys = [x[name] for x in rows]
    assert keys == sorted(set(keys))
    return dict(zip(keys, rows, strict=True))


def semantic(snapshot, records):
    """Independent fixture oracle trustworthy only for the represented input states."""
    facts = index(snapshot["coverage"]["requirements"], "requirement_id")
    ledger = index(snapshot["coverage_policy"], "requirement_id")
    traces = index(snapshot["traceability_facts"], "requirement_id")
    req = {key: r["status"] for key, r in records.items() if r["type"] == "requirement"}
    tests = {key: r for key, r in records.items() if r["type"] == "test_case"}
    assert facts.keys() == ledger.keys() == traces.keys() == req.keys()
    test_context = any(t["status"] != "obsolete" for t in tests.values())
    settings, = next(s["settings"] for s in snapshot["settings"] if s["rule"] == RULE)
    usage = {w["key"]["artifact"]: w for w in snapshot["waiver_usage"] if w["key"]["rule"] == RULE}
    declarations = [w["artifact"] for w in snapshot["waivers"] if w["rule"] == RULE]
    assert declarations == sorted(set(declarations))
    assert list(usage) == declarations
    masks = {}
    derived = {i: set() for i in req}
    for child in req:
        for edge in records[child].get("relationships", []):
            if edge["type"] == "derives_from":
                derived[edge["target"]].add(child)
    for key in facts:
        expected = [dict(test_id=i, eligible=test["status"]==APPROVED) for i,test in sorted(tests.items())
                    if {"type": "verifies", "target": key} in test.get("relationships", [])]
        assert traces[key]["verifies"] == expected
        eligible = [tests[e["test_id"]]["method"] for e in expected if e["eligible"]]
        masks[key] = ("manual" in eligible) + 2 * ("automated" in eligible)
        assert traces[key]["method_mask"] == masks[key]
        reachable = set()
        todo = list(derived[key])
        while todo:
            child = todo.pop()
            if child not in reachable:
                reachable.add(child)
                todo.extend(derived[child])
        reached = {i for i in reachable if req[i] == APPROVED}
        covered = {e["target"] for t in tests.values() if t["status"] == APPROVED
                   for e in t.get("relationships", []) if e["type"] == "verifies"}
        assessed = req[key] == APPROVED
        missing = ("ineligible_only" if expected else "no_test_links") if assessed and not eligible else None
        assert facts[key] == dict(requirement_id=key, assessed=assessed, direct_covered=bool(eligible),
            eligible_test_count=len(eligible), missing_reason=missing,
            descendant_coverage=ratio(len(reached & covered), len(reached)))
        row = ledger[key]
        severity, origin = settings["severity"], settings["origin"]
        reason = None
        if not assessed:
            outcome, reason, severity, origin = "not_applicable", "intrinsic", None, None
        elif settings["severity"] == "off":
            outcome = "disabled"
        elif not test_context and not settings["bypass_context"]:
            outcome, reason = "not_applicable", "context"
        elif eligible:
            outcome = "passed"
        else:
            outcome = "waived" if key in usage else "violated"
        identity = dict(rule=RULE, artifact=key) if outcome == "waived" else None
        assert row == dict(requirement_id=key, outcome=outcome, reason=reason,
                           severity=severity, origin=origin, waiver_identity=identity)
    for key, row in usage.items():
        outcome = ledger.get(key, {}).get("outcome")
        assert row["usage"] == ("used" if outcome == "waived" else "unused")
        assert row["unused_reason"] == {None:"artifact_missing", "not_applicable":"rule_not_applicable",
            "disabled":"rule_disabled", "passed":"violation_absent", "waived":None}[outcome]
    assert snapshot["coverage"]["global"] == aggregate(facts, masks, req)
    outcomes = next(r["summary"] for r in snapshot["results"] if r["rule"] == RULE)
    assert outcomes == {name: sum(row["outcome"] == name for row in ledger.values()) for name in outcomes}


def exercise():
    old_docs = [read(path) for path in RELEASED + [M3 / "schemas/build-result-0.1.schema.json"]]
    docs = [read(path) for path in SCHEMAS] + list(generate().values())
    registry = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in old_docs + docs)
    for s in docs:
        Draft202012Validator.check_schema(s)
    lookup = {s["$id"].split("/")[-1].removesuffix(".schema.json"): s["$id"] for s in docs}
    count = [0,0]
    def check(name, value, valid=True, *, legacy=False):
        ident = ("https://reqspindle.invalid/planning/m3/" + name + ".schema.json") if legacy else lookup[name]
        result = Draft202012Validator({"$ref": ident},registry=registry).is_valid(value)
        if result != valid:
            errors = list(Draft202012Validator({"$ref": ident},registry=registry).iter_errors(value))
            raise AssertionError((name, valid, [(list(e.path),e.message[:130],
                [(list(c.path),c.message[:130]) for c in e.context[:5]]) for e in errors[:2]]))
        count[0 if valid else 1] += 1
    for case in read(HERE / "fixtures/contracts.json"):
        assert Draft202012Validator({"$ref":case["schema"]},registry=registry).is_valid(case["document"]) == case["valid"], case["name"]
        count[0 if case["valid"] else 1] += 1
    rules = read(E / "rules-first.json")
    legacy_policy = read(E / "approved-policies-first.json")
    old_normal = read(F / "normalized-input-1.valid.json")
    normal = deepcopy(old_normal)
    approved = dict(status=APPROVED, severity="warning", origin="built_in", bypass_context=False)
    new_entry = dict(next(r for r in rules["rules"] if r["code"] == "REQUIREMENT_WITHOUT_ORIGIN"),
                     code=RULE, title="Requirement without test coverage", defaults=[approved],
                     description="An approved requirement lacks an approved directly verifying test.",
                     intrinsic_applicability="Approved requirements only.",
                     contextual_activation="At least one non-obsolete test in the complete project.")
    rules["rules_version"] = "0.2"
    rules["rules"] = sorted([*rules["rules"], new_entry],key=lambda r:r["code"])
    check("rules-0.2",rules)
    check("rules-0.2",dict(rules,rules=rules["rules"][:-1]),False)
    setting = dict(rule=RULE, intrinsic_applicability=new_entry["intrinsic_applicability"],
                   contextual_activation=new_entry["contextual_activation"],settings=[approved])
    policies = dict(legacy_policy,policies_version="0.2",
        effective_policies=sorted([*legacy_policy["effective_policies"],setting],key=lambda r:r["rule"]))
    check("policies-0.2",policies)
    check("policies-0.2",dict(policies,effective_policies=legacy_policy["effective_policies"]),False)
    wafer = dict(rule=RULE, artifact="DEMO-REQ-002")
    declaration = dict(wafer,rationale="Synthetic acceptance vector.")
    for name in ("config-0.2","project-config-0.3"):
        doc = read(F/"project-config-0.3.valid.json")
        doc["portal"]={}
        if name=="config-0.2":
            doc["config_version"]="0.2"
            del doc["portal"]
        check(name,doc)
        doc.update(policies={RULE:{"severity":"error","by_status":{"draft":"info"}}},waivers=[declaration])
        check(name,doc)
        check(name,dict(doc,waivers=[dict(declaration,artifact="DEMO-TST-001")]),False)
    build = read(F / "build-result-0.1.valid.json")
    check("build-result-0.1",build,legacy=True)
    check("build-result-0.2",dict(build,build_version="0.2"))
    check("build-result-0.2",build,False)
    check("normalized-input-1",old_normal,legacy=True)
    # The released envelope fields stay intact. The proof fixture uses the same released options and facts.
    normal.update(input_version=2,catalogue=rules["rules"],coverage=None,coverage_policy=None,traceability_facts=None)
    if normal["graph"] is None:
        check("normalized-input-2",normal)
    report = read(E / "approved-validate-first.json")
    rejected = dict(report, report_version="0.3", status="invalid", integrity="invalid", graph=None,
                    evaluation_complete=False, policy_compliance="not_evaluated", policy_results=None,
                    effective_policies=policies["effective_policies"], coverage=None,coverage_policy=None)
    rejected["summary"] = dict(rejected["summary"],errors=1)
    check("report-0.3",rejected)
    check("report-0.3",dict(rejected,coverage_policy=[]),False)
    older = read(F / "identities-1.valid.json")
    check("identities-1",older,legacy=True)
    check("identities-2",older)
    old_portal = read(F / "portal-data-0.1.valid.json")
    check("portal-data-0.1",old_portal,legacy=True)
    check("portal-data-0.2",dict(old_portal,schema_version="0.2",global_coverage=None,traceability_index=None))
    check("portal-data-0.2",old_portal,False)

    ids = ["DEMO-REQ-001","DEMO-REQ-002","DEMO-TST-001"]
    a,b,t = ids
    req = lambda i,**kw: dict(id=i,type="requirement",title="Requirement "+i,status=APPROVED,description="Fixture.",**kw)
    test = dict(id=t,type="test_case",title='Quoted "test" Ω',status=APPROVED,method="manual",level="unit",
        description="Fixture.",steps=["Inspect."],expected=["Exact."],relationships=[dict(type="verifies",target=a)],
        implementation_refs=[dict(path="tests/a #25%.py",selector="opaque [x]")]*2)
    raw = yaml.safe_dump(dict(schema_version="0.2",artifacts=[test]),allow_unicode=True)
    yaml_bundle = yaml.safe_load(raw)
    markdown = "---\n"+raw+"---\n# Inert narrative\n"
    check("artifacts-0.2", yaml_bundle)
    check("artifacts-0.2",yaml.safe_load(markdown.split("---\n")[1]))
    check("artifacts-0.2",dict(yaml_bundle,schema_version="0.1"),False)
    records={a:req(a),b:req(b,relationships=[dict(type="derives_from",target=a)]),t:test}
    loc = dict(source="demo",path="docs/mixed.yaml")
    graph = dict(artifacts=[dict(location=loc,record=r) for r in records.values()],
                 incoming={a:[dict(source_id=b,edge_index=0),dict(source_id=t,edge_index=0)]})
    graph["incoming"][a]=[dict(source=i,edge_index=0) for i in [b,t]]
    r_a=dict(requirement_id=a,assessed=True,direct_covered=True,eligible_test_count=1,
             missing_reason=None,descendant_coverage=ratio(0,1))
    r_b=dict(requirement_id=b,assessed=True,direct_covered=False,eligible_test_count=0,
             missing_reason="no_test_links",descendant_coverage=ratio(0,0))
    ledger=[dict(requirement_id=i,outcome=o,reason=None,severity="warning",origin="built_in",waiver_identity=w)
            for i,o,w in [(a,"passed",None),(b,"waived",wafer)]]
    masks={a:1,b:0}
    coverage=dict(global_=aggregate({a:r_a,b:r_b},masks,{a:APPROVED,b:APPROVED}),requirements=[r_a,r_b])
    coverage["global"]=coverage.pop("global_")
    facts=dict(coverage=coverage,coverage_policy=ledger,
               traceability_facts=[dict(requirement_id=a,method_mask=1,verifies=[dict(test_id=t,eligible=True)]),
                                   dict(requirement_id=b,method_mask=0,verifies=[])])
    result = dict(rule=RULE,unit="artifact",summary=dict(passed=1,violated=0,waived=1,not_applicable=0,disabled=0),
                  violations_by_severity=dict(error=0,warning=0,info=0))
    usage=[dict(key=wafer,usage="used",unused_reason=None)]
    normal.update(**facts,graph=graph,settings=policies["effective_policies"],waivers=[declaration],waiver_usage=usage,
                  results=sorted([*(old_normal["results"] or report["policy_results"]),result],key=lambda r:r["rule"]))
    normal["mode"]="engineering"
    normal["evaluation"].update(status="success",exit_code=0,integrity="valid",evaluation_complete=True,graph_available=True)
    normal["evaluation"]["summary"].update(artifacts=3)
    src=dict(key="demo",commit="a"*40,workspace="clean")
    waived_diagnostic=dict(code=RULE,severity="warning",message="Fixture waiver.",artifact_id=b,location=loc,
        related_locations=[],related_location_count=0,details_complete=True,identity=wafer,
        outcome="waived",rationale=declaration["rationale"])
    normal["provenance"].update(project="Example",cleanliness="clean",sources=[src])
    normal["evaluation"]["summary"].update(artifacts=3,files=2,errors=0,warnings=0,infos=0,waived=1)
    normal["evaluation"].update(policy_compliance="compliant_with_waivers",
        restitution=dict(diagnostics_complete=True,diagnostic_counts=dict(detected=1,exported=0,omitted=1)))
    normal["diagnostics"],normal["diagnostic_scope"]=[],[]
    for row in normal["results"]:
        if row["rule"]!=RULE:
            row["summary"]=dict.fromkeys(row["summary"],0)
            row["violations_by_severity"]=dict.fromkeys(row["violations_by_severity"],0)
    active=dict(report,report_version="0.3",project="Example",sources=[src],status="success",
        integrity="valid",evaluation_complete=True,policy_compliance="compliant_with_waivers",
        summary=normal["evaluation"]["summary"],diagnostics=[waived_diagnostic],diagnostics_complete=True,
        diagnostic_counts=dict(detected=1,exported=1,omitted=0),graph=graph,
        effective_policies=normal["settings"],waivers=normal["waivers"],policy_results=normal["results"],
        coverage=coverage,coverage_policy=ledger)
    check("report-0.3",active)
    check("build-result-0.2",dict(build,build_version="0.2",
        diagnostics=dict(build["diagnostics"],engineering=[waived_diagnostic])))
    check("normalized-input-2",normal)
    semantic(normal,records)
    for mutate in (
        lambda z:z["traceability_facts"][0].update(method_mask=2),
        lambda z:z["traceability_facts"][0]["verifies"][0].update(eligible=False),
        lambda z:z["traceability_facts"][0]["verifies"][0].update(test_id="DEMO-TST-002"),
        lambda z:z["coverage"]["global"].update(percent="50.01"),
        lambda z:z["coverage_policy"][1]["waiver_identity"].update(artifact=a),
    ):
        altered=deepcopy(normal)
        mutate(altered)
        check("normalized-input-2",altered)
        try:
            semantic(altered,records)
        except AssertionError:
            pass
        else:
            raise AssertionError("semantic contradiction accepted")
    raw_portal = read(F/"portal-semantic-proof.json")["preimage"]
    if "input" not in raw_portal:
        raw_portal = {"domain":"reqspindle-generation-v1","input":raw_portal}
    check("identities-1",raw_portal,legacy=True)
    new_proof = deepcopy(raw_portal)
    new_proof["domain"]="reqspindle-generation-v2"
    new_proof["input"].update({field:normal[field] for field in [
        "mode","graph","catalogue","settings","waivers","results","diagnostics","diagnostic_scope","waiver_usage",
        "coverage","coverage_policy","traceability_facts"]})
    check("identities-2",new_proof)
    check("identities-2",raw_portal,False)
    check("identities-1",new_proof,False,legacy=True)
    proof_hash=sha256(canonical(new_proof)).hexdigest()
    shard=dict(schema_version="0.2",generation_id=proof_hash,kind="traceability",lane="requirement",
               rows=[dict(fact=f,policy=p,method_mask=masks[f["requirement_id"]]) for f,p in zip(coverage["requirements"],ledger,strict=True)])
    edge=dict(shard,lane="verifies",rows=[dict(requirement_id=a,test_id=t,eligible=True)])
    waiver_shard=dict(schema_version="0.2",generation_id=proof_hash,kind="waiver",
                      declarations=[declaration],usage=usage)
    for value in (shard,edge,waiver_shard):
        check("portal-data-0.2",value)
    meta=dict(old_portal["facts"],validation=normal["evaluation"],provenance=normal["provenance"],diagnostics_visible=0)
    new_proof["input"]["facts"]=meta
    proof_hash=sha256(canonical(new_proof)).hexdigest()
    for value in (shard,edge,waiver_shard):
        value["generation_id"]=proof_hash
    raw_stage=[canonical(v) for v in (shard,edge,waiver_shard)]
    receipt=[(len(v),sha256(v).hexdigest()) for v in raw_stage]
    def reconstruct(parts, expected_receipt):
        assert [(len(v),sha256(v).hexdigest()) for v in parts]==expected_receipt
        req_part,edges,waivers=map(json.loads,parts)
        assert all(p["generation_id"]==proof_hash for p in (req_part,edges,waivers))
        meaning=new_proof["input"]
        assert [r["fact"] for r in req_part["rows"]]==meaning["coverage"]["requirements"]
        assert [r["policy"] for r in req_part["rows"]]==meaning["coverage_policy"]
        assert [r["method_mask"] for r in req_part["rows"]]==[r["method_mask"] for r in meaning["traceability_facts"]]
        assert edges["rows"]==[dict(e,requirement_id=r["requirement_id"]) for r in meaning["traceability_facts"] for e in r["verifies"]]
        assert waivers["declarations"]==meaning["waivers"] and waivers["usage"]==meaning["waiver_usage"]
        for field in ("coverage","coverage_policy","traceability_facts","waiver_usage","diagnostic_scope"):
            assert meaning[field]==normal[field]
        assert meaning["facts"]["validation"]["restitution"]==normal["evaluation"]["restitution"]
    reconstruct(raw_stage,receipt)
    for i,mutate in [
        (0,lambda v:v.update(generation_id="3"*64)),
        (0,lambda v:v["rows"][0].update(method_mask=2)),
        (1,lambda v:v["rows"][0].update(eligible=False)),
        (2,lambda v:v["usage"][0].update(unused_reason="rule_disabled")),
    ]:
        broken=list(raw_stage)
        doc=json.loads(broken[i])
        mutate(doc)
        broken[i]=canonical(doc)
        try:
            reconstruct(broken,[(len(v),sha256(v).hexdigest()) for v in broken])
        except AssertionError:
            pass
        else:
            raise AssertionError("altered stage accepted with matching digests")
    check("identities-2",new_proof)
    rejected=dict(rejected,coverage=coverage,coverage_policy=ledger)
    check("report-0.3",rejected,False)
    for outcome in ("passed","waived","violated","disabled"):
        bad=dict(ledger[1] if outcome=="waived" else ledger[0],outcome=outcome,severity="off")
        altered=dict(normal,coverage_policy=[bad,*ledger[1:]])
        check("normalized-input-2",altered,False)
    check("normalized-input-2",dict(normal,coverage_policy=None),False)
    check("normalized-input-2",dict(normal,coverage=None),False)
    export=deepcopy(read(HERE/"fixtures/contracts.json")[0]["document"])
    export.update(project=normal["provenance"]["project"] or "Example",global_coverage=coverage["global"],scoped_coverage=coverage["global"],
        requirements=[dict(id=a,title=records[a]["title"],status=APPROVED,assessed=True,direct_covered=True,
            descendant_coverage=r_a["descendant_coverage"],target_count=1,targets=[
                {k:test[k] for k in ("id","title","status","type","method","level")} | {"eligible":True}]),
            dict(id=b,title=records[b]["title"],status=APPROVED,assessed=True,direct_covered=False,
                descendant_coverage=r_b["descendant_coverage"],target_count=0,targets=[])])
    check("traceability-0.1",export)
    check("traceability-0.1",dict(export,scope=dict(export["scope"],id=a)),False)
    bad=deepcopy(export)
    bad["requirements"][0]["target_count"]=0
    check("traceability-0.1",bad,False)
    def matrix_semantics(doc):
        assert doc["requirements"]==export["requirements"]
        assert doc["global_coverage"]==coverage["global"]
        assert doc["scoped_coverage"]==coverage["global"]
        assert doc["scope"]==export["scope"]
    matrix_semantics(export)
    for mutate in [
        lambda doc:doc["requirements"][0].update(target_count=2),
        lambda doc:doc["requirements"][0]["targets"][0].update(id="DEMO-TST-002"),
        lambda doc:doc["scoped_coverage"].update(covered=2,percent="100.00"),
        lambda doc:doc["requirements"][0]["descendant_coverage"].update(covered=2),
    ]:
        changed=deepcopy(export)
        mutate(changed)
        check("traceability-0.1",changed)
        try:
            matrix_semantics(changed)
        except AssertionError:
            pass
        else:
            raise AssertionError("matrix lost graph fidelity")
    empty_cov=read(HERE/"fixtures/contracts.json")[0]["document"]["global_coverage"]
    check("facts",dict(coverage=None,coverage_policy=[]),False)
    check("facts",dict(coverage={"global":empty_cov,"requirements":[]},coverage_policy=None),False)
    hygiene=dict(schema_version="0.2",generation_id=proof_hash,kind="waiver",declarations=[declaration],
        usage=[dict(key=wafer,usage="unused",unused_reason="artifact_missing")])
    check("portal-data-0.2",hygiene)
    check("portal-data-0.2",dict(hygiene,usage=[dict(key=wafer,usage="unused",unused_reason="relationship_missing")]),False)
    unrelated=dict(rule="REQUIREMENT_WITHOUT_ORIGIN",artifact=a)
    check("portal-data-0.2",dict(hygiene,declarations=[dict(unrelated,rationale="Existing rule.")],
        usage=[dict(key=unrelated,usage="unused")]))
    check("portal-data-0.2",dict(hygiene,declarations=[dict(unrelated,rationale="Existing rule.")],
        usage=[dict(key=unrelated,usage="unused",unused_reason=None)]),False)
    def dispatcher(v,doc):
        url=lookup["artifacts-0.2"] if v=="0.2" else "https://reqspindle.invalid/schema/artifacts-0.1.schema.json"
        return Draft202012Validator({"$ref":url},registry=registry).is_valid(doc)
    for wire,is_md,code in [
        (raw,False,"admitted"),(markdown,True,"admitted"),
        ("schema_version: '9.9'\nartifacts: scalar\nextra: true",False,"ARTIFACT_VERSION_UNSUPPORTED"),
        ("schema_version: '0.2'\nartifacts: scalar",False,"ARTIFACT_SCHEMA_INVALID"),
        ("schema_version: 0.2\nartifacts: []",False,"ARTIFACT_SCHEMA_INVALID"),
        ("schema_version: '9.9'\nartifacts: [",False,"YAML_INVALID"),
        ("---\nschema_version: '9.9'\nartifacts: []\n---\n",True,"MARKDOWN_INVALID"),
    ]:
        assert envelope_oracle(wire,is_md,dispatcher)==code
    assert dispatcher("0.1",dict(schema_version="0.1",artifacts=[records[a],records[b]]))
    valid_paths=["tests/a #25%.py","résumé/%41.txt","literal/%F0%9F%9A%80.py","tests/percent%.py"]
    bad_paths=["/abs","a//x","a/../x","a/.GiT/x","a/%2egit/x","%2E%2e/x","a/%25/x","a/%2F/x",
               "a/%5C/x","a/%1F/x","a/%C2%85/x","a/%7F/x","a/COM¹.txt","a/NUL .py", "a?q","x\\y","a./x","a/<x"]
    assert all(valid_ref(p,"opaque [x]") for p in valid_paths)
    assert all(not valid_ref(p) for p in bad_paths)
    assert all(not valid_ref("a",s) for s in [" ","x\u2028y","x\n"])
    assert source_link("https://example.test/{source}/{revision}/{path}",test["implementation_refs"][0]["path"],"demo","a"*40).endswith("/tests/a%20%2325%25.py")
    assert source_link(None,"tests/a","demo","a"*40) is None
    for template in ("https://{source}.test/{revision}/{path}","https://u@x.test/{revision}/{path}",
                     "https://x.test/{revision}#{path}","https://x.test/static"):
        try:
            source_link(template,"tests/a","demo","a"*40)
        except AssertionError:
            pass
        else:
            raise AssertionError("unsafe source link admitted")

    print(f"{len(docs)} current schemas meta-validated; {count[0]} positive and {count[1]} negative shape assertions")
    print("13 semantic/stage mutations rejected; seven envelope precedence vectors and reference/source checks passed")
    return normal, new_proof, shard

if __name__=="__main__":
    exercise()
