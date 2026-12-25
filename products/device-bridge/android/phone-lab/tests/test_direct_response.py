import pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class DirectResponseContract(unittest.TestCase):
 def test_separate_native_modes(self):
  src=(ROOT/'native/bridge.cpp').read_text()
  self.assertIn('profile_prompt(rendered_prompt,kind)',src);self.assertIn('llama_chat_apply_template("chatml"',src)
  self.assertNotIn('direct_response_prompt(',src);self.assertNotIn(' /no_think',src)
 def test_native_distinguishes_eog_and_token_limit(self):
  src=(ROOT/'native/bridge.cpp').read_text()
  self.assertIn('bool reached_eog=false;',src);self.assertIn('reached_eog=true;break;',src)
  self.assertIn('metrics_frame(out,reached_eog,m)',src)
 def test_java_reports_truncation_and_no_final_answer(self):
  src=(ROOT/'app/src/main/java/org/voxterrae/optimus/phone/lab/CommanderActivity.java').read_text()
  self.assertIn('Límite de 64 tokens · respuesta incompleta',src);self.assertIn('Sin respuesta final',src);self.assertIn('!result.eog',src)
 def test_update_preserves_application_id_and_increments_version(self):
  s=(ROOT/'build-unsigned.sh').read_text()
  self.assertIn("org.voxterrae.optimus.phone.lab2",s);self.assertIn('--version-code 8 --version-name 0.2.6-lab',s);self.assertNotIn('BASE_APK',s)
if __name__=='__main__': unittest.main()
