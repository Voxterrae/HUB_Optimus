import pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
J=ROOT/'app/src/main/java/org/voxterrae/optimus/phone/lab'
class SplitContract(unittest.TestCase):
 def test_native_distinct_parameters(self):
  s=(ROOT/'native/bridge.cpp').read_text()
  for token in ['cp.n_threads=genThreads','cp.n_threads_batch=batchThreads','llama_n_threads(ctx.get())','llama_n_threads_batch(ctx.get())','nativeBenchmarkRun','allowed_split','std::max(batchThreads,genThreads)']:
   self.assertIn(token,s)
 def test_manual_unchanged(self):
  s=(J/'CommanderActivity.java').read_text()
  self.assertIn('profile.nativeKind,1)',s)
  self.assertIn('nativeBenchmarkRun',s)
 def test_guard_max_and_deadline(self):
  s=(J/'DiagnosticActivity.java').read_text()
  for token in ['Math.max(batch,gen)','nativeBenchmarkRun','batchDeadline-SystemClock.elapsedRealtime()','BenchmarkPolicy.allowedPair','profile8Batch.isChecked()','profile8Both.isChecked()','high.setChecked(false)','profile8Batch.setChecked(false)','profile8Both.setChecked(false)','watch.postDelayed(this,500)','CommanderActivity.ramOk','nativeCancel(id)']:
   self.assertIn(token,s)
 def test_schedule_receipt(self):
  s=(J/'SyntheticLab.java').read_text()
  for token in ['optimus.lab.synthetic.v4','0.2.7-lab','version_code",9','schedule_id','high_opt_in','profile_8_4_opt_in','profile_8_8_opt_in','batch_threads','generation_threads','ordinal','block','BenchmarkPolicy.pairAt','receipt exceeds']:
   self.assertIn(token,s)
 def test_build_version(self):
  s=(ROOT/'build-unsigned.sh').read_text()
  self.assertIn('--version-code 9 --version-name 0.2.7-lab',s)
  self.assertIn('Optimus-Phone-LAB-0.2.7-UNSIGNED.apk',s)
if __name__=='__main__':unittest.main()
