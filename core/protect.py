# SPDX-License-Identifier: MIT
"""JuniorDrive protect: compliance + protections gate, research-suite dense.
Descriptive/read-only/sim/paper only. Held actions have no path here:
no ecu_write/flash/actuate/hv_enable/advice/order/executed, ever.
This module certifies nothing; operator verifies independently.
Integer milli hot path; float/bool refused in numeric inputs.
"""

import hashlib, json, re
SCHEMA="drive-protect/1"; SLOT=17; REGISTRY=(28,22)
PLANES=("os","vault","notes","media","cad","stock")
GATE=-320; HORIZON_MZ=2000
FLAGS={"actuate":False,"advice":False,"certified":False,"ecu_write":False,"executed":False,"fetch":False,"flash":False,"hv_enable":False,"mint":False,"model_pull":False,"order":False,"render_claim":False,"socket":False,"train":False,"ue5_launch":False}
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

SURFACES=("dyno","fuel","ion","air","thermal","robotics","scene")
ALLOWED=("read","decode","score","sim","paper","receipt","export_local","audit")
HELD_ACTIONS=("ecu_write","flash","tune_write","actuate","hv_enable","advice","order","executed","fetch","model_pull","train","mint","ue5_launch","bind_public","docker_sock","render_claim","delete")
CLAIMS=("road-legal","road legal","emissions-compliant","emissions compliant","epa approved","certified safe","guaranteed safe","safe to run","will pass inspection","legal advice","tuning advice","street legal","oem approved")
NEG=("not","no","never","none","without","isnt","isn't","doesnt","doesn't","cannot","cant","can't")
PERSONAL_KEYS=("name","email","phone","plate","vin","address","owner","driver")
EMAIL=re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE=re.compile(r"(?<!\d)(?:\+?1[-. ]?)?\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}(?!\d)")
VIN=re.compile(r"\b[A-HJ-NPR-Z0-9]{17}\b")
def prepare(surface="dyno"):
 if surface not in SURFACES: raise Violation("surface")
 return {"surface":surface,"rate_milli":50,"paper_cap_milli":250,"kill_switch":True}
def check_action(cfg,action):
 if type(action) is not str or not action: raise Violation("action")
 if action in HELD_ACTIONS: cls="held"
 elif action in ALLOWED: cls="etched"
 else: cls="photon"
 return {"surface":cfg["surface"],"action":action,"class":cls,"executed":False,"advice":False,"certified":False}
def scan_claims(text):
 if type(text) is not str: raise Violation("text")
 low=" "+text.lower()+" "; findings=[]
 for phrase in CLAIMS:
  start=0
  while True:
   i=low.find(phrase,start)
   if i<0: break
   before=low[max(0,i-40):i].replace("-"," ").split()
   if not any(w.strip(".,;:()") in NEG for w in before[-4:]): findings.append(phrase)
   start=i+len(phrase)
 return {"findings":findings,"hits":len(findings),"class":"held" if findings else "etched","certified":False}
def scan_license(name):
 if type(name) is not str or not name: raise Violation("license")
 n=name.lower()
 if n in ("mit","mit-0","isc","bsd-2-clause","bsd-3-clause"): cls="etched"
 elif "apache" in n or "noncommercial" in n or "cc-by-nc" in n or "proprietary" in n: cls="held"
 elif "gpl" in n or "lgpl" in n: cls="photon"
 else: cls="photon"
 return {"license":name,"class":cls,"vendored":cls=="etched","operator_separate":cls=="photon"}
def scan_payload(payload):
 hits=[]
 def walk(x,path):
  if isinstance(x,dict):
   for k,v in x.items():
    if type(k) is str and k.lower() in PERSONAL_KEYS: hits.append(path+"/"+k.lower())
    walk(v,path+"/"+str(k))
  elif isinstance(x,(list,tuple)):
   for i,v in enumerate(x): walk(v,path+"/"+str(i))
  elif type(x) is str:
   if EMAIL.search(x): hits.append(path+"/email")
   if PHONE.search(x): hits.append(path+"/phone")
   if VIN.search(x): hits.append(path+"/vin")
 walk(payload,"")
 return {"findings":hits,"hits":len(hits),"class":"held" if hits else "etched","personal_data_in_payload":bool(hits)}
def check_bind(host):
 if type(host) is not str or not host: raise Violation("host")
 if host in ("127.0.0.1","localhost","stdio","::1"): cls="etched"
 elif host in ("0.0.0.0","::","docker.sock") or host.endswith("docker.sock"): cls="held"
 else: cls="photon"
 return {"host":host,"class":cls,"loopback_only":cls=="etched"}
ATTEST_KEYS=("vehicle","hardware","venue","laws","verify_independent")
def attest(checks):
 if not isinstance(checks,dict): raise Violation("attest dict")
 unknown=[k for k in checks if k not in ATTEST_KEYS]
 if unknown: raise Violation("unknown attest key")
 done=sum(1 for k in ATTEST_KEYS if checks.get(k) is True)
 return {"done":done,"denominator":len(ATTEST_KEYS),"class":"etched" if done==len(ATTEST_KEYS) else "held","certified":False,"operator_responsible":True}
_RANK={"etched":0,"passed":1,"photon":2,"held":3}
def _worst(classes): return max(classes,key=lambda c:_RANK[c])
def check_case(cfg,case):
 if not isinstance(case,dict): raise Violation("case dict")
 a=check_action(cfg,case.get("action","read")); c=scan_claims(case.get("text",""))
 lic=scan_license(case.get("license","MIT")); p=scan_payload(case.get("payload",{}))
 b=check_bind(case.get("bind","127.0.0.1")); at=attest(case.get("attest",{k:True for k in ATTEST_KEYS}))
 cls=_worst([a["class"],c["class"],lic["class"],p["class"],b["class"],at["class"]])
 return {"class":cls,"action":a,"claims":c,"license":lic,"payload":p,"bind":b,"attest":at,
 "scores":{"os":1000-_RANK[a["class"]]*333,"vault":1000-_RANK[lic["class"]]*333,
 "notes":1000-c["hits"]*250,"media":1000-p["hits"]*250,"cad":1000-_RANK[b["class"]]*333,
 "stock":at["done"]*200},"benefit_milli":0,"certified":False}
def _cases(cfg,cases):
 if not cases: raise Violation("empty cases")
 return [check_case(cfg,c) for c in cases]
def summary(cfg,cases,overrides=None):
 resolve_vars(overrides); st=_cases(cfg,cases); c={"etched":0,"photon":0,"passed":0,"held":0}
 for x in st: c[x["class"]]+=1
 return {**c,"denominator":len(st),"present_mask":63,
 "claim_hits":sum(x["claims"]["hits"] for x in st),
 "payload_hits":sum(x["payload"]["hits"] for x in st),
 "held_actions":sum(1 for x in st if x["action"]["class"]=="held"),
 "benefit_milli":0,"certified":False,"weights_absent":True}
def plane_rows(cfg,cases,split_id):
 _split(split_id); st=_cases(cfg,cases); rows=[]
 for p in PLANES:
  vec,gamma=quantize64([x["scores"][p] for x in st]); pos,neg=masks(vec)
  rows.append({"plane":p,"present":True,"vec":vec,"pos":pos,"neg":neg,"gamma_milli":gamma,"split_id":split_id})
 return rows
def desk(cases):
 estimates=[]
 for surface in ("dyno","fuel","thermal","robotics"):
  estimates.append(summary(prepare(surface),cases)["held"])
 med=sorted(estimates)[len(estimates)//2]
 abstain=sum(1 for e in estimates if e==med)
 return {"held_estimates":estimates,"median":med,"abstain":abstain,"denominator":len(estimates),"paper_only":True,"advice":False,"executed":False}
def bench(n=400):
 _int(n,"n",1,100000); cfg=prepare()
 actions=("read","score","sim","ecu_write","mystery","paper")
 texts=("descriptive only, not road-legal","road-legal guaranteed safe","paper ledger","not certified safe")
 lics=("MIT","Apache-2.0","GPL-3.0","MIT")
 binds=("127.0.0.1","0.0.0.0","stdio","192.168.1.9")
 cases=[]
 for i in range(n):
  cases.append({"action":actions[i%len(actions)],"text":texts[i%len(texts)],
   "license":lics[i%len(lics)],"bind":binds[i%len(binds)],
   "payload":{"rpm_milli":1000+i} if i%5 else {"email":"a@example.com"},
   "attest":{k:True for k in ATTEST_KEYS} if i%3 else {"vehicle":True}})
 rec=infer(cfg,cases,"bench-protect"); summ=rec["summary"]
 return {"n":n,**{k:summ[k] for k in ("etched","photon","passed","held","denominator","claim_hits","payload_hits","held_actions")},"decision":rec["decision"],"vote_mask":rec["vote_mask"],"close":rec["close"],"synthetic":True}
if __name__=="__main__": print(json.dumps(bench(),sort_keys=True))
