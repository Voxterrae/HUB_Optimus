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
  String[] names=new String[3+BenchmarkPolicy.PAIR_COUNT*BenchmarkPolicy.REPEATS];
  names[0]="qwen_integer_42_1t";names[1]="qwen_spanish_word_1t";names[2]="qwen_instruction_1t";
  for(int i=3;i<names.length;i++)names[i]=trialName(pair(i),block(i));
  return names;
 }
 private static String trialName(int[] p,int block){return "qwen_parte_b"+p[0]+"_g"+p[1]+"_r"+block;}
 static int[] pair(int idx){return idx<3?new int[]{1,1}:BenchmarkPolicy.pairAt(idx-3);}
 static int block(int idx){return idx<3?0:(idx-3)/BenchmarkPolicy.PAIR_COUNT+1;}
 static int questionIndex(int idx){return idx<3?idx:3;}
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
  final String state,reason;final int batch,gen,block,ordinal;final NativeResult metrics;final int before,after,peak;
  Trial(String state,String reason,int idx,NativeResult metrics,int before,int after,int peak){
   this.state=state;this.reason=reason;int[] p=pair(idx);batch=p[0];gen=p[1];block=block(idx);ordinal=idx+1;this.metrics=metrics;this.before=before;this.after=after;this.peak=peak;
  }
  static Trial skip(String reason,int idx){return new Trial(SKIPPED,reason,idx,null,-1,-1,-1);}
  static Trial error(int idx){return new Trial(FAIL,"ERROR",idx,null,-1,-1,-1);}
  static Trial measured(NativeResult r,String expected,int idx,int before,int after,int peak){return new Trial(r.eog&&r.finalText(ModelProfile.INSTRUCT).equals(expected)?PASS:FAIL,r.eog?"EOG":"TOKEN_LIMIT",idx,r,before,after,peak);}
  JSONObject sanitized()throws Exception{
   JSONObject o=new JSONObject();o.put("state",state);o.put("reason",reason);o.put("batch_threads",batch);o.put("generation_threads",gen);o.put("block",block);o.put("ordinal",ordinal);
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
 static JSONObject summaries(Map<String,Trial> trials)throws Exception{
  JSONObject all=new JSONObject();
  for(int i=0;i<BenchmarkPolicy.PAIR_COUNT;i++){
   int[] p=BenchmarkPolicy.profile(i);
   long[][] values=new long[6][BenchmarkPolicy.REPEATS];int count=0;
   for(int r=0;r<BenchmarkPolicy.REPEATS;r++){
    Trial t=trials.get(trialName(p,r+1));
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
   all.put("b"+p[0]+"_g"+p[1],o);
  }
  return all;
 }
 static String receipt(Map<String,String> checks,Map<String,Trial> trials,boolean highOptIn,boolean eightBatch,boolean eightBoth)throws Exception{
  if(!highOptIn&&(eightBatch||eightBoth))throw new IllegalArgumentException("opt-in");
  JSONObject checksJson=new JSONObject(),runs=new JSONObject();int pass=0,fail=0,skip=0;
  for(String name:JSON_NAMES){
   String value=checks.get(name);if(!PASS.equals(value)&&!FAIL.equals(value))throw new IllegalArgumentException();
   checksJson.put(name,value);if(PASS.equals(value))pass++;else fail++;
  }
  for(int i=0;i<TRIAL_NAMES.length;i++){
   Trial t=trials.get(TRIAL_NAMES[i]);int[] p=pair(i);if(t==null||t.batch!=p[0]||t.gen!=p[1]||t.block!=block(i)||t.ordinal!=i+1)throw new IllegalArgumentException();
   runs.put(TRIAL_NAMES[i],t.sanitized());
   if(PASS.equals(t.state))pass++;else if(FAIL.equals(t.state))fail++;else if(SKIPPED.equals(t.state))skip++;else throw new IllegalArgumentException();
  }
  JSONObject out=new JSONObject();out.put("schema","optimus.lab.synthetic.v4");out.put("app_version","0.2.7-lab");out.put("version_code",9);
  out.put("schedule_id",BenchmarkPolicy.SCHEDULE_ID);out.put("high_opt_in",highOptIn);out.put("profile_8_4_opt_in",eightBatch);out.put("profile_8_8_opt_in",eightBoth);
  out.put("biometric_gate","ANDROID_STRONG_CALLBACK");out.put("model_sha256",ModelProfile.INSTRUCT.sha);
  out.put("checks",checksJson);out.put("runs",runs);out.put("profile_medians",summaries(trials));out.put("passed",pass);out.put("failed",fail);out.put("skipped",skip);out.put("total",JSON_NAMES.length+TRIAL_NAMES.length);
  String payload=out.toString();
  String sha=CommanderActivity.toHex(MessageDigest.getInstance("SHA-256").digest(payload.getBytes(StandardCharsets.UTF_8)));
  JSONObject envelope=new JSONObject();envelope.put("payload_json",payload);envelope.put("payload_sha256",sha);envelope.put("integrity_note","checksum_only_not_signed");
  String raw=envelope.toString(2);if(raw.getBytes(StandardCharsets.UTF_8).length>16384)throw new IllegalArgumentException("receipt exceeds limit");return raw;
 }
}
