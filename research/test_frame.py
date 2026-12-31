"""Run with python -I -B test_frame.py from the frozen proposal directory."""
import copy
from hashlib import sha256
from pathlib import Path
import runpy
import unittest

ROOT = Path(__file__).resolve().parent
api = runpy.run_path(str(ROOT / "verify_frame.py"))
validate, decode, canonical = (api[k] for k in ("validate","decode","canonical"))
CROSSWALK = "28e459fe3cb1b684d3f8f856958e844ee4dd6e25e95f3ecfbd31fd9059f3d46d"

class ScopeTests(unittest.TestCase):
    def setUp(self):
        self.frame = decode((ROOT/"discovery.json").read_bytes())

    def test_crosswalk(self):
        result = validate(self.frame)
        self.assertEqual(result["counts"]["release_questions"],60)
        self.assertEqual(len({(r["question"],r["release"]) for r in result["pairs"]}),60)
        self.assertEqual(sha256(canonical(result)).hexdigest(), CROSSWALK)

    def test_order(self):
        before = canonical(validate(self.frame))
        for key in ("families","questions","cohorts","leads","challenge_sources"):
            self.frame[key].reverse()
        for lead in self.frame["leads"]:
            lead["sources"].reverse()
        self.assertEqual(before, canonical(validate(self.frame)))

    def test_orphan_challenges_and_transitive_peers(self):
        emitted = validate(self.frame)
        pairs = emitted["pairs"]
        groups = {s["id"] for s in self.frame["challenge_sources"]}
        self.assertEqual(groups,{s for p in pairs for s in p["challenges"]})
        self.assertTrue(all(p["rights"] in p["sources"] and set(p["challenges"])<=set(p["sources"]) for p in pairs))
        for p in pairs:
            if p["question"]=="W3":
                self.assertEqual(set(p["combined_test_peers"]),set(self.frame["mandatory_peers"])|set(self.frame["conditional_peers"]))
                self.assertIn("H3",p["branch_tests"]["rank-targets"])
        self.assertEqual(len({tuple(r) for r in emitted["trial_seeds"]}),268)

    def test_split_profile_and_mode(self):
        py = self.frame["cohorts"][0]
        left,right = py["prior_target_map"][:2]
        self.assertEqual(left["hosts"],right["hosts"])
        self.assertNotEqual(left["profiles"],right["profiles"])
        self.assertTrue({"directory entry","zip entry"}<=set(py["modes"]))
        self.assertTrue({"file .js with no package metadata","file .js with empty package metadata",
                         "file .js with type module","file .js with type commonjs"}<=set(self.frame["cohorts"][1]["modes"]))

    def test_membership_precedes_preference(self):
        decide = api["decision_control"]
        req = dict(require_library=True,library="sample",mode="yes",support="yes")
        self.assertEqual(decide(**req,membership="yes"),("eligible",[],[]))
        self.assertEqual(decide(**req,membership="no"),("exclude",["library"],[]))
        for state in ("unknown","conflicting","withdrawn","expired"):
            self.assertEqual(decide(**req,membership=state),("unresolved",[],["library"]))
        self.assertEqual(decide(**dict(req,mode="no",support="no"),membership="unknown"),
                         ("exclude",["mode","support"],["library"]))
        self.assertEqual(decide(**dict(req,require_library=False,library=""),membership="no"),("eligible",[],[]))
        for altered in (dict(req,library=""),dict(req,require_library=False),dict(req,require_library=1)):
            with self.assertRaises(ValueError):
                decide(**altered,membership="yes")

    def test_same_day_distinct_builds(self):
        compare = api["binding_control"]
        req = dict(product="a",release="1",build="b1",profile="full",host="h",configuration="c",
                   revision="r1",library="component",day=1)
        self.assertEqual(compare(req,req),([],[]))
        for key in set(req)-{"day"}:
            self.assertEqual(compare(req,dict(req,**{key:"other"})),([key],[]))
        self.assertEqual(compare(req,dict(req,product="b",build="b2",host=None)),(["build","product"],["host"]))

    def test_separate_clocks(self):
        active = api["validity_control"]
        day = 86400
        # Keep support fixed. Evidence expires on day 30, authorization on day 90.
        for offset,expected in [(0,True),(1,True),(30,False),(180,False)]:
            self.assertEqual(active(0,30*day,offset*day), expected)
        for end in (30*day,90*day):
            self.assertEqual([active(0,end,i) for i in (-1,0,1)],[False,True,True])
            self.assertEqual([active(0,end,end+i) for i in (-1,0,1)],[True,False,False])
            self.assertEqual([active(0,end,day+i,day) for i in (-1,0,1)],[True,False,False])
        self.assertTrue(active(0,90*day,30*day))
        self.assertFalse(active(0,30*day,30*day))
        with self.assertRaises(ValueError):
            active(2,1,1)

    def test_bad_inputs(self):
        for name, mutate in [
            ("missing family",lambda x:x["families"].pop()),
            ("missing question",lambda x:x["questions"].pop()),
            ("dropped release",lambda x:x["leads"].pop()),
            ("changed order",lambda x:x["cohorts"][0]["release_leads"].reverse()),
            ("mixed cohorts",lambda x:x["questions"][0]["cohorts"].append("N")),
            ("missing host",lambda x:x["axes"].remove("host")),
            ("duplicate identity",lambda x:x["leads"][0]["sources"][0].update(id=x["leads"][1]["id"])),
            ("missing inventory",lambda x:x["leads"][0]["sources"].pop()),
            ("mutable manual",lambda x:x["leads"][0]["sources"][1].update(search=["https://example.org/blob/main/manual"])),
            ("missing Language",lambda x:x["mandatory_peers"].pop("language-index")),
            ("lost conditional",lambda x:x["questions"][0].update(conditional_peer_tests=[])),
            ("unreviewed results",lambda x:x["pair_probe"].update(expected_outcomes=True)),
            ("fake selection",lambda x:x["selected_claims"].append("example")),
            ("weakened review",lambda x:x["predicates"]["execute"].update(targeted_review=False)),
            ("lost peer control",lambda x:x["controls"]["per_peer"].remove("withdrawn")),
            ("lost operation",lambda x:x["operations"].pop("execute")),
            ("invented approval",lambda x:x.update(qualification="approved")),
            ("deleted challenge groups",lambda x:x.update(challenge_sources=[])),
            ("deleted challenge URL",lambda x:x["challenge_sources"][1]["search"].pop()),
            ("missing component comparison",lambda x:x["challenge_sources"][0]["questions"].remove("S1")),
            ("dropped profile",lambda x:x["cohorts"][0]["profiles"].pop()),
            ("dropped host",lambda x:x["cohorts"][0]["hosts"].pop()),
            ("dropped feature",lambda x:x["cohorts"][1]["features"].pop()),
            ("dropped library",lambda x:x["cohorts"][1]["libraries"].pop()),
            ("empty ranking inputs",lambda x:x["operations"]["rank-targets"].update(inputs=[])),
            ("missing membership",lambda x:x["operations"]["eligible"]["predicates"].remove("bundled-library")),
            ("lost claim scope",lambda x:x["predicates"]["execute"]["scope_dimensions"].remove("host")),
            ("lost capture",lambda x:x.pop("capture")),
            ("lost accounting",lambda x:x.pop("denominators")),
            ("lost first study",lambda x:x.pop("first_trial")),
            ("lost trial selector",lambda x:x.pop("trial_selection")),
            ("missing trial",lambda x:x["trial_selection"]["cases"].pop()),
            ("changed phase",lambda x:x["pair_probe"].update(phase="outside entry")),
            ("extra phase",lambda x:x["pair_probe"]["other_phases"].append("invented")),
            ("missing rights",lambda x:x["pair_probe"]["authority"].remove("rights")),
            ("changed governance",lambda x:x["governance"].update(sces_commit="0"*40)),
            ("changed predecessor",lambda x:x["previous"].update(manifest_sha256="0"*64)),
            ("lost lifecycle",lambda x:x["leads"][0]["sources"][5]["search"].pop()),
            ("expired control",lambda x:x["controls"]["per_peer"].remove("at-expiry")),
            ("omitted validity offset",lambda x:x["time_probes"]["evaluation_offsets_days"].remove(1)),
            ("missing manual",lambda x:x["leads"][0]["sources"][1]["search"].pop()),
            ("duplicate URL",lambda x:x["leads"][0]["sources"][1]["search"].__setitem__(1,x["leads"][0]["sources"][1]["search"][0])),
            ("dropped prerequisite",lambda x:x["dependency_paths"]["activated_tests"]["rank-targets"].remove("H3")),
            ("unreviewed question change",lambda x:x["questions"][0].update(criterion="changed")),
            ("changed authority purpose",lambda x:x["authority_classes"].update(host="changed")),
        ]:
            with self.subTest(case=name):
                altered = copy.deepcopy(self.frame)
                mutate(altered)
                with self.assertRaises(ValueError):
                    validate(altered)

    def test_strict_input(self):
        for data in ('{"k":1,"k":2}','{"k":1.1}','{"k":NaN}'):
            with self.assertRaises(ValueError):
                decode(data)

if __name__=="__main__":
    unittest.main(verbosity=2)
