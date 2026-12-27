import java.util.*;
import java.util.concurrent.*;
import java.util.regex.*;
import java.io.*;
import java.net.*;
import android.database.*;
import android.database.sqlite.*;
import android.os.*;
import android.text.Html;
import org.json.*;

final class Music100 {
    static final ExecutorService pool=Executors.newFixedThreadPool(3);
    static final Handler ui=new Handler(Looper.getMainLooper());
    static void invalidate(){Aura98.state.setValue(Integer.valueOf(++Aura98.revision));}
    static String norm(String text){
        return java.text.Normalizer.normalize(text==null?"":text,java.text.Normalizer.Form.NFD)
            .toLowerCase(Locale.ROOT).replaceAll("[^\\p{L}\\p{N}]","");
    }
    static class Taste {
        final Map<String,Integer> artists=new LinkedHashMap<>();
        final Set<String> played=new HashSet<>(), muted=new HashSet<>();
        final List<String> seeds=new ArrayList<>();
        void add(String a,int score){
            if(a==null||a.trim().isEmpty())return;
            a=a.split(", | & | feat\\. ")[0].trim();
            if(a.length()<2||a.length()>65)return;
            String k=norm(a);
            if(!artists.containsKey(k))seeds.add(a);
            artists.put(k,Math.min(18,score+artists.getOrDefault(k,0)));
        }
    }
    static volatile Taste taste=new Taste();
    static volatile List<wh2> suggestions=Collections.emptyList();
    static volatile List<zg2> albums=Collections.emptyList();
    static volatile Set<String> neighbors=Collections.emptySet();
    static volatile long lastRead;
    static synchronized void readTaste(){
        long now=SystemClock.elapsedRealtime();
        if(lastRead!=0 && now-lastRead<60000)return;
        Taste t=new Taste();
        try { t.add(NativeHome.favorite(),12); }catch(Exception ignored){}
        try{
            File path=AuraYt.sCtx.getDatabasePath("data.db");
            if(path.isFile())try(SQLiteDatabase db=SQLiteDatabase.openDatabase(path.getPath(),null,SQLiteDatabase.OPEN_READONLY|SQLiteDatabase.NO_LOCALIZED_COLLATORS);
                Cursor c=db.rawQuery("SELECT id,artistsText,totalPlayTimeMs,likedAt,blacklisted FROM Song WHERE blacklisted=1 OR likedAt IS NOT NULL OR totalPlayTimeMs>=30000 ORDER BY blacklisted DESC,(totalPlayTimeMs+CASE WHEN likedAt IS NOT NULL THEN 600000 ELSE 0 END) DESC LIMIT 500",null)){
                while(c.moveToNext()){
                    if(c.getInt(4)!=0){t.muted.add(c.getString(0));continue;}
                    t.played.add(c.getString(0));
                    t.add(c.getString(1),(c.isNull(3)?0:6)+Math.min(9,1+(int)(c.getLong(2)/120000)));
                }
            }
        }catch(Exception ignored){}
        t.seeds.sort((a,b)->Integer.compare(t.artists.get(norm(b)),t.artists.get(norm(a))));
        taste=t;lastRead=now;
    }
    static boolean blocked(wh2 s){return taste.muted.contains(s.a());}
    static int bonus(wh2 s){
        String artist=norm(HomeRank.artist(s));
        return taste.artists.getOrDefault(artist,0)+(neighbors.contains(artist)?7:0)-(taste.played.contains(s.a())?7:0);
    }
    static void related(e42 home){
        Object result=home.r.getValue();
        if(!(result instanceof yv4)||!(((yv4)result).i instanceof th2))return;
        th2 p=(th2)((yv4)result).i;
        if(p.a==suggestions)return;
        if(p.a!=null)suggestions=p.a;
        if(p.c!=null)albums=p.c;
        Set<String> n=new HashSet<>();
        if(p.d!=null)for(Object x:p.d)if(x instanceof ch2 && ((ch2)x).a!=null)n.add(norm(((ch2)x).a.a));
        neighbors=n;
    }
    static List<wh2> quick(List<wh2> songs){
        if(songs==null||songs.isEmpty())return songs;
        List<wh2> list=new ArrayList<>();
        Set<String> seen=new HashSet<>();
        for(wh2 s:songs)if(s!=null&&!blocked(s)&&seen.add(s.a()))list.add(s);
        list.sort((a,b)->Integer.compare(bonus(b),bonus(a)));
        return list;
    }
    static List<wh2> search(String q){
        List<wh2> out=new ArrayList<>();
        try{
            JSONArray json=HomeSearch.query(q);
            for(int i=0;i<json.length();i++){
                wh2 s=(wh2)pm2.d.a(uh2.a,json.getString(i));
                if(s.a!=null&&s.a.a!=null&&!blocked(s))out.add(s);
            }
        }catch(Exception ignored){}
        return out;
    }
    static class Entry {
        int rank,delta;String movement,title,artist;
        Entry(int r,String d,String t,String a){rank=r;movement=d;title=t;artist=a;
            if(d.matches("[+][0-9]+"))delta=Integer.parseInt(d.substring(1));}
    }
    static class Chart {
        List<Entry> rows=new ArrayList<>();String date="",country="";
    }
    static String read(InputStream is)throws IOException{
        try(BufferedReader br=new BufferedReader(new InputStreamReader(is,"UTF-8"))){
            StringBuilder b=new StringBuilder();String line;
            while((line=br.readLine())!=null && b.length()<1500000)b.append(line).append('\n');
            return b.toString();
        }
    }
    static Chart chart(String cc)throws Exception{
        if(!cc.matches("[a-z]{2}|global"))throw new IOException();
        HttpURLConnection conn=(HttpURLConnection)new URL("https://kworb.net/spotify/country/"+cc+"_daily.html").openConnection();
        conn.setConnectTimeout(5000);conn.setReadTimeout(7000);
        conn.setRequestProperty("User-Agent","Mozilla/5.0 (Android) AuraMusic/8.4.9");
        String html;
        try{html=read(conn.getInputStream());}finally{conn.disconnect();}
        Chart chart=new Chart();chart.country=cc;
        Matcher date=Pattern.compile(" - (20[0-9]{2}/[0-9]{2}/[0-9]{2})").matcher(html);
        if(date.find())chart.date=date.group(1);
        Pattern row=Pattern.compile("<td class=\"np\">([0-9]+)</td>\\s*<td class=\"np\">([^<]+)</td>.*?/artist/[^>]+>([^<]+)<.*?/track/[^>]+>([^<]+)<",Pattern.DOTALL);
        for(String tr:html.split("<tr>")){
            Matcher m=row.matcher(tr);
            if(m.find())chart.rows.add(new Entry(Integer.parseInt(m.group(1)),m.group(2),Html.fromHtml(m.group(4),0).toString(),Html.fromHtml(m.group(3),0).toString()));
        }
        if(chart.rows.isEmpty()||chart.date.isEmpty())throw new IOException();
        return chart;
    }
    static wh2 match(Entry e){
        String title=norm(e.title),artist=norm(e.artist);
        for(wh2 s:search(e.artist+" "+e.title)){
            String t=norm(s.a.a),a=norm(HomeRank.artist(s));
            if(a.isEmpty()||!(a.equals(artist)||a.startsWith(artist+"and")))continue;
            if(t.equals(title)||t.equals(title+"remastered")||t.equals(title+"singleversion"))return s;
        }
        return null;
    }
    static boolean holiday(int day){return day>=20261201&&day<=20270107;}
    static List<wh2> christmas(){
        List<Entry> list=new ArrayList<>();
        try{
            for(Entry e:chart("global").rows)
                if(e.title.toLowerCase(Locale.ROOT).matches(".*(christmas|santa |jingle |navidad|mistletoe|sleigh ride|let it snow|wonderful time of the year|winter wonderland|silent night|snowman|holly jolly|happy xmas|drummer boy|deck the halls|white xmas).*"))list.add(e);
        }catch(Exception ignored){}
        try{
            for(String line:read(AuraYt.sCtx.getAssets().open("global-dec25.tsv")).split("\n")){
                String[] pair=line.split("\t");
                if(pair.length==2)list.add(new Entry(0,"",pair[1],pair[0]));
            }
        }catch(Exception ignored){}
        List<Future<wh2>> jobs=new ArrayList<>();Set<String> seen=new HashSet<>();
        for(Entry e:list)if(seen.add(norm(e.title))&&jobs.size()<12)jobs.add(pool.submit(()->match(e)));
        List<wh2> out=new ArrayList<>();
        long end=SystemClock.elapsedRealtime()+24000;
        for(Future<wh2> f:jobs)try{
            wh2 s=f.get(Math.max(1,end-SystemClock.elapsedRealtime()),TimeUnit.MILLISECONDS);
            if(s!=null)out.add(s);
            if(out.size()==8)break;
        }catch(Exception ignored){}
        if(out.isEmpty())for(wh2 s:search("Christmas global hits")){
            String title=norm(s.a.a);
            for(Entry e:list)if(title.equals(norm(e.title))&&norm(e.artist).equals(norm(HomeRank.artist(s)))&&!out.contains(s))out.add(s);
            if(out.size()==8)break;
        }
        return out;
    }
    static boolean fits(int index,String title){
        String text=title.toLowerCase(Locale.ROOT);
        if(text.matches(".*(karaoke|tribute to|\\bhours?\\b|nonstop|sped up|nightcore|slowed|megamix).*"))return false;
        switch(index){
            case 1:return text.matches(".*(chill|acoustic|unplugged|soft|calm|relax|acustic).*");
            case 2:return text.matches(".*(dance|workout|energy|running|remix|gym|cardio).*");
            case 3:return text.matches(".*(lo-fi|lofi|study|piano|focus|instrumental|ambient).*");
            default:return false;
        }
    }
    static final String[] tags={"hits","acoustic chill","workout energy","lofi piano focus","pop","rap","rock","indie"};
    static JSONArray feed(int index,int day){
        readTaste();
        JSONArray json=new JSONArray();
        List<wh2> rows=new ArrayList<>();
        if(index==0&&holiday(day))rows=christmas();
        else{
            Taste t=taste;
            String[] generic={"hit del momento","chill acoustic songs","workout energy hits","lofi piano focus","pop italiano hit","rap italiano hit","rock hits Italia","indie italiano hit"};
            List<wh2> base=search(generic[index]);
            Set<String> relevant=new HashSet<>();
            for(wh2 s:base)relevant.add(norm(HomeRank.artist(s)));
            List<String> seeds=new ArrayList<>(t.seeds);
            seeds.removeIf(x->!relevant.contains(norm(x)));
            if(seeds.isEmpty()&&index<4)seeds.addAll(t.seeds);
            if(!seeds.isEmpty()){
                String seed=seeds.get(Math.floorMod(day+index,Math.min(5,seeds.size())));
                for(wh2 s:search(seed+" "+tags[index])){
                    if(rows.size()>=4)break;
                    boolean inGenre=relevant.contains(norm(HomeRank.artist(s)));
                    if(index==0 || (index<4?fits(index,s.a.a):inGenre))rows.add(s);
                }
            }
            rows.addAll(base);
        }
        Set<String> seen=new HashSet<>();
        for(wh2 s:rows)if(seen.add(s.a()))json.put(pm2.d.b(uh2.a,s));
        return json;
    }
}
