package org.voxterrae.optimus.phone.lab;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import org.json.JSONObject;
final class NativeResult {
 static final int HEADER=29;
 final boolean eog; final int promptTokens,generatedTokens,loadMs,prepareMs,prefillMs,generationMs,totalMs;
 final String output;
 private NativeResult(boolean eog,int[] n,String output){
  this.eog=eog;promptTokens=n[0];generatedTokens=n[1];loadMs=n[2];prepareMs=n[3];prefillMs=n[4];generationMs=n[5];totalMs=n[6];this.output=output;
 }
 static NativeResult parse(byte[] b)throws IOException{
  if(b==null||b.length<HEADER||b.length>HEADER+16384||(b[0]!=0&&b[0]!=1))throw new IOException("Frame inválido");
  ByteBuffer bb=ByteBuffer.wrap(b,1,HEADER-1).order(ByteOrder.BIG_ENDIAN);
  int[] n=new int[7];for(int i=0;i<n.length;i++)n[i]=bb.getInt();
  if(n[0]<1||n[0]>512||n[1]<0||n[1]>64)throw new IOException("Conteo fuera de límite");
  for(int i=2;i<n.length;i++)if(n[i]<0||n[i]>180000)throw new IOException("Tiempo fuera de límite");
  return new NativeResult(b[0]==0,n,new String(b,HEADER,b.length-HEADER,StandardCharsets.UTF_8).trim());
 }
 String finalText(ModelProfile p){
  if(!eog)return "";
  if(p==ModelProfile.THINKING){
   int marker=output.indexOf("</think>");return marker<0?"":output.substring(marker+"</think>".length()).trim();
  }
  if(output.contains("<think>")||output.contains("</think>"))return "";
  return output;
 }
 JSONObject metrics()throws Exception{
  JSONObject o=new JSONObject();o.put("stop_reason",eog?"EOG":"TOKEN_LIMIT");o.put("prompt_tokens",promptTokens);o.put("generated_tokens",generatedTokens);
  o.put("load_ms",loadMs);o.put("prepare_ms",prepareMs);o.put("prefill_ms",prefillMs);o.put("generation_ms",generationMs);o.put("total_ms",totalMs);return o;
 }
}
