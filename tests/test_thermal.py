# SPDX-License-Identifier: MIT
import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),"..","core"))
import thermal as t
S=[(85000+i*100,95000+i*100,600000+i*1000,30000,20000,500) for i in range(80)]
class T(unittest.TestCase):
 def test_normal(self):
  x=t.step(t.prepare(),90000,100000,700000,30000,20000,500)
  self.assertEqual(x["class"],"etched");self.assertEqual(x["derate_milli"],0)
 def test_cold_passed(self):
  self.assertEqual(t.step(t.prepare(),60000,70000,300000,20000,10000,200)["class"],"passed")
 def test_near_photon(self):
  self.assertEqual(t.step(t.prepare(),105000,100000,700000,30000,20000,500)["class"],"photon")
 def test_over_held_derate(self):
  x=t.step(t.prepare(),120000,100000,700000,30000,20000,500)
  self.assertEqual(x["class"],"held");self.assertGreater(x["derate_milli"],0)
 def test_heat(self):
  x=t.step(t.prepare(),90000,100000,700000,30000,20000,1000)
  self.assertEqual(x["heat_milli_kw"],140000)
 def test_float_bool_refused(self):
  for bad in (1.0,True):
   with self.assertRaises(t.Violation): t.step(t.prepare(),bad,100000,700000,30000,20000,500)
 def test_pack(self):
  pos,neg=t.masks((0,1,-1,0)*16)
  self.assertEqual(t.pack_masks(pos,neg)[0],0x24);self.assertEqual(t.pack_masks(pos,neg,"ms")[0],0x49)
 def test_gate_tie(self): self.assertEqual(t.classify(-320),"photon")
 def test_infer_verify(self):
  r=t.infer(t.prepare(),S,"s1");self.assertTrue(t.verify(r))
 def test_bench_desk(self):
  self.assertEqual(t.bench()["denominator"],400);self.assertEqual(t.desk(S)["denominator"],4)
if __name__=="__main__":unittest.main()
