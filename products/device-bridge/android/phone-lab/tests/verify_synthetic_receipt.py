#!/usr/bin/env python3
"""Verify voluntarily shared LAB v2 receipt; checksum only, not device attestation."""
import hashlib,json,pathlib,sys
JSON_NAMES={"json_false","json_zero","json_unavailable","json_invalid_rejected","json_duplicate_rejected"}
RUNS={"qwen_integer_42_1t":1,"qwen_spanish_word_1t":1,"qwen_instruction_1t":1,"qwen_integer_42_2t":2,"qwen_integer_42_4t":4}
MODEL="85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9"
METRICS={"stop_reason","prompt_tokens","generated_tokens","load_ms","prepare_ms","prefill_ms","generation_ms","total_ms"}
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
 if set(p)!={"schema","app_version","version_code","biometric_gate","model_sha256","checks","runs","passed","failed","skipped","total"}:raise ValueError("unexpected payload")
 if (p["schema"],p["app_version"],p["version_code"],p["biometric_gate"],p["model_sha256"],p["total"])!=("optimus.lab.synthetic.v2","0.2.4-lab",6,"ANDROID_STRONG_CALLBACK",MODEL,10):raise ValueError("wrong contract")
 checks,runs=p["checks"],p["runs"]
 if set(checks)!=JSON_NAMES or any(v not in {"PASS","FAIL"} for v in checks.values()) or set(runs)!=set(RUNS):raise ValueError("unexpected check")
 states=list(checks.values())
 for k,n in RUNS.items():
  t=runs[k];state=t["state"];reason=t["reason"]
  if t["threads"]!=n:raise ValueError("threads")
  if state=="SKIPPED":
   if reason not in SKIPS or set(t)!={"state","reason","threads"}:raise ValueError("skip")
  elif state=="FAIL" and reason=="ERROR":
   if set(t)!={"state","reason","threads"}:raise ValueError("error")
  elif state in {"PASS","FAIL"}:
   if set(t)!={"state","reason","threads","metrics"}:raise ValueError("trial")
   m=t["metrics"]
   if set(m)!=METRICS or reason!=m["stop_reason"] or reason not in {"EOG","TOKEN_LIMIT"} or (state=="PASS" and reason!="EOG"):raise ValueError("stop")
   for key in METRICS-{"stop_reason"}:
    if type(m[key])is not int or m[key]<0 or m[key]>180000:raise ValueError("metric")
   if not 1<=m["prompt_tokens"]<=512 or m["generated_tokens"]>64:raise ValueError("tokens")
  else:raise ValueError("state")
  states.append(state)
 if runs["qwen_integer_42_1t"]["state"]!="PASS" and runs["qwen_integer_42_2t"]["state"]!="SKIPPED":raise ValueError("baseline")
 if runs["qwen_integer_42_2t"]["state"]!="PASS" and runs["qwen_integer_42_4t"]["state"]!="SKIPPED":raise ValueError("preceding profile")
 for label,status in (("passed","PASS"),("failed","FAIL"),("skipped","SKIPPED")):
  if type(p[label])is not int or p[label]!=states.count(status):raise ValueError("count mismatch")
 return {"schema":p["schema"],"passed":p["passed"],"failed":p["failed"],"skipped":p["skipped"],"total":p["total"],"checks":checks,"runs":runs,"integrity":"checksum_only_not_signed"}
if __name__=="__main__":
 if len(sys.argv)!=2:raise SystemExit("usage: verify_synthetic_receipt.py exported.json")
 try:print(json.dumps(verify(pathlib.Path(sys.argv[1]).read_bytes()),indent=2))
 except Exception as e:raise SystemExit("REJECTED: "+str(e))
