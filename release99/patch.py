from pathlib import Path
import re
src=Path(__file__).parent
main=Path('smali')
last=Path('smali_classes7')
def replace(s,a,b,new):
 i=s.index(a)
 return s[:i]+new+'\n'+s[s.index(b,i):]
m=(main/'m45.smali').read_text()
i=m.index('const-string v6, "EgWKAQIIAWo')
mapper=m[m.rindex('    sget-object v1, Lzh2;',0,i):m.index('    iput-object v7, v0',i)]
(last/'HomeSearch.smali').write_text((src/'HomeSearch.smali').read_text().replace('    # MAPPER',re.sub(r'    \.line \d+\n','',mapper)))
p=last/'Aura98.smali'
s=p.read_text().replace('aura.daily.98','aura.native.99').replace('canzoni di Natale','hit del momento')
s=replace(s,'    invoke-static {}, LAura98;->country()', '    .line 149','    const/4 v1, 0x0')
s=replace(s,'.method static online(','.end method',''' .method static online(IILjava/lang/String;)Lorg/json/JSONArray;
    .locals 1
    sget-object v0, LAura98;->QUERIES:[Ljava/lang/String;
    aget-object v0, v0, p0
    invoke-static {v0}, LHomeSearch;->query(Ljava/lang/String;)Lorg/json/JSONArray;
    move-result-object v0
    return-object v0''')
i=s.index('.method static restore(')
r=s[i:]
r=replace(r,'    new-instance v1, Lorg/json/JSONArray;', '    const/4 v2, 0x0','')
r=replace(r,'    if-nez v3, :cond_1','    :try_end_0','''    new-instance v5, Lorg/json/JSONArray;
    invoke-direct {v5}, Lorg/json/JSONArray;-><init>()V
    if-lez v4, :cond_3''').replace('    if-ne v4, v6, :cond_3','')
s=s[:i]+r
s=replace(s,'    if-nez p0, :cond_1','    invoke-virtual {v0, v4}, Ljava/util/ArrayList;->add','''    :try_start_0
    invoke-virtual {p2, v3}, Lorg/json/JSONArray;->getString(I)Ljava/lang/String;
    move-result-object v4
    sget-object v5, Lpm2;->d:Lom2;
    sget-object v6, Luh2;->a:Luh2;
    invoke-virtual {v5, v6, v4}, Lpm2;->a(Lap2;Ljava/lang/String;)Ljava/lang/Object;
    move-result-object v4
    check-cast v4, Lwh2;
    invoke-virtual {v4}, Lwh2;->a()Ljava/lang/String;
    move-result-object v5''')
s=s.replace('    :goto_2\n    nop\n    :cond_2','    :catch_0\n    move-exception v4\n    :cond_2',1)
s=s.replace('const/16 v6, 0x8\n\n    if-lt v5','const/4 v6, 0x1\n\n    if-lt v5').replace('const/16 v7, 0x8\n\n    if-lt v6','const/4 v7, 0x1\n\n    if-lt v6')
p.write_text(s)
p=main/'AuraCover.smali'
s=p.read_text()
s=replace(s,'    invoke-static {v1}, LAuraCover;->exists','    return-object v1','')
s=replace(s,'.method public static url(','.end method','''.method public static url(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    .locals 1
    invoke-static {p1}, LAuraCover;->gh(Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    return-object v0''')
p.write_text(s)
for name in ['AuraYt','AuraYt2']:
 p=main/(name+'.smali')
 p.write_text(p.read_text().replace('    invoke-static {v4}, LAuraCover;->warm(Ljava/lang/String;)V',''))
p=Path('AndroidManifest.xml')
b=p.read_bytes()
for a,c in [(bytes.fromhex('0800001062000000'),bytes.fromhex('0800001063000000')),('8.4.7'.encode('utf-16le'),'8.4.8'.encode('utf-16le'))]:
 assert b.count(a)==1
 b=b.replace(a,c)
p.write_bytes(b)
