import java.util.*;
import java.util.regex.Pattern;

// Only this class goes into classes8.dex. The declarations below bind to the
// existing Android app. Run once per change to Quick picks or the daily lists.
public final class HomeRank {
    private static final Pattern extras=Pattern.compile("(?i)\\b(karaoke|tribute to|nonstop|megamix|full album|1 hour|[2-9] hours|sped up|slowed)\\b");
    private static final List<?>[] inputs=new List<?>[8];
    private static final List<?>[] output=new List<?>[8];
    private static final Set<String> suggested=new HashSet<>();
    private static List<?> last;
    private static String favorite="", user="";
    private static long checked;
    private static String artist(wh2 s){
        if(s.b==null || s.b.isEmpty())return "";
        ih2 a=s.b.get(0);
        return a==null||a.a==null?"":a.a.trim().toLowerCase(Locale.ROOT);
    }
    private static void refresh(e42 home){
        Object result=home.r.getValue();
        Object page=result instanceof yv4 ? ((yv4)result).i:null;
        List<?> quick=page instanceof th2?((th2)page).a:null;
        long now=System.nanoTime();
        String id=NativeHome.user();
        boolean changed=!Objects.equals(user,id)||quick!=last;
        if(!changed && now-checked<30000000000L && checked!=0)return;
        checked=now;
        String f=NativeHome.favorite().trim().toLowerCase(Locale.ROOT);
        if(!changed && favorite.equals(f))return;
        favorite=f; user=id; last=quick;
        suggested.clear();
        if(quick!=null)for(Object x:quick)if(x instanceof wh2)suggested.add(artist((wh2)x));
        suggested.remove("");
        Arrays.fill(inputs,null);
    }
    public static List<?> select(e42 home,List<wh2> songs,int index){
        if(songs==null||songs.isEmpty())return Collections.emptyList();
        try{
            refresh(home);
            if(inputs[index]==songs)return output[index];
            List<wh2> picks=rank(songs, favorite, suggested,index);
            output[index]=picks;
            inputs[index]=songs;
            return picks;
        }catch(RuntimeException e){return songs.subList(0,Math.min(8,songs.size()));}
    }
    static List<wh2> rank(List<wh2> songs,String fav,Set<String> related,int index){
        List<wh2> ranked=new ArrayList<>();
        List<Integer> scores=new ArrayList<>();
        Set<String> ids=new HashSet<>();
        int position=0;
        for(wh2 s:songs){
            if(s==null||s.a==null||s.a.a==null||s.a.a.trim().isEmpty()||!ids.add(s.a()))continue;
            String name=artist(s);
            int score=-position++;
            if(!name.isEmpty()&&name.equals(fav))score+=14;
            else if(related.contains(name))score+=7;
            if(extras.matcher(s.a.a).find())score-=30;
            int at=0;
            while(at<scores.size()&&scores.get(at)>=score)at++;
            scores.add(at,score);ranked.add(at,s);
        }
        List<wh2> out=new ArrayList<>();
        Set<String> seen=new HashSet<>();
        for(wh2 s:ranked){
            String key=artist(s);
            if(!key.isEmpty()&&!seen.add(key))continue;
            out.add(s);if(out.size()==8)return out;
        }
        for(wh2 s:ranked)if(!out.contains(s)){out.add(s);if(out.size()==8)break;}
        return out;
    }
}
class wh2 { public ih2 a; public List<ih2> b; public String a(){return a.a;} }
class ih2 {public String a;}
class e42 {public an3 r;}
interface an3 {Object getValue();}
class yv4 {public Object i;}
class th2 {public List<?> a;}
class NativeHome {public static native String user();public static native String favorite();}
