"""Check a proposed scope and emit a deterministic question crosswalk. No I/O beyond the frame and stdout."""
from hashlib import sha256
import json
from copy import deepcopy
from itertools import product
from pathlib import Path
import re
import sys
from uuid import UUID

ROOT = Path(__file__).resolve().parent
MAPPING = {
    "L": ("Language binding", "L1 L2 L3"),
    "H": ("Platform and host constraints", "H1 H2 H3"),
    "S": ("Software release identity", "S1 S2 S3"),
    "M": ("Execution modes and features", "M1 M2 M3 M4 M5"),
    "B": ("Bundled libraries", "B1 B2 B3"),
    "W": ("Support windows and incompatibilities", "W1 W2 W3"),
}
COHORTS = {"P": ("CPython", ["3.12.0","3.13.0"]), "N": ("Node.js", ["22.11.0","22.12.0"])}
SUBSETS = {"P":{"L1","M1","M2","B1","B2"}, "N":{"L2","H2","M3","M4","B3"}}
CONDITIONS = {"computer-architecture-index":{"H3"}, "computing-concept-index":{"L3","M2","M3"},
              "specification-index":{"L1","L2","M3"}}
REQUIRED = {"language-index","platform-index","software-index"}
AUTHORITY = {"release","manual","edition","host","bundle","lifecycle","change","rights","implementation"}
PREVIOUS = "f483d2ba0bb100c5c811113caa5b4030586cdc5fe8129b86c4673e6305cdfa11"
SCOPE = "ca196e74afa73ab61c6f2d23a5260509ca4d8b7a13be99625aab129ce4ee49d2"
SOURCES = {
    "component": ("N","S1 S2 S3"),
    "alternate-provider": ("P","S1 S2 S3"),
    "platform-dates": ("PN","H1 W1 W2 W3"),
    "translator": ("PN","H1 H3 M5"),
    "processor": ("PN","H3"),
    "host-abi": ("PN","H1 H3"),
    "libc": ("N","H1 H2 H3 W1 W2 W3"),
}
INPUTS = {
    "lookup":"id:str", "find":"query:str", "contrast":"left:str right:str",
    "sources":"id:str", "prerequisites":"id:str",
    "execute":"id:str product:str build:str edition:str host:str mode:str profile:str feature:str day:int configuration:str",
    "entry-argument":"id:str mode:str phase:str",
    "bundled-library":"id:str library:str profile:str day:int build:str revision:str host:str configuration:str",
    "support-window":"id:str host:str day:int",
    "eligible":"edition:str host:str mode:str feature:str day:int library:str requireLibrary:bool configuration:str",
    "rank-targets":"edition:str host:str mode:str feature:str day:int preferredProfile:str library:str requireLibrary:bool configuration:str",
    "compose-contract":"id:str edition:str host:str mode:str feature:str library:str day:int requireLibrary:bool configuration:str",
}
DIMENSIONS = {
    "identity":"engine mode target edition",
    "execute":"engine mode target edition host modes",
    "bundled-library":"engine mode target edition libraries since removed",
}

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def unique(pairs):
    value = dict(pairs)
    check(len(value)==len(pairs), "duplicate JSON key")
    return value

def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",",":"), allow_nan=False)+"\n").encode()

def decode(data):
    return json.loads(data, object_pairs_hook=unique, parse_float=bad_number, parse_constant=bad_number)

def bad_number(_):
    raise ValueError("invalid number")

def same(items, required, label):
    check(len(items)==len(set(items)) and set(items)==set(required), label)

def scope_digest(frame):
    doc = deepcopy(frame)
    for name in ("cohorts","families","leads","questions","challenge_sources"):
        doc[name].sort(key=lambda row:row["id"])
    for leader in doc["leads"]:
        leader["sources"].sort(key=lambda row:row["id"])
    return sha256(canonical(doc)).hexdigest()

def decision_control(*,require_library, library, membership, mode, support):
    """Exercise a planning distinction on abstract states. No publisher knowledge."""
    check(type(require_library) is bool and type(library) is str and require_library==bool(library.strip()),
          "inconsistent library request")
    check(library==library.strip(),"unnormalized library request")
    states = {"mode":mode,"support":support}
    if require_library:
        states["library"]=membership
    check(set(states.values()) <= {"yes","no","unknown","conflicting","expired","withdrawn"}, "state")
    failed = sorted(k for k,v in states.items() if v=="no")
    gaps = sorted(k for k,v in states.items() if v not in ("yes","no"))
    verdict = "exclude" if failed else "unresolved" if gaps else "eligible"
    return verdict,failed,gaps

def validity_control(start,end,instant,withdrawal=None):
    """Abstract UTC instants for validity controls only. Support intervals keep their own rules."""
    check(start < end,"invalid decision interval")
    return start <= instant < end and (withdrawal is None or instant < withdrawal)

def binding_control(request, record):
    """Return mismatches and missing fields for an abstract exact-revision membership test."""
    keys = {"product","release","build","profile","host","configuration","revision","library"}
    failed = sorted(k for k in keys if request.get(k) and record.get(k) and request[k]!=record[k])
    gaps = sorted(k for k in keys if not request.get(k) or not record.get(k))
    return failed,gaps

def validate(frame):
    try:
        return validate_scope(frame)
    except (KeyError,TypeError,AttributeError,IndexError) as exc:
        raise ValueError("malformed proposal") from exc

def validate_scope(frame):
    check(frame["format"]=="runtime-discovery/1" and frame["revision"]==2 and frame["task"]=="runtime-cli-001","revision")
    check(frame["previous"]["manifest_sha256"]==PREVIOUS and frame["previous"]["revision"]==1, "predecessor")
    same(frame["predicates"], DIMENSIONS, "adoption")
    for key,dimensions in DIMENSIONS.items():
        same(frame["predicates"][key]["scope_dimensions"], dimensions.split(), "required scope")
    same(frame["denominators"], "discovery inventory build population depth tests trials clocks breakdowns".split(), "accounting")
    check(all(frame["denominators"].values()),"empty denominator")
    check(frame["capture"]["status"]=="required-before-evidence" and len(frame["capture"]["verification"])==6, "capture")
    same(frame["coverage_dimensions"], ["language binding","host conditions","execution profiles","engine modes",
                                      "enabled features","supplied libraries","support windows"],"dimensions")
    check(set(frame["identity_keys"]["matrix_cell"])=={"physical-target-id","language-edition","mode","host","feature"},"matrix")
    check({"host-version","host-abi","configuration","execution-path"}<=set(frame["extra_dimensions"]), "axes")
    check(frame["time_probes"]["offsets"]==[-1,0,1] and frame["time_probes"]["evaluation_offsets_days"]==[0,1,30,180],
          "time controls")
    cases = frame["trial_selection"]["cases"]
    same([trial["key"] for trial in cases], ["entry","python-edition","python-bundle","loader","node-bundle"], "trial plan")
    check(len(frame["trial_selection"]["capture"])>=20 and frame["first_trial"]["governance"], "trial capture")
    check(frame["status"]=="proposal-awaiting-independent-omission-challenge" and frame["source_inspections"]==0 and
          frame["qualification"] is None and frame["lead_status"]=="unexamined", "claim of progress")
    check(all(frame[k]==[] for k in ("selected_claims","findings","peer_bindings","reviews")), "unexpected results")
    check(frame["cutoff_exclusive"]=="2026-12-31T00:00:00Z", "cutoff")
    same(frame["mandatory_peers"], REQUIRED, "required peer")
    same(frame["conditional_peers"], CONDITIONS, "conditional peer")
    same(frame["downstream"], ["integration-index","observation-index","software-atlas"], "consumer")
    same(frame["axes"], ["build","language-edition","mode","host","feature"], "denominator")
    same(frame["authority_classes"], AUTHORITY, "authorities")
    same([c["key"] for c in frame["cohorts"]], COHORTS, "cohorts")
    same([f["id"] for f in frame["families"]], MAPPING, "families")
    for family in frame["families"]:
        name, ids = MAPPING[family["id"]]
        check(family["name"]==name, name)
        same(family["questions"], ids.split(), name)
    questions = {q["id"]:q for q in frame["questions"]}
    same([q["id"] for q in frame["questions"]], [key for _,qs in MAPPING.values() for key in qs.split()], "questions")
    check(frame["review_order"][:3]==["independent omission challenge","inventory lock","research"], "review order")
    check(all(p["targeted_review"] for p in frame["predicates"].values()), "review scope")
    ops = frame["operations"]
    same(ops,INPUTS,"operation inventory")
    for op in frame["library_request"]["operations"]:
        same(ops[op]["predicates"],DIMENSIONS, "membership and execution")
    check({o["kind"] for o in ops.values()}==set("get search compare traverse dependencies rule filter rank compose".split()), "kinds")
    same(ops, set().union(*(set(q["operations"]) for q in questions.values())), "unexercised operation")
    for name,op in ops.items():
        same(op["inputs"],INPUTS[name].split(), "signature "+name)
        check(all(re.fullmatch(r"[A-Za-z]+:(str|int|bool)",t) for t in op["inputs"]) and bool(op["out"]),name)
        check(bool(op["predicates"]) and set(op["predicates"])<=set(frame["predicates"]),name)
    for name, field in {"per_operation":"positive explicit-negative boundary conflict omitted historical withdrawn",
                        "per_peer":"compatible missing incompatible stale withdrawn replaced"}.items():
        values = frame["controls"][name]
        check(set(field.split())|{"before-expiry","at-expiry","after-expiry"}<=set(values) and len(values)==len(set(values)), name)
    lead_by_id = {r["id"]:r for r in frame["leads"]}
    same([r["id"] for r in frame["leads"]], [lead for c in frame["cohorts"] for lead in c["release_leads"]], "release leads")
    all_ids = [r["id"] for r in frame["challenge_sources"]]
    same([r["key"] for r in frame["challenge_sources"]], SOURCES, "challenge inventory")
    for r in frame["challenge_sources"]:
        keys, qids = SOURCES[r["key"]]
        same(r["cohorts"],keys,"challenge applicability")
        same(r["questions"],qids.split(),"challenge question")
        check(r["status"]=="unexamined" and len(set(r["search"]))==len(r["search"])>0 and
              all(u.startswith("https://") for u in r["search"]), "challenge URLs")
    paths = sum(len(r["search"]) for r in frame["challenge_sources"])
    by_cohort = {}
    for c in frame["cohorts"]:
        key = c["key"]
        all_ids.append(c["id"])
        by_cohort[key] = c["release_leads"]
        check(COHORTS[key]==(c["engine"],[lead_by_id[i]["proposed_version"] for i in c["release_leads"]]),"release order")
        for attr in ("modes","editions","hosts","profiles","features","libraries","configurations"):
            check(len(set(c[attr]))>=2 and len(set(c[attr]))==len(c[attr]),attr)
        expected_sizes = (8,6,3,5,4) if key=="P" else (10,8,5,5,4)
        check(tuple(len(c[k]) for k in ("modes","hosts","profiles","features","libraries"))==expected_sizes, "cohort strata")
        check(set(c["hosts"])<=frame["host_seeds"].keys() and set(c["hosts"]).isdisjoint(c["profiles"]),"host profile")
        check({frame["host_seeds"][h]["path"] for h in c["hosts"]}=={"native","translated"}, "execution paths")
        check(len(c["prior_target_map"])==4 and all(set(m["hosts"])<=set(c["hosts"]) and
            set(m["profiles"])<=set(c["profiles"]) for m in c["prior_target_map"]), "prior populations")
        planned = [trial for trial in cases if trial["cohort"]==key]
        check(set().union(*(set(t["modes"]) for t in planned))==set(c["modes"]), "trial modes")
        check(all(t["expected"] is None and t["observe"] and t["variants"] and
              all(key in questions[q]["cohorts"] for q in t["questions"]) for t in planned), "trial conditions")
        for lead in c["release_leads"]:
            item = lead_by_id[lead]
            all_ids.append(lead)
            check(item["status"]=="unexamined" and item["cohort"]==c["id"], "cohort mapping")
            same([s["kind"] for s in item["sources"]], AUTHORITY, "edition sources")
            check(item["tag"]=="v"+item["proposed_version"],"version lead")
            for s in item["sources"]:
                all_ids.append(s["id"])
                paths += len(s["search"])
                check(s["search"] and all(url.startswith("https://") and "{" not in url for url in s["search"]), "locator")
                check(s["status"]=="unexamined" and len(s["search"])==len(set(s["search"])), "source group")
                if s["kind"] in {"manual","implementation"}:
                    check(all("/blob/"+item["tag"]+"/" in u for u in s["search"]), "manual lead")
    check(len(all_ids)==len(set(all_ids)) and all(UUID(u).version==4 and UUID(u).hex==u for u in all_ids), "opaque IDs")
    probe = frame["pair_probe"]
    same(probe["authority"],["release","manual","change","rights"],"probe rights")
    check(probe["phase"]=="first instruction in the selected user code" and
          probe["predicate"]=="execute" and probe["category"]=="documented", "probe scope")
    check(probe["leads"]==by_cohort["P"] and probe["modes"]==["-c command","-m module"] and
          probe["expected_outcomes"] is None and probe["operation"] in questions["M1"]["operations"] and
          probe["category"] in frame["predicates"][probe["predicate"]]["categories"], "first study")
    scope = scope_digest(frame)
    check(scope==SCOPE,"unreviewed scope drift")
    pairs = []
    groups = {s["id"]:s for lead in frame["leads"] for s in lead["sources"]}
    groups.update({s["id"]:s for s in frame["challenge_sources"]})
    activated = frame["dependency_paths"]["activated_tests"]
    for qid,q in sorted(questions.items()):
        expected = next(([k] for k,keys in SUBSETS.items() if qid in keys), ["P","N"])
        same(q["cohorts"], expected, qid)
        same(q["conditional_peer_tests"], [k for k,keys in CONDITIONS.items() if qid in keys], "trigger "+qid)
        check(set(q["authority"])<=AUTHORITY and q["authority"] and q["operations"] and
              q["decision"] and q["criterion"] and len(set(q["alternatives"]))>=2, qid)
        for key in sorted(q["cohorts"]):
            for lead in by_cohort[key]:
                source_groups = lead_by_id[lead]["sources"]
                sources = [s["id"] for s in source_groups if s["kind"] in set(q["authority"])|{"release","rights"}]
                challenges = [s["id"] for s in frame["challenge_sources"] if qid in s["questions"] and key in s["cohorts"]]
                rights = next(s["id"] for s in source_groups if s["kind"]=="rights")
                branches = {op:sorted(x for x in activated[op] if key in questions[x]["cohorts"])
                            for op in q["operations"] if op in activated}
                extra = {peer for branch in branches.values() for x in branch for peer in questions[x]["conditional_peer_tests"]}
                direct = REQUIRED|set(q["conditional_peer_tests"])
                pairs.append(dict(question=qid,cohort=key,release=lead,sources=sorted(sources+challenges),
                                  challenges=sorted(challenges),rights=rights,operations=sorted(q["operations"]),
                                  target_peers=sorted(direct),branch_tests=branches,combined_test_peers=sorted(direct|extra),
                                  trial_cases=sorted(t["key"] for t in cases if t["cohort"]==key and qid in t["questions"])))
    check(set(groups)=={s for row in pairs for s in row["sources"]},"orphan source group")
    trial_rows = []
    for c in sorted(frame["cohorts"],key=lambda c:c["key"]):
        for release,host,profile,trial in product(c["release_leads"],sorted(c["hosts"]),sorted(c["profiles"]),cases):
            if trial["cohort"]==c["key"]:
                trial_rows.append([release,host,profile,trial["key"]])
    controls = frame["controls"]
    counts = {"families":len(MAPPING),"questions":len(questions),"release_questions":len(pairs),"release_leads":len(lead_by_id),
              "search_paths_including_reuse":paths,"operations":len(ops),"preliminary_probe_cells":len(probe["leads"])*len(probe["modes"])}
    counts.update(question_source_links=sum(len(row["sources"]) for row in pairs),
                  question_operation_links=sum(len(row["operations"]) for row in pairs),
                  challenge_paths=sum(len(s["search"]) for s in frame["challenge_sources"]),
                  direct_peer_controls=sum(len(row["target_peers"]) for row in pairs)*len(controls["per_peer"]),
                  combined_peer_controls=sum(len(row["combined_test_peers"]) for row in pairs)*len(controls["per_peer"]),
                  operation_controls=len(ops)*len(controls["per_operation"]),trial_seed_rows=len(trial_rows))
    return {"counts":counts,"pairs":pairs,"scope_sha256":scope,"trial_seeds":trial_rows,
            "locators":{k:dict(search=v["search"],rights_review="each locator and every nested work") for k,v in groups.items()},
            "scope":"Proposed inquiries only. No measured coverage, claims or authorizations."}

if __name__=="__main__":
    frame = decode((ROOT/"discovery.json").read_bytes())
    result = validate(frame)
    if sys.argv[1:]==["--emit"]:
        sys.stdout.buffer.write(canonical(result))
    elif sys.argv[1:]==[]:
        print(json.dumps({"counts":result["counts"],"crosswalk_sha256":sha256(canonical(result)).hexdigest()},sort_keys=True))
    else:
        raise ValueError("use --emit or no arguments")
