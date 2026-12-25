import hashlib,json,unittest
from verify_synthetic_receipt import verify,JSON_NAMES,RUNS,MODEL,PROFILES
def fake():
 return {"schema":"optimus.lab.synthetic.v3","app_version":"0.2.6-lab","version_code":8,"biometric_gate":"ANDROID_STRONG_CALLBACK","model_sha256":MODEL,"checks":{n:"PASS" for n in JSON_NAMES},"runs":{k:{"state":"SKIPPED","reason":"MODEL_MISSING","threads":n} for k,n in RUNS.items()},"profile_medians":{str(n):{"samples":0} for n in PROFILES},"passed":5,"failed":0,"skipped":18,"total":23}
def envelope(p):
 s=json.dumps(p,separators=(",",":"));return {"payload_json":s,"payload_sha256":hashlib.sha256(s.encode()).hexdigest(),"integrity_note":"checksum_only_not_signed"}
def raw(e):return json.dumps(e).encode()
def trial(n=1,t=0):
 return {"state":"PASS","reason":"EOG","threads":n,"thermal_before":t,"thermal_after":t,"thermal_peak_observed":t,"metrics":{"stop_reason":"EOG","prompt_tokens":70,"generated_tokens":6,"load_ms":100,"prepare_ms":20,"prefill_ms":700,"generation_ms":300,"total_ms":1120,"prefill_millitokens_per_s":100000,"generation_millitokens_per_s":20000,"total_millitokens_per_s":5357}}
def full():
 p=fake()
 p["runs"]={k:trial(n) for k,n in RUNS.items()};p["passed"]=23;p["skipped"]=0
 p["profile_medians"]={str(n):{"samples":3,"prefill_ms":700,"generation_ms":300,"total_ms":1120,"prefill_millitokens_per_s":100000,"generation_millitokens_per_s":20000,"total_millitokens_per_s":5357} for n in PROFILES}
 return p
def opted_out_from(n):
 p=full()
 for k,threads in RUNS.items():
  if k.startswith("qwen_parte_") and threads>=n:
   p["runs"][k]={"state":"SKIPPED","reason":"OPT_OUT","threads":threads}
 for threads in PROFILES:
  if threads>=n:p["profile_medians"][str(threads)]={"samples":0}
 p["skipped"]=3*sum(threads>=n for threads in PROFILES)
 p["passed"]=23-p["skipped"]
 return p
class ReceiptTests(unittest.TestCase):
 def test_standard_profiles_cannot_opt_out(self):
  for n in (1,2,4):
   with self.subTest(threads=n):
    with self.assertRaisesRegex(ValueError,"opt-out"):verify(raw(envelope(opted_out_from(n))))
 def test_quality_cannot_opt_out(self):
  p=fake()
  p["runs"]["qwen_integer_42_1t"]["reason"]="OPT_OUT"
  with self.assertRaisesRegex(ValueError,"opt-out"):verify(raw(envelope(p)))
 def test_high_profiles_may_opt_out(self):
  for n in (6,8):
   with self.subTest(threads=n):
    p=opted_out_from(n)
    self.assertEqual(verify(raw(envelope(p)))["passed"],p["passed"])

 def test_shape(self):
  for name,code in (("0.2.5-lab",7),("0.2.6-lab",8)):
   with self.subTest(version=name,code=code):
    p=fake();p.update(app_version=name,version_code=code)
    self.assertEqual(verify(raw(envelope(p)))["passed"],5)
  for name,code in (("0.2.5-lab",8),("0.2.6-lab",7),("0.2.7-lab",9),("0.2.6-lab",8.0)):
   with self.subTest(version=name,code=code):
    p=fake();p.update(app_version=name,version_code=code)
    with self.assertRaisesRegex(ValueError,"wrong version pair"):verify(raw(envelope(p)))
 def test_full(self):self.assertEqual(verify(raw(envelope(full())))["passed"],23)
 def test_tamper(self):
  e=envelope(fake());e["payload_sha256"]="0"*64
  with self.assertRaises(ValueError):verify(raw(e))
 def test_extra(self):
  p=fake();p["private_output"]="forbidden"
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
 def test_counts(self):
  p=fake();p["passed"]=6
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
 def test_profile_order(self):
  p=fake();p["runs"]["qwen_parte_2t_r1"]=trial(2);p["passed"]=6;p["skipped"]=17
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
 def test_rate(self):
  p=full();p["runs"]["qwen_parte_1t_r1"]["metrics"]["total_millitokens_per_s"]=0
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
 def test_median(self):
  p=full();p["profile_medians"]["4"]["total_ms"]=1
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
 def test_high_temperature(self):
  p=full();p["runs"]["qwen_parte_8t_r1"]["thermal_after"]=1
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
if __name__=="__main__":unittest.main()
