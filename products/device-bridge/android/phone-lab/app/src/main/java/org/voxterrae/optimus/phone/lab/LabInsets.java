package org.voxterrae.optimus.phone.lab;
import android.app.Activity;
import android.graphics.Color;
import android.graphics.Insets;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.widget.ScrollView;

/** Explicit edge-to-edge handling; controller is queried only after actual view attachment. */
final class LabInsets {
 private LabInsets(){}
 static void install(Activity activity,ScrollView scroll){
  Window window=activity.getWindow();
  window.setDecorFitsSystemWindows(false);
  window.setStatusBarColor(Color.TRANSPARENT);
  window.setNavigationBarColor(Color.TRANSPARENT);
  window.setNavigationBarContrastEnforced(false);
  scroll.setBackgroundColor(Color.rgb(8,23,34));
  scroll.setFillViewport(true);
  scroll.setClipToPadding(true);
  scroll.setOnApplyWindowInsetsListener((v,insets)->{
   Insets bars=insets.getInsets(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());
   Insets keyboard=insets.getInsets(WindowInsets.Type.ime());
   v.setPadding(bars.left,bars.top,bars.right,Math.max(bars.bottom,keyboard.bottom));
   return insets;
  });
  activity.setContentView(scroll);
  attachController(scroll);
 }
 private static void attachController(ScrollView scroll){
  // On Android/HyperOS setContentView does not guarantee decor attachment yet.
  scroll.addOnAttachStateChangeListener(new View.OnAttachStateChangeListener(){
   @Override public void onViewAttachedToWindow(View view){postAttached(scroll);}
   @Override public void onViewDetachedFromWindow(View view){}
  });
  if(scroll.isAttachedToWindow())postAttached(scroll);
 }
 private static void postAttached(ScrollView scroll){
  scroll.post(()->{
   if(!scroll.isAttachedToWindow())return;
   // Optional system bar appearance. Never use the unattached PhoneWindow controller.
   try{
    WindowInsetsController c=scroll.getWindowInsetsController();
    if(c!=null)c.setSystemBarsAppearance(0,WindowInsetsController.APPEARANCE_LIGHT_STATUS_BARS|WindowInsetsController.APPEARANCE_LIGHT_NAVIGATION_BARS);
   }catch(RuntimeException ignored){
    // OEM may not expose controller. Insets listener still protects content.
   }
   scroll.requestApplyInsets();
  });
 }
}
