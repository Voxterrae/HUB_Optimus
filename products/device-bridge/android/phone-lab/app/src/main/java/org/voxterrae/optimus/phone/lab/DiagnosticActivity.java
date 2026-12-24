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
 private CheckBox speed;
 private volatile long activeId=0;
 private int epoch=0;
 private CancellationSignal auth;
 private PowerManager power;
 private boolean listenerRegistered=false;
 private String receipt=null,pendingExport=null;
 private final PowerManager.OnThermalStatusChangedListener thermalListener=t->{
  if(t>=PowerManager.THERMAL_STATUS_MODERATE&&activeId!=0)cancel("Cancelado por estado térmico Android");
 };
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
  TextView brand=new TextView(this);brand.setText("HUB_OPTIMUS / LAB 0.2.4");brand.setTextColor(Color.rgb(57,196,234));brand.setTextSize(15);layout.addView(brand);
  TextView title=new TextView(this);title.setText("Pruebas sintéticas");title.setTextColor(Color.WHITE);title.setTextSize(28);title.setAccessibilityHeading(true);layout.addView(title);
  TextView desc=new TextView(this);desc.setText("5 pruebas JSON, 3 pruebas Qwen Instruct. Opcional: medir 2 y 4 hilos después de EOG42 correcto con 1 hilo. No se exportan prompts ni respuestas.");desc.setTextColor(Color.rgb(176,207,222));desc.setTextSize(16);layout.addView(desc);
  speed=new CheckBox(this);speed.setText("Medir 2 y 4 hilos (opcional)");speed.setTextColor(Color.WHITE);speed.setChecked(false);layout.addView(speed);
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
  final int request=++epoch;final boolean measure=speed.isChecked();
  if(auth!=null)auth.cancel();auth=new CancellationSignal();
  LabUsbGate.revoke(this);receipt=null;save.setEnabled(false);share.setEnabled(false);results.setText("");run.setEnabled(false);
  new BiometricPrompt.Builder(this).setTitle("Optimus LAB · pruebas sintéticas")
   .setSubtitle(measure?"Autoriza pruebas fijas y perfiles progresivos 1/2/4 CPU.":"Autoriza pruebas fijas locales con 1 hilo CPU.")
   .setAllowedAuthenticators(BIOMETRIC_STRONG)
   .setNegativeButton("Cancelar",getMainExecutor(),(d,w)->{if(request==epoch){++epoch;run.setEnabled(true);status.setText("Cancelado");}})
   .build().authenticate(auth,getMainExecutor(),new BiometricPrompt.AuthenticationCallback(){
    @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result){
     if(request!=epoch||isFinishing())return;
     if(result.getAuthenticationType()!=BiometricPrompt.AUTHENTICATION_RESULT_TYPE_BIOMETRIC){cancel("Denegado");return;}
     startTests(measure);
    }
    @Override public void onAuthenticationError(int code,CharSequence text){if(request==epoch){++epoch;run.setEnabled(true);status.setText("Autenticación no completada");}}
   });
 }
 private boolean valid(long id){return activeId==id&&power!=null&&listenerRegistered&&power.getCurrentThermalStatus()<PowerManager.THERMAL_STATUS_MODERATE;}
 private SyntheticLab.Trial runTrial(long id,int idx){
  int threads=SyntheticLab.threadCount(idx),q=SyntheticLab.questionIndex(idx);
  if(!valid(id)||!CommanderActivity.ramOk(this))return SyntheticLab.Trial.skip("GUARD",threads);
  File model=ModelProfile.INSTRUCT.file(this);if(!ModelProfile.INSTRUCT.present(this))return SyntheticLab.Trial.skip("MODEL_MISSING",threads);
  runOnUiThread(()->{if(activeId==id)status.setText("LAB "+SyntheticLab.TRIAL_NAMES[idx]+" · "+threads+" hilos");});
  try{
   NativeResult r=NativeResult.parse(CommanderActivity.nativeRun(id,model.getAbsolutePath(),SyntheticLab.QUESTIONS[q].getBytes(StandardCharsets.UTF_8),ModelProfile.INSTRUCT.nativeKind,threads));
   if(!valid(id))return SyntheticLab.Trial.skip("GUARD",threads);
   return SyntheticLab.Trial.measured(r,SyntheticLab.EXPECTED[q],threads);
  }catch(Exception|LinkageError ignored){return SyntheticLab.Trial.error(threads);}
 }
 private void startTests(boolean measure){
  if(power==null||!listenerRegistered||power.getCurrentThermalStatus()>=PowerManager.THERMAL_STATUS_MODERATE){run.setEnabled(true);status.setText("Estado térmico no apto");return;}
  if(!CommanderActivity.BUSY.compareAndSet(false,true)){run.setEnabled(true);status.setText("Operación en curso");return;}
  final long id=CommanderActivity.NEXT.incrementAndGet();activeId=id;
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
    for(int idx=0;idx<3;idx++){
     SyntheticLab.Trial t=ready?runTrial(id,idx):SyntheticLab.Trial.skip(skipReason,1);
     trials.put(SyntheticLab.TRIAL_NAMES[idx],t);
     if(!valid(id))throw new IOException();
    }
    // Only the same exact EOG42 baseline gates 2 then 4. Quality cases independent.
    boolean prior=ready&&SyntheticLab.PASS.equals(trials.get(SyntheticLab.TRIAL_NAMES[0]).state);
    for(int idx=3;idx<5;idx++){
     SyntheticLab.Trial t=!measure?SyntheticLab.Trial.skip("OPT_OUT",SyntheticLab.threadCount(idx)):
         prior?runTrial(id,idx):SyntheticLab.Trial.skip("BASELINE_OR_PREVIOUS_FAIL",SyntheticLab.threadCount(idx));
     trials.put(SyntheticLab.TRIAL_NAMES[idx],t);prior=SyntheticLab.PASS.equals(t.state);
     if(!valid(id))throw new IOException();
    }
    output=SyntheticLab.receipt(checks,trials);
    StringBuilder s=new StringBuilder();for(String key:checks.keySet())s.append(key).append(": ").append(checks.get(key)).append("\n");
    for(String key:trials.keySet()){
     SyntheticLab.Trial t=trials.get(key);s.append(key).append(": ").append(t.state).append(" · ").append(t.reason);
     if(t.metrics!=null)s.append(" · ").append(t.metrics.totalMs).append(" ms · ").append(t.metrics.generatedTokens).append(" tokens");
     s.append("\n");
    }
    summary=s.toString();
   }catch(Exception|LinkageError ignored){}
   finally{
    CommanderActivity.BUSY.set(false);
    final String done=output,shown=summary;
    runOnUiThread(()->{
     if(activeId!=id||isFinishing())return;activeId=0;run.setEnabled(true);
     if(done==null){status.setText("Pruebas no completadas");return;}
     receipt=done;save.setEnabled(true);share.setEnabled(true);results.setText(shown);status.setText("LAB completado · recibo disponible solo con tu autorización");
    });
   }
  });
 }
 private void cancel(String reason){
  long id=activeId;activeId=0;++epoch;if(auth!=null){auth.cancel();auth=null;}
  if(id!=0&&CommanderActivity.ENGINE)CommanderActivity.nativeCancel(id);
  LabUsbGate.revoke(this);receipt=null;save.setEnabled(false);share.setEnabled(false);results.setText("");run.setEnabled(true);status.setText(reason);
 }
 private void chooseExport(){
  if(receipt==null)return;pendingExport=receipt;
  Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("application/json");i.addCategory(Intent.CATEGORY_OPENABLE);
  i.putExtra(Intent.EXTRA_TITLE,"Optimus-LAB-0.2.4-synthetic.json");i.putExtra(Intent.EXTRA_LOCAL_ONLY,true);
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
