# SPDX-License-Identifier: MIT
import importlib.util, pathlib, unittest
p=pathlib.Path(__file__).resolve()
cand=[p.parent.parent/"protect.py",p.parent.parent/"core"/"protect.py"]
src=next(x for x in cand if x.exists())
spec=importlib.util.spec_from_file_location("protect",src); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class T(unittest.TestCase):
 def test_held_actions_no_path(self):
  for a in m.HELD_ACTIONS:
   r=m.check_action(m.prepare(),a); self.assertEqual(r["class"],"held"); self.assertFalse(r["executed"])
 def test_allowed_etched_unknown_photon(self):
  self.assertEqual(m.check_action(m.prepare(),"read")["class"],"etched")
  self.assertEqual(m.check_action(m.prepare(),"teleport")["class"],"photon")
 def test_claims_negation_aware(self):
  self.assertEqual(m.scan_claims("not road-legal, no legal advice")["hits"],0)
  self.assertGreater(m.scan_claims("road-legal and guaranteed safe")["hits"],0)
 def test_license_cull(self):
  self.assertEqual(m.scan_license("MIT")["class"],"etched")
  self.assertEqual(m.scan_license("Apache-2.0")["class"],"held")
  self.assertEqual(m.scan_license("GPL-3.0")["class"],"photon")
 def test_payload_personal_held(self):
  self.assertEqual(m.scan_payload({"rpm_milli":5})["class"],"etched")
  self.assertEqual(m.scan_payload({"email":"a@example.com"})["class"],"held")
  self.assertEqual(m.scan_payload({"note":"call 812-555-0100"})["class"],"held")
 def test_bind_loopback_only(self):
  self.assertEqual(m.check_bind("127.0.0.1")["class"],"etched")
  self.assertEqual(m.check_bind("0.0.0.0")["class"],"held")
  self.assertEqual(m.check_bind("/run/docker.sock")["class"],"held")
 def test_attest_never_certifies(self):
  full={k:True for k in m.ATTEST_KEYS}; r=m.attest(full)
  self.assertEqual(r["class"],"etched"); self.assertFalse(r["certified"])
  self.assertEqual(m.attest({"vehicle":True})["class"],"held")
 def test_case_worst_wins(self):
  good={"action":"read","text":"descriptive","license":"MIT","payload":{},"bind":"stdio","attest":{k:True for k in m.ATTEST_KEYS}}
  self.assertEqual(m.check_case(m.prepare(),good)["class"],"etched")
  self.assertEqual(m.check_case(m.prepare(),{**good,"action":"flash"})["class"],"held")
 def test_gaia_ms_roundtrip(self):
  vec=tuple((i%3)-1 for i in range(64)); pos,neg=m.masks(vec)
  self.assertEqual(m.pack_masks(*m.masks((0,1,-1,0)+(0,)*60))[:1],bytes([0x24]))
  self.assertEqual(m.pack_masks(*m.masks((0,1,-1,0)+(0,)*60),mode="ms")[:1],bytes([0x49]))
  self.assertEqual(m.unpack_masks(m.pack_masks(pos,neg)),(pos,neg))
 def test_gate_tie_photon(self):
  self.assertEqual(m.classify(-320),"photon"); self.assertEqual(m.classify(-319),"etched")
 def test_infer_record_verify(self):
  cases=[{"action":"read"}]*8; rec=m.infer(m.prepare(),cases,"split-x")
  self.assertTrue(m.verify(rec)); self.assertEqual(rec["flags"]["ecu_write"],False)
  self.assertEqual(rec["summary"]["denominator"],8)
 def test_bench_deterministic(self):
  a=m.bench(); b=m.bench(); self.assertEqual(a,b); self.assertEqual(a["denominator"],400)
  self.assertEqual(a["etched"]+a["photon"]+a["passed"]+a["held"],400)
if __name__=="__main__": unittest.main()
