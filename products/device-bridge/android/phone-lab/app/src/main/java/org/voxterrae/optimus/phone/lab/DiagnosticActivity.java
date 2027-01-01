package org.voxterrae.optimus.phone.lab;
import android.app.Activity;
import android.content.Intent;
import android.graphics.Color;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.net.Uri;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.os.PowerManager;
import android.os.BatteryManager;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.WindowManager;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import static android.hardware.biometrics.BiometricManager.Authenticators.BIOMETRIC_STRONG;

/** Non-exported screen. Fixed fixtures only, real biometric per selected batch. */
public final class DiagnosticActivity extends Activity {
 private static final int EXPORT=482;
 private TextView status,results;
 private Button run,save,share;
 private CheckBox high,profile8Batch,profile8Both;
 private volatile long activeId=0;
 private int epoch=0;
 private CancellationSignal auth;
 private PowerManager power;
 private volatile boolean listenerRegistered=false;
 private volatile int runningThreads=1;
 private final java.util.concurrent.atomic.AtomicInteger peakThermal=new java.util.concurrent.atomic.AtomicInteger(-1);
 private volatile long batchDeadline=0;
 private final Handler watch=new Handler(Looper.getMainLooper());
 private final Runnable monitor=new Runnable(){public void run(){
  if(activeId==0)return;
  int t=thermal(),n=runningThreads;
  if(t>=0)peakThermal.accumulateAndGet(t,Math::max);
  if(SystemClock.elapsedRealtime()>=batchDeadline||t<0||t>=PowerManager.THERMAL_STATUS_MODERATE||cpus()<n||lowMemory()||
     (n>4&&(t!=PowerManager.THERMAL_STATUS_NONE||battery()<BenchmarkPolicy.HIGH_MIN_BATTERY))){
   cancel("Detenido por límite de seguridad; no reintentar automáticamente");return;
  }
  watch.postDelayed(this,500);
 }};
 private String receipt=null,pendingExport=null;
 private final PowerManager.OnThermalStatusChangedListener thermalListener=t->{
  if(t>=0)peakThermal.accumulateAndGet(t,Math::max);
  if((t<0||t>=PowerManager.THERMAL_STATUS_MODERATE||(runningThreads>4&&t!=PowerManager.THERMAL_STATUS_NONE))&&activeId!=0)cancel("Cancelado por estado térmico Android");
 };
 private static String rateText(long milli){return milli<0?"No disponible":String.format(java.util.Locale.ROOT,"%.3f",milli/1000.0);}
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 private Button button(LinearLayout layout,String text){
  Button b=new Button(this);b.setText(text);b.setAllCaps(false);b.setMinHeight(dp(48));layout.addView(b);return b;
 }
 @Override protected void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
  power=getSystemService(PowerManager.class);
  ScrollView scroll=new ScrollView(this);
  LinearLayout layout=new LinearLayout(this);layout.setOrientation(LinearLayout.VERTICAL);layout.setPadding(dp(22),dp(26),dp(22),dp(26));scroll.addView(layout);
  TextView brand=new TextView(this);brand.setText("HUB_OPTIMUS / LAB 0.2.7");brand.setTextColor(Color.rgb(57,196,234));brand.setTextSize(15);layout.addView(brand);
  TextView title=new TextView(this);title.setText("Pruebas sintéticas");title.setTextColor(Color.WHITE);title.setTextSize(28);title.setAccessibilityHeading(true);layout.addView(title);
  TextView desc=new TextView(this);desc.setText("5 pruebas JSON, 3 de calidad y 3 bloques rotados de un parte español sintético. Perfil lote/generación 4/4 obligatorio; 6/4, 6/6, 8/4 y 8/8 opcionales. Se detiene ante un fallo. Pausa 3 s; límite de lote 8 min. Sin prompts ni respuestas en recibo.");desc.setTextColor(Color.rgb(176,207,222));desc.setTextSize(16);layout.addView(desc);
  high=new CheckBox(this);high.setText("Autorizar perfiles 6/4 y 6/6 solo con térmica NORMAL, batería ≥35 %, RAM y CPU aptas");high.setTextColor(Color.WHITE);high.setChecked(false);layout.addView(high);

  profile8Batch=new CheckBox(this);profile8Batch.setText("Incluir 8/4 (lote 8, generación 4)");profile8Batch.setTextColor(Color.WHITE);profile8Batch.setChecked(false);profile8Batch.setEnabled(false);layout.addView(profile8Batch);
  profile8Both=new CheckBox(this);profile8Both.setText("Incluir control 8/8");profile8Both.setTextColor(Color.WHITE);profile8Both.setChecked(false);profile8Both.setEnabled(false);layout.addView(profile8Both);
  high.setOnCheckedChangeListener((button,checked)->{
   profile8Batch.setEnabled(checked);profile8Both.setEnabled(checked);
   if(!checked){profile8Batch.setChecked(false);profile8Both.setChecked(false);}
  });
  run=button(layout,"Autorizar y ejecutar con biometría");run.setOnClickListener(v->authorize());
  Button arm=button(layout,"Armar una petición USB (60 s)");arm.setOnClickListener(v->status.setText(LabUsbGate.arm(this)?"USB armado 60 s · una petición · luego biometría":"USB no armado"));
  Button stop=button(layout,"Cancelar");stop.setOnClickListener(v->cancel("Cancelado"));
  save=button(layout,"Guardar recibo sintético JSON");save.setEnabled(false);save.setOnClickListener(v->chooseExport());
  share=button(layout,"Autorizar una lectura USB del recibo (60 s)");share.setEnabled(false);share.setOnClickListener(v->status.setText(LabUsbGate.grantReceipt(this,receipt)?"Lectura USB del recibo autorizada una vez durante 60 s":"Lectura no autorizada"));
  status=new TextView(this);status.setTextColor(Color.rgb(57,196,234));status.setTextSize(16);layout.addView(status);
  results=new TextView(this);results.setTextColor(Color.WHITE);results.setTextSize(16);results.setTextIsSelectable(false);layout.addView(results);
  LabInsets.install(this,scroll);
  status.setText("Bloqueado · biometría fuerte requerida");
 }
 void requestUsbRun(){if(!isFinishing())authorize();}
 private void authorize(){
  if(!run.isEnabled()||CommanderActivity.BUSY.get()){status.setText("Operación en curso");return;}
  BiometricManager manager=getSystemService(BiometricManager.class);
  if(manager==null||manager.canAuthenticate(BIOMETRIC_STRONG)!=BiometricManager.BIOMETRIC_SUCCESS){status.setText("Biometría fuerte no disponible · denegado");return;}
  final int request=++epoch;final boolean highMeasure=high.isChecked();final boolean eightBatch=highMeasure&&profile8Batch.isChecked(),eightBoth=highMeasure&&profile8Both.isChecked();
  if(auth!=null)auth.cancel();auth=new CancellationSignal();
  LabUsbGate.revoke(this);receipt=null;save.setEnabled(false);share.setEnabled(false);results.setText("");run.setEnabled(false);
  new BiometricPrompt.Builder(this).setTitle("Optimus LAB · pruebas sintéticas")
   .setSubtitle(highMeasure?"4/4, 6/4 y 6/6"+(eightBatch?", 8/4":"")+(eightBoth?", 8/8":"")+" CPU condicionados a seguridad.":"Perfil 4/4 CPU condicionado a seguridad.")
   .setAllowedAuthenticators(BIOMETRIC_STRONG)
   .setNegativeButton("Cancelar",getMainExecutor(),(d,w)->{if(request==epoch){++epoch;run.setEnabled(true);status.setText("Cancelado");}})
   .build().authenticate(auth,getMainExecutor(),new BiometricPrompt.AuthenticationCallback(){
    @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result){
     if(request!=epoch||isFinishing())return;
     if(result.getAuthenticationType()!=BiometricPrompt.AUTHENTICATION_RESULT_TYPE_BIOMETRIC){cancel("Denegado");return;}
     startTests(highMeasure,eightBatch,eightBoth);
    }
    @Override public void onAuthenticationError(int code,CharSequence text){if(request==epoch){++epoch;run.setEnabled(true);status.setText("Autenticación no completada");}}
   });
 }
 private int thermal(){
  if(power==null||!listenerRegistered)return -1;
  try{int t=power.getCurrentThermalStatus();return t>=0&&t<=PowerManager.THERMAL_STATUS_SHUTDOWN?t:-1;}catch(RuntimeException e){return -1;}
 }
 private int battery(){
  try{BatteryManager b=getSystemService(BatteryManager.class);int v=b==null?-1:b.getIntProperty(BatteryManager.BATTERY_PROPERTY_CAPACITY);return v>=0&&v<=100?v:-1;}catch(RuntimeException e){return -1;}
 }
 private boolean lowMemory(){
  try{android.app.ActivityManager m=getSystemService(android.app.ActivityManager.class);if(m==null)return true;android.app.ActivityManager.MemoryInfo info=new android.app.ActivityManager.MemoryInfo();m.getMemoryInfo(info);return info.lowMemory;}catch(RuntimeException e){return true;}
 }
 private int cpus(){return Math.min(8,Runtime.getRuntime().availableProcessors());}
 private boolean valid(long id){int t=thermal();return activeId==id&&SystemClock.elapsedRealtime()<batchDeadline&&t>=0&&t<PowerManager.THERMAL_STATUS_MODERATE;}
 private boolean waitBetween(long id){
  long until=SystemClock.elapsedRealtime()+BenchmarkPolicy.PAUSE_MS;
  while(SystemClock.elapsedRealtime()<until){if(!valid(id))return false;try{Thread.sleep(100);}catch(InterruptedException e){Thread.currentThread().interrupt();return false;}}
  return valid(id);
 }
 private SyntheticLab.Trial runTrial(long id,int idx,boolean highOptIn){
  int[] pair=SyntheticLab.pair(idx);int batch=pair[0],gen=pair[1],threads=Math.max(batch,gen),q=SyntheticLab.questionIndex(idx),before=thermal();
  if(!valid(id)||!BenchmarkPolicy.allowedPair(batch,gen,before,battery(),cpus(),CommanderActivity.ramOk(this),highOptIn))return SyntheticLab.Trial.skip("GUARD",idx);
  File model=ModelProfile.INSTRUCT.file(this);if(!ModelProfile.INSTRUCT.present(this))return SyntheticLab.Trial.skip("MODEL_MISSING",idx);
  runOnUiThread(()->{if(activeId==id)status.setText("LAB "+SyntheticLab.TRIAL_NAMES[idx]+" · lote/generación "+batch+"/"+gen);});
  runningThreads=threads;peakThermal.set(before);
  try{
   if(!valid(id)||!BenchmarkPolicy.allowedPair(batch,gen,thermal(),battery(),cpus(),CommanderActivity.ramOk(this),highOptIn))return SyntheticLab.Trial.skip("GUARD",idx);
   int startedThermal=thermal();if(startedThermal<0||startedThermal>=PowerManager.THERMAL_STATUS_MODERATE||(threads>4&&startedThermal!=0))return SyntheticLab.Trial.skip("GUARD",idx);
   peakThermal.accumulateAndGet(startedThermal,Math::max);
   long remaining=batchDeadline-SystemClock.elapsedRealtime();
   if(remaining<=0)return SyntheticLab.Trial.skip("GUARD",idx);
   NativeResult r=NativeResult.parse(CommanderActivity.nativeBenchmarkRun(id,model.getAbsolutePath(),SyntheticLab.QUESTIONS[q].getBytes(StandardCharsets.UTF_8),batch,gen,highOptIn,remaining));
   int after=thermal();
   if(!valid(id)||lowMemory()||cpus()<threads||(threads>4&&(after!=0||battery()<BenchmarkPolicy.HIGH_MIN_BATTERY)))return SyntheticLab.Trial.skip("GUARD",idx);
   int peak=peakThermal.accumulateAndGet(after,Math::max);
   if(peak>=PowerManager.THERMAL_STATUS_MODERATE||(threads>4&&peak!=0))return SyntheticLab.Trial.skip("GUARD",idx);
   return SyntheticLab.Trial.measured(r,SyntheticLab.EXPECTED[q],idx,before,after,peak);
  }catch(Exception|LinkageError ignored){return SyntheticLab.Trial.error(idx);}
  finally{runningThreads=1;}
 }
 private void startTests(boolean highMeasure,boolean eightBatch,boolean eightBoth){
  int current=thermal();if(current<0||current>=PowerManager.THERMAL_STATUS_MODERATE){run.setEnabled(true);status.setText("Estado térmico no apto");return;}
  if(!CommanderActivity.BUSY.compareAndSet(false,true)){run.setEnabled(true);status.setText("Operación en curso");return;}
  final long id=CommanderActivity.NEXT.incrementAndGet();activeId=id;batchDeadline=SystemClock.elapsedRealtime()+BenchmarkPolicy.MAX_BATCH_MS;watch.removeCallbacks(monitor);watch.post(monitor);
  status.setText("Ejecutando pruebas fijas · sin red");
  CommanderActivity.IO.execute(()->{
   String output=null;String summary=null;
   try{
    if(!valid(id))throw new IOException();
    LinkedHashMap<String,String> checks=SyntheticLab.fixtures();
    LinkedHashMap<String,SyntheticLab.Trial> trials=new LinkedHashMap<>();
    String skipReason="MODEL_MISSING";
    boolean ready=false;
    if(CommanderActivity.ENGINE&&ModelProfile.INSTRUCT.present(this)){
     skipReason="GUARD";
     if(valid(id)&&CommanderActivity.ramOk(this)){
      skipReason="MODEL_INVALID";
      ready=CommanderActivity.verifyModelFile(ModelProfile.INSTRUCT.file(this),ModelProfile.INSTRUCT,()->valid(id));
     }
    }
    boolean prior=ready&&checks.values().stream().allMatch(SyntheticLab.PASS::equals);
    for(int idx=0;idx<3;idx++){
     SyntheticLab.Trial t=prior?runTrial(id,idx,false):SyntheticLab.Trial.skip(ready?"BASELINE_OR_PREVIOUS_FAIL":skipReason,idx);
     trials.put(SyntheticLab.TRIAL_NAMES[idx],t);
     prior=prior&&SyntheticLab.PASS.equals(t.state);
     if(!valid(id))throw new IOException();
     if(prior&&!waitBetween(id))throw new IOException();
    }
    // Rotate exact planned slots. Unselected optional slots do not break prior PASS.
    for(int idx=3;idx<SyntheticLab.TRIAL_NAMES.length;idx++){
     int[] p=SyntheticLab.pair(idx);
     boolean selected=BenchmarkPolicy.selected(p[0],p[1],highMeasure,eightBatch,eightBoth);
     SyntheticLab.Trial t=!selected?SyntheticLab.Trial.skip("OPT_OUT",idx):
          prior?runTrial(id,idx,highMeasure):SyntheticLab.Trial.skip("BASELINE_OR_PREVIOUS_FAIL",idx);
     trials.put(SyntheticLab.TRIAL_NAMES[idx],t);
     if(selected)prior=SyntheticLab.PASS.equals(t.state);
     if(!valid(id))throw new IOException();
     if(selected&&prior&&!waitBetween(id))throw new IOException();
    }
    output=SyntheticLab.receipt(checks,trials,highMeasure,eightBatch,eightBoth);
    StringBuilder s=new StringBuilder();for(String key:checks.keySet())s.append(key).append(": ").append(checks.get(key)).append("\n");
    for(String key:trials.keySet()){
     SyntheticLab.Trial t=trials.get(key);s.append(key).append(": ").append(t.state).append(" · ").append(t.reason);
     if(t.metrics!=null)s.append(" · ").append(t.metrics.totalMs).append(" ms · ").append(t.metrics.generatedTokens).append(" tokens");
     s.append("\n");
    }
    org.json.JSONObject med=SyntheticLab.summaries(trials);
    s.append("\nMedianas del parte sintético (3/3 PASS por perfil):\n");
    for(int i=0;i<BenchmarkPolicy.PAIR_COUNT;i++){
     int[] p=BenchmarkPolicy.profile(i);org.json.JSONObject o=med.getJSONObject("b"+p[0]+"_g"+p[1]);
     s.append(p[0]).append("/").append(p[1]).append(" hilo(s) lote/generación — ").append(o.getInt("samples")).append("/3");
     if(o.has("total_ms"))s.append(" · prefill ").append(o.getLong("prefill_ms")).append(" ms · generación ").append(o.getLong("generation_ms")).append(" ms · total ").append(o.getLong("total_ms")).append(" ms\n  tasas (tok/s): prefill ").append(rateText(o.getLong("prefill_millitokens_per_s"))).append(" · generación ").append(rateText(o.getLong("generation_millitokens_per_s"))).append(" · total ").append(rateText(o.getLong("total_millitokens_per_s")));
     s.append("\n");
    }
    summary=s.toString();
   }catch(Exception|LinkageError ignored){}
   finally{
    CommanderActivity.BUSY.set(false);
    final String done=output,shown=summary;
    runOnUiThread(()->{
     if(activeId!=id||isFinishing())return;activeId=0;watch.removeCallbacks(monitor);run.setEnabled(true);
     if(done==null){status.setText("Pruebas no completadas");return;}
     receipt=done;save.setEnabled(true);share.setEnabled(true);results.setText(shown);status.setText("LAB completado · recibo disponible solo con tu autorización");
    });
   }
  });
 }
 private void cancel(String reason){
  long id=activeId;activeId=0;watch.removeCallbacks(monitor);runningThreads=1;++epoch;if(auth!=null){auth.cancel();auth=null;}
  if(id!=0&&CommanderActivity.ENGINE)CommanderActivity.nativeCancel(id);
  LabUsbGate.revoke(this);receipt=null;save.setEnabled(false);share.setEnabled(false);results.setText("");run.setEnabled(true);status.setText(reason);
 }
 private void chooseExport(){
  if(receipt==null)return;pendingExport=receipt;
  Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("application/json");i.addCategory(Intent.CATEGORY_OPENABLE);
  i.putExtra(Intent.EXTRA_TITLE,"Optimus-LAB-0.2.7-synthetic.json");i.putExtra(Intent.EXTRA_LOCAL_ONLY,true);
  try{startActivityForResult(i,EXPORT);}catch(Exception e){pendingExport=null;status.setText("No se pudo abrir selector de guardado");}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);
  if(request!=EXPORT)return;String safe=pendingExport;pendingExport=null;
  if(result!=RESULT_OK||safe==null||data==null||data.getData()==null){status.setText("Guardado cancelado");return;}
  Uri uri=data.getData();if(!"content".equals(uri.getScheme()))return;
  try(OutputStream out=getContentResolver().openOutputStream(uri,"wt")){
   if(out==null)throw new IOException();out.write(safe.getBytes(StandardCharsets.UTF_8));status.setText("Recibo sintético guardado por el usuario");
  }catch(Exception e){status.setText("No se pudo guardar recibo");}
 }
 @Override protected void onStart(){
  super.onStart();if(power!=null){try{power.addThermalStatusListener(getMainExecutor(),thermalListener);listenerRegistered=true;}catch(RuntimeException ignored){listenerRegistered=false;}}
 }
 @Override protected void onResume(){super.onResume();LabUsbGate.enter(this);}
 @Override protected void onPause(){LabUsbGate.leave(this);super.onPause();}
 @Override protected void onStop(){
  cancel("Bloqueado al salir");
  if(power!=null&&listenerRegistered){power.removeThermalStatusListener(thermalListener);listenerRegistered=false;}
  super.onStop();
 }
 @Override protected void onDestroy(){pendingExport=null;LabUsbGate.leave(this);super.onDestroy();}
}
