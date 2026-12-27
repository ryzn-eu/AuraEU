import java.util.*;
import java.util.concurrent.*;
import kotlin.jvm.functions.*;
import android.os.*;
import static java.util.Collections.*;

final class Discover100 {
    static Music100.Chart chart;
    static String region,heading="";
    static int day,section=-1,offset,generation;
    static boolean loading,error,matching;
    static final ExecutorService worker=Executors.newSingleThreadExecutor();
    static final Map<Integer,wh2> found=new TreeMap<>();
    static final String[] titles={"Top 50","In salita","Nuovi ingressi","Rientri"};
    static final String fallback="file:///android_asset/aura_cover_default.png";
    static long profileCheck;
    static void start(){
        Aura98.start();
        long now=SystemClock.elapsedRealtime();
        if(now-profileCheck>60000||profileCheck==0){
            profileCheck=now;
            worker.execute(()->{Music100.readTaste(); Music100.ui.post(Music100::invalidate);});
        }
        if(loading || day==Aura98.day&&(chart!=null||error))return;
        day=Aura98.day;loading=true;error=false;
        worker.execute(()->{
            Music100.Chart result=null;
            try{
                String cc=region==null?Aura98.country().toLowerCase(Locale.ROOT):region;
                result=Music100.chart(cc);
            }catch(Exception ignored){}
            final Music100.Chart value=result;
            Music100.ui.post(()->{
                chart=value;error=value==null;loading=false;section=-1;generation++;
                Music100.invalidate();
            });
        });
    }
    static List<Music100.Entry> entries(int i){
        List<Music100.Entry> out=new ArrayList<>();
        if(chart!=null)for(Music100.Entry e:chart.rows){
            if(i==0&&e.rank<=50 ||i==1&&e.delta>0 ||i==2&&"NEW".equals(e.movement)||i==3&&"RE".equals(e.movement))out.add(e);
        }
        if(i==1)out.sort((a,b)->Integer.compare(b.delta,a.delta));
        return out;
    }
    static void page(int tab,int from){
        int request=++generation;
        section=tab;offset=from;found.clear();matching=false;
        Music100.invalidate();
        if(tab<0)return;
        List<Music100.Entry> all=entries(tab);
        if(from>=all.size())return;
        matching=true;
        List<Music100.Entry> part=all.subList(from,Math.min(all.size(),from+6));
        final int[] left={part.size()};
        for(int i=0;i<part.size();i++){
            int idx=i;
            Music100.pool.execute(()->{
                if(request!=generation)return;
                Music100.Entry e=part.get(idx);
                wh2 song=Music100.match(e);
                Music100.ui.post(()->{
                    if(request!=generation)return;
                    if(song!=null)found.put(idx,song);
                    matching=--left[0]>0;Music100.invalidate();
                });
            });
        }
    }
    static xg3 click(xg3 m,String title,Runnable run){
        Function0<Object> f=()->{run.run();return y86.a;};
        return d9.q(0,m,title,f,true);
    }
    static void text(xv1 c,String t,int size){
        AuraUi.label(c,t,AuraUi.pad(AuraUi.wide(AuraUi.M),AuraUi.gutter(c),7),size,size>=16?AuraUi.WHITE:AuraUi.LILAC,2,false);
    }
    static void button(xv1 c,String t,Runnable r){
        AuraUi.label(c,t,AuraUi.pad(click(AuraUi.M,t,r),13,13),14,AuraUi.LILAC,2,false);
    }
    static void song(h32 h,xv1 c,wh2 s,float w){
        if(s.f==null||s.f.a==null||s.f.a.trim().isEmpty())s=wh2.b(s,s.b,s.c,new zz5(7,fallback,null,null),4);
        AuraPair.cell(s,h.v,h.u,w,false,null,c);
    }
    static List<wh2> picks(){
        List<wh2> all=new ArrayList<>(Music100.suggestions);
        for(int i=1;i<8;i++){
            List<wh2> list=Aura98.shelves[i];if(list!=null)for(wh2 s:list)if(Music100.bonus(s)>0)all.add(s);
        }
        if(all.isEmpty())for(int i=1;i<8;i++)if(Aura98.shelves[i]!=null&&!Aura98.shelves[i].isEmpty())all.add(Aura98.shelves[i].get(0));
        List<wh2> out=new ArrayList<>();
        Set<String> seen=new HashSet<>();
        for(wh2 s:Music100.quick(all)){
            if(!Music100.taste.played.contains(s.a())&&seen.add(HomeRank.artist(s)))out.add(s);
            if(out.size()==5)break;
        }
        return out;
    }
    static void draw(h32 h,xv1 c){
        c.a0(0x71a81);
        start();Aura98.state.getValue();
        int gutter=AuraUi.gutter(c);
        float w=Math.max(200,AuraUi.config(c).screenWidthDp-2*gutter);
        String country=chart==null?"":new Locale("",chart.country.toUpperCase(Locale.ROOT)).getDisplayCountry(Locale.ITALIAN);
        text(c,"Tendenze Spotify"+(chart==null?"":" · "+country),20);
        c.a0(0x71a82);
        if(loading)text(c,"Caricamento della classifica…",14);
        else if(error){
            text(c,"Classifica locale non disponibile",14);
            button(c,"Riprova",()->{error=false;day=-1;Music100.invalidate();});
            button(c,"Mostra Italia",()->{region="it";error=false;day=-1;Music100.invalidate();});
        }else if(chart!=null){
            text(c,chart.date+"  ·  Spotify via Kworb",13);
            for(int r=0;r<2;r++){
                AuraUi.layout(c,AuraUi.pad(AuraUi.wide(AuraUi.M),gutter-3,3),true,false);
                for(int j=0;j<2;j++){
                    int i=r*2+j;
                    String title=titles[i]+(i==0?" "+country:"");
                    xg3 m=click(AuraUi.pad(AuraUi.weight(),4,0),title,()->page(i==section?-1:i,0));
                    AuraUi.tileContent(c,i,title,m,Math.min(230,w/2-5),false);
                }
                c.q(true);
            }
            c.a0(0x71a83);
            if(section>=0){
                List<Music100.Entry> rows=entries(section);
                text(c,titles[section]+"  ·  "+rows.size(),18);
                c.a0(0x71a84);
                for(Map.Entry<Integer,wh2> hit:found.entrySet()){
                    Music100.Entry row=rows.get(offset+hit.getKey());
                    c.a0(row.rank+0x71a90);
                    text(c,"#"+row.rank+(row.delta>0?"   ↑ "+row.delta:""),12);
                    song(h,c,hit.getValue(),w);
                    c.q(false);
                }
                c.q(false);
                if(matching)text(c,"Cerco nel catalogo Aura…",13);
                else if(found.isEmpty())text(c,rows.isEmpty()?"Nessun movimento oggi":"Nessuna corrispondenza per questi brani",14);
                AuraUi.layout(c,AuraUi.pad(AuraUi.wide(AuraUi.M),gutter,2),true,false);
                if(offset>0)button(c,"‹ Prima",()->page(section,offset-6));
                if(offset+6<rows.size())button(c,"Altri ›",()->page(section,offset+6));
                button(c,"Chiudi",()->page(-1,0));
                c.q(true);
            }
            c.q(false);
        }
        c.q(false);
        List<wh2> picks=picks();
        text(c,"Brani per te",20);
        c.a0(0x71b12);
        if(picks.isEmpty())text(c,"I consigli si aggiornano con gli ascolti",14);
        for(wh2 s:picks)song(h,c,s,w);
        c.q(false);
        LinkedHashMap<String,zg2> albums=new LinkedHashMap<>();
        for(Object a:Music100.albums)if(a instanceof zg2)add(albums,(zg2)a);
        for(wh2 s:picks)if(s.c!=null&&s.c.b instanceof qo3&&s.b!=null)
            add(albums,new zg2(s.c,new ArrayList<>(s.b),null,s.f));
        boolean personal=!albums.isEmpty();
        Object v=h.r.getValue();
        if(v instanceof yv4&&((yv4)v).i instanceof fh2){
            List<?> more=((fh2)((yv4)v).i).a;
            if(more!=null)for(Object a:more)if(a instanceof zg2)add(albums,(zg2)a);
        }
        c.a0(0x71b13);
        if(!albums.isEmpty()){
            text(c,personal?"Album affini":"Nuovi album",20);
            int i=0;
            for(zg2 a:albums.values()){
                if(i%2==0)AuraUi.layout(c,AuraUi.pad(AuraUi.wide(AuraUi.M),gutter,6),true,false);
                sk2.b(a,w/2-10,click(AuraUi.pad(AuraUi.weight(),4,0),a.a.a,()->h.t.invoke(a.a())),true,c,0xc00,0);
                if(++i%2==0)c.q(true);
                if(i>=6)break;
            }
            if(i%2==1)c.q(true);
        }
        c.q(false);c.q(false);
    }
    static void add(Map<String,zg2> albums,zg2 a){
        if(a.a==null||a.a.a==null||!(a.a.b instanceof qo3)||((qo3)a.a.b).c==null)return;
        if(a.d==null||a.d.a==null||a.d.a.isEmpty())a=new zg2(a.a,a.b==null?new ArrayList<>():new ArrayList<>(a.b),null,new zz5(7,fallback,null,null));
        albums.putIfAbsent(a.a(),a);
    }
}
