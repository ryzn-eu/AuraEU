import java.util.*;
public class Logic {
    static wh2 song(String title,String artist){
        wh2 s=new wh2(){public String a(){return a.a;}};
        s.a=new ih2(); s.a.a=title;
        ih2 singer=new ih2();singer.a=artist;s.b=Collections.singletonList(singer);
        return s;
    }
    public static void main(String[] args) {
        assert Music100.holiday(20261227);
        assert Music100.holiday(20270107);
        assert !Music100.holiday(20270108);
        assert !Music100.holiday(20271225);
        assert Music100.fits(1,"Acoustic version");
        assert !Music100.fits(2,"Acoustic version");
        assert Music100.fits(2,"Running Remix");
        assert Music100.fits(3,"Focus piano");
        assert !Music100.fits(3,"Piano karaoke");
        assert Music100.norm("José Feliciano").equals("josefeliciano");
        Discover100.chart=new Music100.Chart();
        int i=0;
        for(String d:new String[]{"=","NEW","RE","+3","+23"}) Discover100.chart.rows.add(new Music100.Entry(++i,d,"song","a"));
        assert Discover100.entries(1).get(0).delta==23;
        assert Discover100.entries(2).size()==1 && Discover100.entries(3).size()==1;
        List<wh2> input=Arrays.asList(song("A","Xx"),song("B","Yy"),song("C","Zz"),song("C","Zz"));
        Music100.taste.add("Zz",9);
        Music100.taste.muted.add("B");
        assert Music100.quick(input).size()==2;
        assert Music100.quick(input).get(0).a().equals("C");
        assert HomeRank.rank(input,"",Collections.emptySet(),2).get(0).a().equals("C");
        System.out.println("PASS dates, category filters, trend movements, ranking, exclusions and duplicate IDs");
    }
}
