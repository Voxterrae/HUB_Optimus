package org.voxterrae.optimus.phone.lab;
import android.content.ContentProvider;
import android.content.ContentValues;
import android.content.Context;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.Binder;
import android.os.Bundle;
import android.os.ParcelFileDescriptor;
import java.util.Arrays;

/** DUMP + actual Binder shell identity; fixed methods, no extras or file/data access. */
public final class UsbLabProvider extends ContentProvider {
 @Override public boolean onCreate(){return true;}
 private void requireShell(){
  Context c=getContext();
  if(c==null||Binder.getCallingUid()!=2000||c.checkCallingPermission("android.permission.DUMP")!=PackageManager.PERMISSION_GRANTED)throw new SecurityException("LAB USB denegado");
  String[] packages=c.getPackageManager().getPackagesForUid(Binder.getCallingUid());
  if(packages==null||!Arrays.asList(packages).contains("com.android.shell"))throw new SecurityException("Identidad shell no acreditada");
 }
 @Override public Bundle call(String method,String arg,Bundle extras){
  requireShell();
  if(arg!=null||(extras!=null&&!extras.isEmpty()))throw new SecurityException("Argumentos no admitidos");
  Bundle result=new Bundle();
  if("runSynthetic".equals(method)){result.putBoolean("accepted",LabUsbGate.requestRun());return result;}
  if("getReceipt".equals(method)){String receipt=LabUsbGate.consumeReceipt();result.putBoolean("available",receipt!=null);if(receipt!=null)result.putString("receipt",receipt);return result;}
  throw new SecurityException("Método no admitido");
 }
 @Override public Cursor query(Uri uri,String[] projection,String selection,String[] args,String sort){throw new SecurityException("No query");}
 @Override public String getType(Uri uri){throw new SecurityException("No type");}
 @Override public Uri insert(Uri uri,ContentValues values){throw new SecurityException("No insert");}
 @Override public int delete(Uri uri,String selection,String[] args){throw new SecurityException("No delete");}
 @Override public int update(Uri uri,ContentValues values,String selection,String[] args){throw new SecurityException("No update");}
 @Override public ParcelFileDescriptor openFile(Uri uri,String mode){throw new SecurityException("No files");}
}
