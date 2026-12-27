import java.util.*;
class RankTest {
 static wh2 song(String t,String a){
  wh2 s=new wh2(); s.a=new ih2(); s.a.a=t;
  ih2 singer=new ih2(); singer.a=a;s.b=Collections.singletonList(singer);return s;
 }
 public static void main(String[] args){
  List<wh2> input=new ArrayList<>();
  input.add(song("Karaoke","Cover"));
  for(int i=0;i<14;i++)input.add(song("track"+i,"artist"+i));
  input.add(song("track2","Other"));
  for(int i=0;i<8;i++){
   List<wh2> out=HomeRank.rank(input,"artist9",Collections.singleton("artist4"),i);
   assert out.size()==8 && out.get(0)==input.get(10) && out.get(1)==input.get(5);
   assert !out.contains(input.get(0)) && !out.contains(input.get(15));
   assert HomeRank.rank(input,"",Collections.emptySet(),i).get(0)==input.get(1);
  }
  System.out.println("PASS ranking, duplicate filtering, cold start, 8 categories");
 }
}
