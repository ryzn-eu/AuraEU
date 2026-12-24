package it.aura.overlaytest;

import android.app.*;
import android.content.Intent;
import android.graphics.Bitmap;
import android.net.Uri;
import android.os.*;
import android.view.View;
import java.io.*;
import java.lang.ref.Reference;
import java.lang.reflect.Field;
import java.util.*;

/** Separate instrumentation APK, never packaged in Aura. Enqueue only a paused local placeholder. */
public final class OverlayTest extends Instrumentation {
    private Activity activity;
    private View card;
    private Object web;
    private Throwable error;
    private final StringBuilder trace=new StringBuilder();
    private interface Step { void run() throws Exception; }
    private void ui(Step step) throws Exception {
        runOnMainSync(() -> { try {step.run();} catch (Throwable t) { error=t; } });
        if (error!=null) throw new Exception(error);
    }
    private Class<?> type(String name) throws Exception {
        return getTargetContext().getClassLoader().loadClass(name);
    }
    private Object read(Object owner,String field) throws Exception {
        Class<?> c = owner instanceof Class ? (Class<?>)owner : owner.getClass();
        Field f=c.getDeclaredField(field);
        f.setAccessible(true);
        return f.get(owner instanceof Class ? null : owner);
    }
    private Object sheet() throws Exception {
        return ((Reference<?>)read(type("Beam"),"musicSheet")).get();
    }
    private void revealCard() throws Exception {
        for(int i=0;i<5;i++){
            ui(() -> {
                View v=(View)read(type("Beam"),"card");
                if(v!=null && v.isShown() && v.getY()<=v.getRootView().getHeight()*0.6f)card=v;
            });
            if(card!=null) {
                SystemClock.sleep(3500);
                return;
            }
            // Quick starts with recommendations and the live slot is usually below the fold.
            try(InputStream stream=new ParcelFileDescriptor.AutoCloseInputStream(
                    getUiAutomation().executeShellCommand("input swipe 500 1450 500 700 650"))){
                while(stream.read()!=-1) {}
            }
            SystemClock.sleep(1700);
        }
        throw new AssertionError("Could not scroll the Quick card into view");
    }
    private void queuePlaceholder() throws Exception {
        Object player=read(read(type("AuraArtist827"),"current"),"player");
        Object metadata=type("ce3").getConstructor().newInstance();
        type("ce3").getField("a").set(metadata,"Prova lettore");
        type("ce3").getField("b").set(metadata,"Aura");
        type("ce3").getField("J").set(metadata,new Bundle());
        Object builder=type("tc3").getConstructor().newInstance();
        type("tc3").getField("a").set(builder,"local:9000");
        type("tc3").getField("b").set(builder,Uri.parse("file:///data/local/tmp/aura-placeholder.wav"));
        type("tc3").getField("g").set(builder,"local:9000");
        type("tc3").getField("k").set(builder,type("de3").getConstructor(type("ce3")).newInstance(metadata));
        Object item=type("tc3").getMethod("a").invoke(builder);
        type("jl1").getMethod("a",int.class,List.class).invoke(player,0,Collections.singletonList(item));
    }
    private void check(String stage, boolean open) throws Exception {
        SystemClock.sleep(2100);
        ui(() -> {
            Object state=sheet();
            float current=(float)type("zv").getMethod("h").invoke(state);
            float mini=(float)read(state,"o");
            boolean visible=card.isShown();
            trace.append(stage).append(" height=").append(current).append(" mini=").append(mini)
                 .append(" visible=").append(visible).append(" focus=").append(activity.hasWindowFocus()).append("\n");
            if (!activity.hasWindowFocus() || current<=0 || open!=(current>mini) || open==visible ||
                card!=read(type("Beam"),"card") || web==null || web!=read(card,"web"))
                throw new AssertionError("Unexpected sheet/card state at "+stage);
        });
    }
    private void capture(String stage) throws Exception {
        Bitmap b=getUiAutomation().takeScreenshot();
        try(FileOutputStream file=new FileOutputStream(new File(getTargetContext().getExternalFilesDir(null),stage+".png"))) {
            b.compress(Bitmap.CompressFormat.PNG,100,file);
        }
        b.recycle();
    }
    @Override public void onCreate(Bundle args) { super.onCreate(args); start(); }
    @Override public void onStart() {
        Bundle result=new Bundle();
        int code=Activity.RESULT_CANCELED;
        try {
            Intent i=new Intent(Intent.ACTION_MAIN).setClassName(getTargetContext(),"app.vitune.android.MainActivity")
                       .addCategory(Intent.CATEGORY_LAUNCHER).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
            activity=startActivitySync(i);
            SystemClock.sleep(6500);
            revealCard();
            capture("before");
            ui(() -> {
                card=(View)read(type("Beam"),"card");
                if(card==null || !card.isShown()) throw new AssertionError("Start in Quick with the banner in view");
                web=read(card,"web");
                queuePlaceholder();
            });
            SystemClock.sleep(1200);
            ui(() -> type("zv").getMethod("b").invoke(sheet()));
            check("mini",false);
            capture("mini");
            for(int n=0;n<2;n++){
                ui(() -> type("zv").getMethod("e").invoke(sheet()));
                check("open",true);
                capture("music");
                ui(() -> type("zv").getMethod("b").invoke(sheet()));
                check("closed",false);
                capture("restored");
            }
            code=Activity.RESULT_OK;
            trace.append("OVERLAY_TEST_OK");
        } catch(Throwable t) {
            trace.append(android.util.Log.getStackTraceString(t));
            try {capture("failed");} catch(Throwable ignored){}
        }
        result.putString("stream",trace.toString()+"\n");
        finish(code,result);
    }
}
