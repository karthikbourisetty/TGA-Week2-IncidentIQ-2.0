#!/usr/bin/env python3
"""Offline, standard-library-only dataset validator. Exits nonzero on failure."""
import csv
import json
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path
from datetime import date, datetime, timezone

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
SOURCE_SHA = "57d9392313fb73e4b87b5cd5fe72b4d677da8e62"
SOURCE_FIELDS = ["incident_id","date","application","severity","root_cause","recovery_minutes"]

def require(condition, message):
    if not condition:
        raise ValueError(message)

def rows(path, fields):
    with (DATA / path).open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        require(reader.fieldnames == fields, f"Wrong columns: {path}")
        result = list(reader)
    require(all(all(isinstance(v,str) and v.strip() for v in row.values()) for row in result), f"Empty field: {path}")
    return result

def index(records, key, count=None):
    result = {row[key]: row for row in records}
    require(len(result) == len(records), f"Duplicate {key}")
    if count is not None:
        require(len(result) == count, f"Expected {count} entries for {key}; got {len(result)}")
    return result

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def validate():
    original = DATA / "synthetic_production_incidents.csv"
    data = original.read_bytes()
    blob = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
    require(blob == SOURCE_SHA, "Original CSV differs from the verified GitHub blob")
    incidents = index(rows("synthetic_production_incidents.csv",SOURCE_FIELDS),"incident_id",48)
    for i in incidents.values():
        date.fromisoformat(i["date"])
        require(i["severity"] in {"P1","P2","P3","P4"} and int(i["recovery_minutes"]) >= 0, f"Invalid incident: {i}")
    apps = index(rows("topology/applications.csv",["application_id","application","description","team_id"]),"application_id",5)
    components = index(rows("topology/components.csv",["component_id","name","kind","application_id"]),"component_id",10)
    teams = index(rows("topology/teams.csv",["team_id","name","responsibility"]),"team_id",5)
    causes = index(rows("topology/root_causes.csv",["root_cause_id","name"]),"root_cause_id",8)
    runbooks = index(rows("topology/runbooks.csv",["runbook_id","application_id","root_cause_id","component_id","team_id","title"]),"runbook_id",9)
    links = index(rows("topology/incident_links.csv",["incident_id","application_id","root_cause_id","component_id","team_id","rca_id","runbook_id"]),"incident_id",48)
    require(set(incidents)==set(links),"Incident/link ID mismatch")
    require({a["application"] for a in apps.values()}=={i["application"] for i in incidents.values()},"Application coverage mismatch")
    require({a["name"] for a in causes.values()}=={i["root_cause"] for i in incidents.values()},"Root cause coverage mismatch")
    for a in apps.values(): require(a["team_id"] in teams,f"Unknown application owner: {a}")
    for c in components.values(): require(c["application_id"] in apps,f"Unknown component owner: {c}")
    for rb in runbooks.values():
        require(rb["application_id"] in apps and rb["component_id"] in components and rb["root_cause_id"] in causes and rb["team_id"] in teams,f"Unknown runbook entity: {rb}")
        require(components[rb["component_id"]]["application_id"]==rb["application_id"] and apps[rb["application_id"]]["team_id"]==rb["team_id"],f"Runbook ownership mismatch: {rb}")
    pairs={(rb["application_id"],rb["root_cause_id"]) for rb in runbooks.values()}
    require(len(pairs)==9,"Runbook application/cause pairs must be unique")
    docs = index([json.loads(line) for line in (DATA/"document_metadata.jsonl").read_text().splitlines()],"document_id",108)
    counts = Counter(d["document_type"] for d in docs.values())
    require(counts=={"incident":48,"rca":48,"runbook":9,"policy":3},"Unexpected document counts")
    require({d["source"] for d in docs.values()}=={str(p.relative_to(ROOT)) for p in DATA.rglob("*.md")},"Metadata/Markdown file coverage mismatch")
    for did,d in docs.items():
        kind=d["document_type"]; folder={"incident":"incidents","rca":"rca","runbook":"runbooks","policy":"policies"}[kind]
        require(d["source"]==f"data/{folder}/{did}.md",f"Invalid document path: {did}")
        p=ROOT/d["source"]; body=p.read_text(encoding="utf-8")
        require(d["synthetic"] is True and "synthetic" in body.lower(),f"Missing synthetic disclosure: {did}")
        require(digest(p)==d["sha256"],f"Document checksum mismatch: {did}")
        require(did in body and d["title"] in body,f"Missing document ID/title: {did}")
        require(len(d["related_document_ids"])==len(set(d["related_document_ids"])),f"Duplicate document link: {did}")
        for ref in d["related_document_ids"]:
            require(ref in docs and ref in body,f"Broken or unmentioned reference: {did} -> {ref}")
        if kind in {"incident","rca"}:
            i=incidents[d["incident_id"]]; l=links[i["incident_id"]]
            for key in ("application_id","root_cause_id","component_id","team_id","runbook_id"):
                require(d[key]==l[key] and l[key] in body,f"Document/link mismatch: {did} {key}")
            require(d["application"]==i["application"] and d["incident_date"]==i["date"] and d["severity"]==i["severity"] and d["recovery_minutes"]==int(i["recovery_minutes"]),f"Original values changed: {did}")
            epoch=int(datetime.fromisoformat(i["date"]).replace(tzinfo=timezone.utc).timestamp())
            require(d["incident_date_epoch"]==epoch,f"Invalid epoch: {did}")
            for label,key in [("Incident ID","incident_id"),("Date","date"),("Application","application"),("Severity","severity"),("Recorded root cause","root_cause"),("Recovery minutes","recovery_minutes")]:
                require(f"- {label}: {i[key]}" in body.splitlines(),f"Original field missing/changed: {did} {key}")
        if kind=="runbook":
            require(did in runbooks,f"Unknown runbook: {did}")
            for k in ("application_id","root_cause_id","component_id","team_id","title"):
                require(d[k]==runbooks[did][k],f"Runbook metadata mismatch: {did} {k}")
    for iid,l in links.items():
        i=incidents[iid]
        require(l["application_id"] in apps and l["root_cause_id"] in causes and l["component_id"] in components and l["team_id"] in teams and l["runbook_id"] in runbooks,f"Broken incident link: {iid}")
        require(apps[l["application_id"]]["application"]==i["application"] and causes[l["root_cause_id"]]["name"]==i["root_cause"],f"Incident mapping changed: {iid}")
        require(l["rca_id"]=="RCA-"+iid and l["rca_id"] in docs and iid in docs,f"Missing RCA: {iid}")
        require(docs[iid]["document_type"]=="incident" and docs[l["rca_id"]]["document_type"]=="rca",f"Wrong document type: {iid}")
        require({l["rca_id"],l["runbook_id"]}==set(docs[iid]["related_document_ids"]),f"Incident links mismatch: {iid}")
        require({iid,l["runbook_id"],"POL-ESCALATION","POL-RCA"}==set(docs[l["rca_id"]]["related_document_ids"]),f"RCA links mismatch: {iid}")
        for k in ("application_id","root_cause_id","component_id","team_id"):
            require(runbooks[l["runbook_id"]][k]==l[k],f"Wrong runbook assigned: {iid}")
    require({(l["application_id"],l["root_cause_id"]) for l in links.values()}==pairs,"Runbook coverage incomplete")
    deps=rows("topology/dependencies.csv",["dependent_id","dependency_id","description","criticality"])
    depids=set(apps)|set(components)
    depkeys={(d["dependent_id"],d["dependency_id"]) for d in deps}
    require(len(deps)==len(depkeys)==20,"Dependency count/duplicates")
    adj=defaultdict(set)
    for d in deps:
        s,t=d["dependent_id"],d["dependency_id"]
        require(s in depids and t in depids and s!=t and d["criticality"] in {"required","conditional"},f"Invalid dependency: {d}")
        adj[t].add(s)
    def downstream(start):
        visited=set(); queue=[start]
        while queue:
            for item in adj[queue.pop()]:
                if item not in visited: visited.add(item);queue.append(item)
        require(start not in visited,"Dependency graph has a cycle")
        return visited
    for id in depids:downstream(id)
    require(downstream("APP-KAFKA") & set(apps)=={"APP-PAY","APP-SPK","APP-AF"},"Kafka blast-radius fixture mismatch")
    require(downstream("APP-ORA") & set(apps)=={"APP-PAY"},"Oracle blast-radius fixture mismatch")
    nodes=index(rows("graph/nodes.csv",["node_id","label","properties"]),"node_id",136)
    expected_labels={**{k:"Application" for k in apps},**{k:"Component" for k in components},**{k:"Team" for k in teams},**{k:"RootCause" for k in causes},**{k:"Incident" for k in incidents},**{k:{"rca":"RCA","runbook":"Runbook","policy":"Policy"}[v["document_type"]] for k,v in docs.items() if v["document_type"]!="incident"}}
    require(set(nodes)==set(expected_labels),"Graph node inventory mismatch")
    for id,n in nodes.items():
        prop=json.loads(n["properties"])
        require(n["label"]==expected_labels[id] and prop["id"]==id and prop["synthetic"] is True,f"Invalid node: {id}")
        if n["label"]=="Incident":
            i=incidents[id]
            for k in SOURCE_FIELDS[1:]:
                require(prop[k]==(int(i[k]) if k=="recovery_minutes" else i[k]),f"Graph incident value mismatch: {id} {k}")
        if n["label"] in {"RCA","Runbook","Policy"}:
            require(prop["source"]==docs[id]["source"] and prop["title"]==docs[id]["title"],f"Graph document mismatch: {id}")
    edge_rows=rows("graph/relationships.csv",["source_id","target_id","relationship","properties"])
    actual={}
    for e in edge_rows:
        s,t,k=e["source_id"],e["target_id"],e["relationship"]
        require(s in nodes and t in nodes and (s,t,k) not in actual,f"Broken or duplicate edge: {e}")
        prop=json.loads(e["properties"]);require(prop["synthetic"] is True,f"Missing synthetic flag: {e}")
        actual[s,t,k]=prop
    expected={}
    def edge(s,t,k,**p):expected[s,t,k]=dict(synthetic=True,**p)
    for a in apps.values():edge(a["application_id"],a["team_id"],"OWNED_BY")
    for c in components.values():edge(c["application_id"],c["component_id"],"HAS_COMPONENT")
    for l in links.values():
        for key,k in [("application_id","AFFECTS"),("component_id","INVOLVES"),("root_cause_id","HAS_ROOT_CAUSE"),("rca_id","DOCUMENTED_IN")]:edge(l["incident_id"],l[key],k)
        edge(l["rca_id"],l["runbook_id"],"REFERENCES")
        for p in ["POL-ESCALATION","POL-RCA"]:edge(l["rca_id"],p,"REFERENCES")
    for rb in runbooks.values():
        for key,k in [("application_id","APPLIES_TO"),("root_cause_id","ADDRESSES"),("component_id","COVERS"),("team_id","OWNED_BY")]:edge(rb["runbook_id"],rb[key],k)
    for d in deps:edge(d["dependent_id"],d["dependency_id"],"DEPENDS_ON",description=d["description"],criticality=d["criticality"])
    for did,d in docs.items():
        if d["document_type"] in {"runbook","policy"}:
            for ref in d["related_document_ids"]:edge(did,ref,"REFERENCES")
    require(actual==expected,f"Graph edge content mismatch; missing={set(expected)-set(actual)}, extra={set(actual)-set(expected)}")
    manifest=json.loads((ROOT/"manifest.json").read_text())
    require(manifest["source_git_blob_sha1"]==SOURCE_SHA and manifest["source_sha256"]==digest(original),"Manifest source mismatch")
    require(manifest["files"]=={str(p.relative_to(ROOT)):digest(p) for p in DATA.rglob("*") if p.is_file()},"Data manifest file/hash mismatch")
    require(manifest["counts"]==dict(incidents=len(incidents),documents=len(docs),by_type=dict(counts),graph_nodes=len(nodes),graph_relationships=len(actual),dependencies=len(deps),applications=len(apps),components=len(components),teams=len(teams),root_causes=len(causes)),"Manifest count mismatch")
    print("PASS: original 48 incidents byte-identical to GitHub blob")
    print("PASS: 108 documents, original incident values, references, metadata and hashes")
    print("PASS: 136 graph nodes, 430 relationships, 20 directed dependencies")
    print("PASS: expected Kafka and Oracle downstream impact fixtures (potential impact only)")
    print("PASS: all cross-references, runbook coverage, and manifest checks")
    print("No external services contacted.")

if __name__=="__main__":
    try:validate()
    except (ValueError,KeyError,OSError,TypeError) as exc:
        print(f"FAIL: {exc}",file=sys.stderr);sys.exit(1)
