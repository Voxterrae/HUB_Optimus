#!/usr/bin/env python3
"""Verify voluntarily shared LAB v3 receipt; checksum only, not device attestation."""
import hashlib,json,pathlib,sys
JSON_NAMES={"json_false","json_zero","json_unavailable","json_invalid_rejected","json_duplicate_rejected"}
PROFILES=(1,2,4,6,8)
RUNS={"qwen_integer_42_1t":1,"qwen_spanish_word_1t":1,"qwen_instruction_1t":1}
RUNS.update({f"qwen_parte_{n}t_r{r}":n for n in PROFILES for r in range(1,4)})
RATES={"prefill_millitokens_per_s":("prompt_tokens","prefill_ms"),"generation_millitokens_per_s":("generated_tokens","generation_ms"),"total_millitokens_per_s":("generated_tokens","total_ms")}
MEDIANS={"prefill_ms","generation_ms","total_ms"}|set(RATES)
MODEL="85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9"
METRICS={"stop_reason","prompt_tokens","generated_tokens","load_ms","prepare_ms","prefill_ms","generation_ms","total_ms"}|set(RATES)
SKIPS={"MODEL_MISSING","GUARD","MODEL_INVALID","OPT_OUT","BASELINE_OR_PREVIOUS_FAIL"}
def reject_duplicate_keys(pairs):
 result={}
 for key,value in pairs:
  if key in result:raise ValueError("duplicate JSON key")
  result[key]=value
 return result
def verify(raw:bytes)->dict:
 if len(raw)>16384:raise ValueError("receipt too large")
 e=json.loads(raw,object_pairs_hook=reject_duplicate_keys)
 if set(e)!={"payload_json","payload_sha256","integrity_note"} or e["integrity_note"]!="checksum_only_not_signed":raise ValueError("unexpected envelope")
 payload=e["payload_json"]
 if not isinstance(payload,str) or hashlib.sha256(payload.encode()).hexdigest()!=e["payload_sha256"]:raise ValueError("checksum mismatch")
 p=json.loads(payload,object_pairs_hook=reject_duplicate_keys)
 if set(p)!={"schema","app_version","version_code","biometric_gate","model_sha256","checks","runs","profile_medians","passed","failed","skipped","total"}:raise ValueError("unexpected payload")
 # Same v3 schema; retain the exact historical 0.2.5 pair and the 0.2.6 build pair.
 if (p["schema"],p["biometric_gate"],p["model_sha256"],p["total"])!=("optimus.lab.synthetic.v3","ANDROID_STRONG_CALLBACK",MODEL,23):raise ValueError("wrong contract")
 if type(p["version_code"]) is not int or (p["app_version"],p["version_code"]) not in (("0.2.5-lab",7),("0.2.6-lab",8)):raise ValueError("wrong version pair")
 checks,runs=p["checks"],p["runs"]
 if set(checks)!=JSON_NAMES or any(v not in {"PASS","FAIL"} for v in checks.values()) or set(runs)!=set(RUNS):raise ValueError("unexpected check")
 states=list(checks.values())
 for k,n in RUNS.items():
  t=runs[k];state=t["state"];reason=t["reason"]
  if type(t["threads"])is not int or t["threads"]!=n:raise ValueError("threads")
  if state=="SKIPPED":
   if reason not in SKIPS or set(t)!={"state","reason","threads"}:raise ValueError("skip")
   if reason=="OPT_OUT" and n<=4:raise ValueError("standard profile opt-out")
  elif state=="FAIL" and reason=="ERROR":
   if set(t)!={"state","reason","threads"}:raise ValueError("error")
  elif state in {"PASS","FAIL"}:
   if set(t)!={"state","reason","threads","metrics","thermal_before","thermal_after","thermal_peak_observed"}:raise ValueError("trial")
   m=t["metrics"]
   if set(m)!=METRICS or reason!=m["stop_reason"] or reason not in {"EOG","TOKEN_LIMIT"} or (state=="PASS" and reason!="EOG"):raise ValueError("stop")
   for k in ("thermal_before","thermal_after","thermal_peak_observed"):
    if type(t[k])is not int or not 0<=t[k]<(1 if n>4 else 2):raise ValueError("thermal")
   if t["thermal_peak_observed"]<max(t["thermal_before"],t["thermal_after"]):raise ValueError("peak")
   for key in METRICS-{"stop_reason"}-set(RATES):
    if type(m[key])is not int or m[key]<0 or m[key]>180000:raise ValueError("metric")
   if not 1<=m["prompt_tokens"]<=512 or m["generated_tokens"]>64:raise ValueError("tokens")
   for k,(tokens,ms) in RATES.items():
    expected=m[tokens]*1000000//m[ms] if m[ms]>0 else -1
    if type(m[k])is not int or m[k]!=expected:raise ValueError("rate")
  else:raise ValueError("state")
  states.append(state)
 prior=runs["qwen_integer_42_1t"]["state"]=="PASS"
 opted_out=False
 med=p["profile_medians"]
 if set(med)!={str(n) for n in PROFILES}:raise ValueError("profile medians")
 for n in PROFILES:
  passed=[]
  for r in range(1,4):
   t=runs[f"qwen_parte_{n}t_r{r}"]
   if not prior and t["state"]!="SKIPPED":raise ValueError("preceding trial")
   if opted_out and t["state"]!="SKIPPED":raise ValueError("opt-out")
   if t["reason"]=="OPT_OUT":opted_out=True
   prior=t["state"]=="PASS"
   if prior:passed.append(t["metrics"])
  expected={"samples":len(passed)}
  if len(passed)==3:
   for key in MEDIANS:
    values=[x[key] for x in passed]
    expected[key]=sorted(values)[1] if min(values)>=0 else -1
  if med[str(n)]!=expected or any(type(v)is not int for v in med[str(n)].values()):raise ValueError("median")
 for label,status in (("passed","PASS"),("failed","FAIL"),("skipped","SKIPPED")):
  if type(p[label])is not int or p[label]!=states.count(status):raise ValueError("count mismatch")
 return {"schema":p["schema"],"passed":p["passed"],"failed":p["failed"],"skipped":p["skipped"],"total":p["total"],"checks":checks,"runs":runs,"profile_medians":med,"integrity":"checksum_only_not_signed"}
if __name__=="__main__":
 if len(sys.argv)!=2:raise SystemExit("usage: verify_synthetic_receipt.py exported.json")
 try:print(json.dumps(verify(pathlib.Path(sys.argv[1]).read_bytes()),indent=2))
 except Exception as e:raise SystemExit("REJECTED: "+str(e))
