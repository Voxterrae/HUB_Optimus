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
 static final String[] QUESTIONS={"Responde exclusivamente con el número entero resultado de 7 por 6.","Responde exactamente con una sola palabra en español: verde.","Escribe exactamente: prueba local.","Datos sintéticos: 3 expedientes cerrados y 2 pendientes. Devuelve exactamente dos campos en este formato: cerrados=N; pendientes=N. Sustituye N por los valores."};
 static final String[] EXPECTED={"42","verde","prueba local","cerrados=3; pendientes=2"};
 static final String[] TRIAL_NAMES=names();
 private static String[] names(){
  String[] names=new String[3+BenchmarkPolicy.PROFILES.length*BenchmarkPolicy.REPEATS];
  names[0]="qwen_integer_42_1t";names[1]="qwen_spanish_word_1t";names[2]="qwen_instruction_1t";
  for(int i=3;i<names.length;i++)names[i]="qwen_parte_"+threadCount(i)+"t_r"+((i-3)%BenchmarkPolicy.REPEATS+1);
  return names;
 }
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
  final String state,reason;final int threads;final NativeResult metrics;final int before,after,peak;
  Trial(String state,String reason,int threads,NativeResult metrics,int before,int after,int peak){this.state=state;this.reason=reason;this.threads=threads;this.metrics=metrics;this.before=before;this.after=after;this.peak=peak;}
  static Trial skip(String reason,int n){return new Trial(SKIPPED,reason,n,null,-1,-1,-1);}
  static Trial error(int n){return new Trial(FAIL,"ERROR",n,null,-1,-1,-1);}
  static Trial measured(NativeResult r,String expected,int n,int before,int after,int peak){return new Trial(r.eog&&r.finalText(ModelProfile.INSTRUCT).equals(expected)?PASS:FAIL,r.eog?"EOG":"TOKEN_LIMIT",n,r,before,after,peak);}
  JSONObject sanitized()throws Exception{
   JSONObject o=new JSONObject();o.put("state",state);o.put("reason",reason);o.put("threads",threads);
   if(metrics!=null){
    JSONObject m=metrics.metrics();
    m.put("prefill_millitokens_per_s",BenchmarkPolicy.rate(metrics.promptTokens,metrics.prefillMs));
    m.put("generation_millitokens_per_s",BenchmarkPolicy.rate(metrics.generatedTokens,metrics.generationMs));
    m.put("total_millitokens_per_s",BenchmarkPolicy.rate(metrics.generatedTokens,metrics.totalMs));
    o.put("metrics",m);o.put("thermal_before",before);o.put("thermal_after",after);o.put("thermal_peak_observed",peak);
   }
   return o;
  }
 }
 static int threadCount(int idx){return idx<3?1:BenchmarkPolicy.PROFILES[(idx-3)/BenchmarkPolicy.REPEATS];}
 static int questionIndex(int idx){return idx<3?idx:3;}
 static JSONObject summaries(Map<String,Trial> trials)throws Exception{
  JSONObject all=new JSONObject();
  for(int n:BenchmarkPolicy.PROFILES){
   long[][] values=new long[6][BenchmarkPolicy.REPEATS];int count=0;
   for(int r=0;r<BenchmarkPolicy.REPEATS;r++){
    Trial t=trials.get("qwen_parte_"+n+"t_r"+(r+1));
    if(t==null||!PASS.equals(t.state)||t.metrics==null)continue;count++;
    NativeResult m=t.metrics;
    values[0][r]=m.prefillMs;values[1][r]=m.generationMs;values[2][r]=m.totalMs;
    values[3][r]=BenchmarkPolicy.rate(m.promptTokens,m.prefillMs);
    values[4][r]=BenchmarkPolicy.rate(m.generatedTokens,m.generationMs);
    values[5][r]=BenchmarkPolicy.rate(m.generatedTokens,m.totalMs);
   }
   String[] keys={"prefill_ms","generation_ms","total_ms","prefill_millitokens_per_s","generation_millitokens_per_s","total_millitokens_per_s"};
   JSONObject o=new JSONObject();o.put("samples",count);
   if(count==BenchmarkPolicy.REPEATS)for(int j=0;j<keys.length;j++)o.put(keys[j],BenchmarkPolicy.median(values[j]));
   all.put(Integer.toString(n),o);
  }
  return all;
 }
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
  JSONObject out=new JSONObject();out.put("schema","optimus.lab.synthetic.v3");out.put("app_version","0.2.5-lab");out.put("version_code",7);
  out.put("biometric_gate","ANDROID_STRONG_CALLBACK");out.put("model_sha256",ModelProfile.INSTRUCT.sha);
  out.put("checks",checksJson);out.put("runs",runs);out.put("profile_medians",summaries(trials));out.put("passed",pass);out.put("failed",fail);out.put("skipped",skip);out.put("total",JSON_NAMES.length+TRIAL_NAMES.length);
  String payload=out.toString();
  String sha=CommanderActivity.toHex(MessageDigest.getInstance("SHA-256").digest(payload.getBytes(StandardCharsets.UTF_8)));
  JSONObject envelope=new JSONObject();envelope.put("payload_json",payload);envelope.put("payload_sha256",sha);envelope.put("integrity_note","checksum_only_not_signed");
  return envelope.toString(2);
 }
}
