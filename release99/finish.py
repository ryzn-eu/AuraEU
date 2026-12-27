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
# The bridge must forward a completed Result without re-entering the search state machine.
p=Path('smali_classes7/HomeSearch.smali')
p.write_text(p.read_text().replace('new-instance v4, Lz35;', 'new-instance v4, LHomeContinuation;').replace('invoke-direct {v4, v0}, Lsp0;', 'invoke-direct {v4, v0}, LHomeContinuation;'))
Path('smali_classes7/HomeContinuation.smali').write_text('''.class public final LHomeContinuation;
.super Lsp0;
.method public constructor <init>(Lnp0;)V
    .locals 0
    invoke-direct {p0, p1}, Lsp0;-><init>(Lnp0;)V
    return-void
.end method
.method public j(Ljava/lang/Object;)Ljava/lang/Object;
    .locals 0
    return-object p1
.end method
''')
from pathlib import Path
p=Path('smali_classes5/NativeHome.smali')
s=p.read_text()
assert s.count('const/16 v0, -0x63c0')==1
p.write_text(s.replace('const/16 v0, -0x63c0','const v0, 0x9c40'))
p=Path('smali_classes7/Brand98.smali')
s=p.read_text()
anchor='    :cond_3\n    iget-object v0, v8, LFox;->mode:'
assert s.count(anchor)==1
p.write_text(s.replace(anchor,'''    :cond_3
    # Shrink only the fox around its centre, keeping the wordmark unchanged.
    const v2, 0x3f71a9fc
    const/high16 v3, 0x430a0000
    const/high16 v4, 0x41e00000
    invoke-virtual {v9, v2, v2, v3, v4}, Landroid/graphics/Canvas;->scale(FFFF)V
    iget-object v0, v8, LFox;->mode:'''))
p=Path('smali_classes6/AuraChat.smali')
s=p.read_text()
i=s.index('.field ')
s=s[:i]+'.field private volatile requestError:Ljava/lang/String;\n'+s[i:]
i=s.index('    const-string v3, "Non riesco a collegarmi.')
s=s[:i]+'    iget-object v3, p0, LAuraChat;->requestError:Ljava/lang/String;'+s[s.index('\n',i):]
i=s.index('    move-exception p2',s.index('.method synthetic lambda$ask$14'))
j=s.index('    iget-object p2, p0',i)
s=s[:j]+'''    invoke-virtual {p2}, Ljava/lang/Throwable;->getMessage()Ljava/lang/String;
    move-result-object v0
    const-string v1, "HTTP 429"
    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :auth_check
    const-string v1, "Limite di richieste raggiunto (429). Riprova più tardi."
    goto :err_ready
    :auth_check
    const-string v1, "HTTP 401"
    invoke-virtual {v1, v0}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v2
    if-eqz v2, :time_check
    const-string v1, "Sessione non valida (401). Accedi di nuovo ad Aura Music."
    goto :err_ready
    :time_check
    instance-of v2, p2, Ljava/net/SocketTimeoutException;
    if-eqz v2, :other_error
    const-string v1, "Aura AI ha impiegato troppo tempo a rispondere. Riprova."
    goto :err_ready
    :other_error
    const-string v1, "Aura AI non disponibile. Controlla la rete e l’account, poi riprova."
    :err_ready
    iput-object v1, p0, LAuraChat;->requestError:Ljava/lang/String;
''' +s[j:]
p.write_text(s)
from pathlib import Path
p=Path('smali_classes7/Aura98.smali')
s=p.read_text()
a=s.index('.method static assign(')
s=s[:a]+s[a:].replace('const/16 v4, 0x8','const/16 v4, 0x18',1)
p.write_text(s)
p=Path('smali/AuraSection.smali')
s=p.read_text()
for i,label in enumerate(['Aura+','Relax','Energia','Concentrazione','Pop','Rap','Rock','Indie']):
 anchor='    const-string v2, "'+label+'"'
 assert s.count(anchor)==1
 s=s.replace(anchor,f'''    const/4 v0, 0x{i}
    invoke-static {{v14, v1, v0}}, LHomeRank;->select(Le42;Ljava/util/List;I)Ljava/util/List;
    move-result-object v1
'''+anchor)
p.write_text(s)
