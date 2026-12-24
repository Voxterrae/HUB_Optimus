package org.voxterrae.optimus.phone.lab;
import android.os.SystemClock;
import java.lang.ref.WeakReference;

/** Foreground + one-use explicit grants. No persistent or automatic export. */
final class LabUsbGate {
 private static WeakReference<DiagnosticActivity> foreground=new WeakReference<>(null);
 private static long armedUntil=0,receiptUntil=0;
 private static String consentedReceipt=null;
 private LabUsbGate(){}
 static synchronized void enter(DiagnosticActivity activity){foreground=new WeakReference<>(activity);armedUntil=0;receiptUntil=0;consentedReceipt=null;}
 static synchronized void leave(DiagnosticActivity activity){
  if(foreground.get()==activity){foreground.clear();armedUntil=0;receiptUntil=0;consentedReceipt=null;}
 }
 static synchronized void revoke(DiagnosticActivity activity){if(foreground.get()==activity){armedUntil=0;receiptUntil=0;consentedReceipt=null;}}
 static synchronized boolean arm(DiagnosticActivity who){
  if(foreground.get()!=who||CommanderActivity.BUSY.get())return false;
  armedUntil=SystemClock.elapsedRealtime()+60000;return true;
 }
 static synchronized boolean grantReceipt(DiagnosticActivity who,String receipt){
  if(foreground.get()!=who||receipt==null||receipt.length()>16384)return false;
  consentedReceipt=receipt;receiptUntil=SystemClock.elapsedRealtime()+60000;return true;
 }
 static synchronized boolean requestRun(){
  DiagnosticActivity target=foreground.get();
  if(target==null||SystemClock.elapsedRealtime()>armedUntil||armedUntil==0||CommanderActivity.BUSY.get())return false;
  armedUntil=0;receiptUntil=0;consentedReceipt=null;
  target.runOnUiThread(()->{
   synchronized(LabUsbGate.class){if(foreground.get()!=target)return;}
   target.requestUsbRun();
  });
  return true; // dispatched, not authenticated or completed
 }
 static synchronized String consumeReceipt(){
  if(foreground.get()==null||receiptUntil==0||SystemClock.elapsedRealtime()>receiptUntil)return null;
  String result=consentedReceipt;consentedReceipt=null;receiptUntil=0;return result;
 }
}
