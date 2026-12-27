from pathlib import Path
p=Path('smali_classes7/Aura98.smali')
s=p.read_text().replace('    .line 112\n    :goto_2\n    nop','    goto :cond_2\n    :catch_0\n    move-exception v4',1)
p.write_text(s)
p=Path('smali/m45.smali')
s=p.read_text()
a=s.index('    invoke-static {v4, v2}, LAuraYt;->inject')
p.write_text(s[:a]+s[s.index('    .line 429',a):])
p=Path('smali/AuraYt2.smali')
s=p.read_text()
i=s.index('    :goto_0\n    return-void',s.index('.method public static load()'))
s=s[:i]+'''    :goto_0
    new-instance v0, Landroid/os/Handler;
    invoke-static {}, Landroid/os/Looper;->getMainLooper()Landroid/os/Looper;
    move-result-object v1
    invoke-direct {v0, v1}, Landroid/os/Handler;-><init>(Landroid/os/Looper;)V
    new-instance v1, LExclusiveReady;
    invoke-direct {v1}, LExclusiveReady;-><init>()V
    invoke-virtual {v0, v1}, Landroid/os/Handler;->post(Ljava/lang/Runnable;)Z
'''+s[i+len('    :goto_0\n'):]
p.write_text(s)
Path('smali_classes7/ExclusiveReady.smali').write_text('''.class public final LExclusiveReady;
.super Ljava/lang/Object;
.implements Ljava/lang/Runnable;
.method public constructor <init>()V
    .locals 0
    invoke-direct {p0}, Ljava/lang/Object;-><init>()V
    return-void
.end method
.method public run()V
    .locals 2
    sget-object v0, LAura98;->state:Lh54;
    sget v1, LAura98;->revision:I
    add-int/lit8 v1, v1, 0x1
    sput v1, LAura98;->revision:I
    invoke-static {v1}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;
    move-result-object v1
    invoke-virtual {v0, v1}, Lh54;->setValue(Ljava/lang/Object;)V
    return-void
.end method
''')
# Keep independent shelves and cached songs visible when Quick picks fails.
p=Path('smali/e42.smali')
slot='    invoke-static {v5}, LBeamLayout;->slot(Lxv1;)V'
p.write_text(p.read_text().replace(slot,slot+'\n\n    invoke-static {v0, v5}, LAuraSection;->draw(Le42;Lxv1;)V'))
