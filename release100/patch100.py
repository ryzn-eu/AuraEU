from pathlib import Path
p=Path("smali/h32.smali")
s=p.read_text()
a=s.index('    move-object v7, v5',s.index('LAuraUi;->search'))
b=s.index('    :goto_27\n',a)
s=s[:a]+'''    invoke-static {v0, v5}, LDiscover100;->draw(Lh32;Lxv1;)V
    move-object/from16 v42, v1
    move-object v1, v0
    move-object v10, v5
    const/4 v11, 0x1
'''+s[b:]
p.write_text(s)
p=Path("smali/i42.smali")
s=p.read_text()
a=s.index('    const/4 v2, 0x0',s.index('Lth2;->a:Ljava/util/List;'))
p.write_text(s[:a]+'''    invoke-static {p0}, LMusic100;->quick(Ljava/util/List;)Ljava/util/List;
    move-result-object p0
'''+s[a:])
p=Path('smali_classes7/Aura98.smali')
s=p.read_text().replace('aura.native.99','aura.native.100')
a=s.index('    .locals',s.index('.method static online('))
b=s.index('.end method',a)
s=s[:a]+'''    .locals 1
    invoke-static {p0,p1}, LMusic100;->feed(II)Lorg/json/JSONArray;
    move-result-object v0
    return-object v0
'''+s[b:]
i=s.index('    if-lez v4, :cond_3',s.index('.method static restore('))
s=s[:i]+'''    if-nez v3, :other
    if-ne v4, p0, :cond_3
    :other
'''+s[i:]
p.write_text(s)
p=Path('AndroidManifest.xml')
b=p.read_bytes()
for a,c in [(bytes.fromhex('0800001063000000'),bytes.fromhex('0800001064000000')),('8.4.8'.encode('utf-16le'),'8.4.9'.encode('utf-16le'))]:
 assert b.count(a)==1
 b=b.replace(a,c)
p.write_bytes(b)
