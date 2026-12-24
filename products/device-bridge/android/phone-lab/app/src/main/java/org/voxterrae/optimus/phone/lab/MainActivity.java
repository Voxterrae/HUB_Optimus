package org.voxterrae.optimus.phone.lab;
import android.app.Activity;
import android.os.Bundle;
import android.os.CancellationSignal;
import android.content.Intent;
import android.net.Uri;
import android.graphics.Color;
import android.hardware.biometrics.BiometricManager;
import android.hardware.biometrics.BiometricPrompt;
import android.view.WindowManager;
import android.view.View;
import android.widget.*;
import java.io.*;
import java.util.concurrent.*;
import static android.hardware.biometrics.BiometricManager.Authenticators.BIOMETRIC_STRONG;

public final class MainActivity extends Activity {
 private static final int PICK=410;
 private TextView status, report;
 private Button open;
 private CancellationSignal cancel;
 private final ExecutorService io=Executors.newSingleThreadExecutor();
 private volatile int epoch=0;
 private int dp(int n){return Math.round(n*getResources().getDisplayMetrics().density);}
 @Override public void onCreate(Bundle b){
  super.onCreate(b);
  getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
  ScrollView scroll=new ScrollView(this);
  LinearLayout layout=new LinearLayout(this);
  layout.setOrientation(LinearLayout.VERTICAL);
  layout.setPadding(dp(22),dp(28),dp(22),dp(28));
  layout.setBackgroundColor(Color.rgb(8,23,34));
  scroll.addView(layout);
  TextView brand=new TextView(this); brand.setText("HUB_OPTIMUS  /  IA LOCAL");
  brand.setTextColor(Color.rgb(57,196,234));brand.setTextSize(15);layout.addView(brand);
  TextView title=new TextView(this); title.setText("Optimus Phone");title.setTextSize(30);
  title.setTextColor(Color.WHITE);title.setAccessibilityHeading(true);title.setPadding(0,dp(9),0,dp(8));layout.addView(title);
  TextView subtitle=new TextView(this);subtitle.setText("LAB 0.2.5 · Visor offline · Solo lectura\nCommander local en módulo separado.");
  subtitle.setTextColor(Color.rgb(176,207,222));subtitle.setTextSize(15);layout.addView(subtitle);
  open=new Button(this);open.setText("Importar informe local JSON");open.setMinimumHeight(dp(56));open.setAllCaps(false);
  layout.addView(open);open.setOnClickListener(v->choose());
  Button commander=new Button(this);commander.setText("Abrir Optimus Commander · Qwen local");commander.setMinHeight(dp(48));commander.setAllCaps(false);layout.addView(commander);commander.setOnClickListener(v->startActivity(new Intent(this,CommanderActivity.class)));
  Button diagnostics=new Button(this);diagnostics.setText("LAB · pruebas sintéticas");diagnostics.setMinHeight(dp(48));diagnostics.setAllCaps(false);layout.addView(diagnostics);diagnostics.setOnClickListener(v->startActivity(new Intent(this,DiagnosticActivity.class)));
  status=new TextView(this);status.setTextColor(Color.rgb(57,196,234));status.setTextSize(16);status.setPadding(0,dp(12),0,dp(12));
  layout.addView(status);
  report=new TextView(this);report.setTextColor(Color.WHITE);report.setTextSize(16);report.setTextIsSelectable(false);
  layout.addView(report);
  LabInsets.install(this,scroll);
  clear("Bloqueado · Huella fuerte requerida para cada importación");
 }
 private void clear(String message){report.setText("");status.setText(message);open.setEnabled(true);}
 private void choose(){
  clear("Selecciona únicamente un informe local reducido");
  Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);
  i.setType("application/json");i.addCategory(Intent.CATEGORY_OPENABLE);
  i.putExtra(Intent.EXTRA_LOCAL_ONLY,true);
  i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
  try{startActivityForResult(i,PICK);}catch(Exception e){clear("Selector local no disponible");}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){
  super.onActivityResult(request,result,data);
  if(request!=PICK)return;
  if(result!=RESULT_OK||data==null||data.getData()==null){clear("Importación cancelada");return;}
  Uri selected=data.getData();
  if(!"content".equals(selected.getScheme())){clear("Proveedor de contenido local requerido");return;}
  authenticate(selected);
 }
 private void authenticate(Uri uri){
  clear("Autenticación biométrica requerida");
  BiometricManager manager=getSystemService(BiometricManager.class);
  if(manager==null||manager.canAuthenticate(BIOMETRIC_STRONG)!=BiometricManager.BIOMETRIC_SUCCESS){
   clear("Biometría fuerte no disponible o no enrolada. No se ha leído el archivo.");return;
  }
  int requestEpoch=++epoch;
  cancel=new CancellationSignal();
  open.setEnabled(false);
  BiometricPrompt prompt=new BiometricPrompt.Builder(this)
   .setTitle("Optimus Phone · Acceso local")
   .setSubtitle("Confirma biometría fuerte para abrir el informe")
   .setAllowedAuthenticators(BIOMETRIC_STRONG)
   .setNegativeButton("Cancelar",getMainExecutor(),(dialog,which)->{
     if(requestEpoch==epoch){++epoch;clear("Cancelado · No se ha leído el informe");}
   }).build();
  prompt.authenticate(cancel,getMainExecutor(),new BiometricPrompt.AuthenticationCallback(){
   @Override public void onAuthenticationSucceeded(BiometricPrompt.AuthenticationResult result){
    if(requestEpoch!=epoch||isFinishing())return;
    if(result.getAuthenticationType()!=BiometricPrompt.AUTHENTICATION_RESULT_TYPE_BIOMETRIC){
     clear("Autenticación inesperada · lectura denegada");return;
    }
    status.setText("Importando informe local…");
    readReport(uri,requestEpoch);
   }
   @Override public void onAuthenticationError(int code,CharSequence text){
    if(requestEpoch==epoch){++epoch;clear("Autenticación no completada · lectura denegada");}
   }
  });
 }
 private void readReport(Uri uri,int requestEpoch){
  io.execute(()->{
   if(requestEpoch!=epoch)return;
   Report parsed=null;
   try{parsed=Report.read(getContentResolver().openInputStream(uri));}catch(Exception ignored){}
   final Report result=parsed;
   runOnUiThread(()->{
    if(requestEpoch!=epoch||isFinishing())return;
    if(result==null)clear("Informe inválido o inaccesible · no se conserva contenido");
    else{status.setText("Informe importado · origen no autenticado");report.setText(result.display);open.setEnabled(true);}
   });
  });
 }
 @Override protected void onStop(){
  ++epoch;if(cancel!=null){cancel.cancel();cancel=null;}
  clear("Bloqueado · Informe descartado al salir");
  super.onStop();
 }
 @Override protected void onDestroy(){++epoch;io.shutdownNow();super.onDestroy();}
}
