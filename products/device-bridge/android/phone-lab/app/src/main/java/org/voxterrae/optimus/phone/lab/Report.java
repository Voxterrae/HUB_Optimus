package org.voxterrae.optimus.phone.lab;
import android.util.JsonReader;
import android.util.JsonToken;
import java.io.*;
import java.math.BigDecimal;
import java.nio.charset.*;
import java.time.OffsetDateTime;
import java.util.*;

final class Report {
 static final int MAX_BYTES=262144;
 final String display;
 private Report(String display){this.display=display;}
 static Report read(InputStream input) throws IOException {
  byte[] bytes;
  try(InputStream in=input; ByteArrayOutputStream out=new ByteArrayOutputStream()){
   if(in==null) throw new IOException("Archivo no disponible");
   byte[] buffer=new byte[4096]; int n;
   while((n=in.read(buffer))!=-1) {
    if(out.size()+n>MAX_BYTES) throw new IOException("Informe demasiado grande");
    out.write(buffer,0,n);
   }
   bytes=out.toByteArray();
  }
  CharsetDecoder decoder=StandardCharsets.UTF_8.newDecoder()
    .onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT);
  String s=decoder.decode(java.nio.ByteBuffer.wrap(bytes)).toString();
  Object val;
  try(JsonReader r=new JsonReader(new StringReader(s))){
   r.setLenient(false); val=parse(r,0);
   if(r.peek()!=JsonToken.END_DOCUMENT) throw new IOException("JSON con datos adicionales");
  }
  Map<String,Object> root=object(val);
  fields(root,Set.of("device_id","observed_at","policy_revision","metrics"),Set.of());
  // Opaque ID only. Never display or export it.
  String id=string(root.get("device_id"));
  if(!id.matches("[A-Za-z0-9_-]{8,64}")) throw new IOException("Identidad opaca inválida");
  String when=string(root.get("observed_at"));
  try{OffsetDateTime.parse(when);}catch(Exception e){throw new IOException("Fecha sin zona válida");}
  if(!(root.get("policy_revision") instanceof BigDecimal rev) || rev.scale()>0 || rev.signum()<0)
   throw new IOException("Revisión inválida");
  Map<String,Object> metrics=object(root.get("metrics"));
  if(metrics.size()>100)throw new IOException("Demasiadas métricas");
  StringBuilder out=new StringBuilder("INFORME IMPORTADO · NO ES UNA LECTURA ACTUAL\n")
    .append("Fecha del origen: ").append(when).append("\nRevisión: ").append(rev.toPlainString()).append("\n")
    .append("Métricas: ").append(metrics.size()).append("\n\n");
  for(Map.Entry<String,Object> e:metrics.entrySet()){
   Map<String,Object> m=object(e.getValue());
   fields(m,Set.of("value","source","availability"),Set.of("unit"));
   String source=string(m.get("source"));
   String availability=string(m.get("availability"));
   if(!Set.of("available","unavailable").contains(availability))throw new IOException("Disponibilidad desconocida");
   Object unit=m.get("unit"); if(unit!=null && !(unit instanceof String))throw new IOException("Unidad inválida");
   Object value=m.get("value");
   out.append(e.getKey()).append("\n")
      .append(availability.equals("unavailable")||value==null?"No disponible":render(value));
   if(unit instanceof String u && !u.isEmpty())out.append(" ").append(u);
   out.append("\nFuente declarada: ").append(source).append("\n\n");
  }
  return new Report(out.toString());
 }
 private static void fields(Map<String,Object> v,Set<String> required,Set<String> optional)throws IOException{
  if(!v.keySet().containsAll(required))throw new IOException("Campos obligatorios ausentes");
  for(String key:v.keySet())if(!required.contains(key)&&!optional.contains(key))throw new IOException("Campo no admitido");
 }
 @SuppressWarnings("unchecked") private static Map<String,Object> object(Object v)throws IOException{
  if(!(v instanceof Map)) throw new IOException("Se requiere objeto JSON");
  return (Map<String,Object>)v;
 }
 private static String string(Object v)throws IOException{
  if(!(v instanceof String s) || s.isEmpty())throw new IOException("Cadena ausente o inválida");
  return s;
 }
 private static String render(Object v){return String.valueOf(v);}
 private static Object parse(JsonReader r,int depth)throws IOException {
  if(depth>8)throw new IOException("JSON demasiado profundo");
  switch(r.peek()){
   case BEGIN_OBJECT:
    Map<String,Object> map=new LinkedHashMap<>();
    r.beginObject();
    while(r.hasNext()){
     String key=r.nextName();
     if(key.length()>128||map.containsKey(key)||map.size()>=256)throw new IOException("Clave duplicada o límite excedido");
     map.put(key,parse(r,depth+1));
    }
    r.endObject(); return map;
   case BEGIN_ARRAY:
    List<Object> list=new ArrayList<>();
    r.beginArray();
    while(r.hasNext()){if(list.size()>=256)throw new IOException("Lista excesiva"); list.add(parse(r,depth+1));}
    r.endArray(); return list;
   case STRING:
    String s=r.nextString(); if(s.length()>4096)throw new IOException("Texto excesivo"); return s;
   case NUMBER:
    String num=r.nextString();
    if(num.length()>64)throw new IOException("Número excesivo");
    try{BigDecimal n=new BigDecimal(num);if(Math.abs((long)n.scale())>128)throw new IOException("Exponente excesivo");return n;}
    catch(NumberFormatException e){throw new IOException("Número inválido");}
   case BOOLEAN:return r.nextBoolean();
   case NULL:r.nextNull();return null;
   default:throw new IOException("JSON inválido");
  }
 }
}
