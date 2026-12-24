import hashlib,json,unittest
from verify_synthetic_receipt import verify,JSON_NAMES,RUNS,MODEL
def fake():
 return {"schema":"optimus.lab.synthetic.v2","app_version":"0.2.4-lab","version_code":6,"biometric_gate":"ANDROID_STRONG_CALLBACK","model_sha256":MODEL,"checks":{n:"PASS" for n in JSON_NAMES},"runs":{k:{"state":"SKIPPED","reason":"MODEL_MISSING","threads":n} for k,n in RUNS.items()},"passed":5,"failed":0,"skipped":5,"total":10}
def envelope(p):
 s=json.dumps(p,separators=(",",":"));return {"payload_json":s,"payload_sha256":hashlib.sha256(s.encode()).hexdigest(),"integrity_note":"checksum_only_not_signed"}
def raw(e):return json.dumps(e).encode()
class ReceiptTests(unittest.TestCase):
 def test_shape(self):self.assertEqual(verify(raw(envelope(fake())))["passed"],5)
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
  p=fake();p["runs"]["qwen_integer_42_2t"]={"state":"FAIL","reason":"ERROR","threads":2};p["failed"]=1;p["skipped"]=4
  with self.assertRaises(ValueError):verify(raw(envelope(p)))
if __name__=="__main__":unittest.main()
