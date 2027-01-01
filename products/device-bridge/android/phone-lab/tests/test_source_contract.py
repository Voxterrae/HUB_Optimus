import pathlib, unittest, xml.etree.ElementTree as ET
ROOT=pathlib.Path(__file__).resolve().parents[1]
A='{http://schemas.android.com/apk/res/android}'
J=ROOT/'app/src/main/java/org/voxterrae/optimus/phone/lab'
class SourceContract(unittest.TestCase):
 def test_manifest(self):
  root=ET.parse(ROOT/'app/src/main/AndroidManifest.xml').getroot()
  self.assertEqual({'android.permission.USE_BIOMETRIC'}, {p.attrib[A+'name'] for p in root.findall('uses-permission')})
  app=root.find('application')
  self.assertEqual('Optimus Phone LAB 0.2.7',app.attrib[A+'label'])
  for key in ['allowBackup','debuggable','usesCleartextTraffic']:self.assertEqual('false',app.attrib[A+key])
  self.assertEqual([],app.findall('service')+app.findall('receiver'))
  self.assertEqual(3,len(app.findall('activity')))
  self.assertEqual(1,sum(p.attrib[A+'exported']=='true' for p in app.findall('activity')))
  acts={p.attrib[A+'name']:p.attrib for p in app.findall('activity')}
  self.assertEqual('false',acts['.DiagnosticActivity'][A+'exported'])
  self.assertEqual('false',acts['.CommanderActivity'][A+'exported'])
  p,=app.findall('provider')
  self.assertEqual('android.permission.DUMP',p.attrib[A+'permission'])
  self.assertEqual('false',p.attrib[A+'grantUriPermissions'])
  self.assertEqual('org.voxterrae.optimus.phone.lab2.synthetic',p.attrib[A+'authorities'])
 def test_viewer_retained(self):
  src=(J/'MainActivity.java').read_text()
  for token in ['BiometricPrompt','BIOMETRIC_STRONG','ACTION_OPEN_DOCUMENT','FLAG_SECURE','onAuthenticationSucceeded','readReport','CancellationSignal','onStop','CommanderActivity']:
   self.assertIn(token,src)
 def test_model_allowlist(self):
  s=(J/'ModelProfile.java').read_text()
  for token in ['2497280480L','85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9','3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f','qwen3-4b-q4-k-m-','qwen3-4b-instruct-2507-q4-k-m-','fromDigest']:
   self.assertIn(token,s)
 def test_commander_import_and_guard(self):
  src=(J/'CommanderActivity.java').read_text()
  for token in ['BiometricPrompt','BIOMETRIC_STRONG','ACTION_OPEN_DOCUMENT','EXTRA_LOCAL_ONLY','FLAG_SECURE','onAuthenticationSucceeded','THERMAL_STATUS_MODERATE','addThermalStatusListener','!listenerRegistered','MIN_RAM=5L*1024*1024*1024','verifyModel(id,profile)','ATOMIC_MOVE','nativeCancel','onStop','/help','/estado','/limpiar','dest.exists()','no sobrescrito']:
   self.assertIn(token,src)
  for token in ['REPLACE_EXISTING','takePersistableUriPermission','Runtime.getRuntime','ProcessBuilder','WebView','android.net.http','java.net.','DEVICE_CREDENTIAL']:
   self.assertNotIn(token,src)
 def test_native_bounds(self):
  src=(ROOT/'native/bridge.cpp').read_text()
  for token in ['mp.n_gpu_layers=0','cp.n_ctx=1024','cp.n_threads=genThreads','cp.n_threads_batch=batchThreads','i<64','seconds(120)','progress_callback','abort_callback','cancelled_through','llama_model_load_from_file','llama_process','llama_sampler_sample','llama_chat_apply_template','allowed_threads','metrics_frame']:
   self.assertIn(token,src)
  for token in ['system(','popen(','execve(','socket(','connect(',' /no_think']:
   self.assertNotIn(token,src)
 def test_window_insets(self):
  src=(J/'LabInsets.java').read_text()
  for token in ['setDecorFitsSystemWindows(false)','setOnApplyWindowInsetsListener','WindowInsets.Type.systemBars()','WindowInsets.Type.displayCutout()','WindowInsets.Type.ime()','Math.max(bars.bottom,keyboard.bottom)','requestApplyInsets']:
   self.assertIn(token,src)
  for activity in ['MainActivity','CommanderActivity','DiagnosticActivity']:
   code=(J/(activity+'.java')).read_text();self.assertIn('LabInsets.install(this,scroll)',code);self.assertIn('FLAG_SECURE',code)
 def test_window_controller_after_attach(self):
  src=(J/'LabInsets.java').read_text()
  self.assertNotIn('window.getInsetsController()',src)
  for token in ['scroll.getWindowInsetsController()','scroll.isAttachedToWindow()','onViewAttachedToWindow','scroll.post','catch(RuntimeException ignored)']:self.assertIn(token,src)
  self.assertLess(src.index('activity.setContentView(scroll)'),src.index('attachController(scroll)'))
 def test_usb_gate(self):
  src=(J/'UsbLabProvider.java').read_text()
  for token in ['Binder.getCallingUid()!=2000','checkCallingPermission("android.permission.DUMP")','getPackagesForUid','contains("com.android.shell")','arg!=null','!extras.isEmpty()','"runSynthetic".equals(method)','"getReceipt".equals(method)','No query','No insert','No update','No delete','No files']:self.assertIn(token,src)
  gate=(J/'LabUsbGate.java').read_text()
  for token in ['WeakReference','foreground.get()!=who','60000','armedUntil=0','receiptUntil=0','consentedReceipt=null','target.runOnUiThread']:self.assertIn(token,gate)
 def test_diagnostic_scope(self):
  src=(J/'DiagnosticActivity.java').read_text()
  for token in ['BIOMETRIC_STRONG','AUTHENTICATION_RESULT_TYPE_BIOMETRIC','startTests(highMeasure,eightBatch,eightBoth)','CommanderActivity.BUSY.compareAndSet','CommanderActivity.verifyModelFile','CommanderActivity.ramOk','THERMAL_STATUS_MODERATE','nativeCancel(id)','FLAG_SECURE','ACTION_CREATE_DOCUMENT','pendingExport=receipt','SyntheticLab.QUESTIONS','SyntheticLab.receipt','prior?runTrial','BASELINE_OR_PREVIOUS_FAIL','LabUsbGate.arm','LabUsbGate.grantReceipt','LabUsbGate.leave']:self.assertIn(token,src)
  for token in ['ProcessBuilder','Runtime.getRuntime','takePersistableUriPermission','setResult(','sendBroadcast(','java.net.','DEVICE_CREDENTIAL']:self.assertNotIn(token,src.replace('Runtime.getRuntime().availableProcessors()',''))
  fixture=(J/'SyntheticLab.java').read_text()
  for token in ['json_false','json_zero','json_unavailable','json_invalid_rejected','json_duplicate_rejected','qwen_integer_42_1t','qwen_spanish_word_1t','qwen_instruction_1t','qwen_parte_','profile_medians','thermal_peak_observed','payload_sha256','checksum_only_not_signed','verde.','prueba local.']:self.assertIn(token,fixture)
  self.assertNotIn('output_text',fixture);self.assertNotIn('device_serial',fixture)
 def test_standard_profiles_selected_by_default(self):
  src=(J/'DiagnosticActivity.java').read_text()
  self.assertIn('boolean selected=BenchmarkPolicy.selected(p[0],p[1],highMeasure,eightBatch,eightBoth);',src)
  self.assertIn('final boolean highMeasure=high.isChecked()',src)
  self.assertIn('high.setChecked(false)',src)
  self.assertNotIn('speed.isChecked()',src)
  self.assertNotIn('high.setEnabled(false)',src)
  self.assertIn('startTests(highMeasure,eightBatch,eightBoth)',src)
  self.assertIn('Perfil 4/4 CPU condicionado a seguridad.',src)
 def test_benchmark_gate(self):
  src=(J/'DiagnosticActivity.java').read_text();p=(J/'BenchmarkPolicy.java').read_text()
  for token in ['highMeasure','BatteryManager.BATTERY_PROPERTY_CAPACITY','availableProcessors()','peakThermal','watch.postDelayed(this,500)','BenchmarkPolicy.MAX_BATCH_MS','BenchmarkPolicy.PAUSE_MS','BenchmarkPolicy.allowed','THERMAL_STATUS_NONE','nativeCancel(id)','if(selected)prior=SyntheticLab.PASS.equals(t.state)']:
   self.assertIn(token,src)
  for token in ['{1,2,4,6,8}','HIGH_MIN_BATTERY=35','MAX_BATCH_MS=480000','PAUSE_MS=3000','thermal<0','threads>available','thermal==0']:
   self.assertIn(token,p)
  self.assertIn('_SC_NPROCESSORS_ONLN',(ROOT/'native/bridge.cpp').read_text())
 def test_fixture(self):
  import json
  d=json.loads((ROOT/'fixtures/synthetic-report.json').read_text())
  self.assertEqual('synthetic-lab-01',d['device_id']);self.assertFalse(d['metrics']['writes_paused']['value'])
  self.assertEqual(0,d['metrics']['battery_level']['value']);self.assertIsNone(d['metrics']['thermal']['value'])
if __name__=='__main__': unittest.main()
