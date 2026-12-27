import java.util.*;
import kotlin.jvm.functions.*;
import android.content.Context;
import org.json.JSONArray;
class wh2 { public ih2 a,c; public List<ih2> b;public String d;public zz5 f; public native String a(); public static native wh2 b(wh2 s,List<ih2> authors,ih2 album,zz5 art,int mask);}
class ih2 {public String a;public hp3 b;}
abstract class hp3{}
class qo3 extends hp3 {public String c;}
class zz5 {public String a;public zz5(int i,String u,Integer x,Integer y){}}
class zg2 {public ih2 a;public List<ih2> b; public zz5 d;public zg2(ih2 a,ArrayList<ih2>b,String c,zz5 d){}public native String a();}
class ch2 {public ih2 a;}
class e42 {public an3 r;}
interface an3 {Object getValue();}
class yv4 {public Object i;}
class th2 {public List<wh2> a; public List<zg2> c; public List<ch2> d;}
class NativeHome {public static native String user();public static native String favorite();}
class AuraYt {public static Context sCtx;}
class Aura98 {static int day,revision;static h54 state;static List<wh2>[] shelves;static native String country();static native void start();}
class h54 {public native Object getValue();public native void setValue(Object value);}
class HomeSearch {public static native JSONArray query(String q);}
class pm2 { public static om2 d;public native Object a(ap2 a,String s);public native String b(ap2 a,Object s);}
class om2 extends pm2{}
interface ap2{}
class uh2 implements ap2 {public static uh2 a;}
class h32 {public mf4 u;public lf3 v;public Function1 t;public an3 r;}
class fh2 {public List<zg2> a;}
class mf4 {}
class lf3 {}
class xv1 {public native void a0(int key);public native void q(boolean node);}
interface xg3 {}
class y86 {public static y86 a;}
class AuraUi {
 static xg3 M; static long WHITE,LILAC;
 static native int gutter(xv1 c);
 static native android.content.res.Configuration config(xv1 c);
 static native void layout(xv1 c,xg3 m,boolean row,boolean center);
 static native void label(xv1 c,String t,xg3 m,int size,long color,int lines,boolean value);
 static native xg3 wide(xg3 m);
 static native xg3 pad(xg3 m,float h,float v);
 static native xg3 weight();
 static native void tileContent(xv1 c,int i,String s,xg3 m,float h,boolean b);
}
class d9 {public static native xg3 q(int i,xg3 m,String s,Function0 f,boolean b);}
class sk2 {public static native void b(zg2 a,float w,xg3 m,boolean flag,xv1 c,int mask,int defaults);}
class AuraPair {public static native void cell(wh2 s,lf3 a,mf4 b,float w,boolean playing,String id,xv1 c);}
