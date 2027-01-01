# SPDX-License-Identifier: MIT
"""JuniorDrive air: speed-density intake/boost, research-suite dense.
Integer milli only; float/bool refused. Descriptive sim, no ECU/actuation.
Benefit/economy claim sealed 0 until operator dyno A/B.
"""

import hashlib, json
SCHEMA="drive-air/1"; SLOT=17; REGISTRY=(28,22)
PLANES=("os","vault","notes","media","cad","stock")
GATE=-320; HORIZON_MZ=2000
FLAGS={"actuate":False,"advice":False,"ecu_write":False,"fetch":False,"flash":False,"mint":False,"model_pull":False,"socket":False,"train":False,"ue5_launch":False}
SEALED={"gate":GATE,"horizon_mz":HORIZON_MZ,"scorer":"11dot-9ham","train":False,"model_pull":False}
CANDIDATE={"margin_thr":40,"present_min":3}
class Violation(RuntimeError): pass
def _int(v,n,lo=None,hi=None):
 if type(v) is not int: raise Violation(n+" int milli required")
 if lo is not None and v<lo: raise Violation(n+" below range")
 if hi is not None and v>hi: raise Violation(n+" above range")
 return v
def _split(s):
 if type(s) is not str or not s: raise Violation("split_id required")
 return s
def seal(body):
 b=dict(body); b["close"]=hashlib.sha256(json.dumps(b,sort_keys=True,separators=(",",":")).encode()).hexdigest()[:16]; return b
def resolve_vars(overrides=None):
 v=dict(CANDIDATE)
 for k,x in (overrides or {}).items():
  if k in SEALED: raise Violation("sealed variable "+k)
  if k not in CANDIDATE: raise Violation("unknown variable "+k)
  v[k]=_int(x,k,0,1000000)
 return v
def bucket64(values):
 vals=[_int(v,"value") for v in values]
 if not vals: raise Violation("empty series")
 return tuple(vals[min(len(vals)-1,i*len(vals)//64)] for i in range(64))
def quantize64(values):
 vals=bucket64(values); mag=sorted(abs(v) for v in vals)
 cap=mag[min(63,60)]  # Winsor P95-ish rank, integer
 capped=[min(abs(v),cap) for v in vals]; total=sum(capped)
 if total==0: return (0,)*64,0
 gamma=(total+32)//64
 # strict deadband: 2*|v|*64 > sum(capped)  <=> |v| > gamma/2 approx exact integer form
 return tuple((1 if v>0 else -1) if 2*abs(v)*64>total else 0 for v in vals),gamma
def masks(vec):
 if len(vec)!=64 or any(type(v) is not int or v not in (-1,0,1) for v in vec): raise Violation("dim64 trit required")
 pos=neg=0
 for i,v in enumerate(vec):
  if v==1: pos|=1<<i
  elif v==-1: neg|=1<<i
 return pos,neg
def vec_of(pos,neg):
 if pos&neg: raise Violation("mask overlap")
 return tuple(1 if pos>>i&1 else -1 if neg>>i&1 else 0 for i in range(64))
def pack_masks(pos,neg,mode="gaia"):
 if mode not in ("gaia","ms"): raise Violation("pack mode")
 out=bytearray()
 for j in range(16):
  b=0
  for k in range(4):
   i=j*4+k; t=1 if pos>>i&1 else -1 if neg>>i&1 else 0
   code={0:0,1:1,-1:2}[t] if mode=="gaia" else {-1:0,0:1,1:2}[t]
   b|=code<<(2*k)
  out.append(b)
 return bytes(out)
def unpack_masks(data,mode="gaia"):
 if len(data)!=16: raise Violation("16 packed bytes")
 pos=neg=0
 for j,byte in enumerate(data):
  for k in range(4):
   code=byte>>(2*k)&3
   if code==3: raise Violation("code3 refused")
   t={0:0,1:1,2:-1}[code] if mode=="gaia" else {0:-1,1:0,2:1}[code]
   i=j*4+k
   if t==1: pos|=1<<i
   elif t==-1: neg|=1<<i
 return pos,neg
def score_masks(pa,na,pb,nb):
 agree=((pa&pb)|(na&nb)).bit_count(); oppose=((pa&nb)|(na&pb)).bit_count(); one=((pa|na)^(pb|nb)).bit_count()
 return 11*agree-29*oppose-9*one
def classify(score):
 _int(score,"score"); return "etched" if score>GATE else "photon" if score==GATE else "passed"
def _add(counters,m):
 for i in range(64):
  if m>>i&1: counters[i]+=1
def fold_masks(rows):
 # bit-sliced sign-sum over present rows, tie -> 0
 pos=[0]*64; neg=[0]*64
 for r in rows:
  if r["present"]: _add(pos,r["pos"]); _add(neg,r["neg"])
 fp=fn=0
 for i in range(64):
  if pos[i]>neg[i]: fp|=1<<i
  elif neg[i]>pos[i]: fn|=1<<i
 return fp,fn
def reflect(mask,axis):
 if axis not in ("x","y","z","invert"): raise Violation("axis")
 if axis=="invert": return mask
 out=0
 for i in range(64):
  x,y,z=i&3,(i>>2)&3,(i>>4)&3
  if axis=="x": x=3-x
  elif axis=="y": y=3-y
  else: z=3-z
  if mask>>i&1: out|=1<<(x|(y<<2)|(z<<4))
 return out
def glass_folds(rows):
 fp,fn=fold_masks(rows); counts={"etched":0,"photon":0,"passed":0,"held":0}
 for axis in ("x","y","z","invert"):
  s=score_masks(fp,fn,reflect(fn,axis) if axis=="invert" else reflect(fp,axis),reflect(fp,axis) if axis=="invert" else reflect(fn,axis))
  counts[classify(s)]+=1
 return {"denominator":4,**counts,"analogue_only":True}
def score_outcomes(pairs):
 hit=miss=abstain=0
 for pred,actual in pairs:
  if pred==0: abstain+=1
  elif pred==actual: hit+=1
  else: miss+=1
 return {"hit":hit,"miss":miss,"abstain":abstain,"denominator":hit+miss+abstain}
def telemetry(rows):
 present=sum(1 for r in rows if r["present"])
 return {"planes":6,"present":present,"present_mask":sum((1<<i) for i,r in enumerate(rows) if r["present"]),"dim":64,"packed_bytes":16*present,"float_bytes":0,"weights_absent":True,"junior_svd":0}
def rail(name):
 if name not in ("mce:temporals","mce:actives"): raise Violation("strand-qualified rail required")
 return {"rail":name,"packet_only":True,"actuate":False}
def pipes(summ,folds,desk_out):
 return [{"pipe":"inference","denominator":summ["denominator"],"etched":summ["etched"],"photon":summ["photon"],"passed":summ["passed"],"held":summ["held"]},
 {"pipe":"glass","denominator":folds["denominator"],"etched":folds["etched"],"photon":folds["photon"],"passed":folds["passed"],"held":folds["held"]},
 {"pipe":"desk","denominator":desk_out["denominator"],"abstain":desk_out["abstain"]}]
def probe(name):
 if name not in ("mlx","metal","neon","c11"): raise Violation("probe")
 return {"probe":name,"state":"skip_absent","parity_required":True,"hardware_present":False}
def quant_ledger(rows,split_id):
 _split(split_id); out=[]; prev="0"*16
 for r in rows:
  rec=seal({"schema":"quant-ledger/1","plane":r["plane"],"present":r["present"],"pos":r["pos"],"neg":r["neg"],"gamma_milli":r["gamma_milli"],"split_id":split_id,"packed_hex":pack_masks(r["pos"],r["neg"]).hex(),"float_bytes":0,"embed_mode":"tied","prev":prev})
  prev=rec["close"]; out.append(rec)
 return out
def verify_ledger(records):
 prev="0"*16
 for r in records:
  body={k:v for k,v in r.items() if k!="close"}
  if r.get("prev")!=prev or seal(body)["close"]!=r.get("close"): return False
  prev=r["close"]
 return True
def infer(cfg,samples,split_id,query=None,overrides=None):
 _split(split_id); summ=summary(cfg,samples,overrides); rows=plane_rows(cfg,samples,split_id)
 fp,fn=fold_masks(rows)
 qp,qn=masks(query) if query is not None else (fp,fn)
 scored=[]
 for r in rows:
  if r["present"]: scored.append((score_masks(qp,qn,r["pos"],r["neg"]),r["plane"]))
 scored.sort(reverse=True); best=scored[0] if scored else (None,None)
 margin=scored[0][0]-scored[1][0] if len(scored)>1 else 0
 votes=0
 votes|=1 if summ["present_mask"]==63 else 0
 votes|=2 if best[0] is not None and best[0]>GATE else 0
 votes|=4 if margin>=resolve_vars(overrides)["margin_thr"] else 0
 votes|=8 if classify(score_masks(qp,qn,fp,fn))=="etched" else 0
 votes|=16 if summ["held"]==0 else 0
 votes|=32 if summ["denominator"]>0 else 0
 decision="etched" if votes==63 else "held"
 rec={"schema":"juniorllm-inference-run/1","source":SCHEMA,"slot":SLOT,"registry":list(REGISTRY),"split_id":split_id,"plane":best[1],"score":best[0],"margin":margin,"vote_mask":votes,"decision":decision,"summary":summ,"rows":[{"plane":r["plane"],"present":r["present"],"pos":r["pos"],"neg":r["neg"],"gamma_milli":r["gamma_milli"],"packed_hex":pack_masks(r["pos"],r["neg"]).hex()} for r in rows],"ledger":quant_ledger(rows,split_id),"flags":dict(FLAGS),"junior_svd":0,"weights_absent":True,"goldend_consumed_not_forked":True,"compliance":"not_responsible_descriptive_only"}
 return seal(rec)
def verify(rec):
 body={k:v for k,v in rec.items() if k!="close"}
 return seal(body)["close"]==rec.get("close") and verify_ledger(rec.get("ledger",[]))
def audit():
 return {"schema":SCHEMA,"slot":SLOT,"registry":list(REGISTRY),"flags":dict(FLAGS),"junior_svd":0,"weights_absent":True,"hardware_present":False,"analogue_only":True,"compliance":"not_responsible_descriptive_only"}
def status(): return audit()

KINDS=("na","turbo","supercharged","diesel","electric_assist")
def prepare(kind="turbo",disp_cc=2000,cylinders=4,stoich_milli=14700,map_limit_milli_kpa=250000):
 if kind not in KINDS: raise Violation("kind")
 return {"kind":kind,"disp_cc":_int(disp_cc,"disp_cc",1,20000),"cylinders":_int(cylinders,"cylinders",1,16),"stoich_milli":_int(stoich_milli,"stoich_milli",1000,30000),"map_limit_milli_kpa":_int(map_limit_milli_kpa,"map_limit",50000,500000)}
def step(cfg,rpm,map_milli_kpa,iat_milli_c,ve_milli,lambda_milli):
 _int(rpm,"rpm",0,20000); _int(map_milli_kpa,"map",1000,500000); _int(iat_milli_c,"iat",-50000,150000); _int(ve_milli,"ve",0,2000); _int(lambda_milli,"lambda",100,3000)
 rho=map_milli_kpa*1000000//(287*(iat_milli_c+273150))  # mg/L, MAP milli-kPa == Pa
 air=rho*cfg["disp_cc"]*rpm*ve_milli//120000000  # mg/s
 fuel=air*1000000//(cfg["stoich_milli"]*lambda_milli) if air else 0
 per_cyl=air*120000//(rpm*cfg["cylinders"]) if rpm else 0  # milli-mg per cyl cycle
 boost=map_milli_kpa-101325; pr=map_milli_kpa*1000//101325
 if map_milli_kpa>cfg["map_limit_milli_kpa"]: cls="held"
 elif boost>0 and lambda_milli>1050: cls="held"  # lean under boost candidate
 elif map_milli_kpa>cfg["map_limit_milli_kpa"]*9//10: cls="photon"
 elif boost>0: cls="etched"
 else: cls="passed"
 return {"rpm":rpm,"map_milli_kpa":map_milli_kpa,"iat_milli_c":iat_milli_c,"ve_milli":ve_milli,"lambda_milli":lambda_milli,"rho_mg_l":rho,"air_mg_s":air,"fuel_mg_s":fuel,"per_cyl_milli_mg":per_cyl,"boost_milli_kpa":boost,"pressure_ratio_milli":pr,"class":cls,"benefit_milli":0}
def _steps(cfg,samples):
 out=[]
 for s in samples:
  if type(s) not in (tuple,list) or len(s)!=5: raise Violation("sample 5-tuple")
  out.append(step(cfg,*s))
 if not out: raise Violation("empty samples")
 return out
def summary(cfg,samples,overrides=None):
 resolve_vars(overrides); st=_steps(cfg,samples); c={"etched":0,"photon":0,"passed":0,"held":0}
 for x in st: c[x["class"]]+=1
 return {**c,"denominator":len(st),"present_mask":63,"peak_air_mg_s":max(x["air_mg_s"] for x in st),"peak_boost_milli_kpa":max(x["boost_milli_kpa"] for x in st),"mean_lambda_milli":sum(x["lambda_milli"] for x in st)//len(st),"benefit_milli":0,"weights_absent":True}
def plane_rows(cfg,samples,split_id):
 _split(split_id); st=_steps(cfg,samples)
 series={"os":[x["air_mg_s"] for x in st],"vault":[x["fuel_mg_s"] for x in st],"notes":[x["lambda_milli"] for x in st],"media":[x["boost_milli_kpa"] for x in st],"cad":[x["per_cyl_milli_mg"] for x in st],"stock":[x["pressure_ratio_milli"] for x in st]}
 rows=[]
 for p in PLANES:
  vec,gamma=quantize64(series[p]); pos,neg=masks(vec)
  rows.append({"plane":p,"present":True,"vec":vec,"pos":pos,"neg":neg,"gamma_milli":gamma,"split_id":split_id})
 return rows
def desk(samples,disp_cc=2000):
 # descriptive consensus across VE assumptions; abstain inside deadband
 estimates=[]
 for ve in (800,900,1000,1100):
  cfg=prepare("turbo",disp_cc); adj=[(s[0],s[1],s[2],ve,s[4]) for s in samples]
  estimates.append(summary(cfg,adj)["peak_air_mg_s"])
 med=sorted(estimates)[len(estimates)//2]; abstain=sum(1 for e in estimates if abs(e-med)<=med//20)
 return {"estimates_mg_s":estimates,"median_mg_s":med,"abstain":abstain,"denominator":len(estimates),"paper_only":True,"advice":False,"executed":False}
def bench(n=400):
 _int(n,"n",1,100000); cfg=prepare(); samples=[(1500+(i*37)%6000,60000+(i*911)%160000,15000+(i*13)%40000,750+(i*7)%450,850+(i*11)%350) for i in range(n)]
 rec=infer(cfg,samples,"bench-air"); summ=rec["summary"]
 return {"n":n,**{k:summ[k] for k in ("etched","photon","passed","held","denominator","peak_air_mg_s","peak_boost_milli_kpa")},"decision":rec["decision"],"vote_mask":rec["vote_mask"],"close":rec["close"],"synthetic":True}
if __name__=="__main__": print(json.dumps(bench(),sort_keys=True))
