package org.voxterrae.optimus.phone.lab;

import android.app.Activity;
import android.app.ActivityManager;
import android.content.Intent;
import android.graphics.Color;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.net.Uri;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.PowerManager;
import android.os.StatFs;
import android.os.SystemClock;
import android.view.WindowManager;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;
import static android.hardware.biometrics.BiometricManager.Authenticators.BIOMETRIC_STRONG;

public final class CommanderActivity extends Activity {
 static final long MODEL_SIZE=ModelProfile.SIZE;
 static final long MIN_RAM=5L*1024*1024*1024;
 static final int MAX_BYTES=2048, PICK=420;
 static final AtomicLong NEXT=new AtomicLong();
 static final AtomicBoolean BUSY=new AtomicBoolean();
 static final ExecutorService IO=Executors.newSingleThreadExecutor();
 static final boolean ENGINE;
 static { boolean ok=false;try{System.loadLibrary("optimus_llama");ok=true;}catch(UnsatisfiedLinkError ignored){} ENGINE=ok; }
 static native byte[] nativeRun(long id,String model,byte[] prompt,int modelKind,int threads);
 static native byte[] nativeBenchmarkRun(long id,String model,byte[] prompt,int batchThreads,int generationThreads,boolean highOptIn,long remainingMs);
 static native void nativeCancel(long id);
 private volatile long activeId=0;
 private int epoch=0;
 private CancellationSignal auth;
 private TextView status, output;
 private EditText prompt;
 private Spinner profileChoice;
 private PowerManager power;
 private boolean listenerRegistered=false;
 private final PowerManager.OnThermalStatusChangedListener thermalListener=t->{
  if(t>=PowerManager.THERMAL_STATUS_MODERATE && activeId!=0) cancel("Cancelado · Estado térmico Android moderado o superior");
 };
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
  power=getSystemService(PowerManager.class);
  ScrollView scroll=new ScrollView(this);
  LinearLayout layout=new LinearLayout(this);
  layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(dp(22),dp(26),dp(22),dp(26));
  layout.setBackgroundColor(Color.rgb(8,23,34));scroll.addView(layout);
  TextView brand=new TextView(this);brand.setText("HUB_OPTIMUS / COMMANDER LAB 0.2.7");brand.setTextColor(Color.rgb(57,196,234));brand.setTextSize(15);layout.addView(brand);
  TextView title=new TextView(this);title.setText("Qwen local · ARM64 CPU");title.setTextSize(27);title.setTextColor(Color.WHITE);title.setAccessibilityHeading(true);layout.addView(title);
  TextView desc=new TextView(this);desc.setText("Dos modelos separados · 2,50 GB cada uno\nInstruct directo / Thinking razonamiento. Sin red, shell, ADB, Astra ni GPU. Respuesta no verificada.");desc.setTextSize(15);desc.setTextColor(Color.rgb(176,207,222));layout.addView(desc);
  profileChoice=new Spinner(this);ArrayAdapter<String> pa=new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,new String[]{ModelProfile.INSTRUCT.label,ModelProfile.THINKING.label});profileChoice.setAdapter(pa);profileChoice.setContentDescription("Perfil de modelo local");profileChoice.setSelection(0);layout.addView(profileChoice);
  Button importBtn=new Button(this);importBtn.setText("Importar GGUF local verificado");importBtn.setMinHeight(dp(48));importBtn.setAllCaps(false);layout.addView(importBtn);importBtn.setOnClickListener(v->choose());
  prompt=new EditText(this);prompt.setHint("Pregunta o /help");prompt.setContentDescription("Pregunta local o comando permitido");prompt.setTextColor(Color.WHITE);prompt.setTextSize(16);prompt.setSingleLine(false);prompt.setMaxLines(5);layout.addView(prompt);
  Button run=new Button(this);run.setText("Ejecutar consulta local");run.setMinHeight(dp(48));run.setAllCaps(false);layout.addView(run);run.setOnClickListener(v->requestRun());
  Button stop=new Button(this);stop.setText("Cancelar / limpiar");stop.setMinHeight(dp(48));stop.setAllCaps(false);layout.addView(stop);stop.setOnClickListener(v->{cancel("Cancelado / limpio");prompt.setText("");});
  status=new TextView(this);status.setTextSize(16);status.setTextColor(Color.rgb(57,196,234));layout.addView(status);
  output=new TextView(this);output.setTextColor(Color.WHITE);output.setTextSize(16);output.setTextIsSelectable(false);layout.addView(output);
  LabInsets.install(this,scroll);
  showState();
 }
 private ModelProfile selected(){return profileChoice.getSelectedItemPosition()==1?ModelProfile.THINKING:ModelProfile.INSTRUCT;}
 private void showState(){status.setText("Motor ARM64 "+(ENGINE?"cargado":"no disponible")+" · Instruct "+(ModelProfile.INSTRUCT.present(this)?"importado":"ausente")+" · Thinking "+(ModelProfile.THINKING.present(this)?"importado":"ausente")+" · offline");}
 private void choose(){
  if(BUSY.get()){status.setText("Operación en curso");return;}
  Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);
  i.setType("application/octet-stream");i.addCategory(Intent.CATEGORY_OPENABLE);
  i.putExtra(Intent.EXTRA_MIME_TYPES,new String[]{"application/octet-stream","application/x-gguf","*/*"});
  i.putExtra(Intent.EXTRA_LOCAL_ONLY,true);i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
  try{startActivityForResult(i,PICK);}catch(Exception e){status.setText("Selector local no disponible");}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);
  if(request!=PICK||result!=RESULT_OK||data==null||data.getData()==null)return;
  Uri uri=data.getData();if(!"content".equals(uri.getScheme())){status.setText("Proveedor local requerido");return;}
  authorize("Importar GGUF local",()->startImport(uri));
 }
 private void requestRun(){
  String q=prompt.getText().toString().trim();
  if(q.equals("/help")){output.setText("/help · /estado · /limpiar\nPreguntas locales breves. /demo y /casos aún no integrados. Sin shell.");return;}
  if(q.equals("/estado")){showState();return;}
  if(q.equals("/limpiar")){cancel("Limpio");prompt.setText("");return;}
  if(q.startsWith("/")){status.setText("Comando no disponible");return;}
  byte[] bytes=q.getBytes(StandardCharsets.UTF_8);
  if(bytes.length<1||bytes.length>MAX_BYTES){status.setText("Pregunta de 1–2048 bytes UTF-8");return;}
  if(!ENGINE){status.setText("Biblioteca ARM64 no cargada");return;}
  ModelProfile p=selected();if(!p.present(this)){status.setText("Importa primero el GGUF exacto de "+p.label);return;}
  authorize("Consulta local CPU · "+p.label,()->startInference(bytes,p));
 }
 private void authorize(String action,Runnable done){
  if(BUSY.get()){status.setText("Operación en curso");return;}
  BiometricManager manager=getSystemService(BiometricManager.class);
  if(manager==null||manager.canAuthenticate(BIOMETRIC_STRONG)!=BiometricManager.BIOMETRIC_SUCCESS){status.setText("Biometría fuerte no disponible · denegado");return;}
  final int request=++epoch;
  if(auth!=null)auth.cancel();
  auth=new CancellationSignal();
  new BiometricPrompt.Builder(this).setTitle("Optimus Commander · Acceso local")
   .setSubtitle(action).setAllowedAuthenticators(BIOMETRIC_STRONG)
   .setNegativeButton("Cancelar",getMainExecutor(),(d,w)->{if(request==epoch){++epoch;status.setText("Cancelado");}})
   .build().authenticate(auth,getMainExecutor(),new BiometricPrompt.AuthenticationCallback(){
    @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result){
     if(request!=epoch||isFinishing())return;
     if(result.getAuthenticationType()!=BiometricPrompt.AUTHENTICATION_RESULT_TYPE_BIOMETRIC){status.setText("Denegado");return;}
     done.run();
    }
    @Override public void onAuthenticationError(int code,CharSequence text){if(request==epoch){++epoch;status.setText("Autenticación no completada");}}
   });
 }
 private long begin(boolean inference){
  if(power==null||!listenerRegistered||power.getCurrentThermalStatus()>=PowerManager.THERMAL_STATUS_MODERATE){status.setText("Estado térmico no apto");return 0;}
  if(inference){
   ActivityManager m=getSystemService(ActivityManager.class);
   if(m==null){status.setText("Memoria no disponible");return 0;}
   ActivityManager.MemoryInfo info=new ActivityManager.MemoryInfo();m.getMemoryInfo(info);
   if(info.lowMemory||info.availMem<MIN_RAM){status.setText("Memoria disponible insuficiente (mín. 5 GiB)");return 0;}
  }
  if(!BUSY.compareAndSet(false,true)){status.setText("Operación en curso");return 0;}
  long id=NEXT.incrementAndGet();activeId=id;output.setText("");return id;
 }
 static boolean ramOk(android.content.Context c){ActivityManager m=c.getSystemService(ActivityManager.class);if(m==null)return false;ActivityManager.MemoryInfo info=new ActivityManager.MemoryInfo();m.getMemoryInfo(info);return !info.lowMemory&&info.availMem>=MIN_RAM;}
 private boolean valid(long id){return activeId==id && power!=null && power.getCurrentThermalStatus()<PowerManager.THERMAL_STATUS_MODERATE;}
 private void finish(long id,String message,String value){
  BUSY.set(false);
  runOnUiThread(()->{if(activeId!=id||isFinishing())return;activeId=0;status.setText(message);output.setText(value);});
 }
 private void startImport(Uri uri){
  long id=begin(false);if(id==0)return;
  status.setText("Importando archivo local y verificando SHA-256…");
  IO.execute(()->{
   File tmp=null;String result="GGUF denegado · archivo inválido, cancelado o espacio insuficiente";
   try{
    if(!valid(id))throw new IOException();
    if(new StatFs(getFilesDir().getAbsolutePath()).getAvailableBytes()<MODEL_SIZE+256L*1024*1024)throw new IOException();
    tmp=File.createTempFile("gguf-import-",".part",getFilesDir());
    MessageDigest digest=MessageDigest.getInstance("SHA-256");long read=0;long started=SystemClock.elapsedRealtime();
    byte[] buf=new byte[1024*1024];
    try(InputStream is=getContentResolver().openInputStream(uri);FileOutputStream os=new FileOutputStream(tmp)){
     if(is==null)throw new IOException();
     int n;while((n=is.read(buf))!=-1){
      if(!valid(id)||SystemClock.elapsedRealtime()-started>600000||read+n>MODEL_SIZE)throw new IOException();
      digest.update(buf,0,n);os.write(buf,0,n);read+=n;
     }
     os.getFD().sync();
    }
    if(!valid(id)||read!=MODEL_SIZE)throw new IOException();
    ModelProfile matched=ModelProfile.fromDigest(toHex(digest.digest()));
    if(matched==null)throw new IOException();
    File dest=matched.file(this);
    if(dest.exists()){result="Ya existe "+matched.label+" · no sobrescrito";}
    else{
     // Serialized by BUSY, private app directory; never replace existing model.
     if(!tmp.setReadOnly())throw new IOException();
     Files.move(tmp.toPath(),dest.toPath(),StandardCopyOption.ATOMIC_MOVE);
     tmp=null;result="GGUF verificado · "+matched.label;
    }
   }catch(Exception ignored){}
   finally{if(tmp!=null)tmp.delete();finish(id,result,"");}
  });
 }
 // API 30 compatible; no dependency on Java 17 HexFormat Android API support.
 static String toHex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b){s.append("0123456789abcdef".charAt((x>>>4)&15));s.append("0123456789abcdef".charAt(x&15));}return s.toString();}
 private boolean verifyModel(long id,ModelProfile profile)throws Exception{return verifyModelFile(profile.file(this),profile,()->valid(id));}
 static boolean verifyModelFile(File file,ModelProfile profile,java.util.function.BooleanSupplier valid)throws Exception{
  MessageDigest digest=MessageDigest.getInstance("SHA-256");long read=0;long started=SystemClock.elapsedRealtime();
  byte[] buf=new byte[1024*1024];
  try(InputStream in=new FileInputStream(file)){
   int n;while((n=in.read(buf))!=-1){
    if(!valid.getAsBoolean()||read+n>MODEL_SIZE||SystemClock.elapsedRealtime()-started>120000)return false;
    digest.update(buf,0,n);read+=n;
   }
  }
  return valid.getAsBoolean()&&read==MODEL_SIZE&&toHex(digest.digest()).equals(profile.sha);
 }
 private void startInference(byte[] bytes,ModelProfile profile){
  long id=begin(true);if(id==0)return;
  status.setText("Verificando SHA-256 local · CPU 1 hilo · 64 tokens / 120 s");
  IO.execute(()->{
   String text="";String msg="Inferencia no completada";
   long begun=SystemClock.elapsedRealtime();
   try{
    if(!valid(id)||!profile.present(this)||!verifyModel(id,profile)||!ramOk(this)||!valid(id))throw new IOException();
    NativeResult result=NativeResult.parse(nativeRun(id,profile.file(this).getAbsolutePath(),bytes,profile.nativeKind,1));
    if(!valid(id))throw new IOException();
    text=result.finalText(profile);
    String duration=" · "+result.totalMs/1000.0+" s · "+result.generatedTokens+" tokens · prefill "+result.prefillMs+" ms";
    if(!result.eog){text="";msg="Límite de 64 tokens · respuesta incompleta"+duration;}
    else if(text.isEmpty()){msg="Sin respuesta final"+duration;}
    else{msg="Respuesta local no verificada"+duration;}
   }catch(Exception|LinkageError ignored){}
   finally{finish(id,msg,text);}
  });
 }
 private void cancel(String reason){
  long id=activeId;activeId=0;++epoch;if(auth!=null){auth.cancel();auth=null;}
  if(id!=0&&ENGINE)nativeCancel(id);
  output.setText("");status.setText(reason);
 }
 @Override protected void onStart(){
  super.onStart();
  if(power!=null){try{power.addThermalStatusListener(getMainExecutor(),thermalListener);listenerRegistered=true;}catch(RuntimeException ignored){listenerRegistered=false;}}
 }
 @Override protected void onStop(){
  cancel("Bloqueado · operaciones detenidas al salir");prompt.setText("");
  if(power!=null&&listenerRegistered){power.removeThermalStatusListener(thermalListener);listenerRegistered=false;}
  super.onStop();
 }
}
