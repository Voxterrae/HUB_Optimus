package org.voxterrae.optimus.phone.lab;
import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
import java.security.MessageDigest;
import org.json.JSONObject;

/** Fixed synthetic inputs only; no prompts or model output are retained in the receipt. */
final class SyntheticLab {
 static final String FIXTURE="{\"device_id\":\"synthetic-lab-01\",\"observed_at\":\"2026-12-24T00:00:00+00:00\",\"policy_revision\":0,\"metrics\":{\"writes_paused\":{\"value\":false,\"unit\":null,\"source\":\"sintético\",\"availability\":\"available\"},\"battery_level\":{\"value\":0,\"unit\":\"%\",\"source\":\"sintético\",\"availability\":\"available\"},\"thermal\":{\"value\":null,\"unit\":\"°C\",\"source\":\"sintético\",\"availability\":\"unavailable\"}}}";
 static final String[] JSON_NAMES={"json_false","json_zero","json_unavailable","json_invalid_rejected","json_duplicate_rejected"};
 static final String[] TRIAL_NAMES={"qwen_integer_42_1t","qwen_spanish_word_1t","qwen_instruction_1t","qwen_integer_42_2t","qwen_integer_42_4t"};
 static final String[] QUESTIONS={"Responde exclusivamente con el número entero resultado de 7 por 6.","Responde exactamente con una sola palabra en español: verde.","Escribe exactamente: prueba local."};
 static final String[] EXPECTED={"42","verde","prueba local"};
 static final String PASS="PASS",FAIL="FAIL",SKIPPED="SKIPPED";
 private static Report parse(String s)throws Exception{return Report.read(new ByteArrayInputStream(s.getBytes(StandardCharsets.UTF_8)));}
 private static boolean rejected(String s){try{parse(s);return false;}catch(Exception expected){return true;}}
 static LinkedHashMap<String,String> fixtures(){
  LinkedHashMap<String,String> result=new LinkedHashMap<>();String display="";
  try{display=parse(FIXTURE).display;}catch(Exception ignored){}
  result.put("json_false",display.contains("writes_paused\nfalse")?PASS:FAIL);
  result.put("json_zero",display.contains("battery_level\n0 %")?PASS:FAIL);
  result.put("json_unavailable",display.contains("thermal\nNo disponible")?PASS:FAIL);
  result.put("json_invalid_rejected",rejected("{")?PASS:FAIL);
  result.put("json_duplicate_rejected",rejected(FIXTURE.replace("\"policy_revision\":0","\"policy_revision\":0,\"policy_revision\":0"))?PASS:FAIL);
  return result;
 }
 static final class Trial {
  final String state,reason;final int threads;final NativeResult metrics;
  Trial(String state,String reason,int threads,NativeResult metrics){this.state=state;this.reason=reason;this.threads=threads;this.metrics=metrics;}
  static Trial skip(String reason,int n){return new Trial(SKIPPED,reason,n,null);}
  static Trial error(int n){return new Trial(FAIL,"ERROR",n,null);}
  static Trial measured(NativeResult r,String expected,int n){return new Trial(r.eog&&r.finalText(ModelProfile.INSTRUCT).equals(expected)?PASS:FAIL,r.eog?"EOG":"TOKEN_LIMIT",n,r);}
  JSONObject sanitized()throws Exception{
   JSONObject o=new JSONObject();o.put("state",state);o.put("reason",reason);o.put("threads",threads);
   if(metrics!=null)o.put("metrics",metrics.metrics());
   return o;
  }
 }
 static int threadCount(int idx){return idx<3?1:(idx==3?2:4);}
 static int questionIndex(int idx){return idx<3?idx:0;}
 static String receipt(Map<String,String> checks,Map<String,Trial> trials)throws Exception{
  JSONObject checksJson=new JSONObject(),runs=new JSONObject();int pass=0,fail=0,skip=0;
  for(String name:JSON_NAMES){
   String value=checks.get(name);if(!PASS.equals(value)&&!FAIL.equals(value))throw new IllegalArgumentException();
   checksJson.put(name,value);if(PASS.equals(value))pass++;else fail++;
  }
  for(int i=0;i<TRIAL_NAMES.length;i++){
   Trial t=trials.get(TRIAL_NAMES[i]);if(t==null||t.threads!=threadCount(i))throw new IllegalArgumentException();
   runs.put(TRIAL_NAMES[i],t.sanitized());
   if(PASS.equals(t.state))pass++;else if(FAIL.equals(t.state))fail++;else if(SKIPPED.equals(t.state))skip++;else throw new IllegalArgumentException();
  }
  JSONObject out=new JSONObject();out.put("schema","optimus.lab.synthetic.v2");out.put("app_version","0.2.4-lab");out.put("version_code",6);
  out.put("biometric_gate","ANDROID_STRONG_CALLBACK");out.put("model_sha256",ModelProfile.INSTRUCT.sha);
  out.put("checks",checksJson);out.put("runs",runs);out.put("passed",pass);out.put("failed",fail);out.put("skipped",skip);out.put("total",10);
  String payload=out.toString();
  String sha=CommanderActivity.toHex(MessageDigest.getInstance("SHA-256").digest(payload.getBytes(StandardCharsets.UTF_8)));
  JSONObject envelope=new JSONObject();envelope.put("payload_json",payload);envelope.put("payload_sha256",sha);envelope.put("integrity_note","checksum_only_not_signed");
  return envelope.toString(2);
 }
}
