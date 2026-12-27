from pathlib import Path
p=Path('smali_classes3/AuraUi.smali')
s=p.read_text()
a=s.index('.method public static hero(')
b=s.index('.end method',a)
h=s[a:b]
assert h.count('const/16 v3, 0x99')==1
# Reserve room for two lines and button. Apply same measured height to
# the clipped container, cropped artwork and overlay, including font scale.
h=h.replace('const/16 v3, 0x99','const/16 v3, 0xae')
h=h.replace('    :goto_f\n','''    :goto_f
    invoke-static {v1, v5}, Lwf5;->c(Lxg3;F)Lxg3;
    move-result-object v1
''',1)
p.write_text(s[:a]+h+s[b:])
