# SPDX-License-Identifier: MIT
import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","core"))
import air as a
S=[(3000+i*10,90000+i*100,20000,900,950) for i in range(80)]
class T(unittest.TestCase):
 def test_density(self):
  x=a.step(a.prepare(),6000,101325,20000,1000,1000)
  self.assertEqual((x["rho_mg_l"],x["air_mg_s"]),(1204,120400))
 def test_boost_double(self):
  x=a.step(a.prepare(),6000,202650,20000,1000,850)
  self.assertEqual(x["air_mg_s"],240800);self.assertEqual(x["class"],"etched")
 def test_lean_boost_held(self):
  self.assertEqual(a.step(a.prepare(),6000,180000,20000,1000,1100)["class"],"held")
 def test_overboost_held(self):
  self.assertEqual(a.step(a.prepare(),6000,260000,20000,1000,850)["class"],"held")
 def test_float_bool_refused(self):
  for bad in (1.0,True):
   with self.assertRaises(a.Violation): a.step(a.prepare(),bad,101325,20000,1000,1000)
 def test_pack_gaia_ms(self):
  pos,neg=a.masks((0,1,-1,0)*16)
  self.assertEqual(a.pack_masks(pos,neg)[0],0x24)
  self.assertEqual(a.pack_masks(pos,neg,"ms")[0],0x49)
  self.assertEqual(a.unpack_masks(a.pack_masks(pos,neg)),(pos,neg))
 def test_gate_tie(self): self.assertEqual(a.classify(-320),"photon")
 def test_infer_verify(self):
  r=a.infer(a.prepare(),S,"s1");self.assertTrue(a.verify(r));self.assertEqual(r["summary"]["denominator"],80)
 def test_desk(self):
  d=a.desk(S);self.assertEqual(d["denominator"],4);self.assertFalse(d["advice"])
 def test_bench(self):
  b=a.bench();self.assertEqual(b["denominator"],400);self.assertEqual(b,a.bench())
if __name__=="__main__":unittest.main()
