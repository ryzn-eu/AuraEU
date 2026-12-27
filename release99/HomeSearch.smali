.class public final LHomeSearch;
.super Ljava/util/concurrent/ArrayBlockingQueue;
.implements Lnp0;

.method public constructor <init>()V
    .locals 1
    const/4 v0, 0x1
    invoke-direct {p0, v0}, Ljava/util/concurrent/ArrayBlockingQueue;-><init>(I)V
    return-void
.end method

.method public e()Lmr0;
    .locals 1
    sget-object v0, Lhg1;->i:Lhg1;
    return-object v0
.end method

.method public g(Ljava/lang/Object;)V
    .locals 0
    if-eqz p1, :done
    invoke-virtual {p0, p1}, Ljava/util/concurrent/ArrayBlockingQueue;->offer(Ljava/lang/Object;)Z
    :done
    return-void
.end method

# The caller is the existing daily refresh worker. Use the same song
# filter, mapper and suspend function as the app's Songs search tab.
.method public static query(Ljava/lang/String;)Lorg/json/JSONArray;
    .locals 16
    move-object/from16 v2, p0
    new-instance v0, LHomeSearch;
    invoke-direct {v0}, LHomeSearch;-><init>()V
    new-instance v4, Lz35;
    invoke-direct {v4, v0}, Lsp0;-><init>(Lnp0;)V
    # MAPPER
    invoke-static {v1, v3, v8, v4}, Lb45;->o(Lzh2;Ls35;Lkotlin/jvm/functions/Function1;Lsp0;)Ljava/io/Serializable;
    move-result-object v1
    sget-object v2, Lwr0;->i:Lwr0;
    if-ne v1, v2, :ready
    const-wide/16 v2, 0xf
    sget-object v4, Ljava/util/concurrent/TimeUnit;->SECONDS:Ljava/util/concurrent/TimeUnit;
    invoke-virtual {v0, v2, v3, v4}, Ljava/util/concurrent/ArrayBlockingQueue;->poll(JLjava/util/concurrent/TimeUnit;)Ljava/lang/Object;
    move-result-object v1
    :ready
    new-instance v0, Lorg/json/JSONArray;
    invoke-direct {v0}, Lorg/json/JSONArray;-><init>()V
    instance-of v2, v1, Lyv4;
    if-eqz v2, :done
    check-cast v1, Lyv4;
    iget-object v1, v1, Lyv4;->i:Ljava/lang/Object;
    instance-of v2, v1, Lkh2;
    if-eqz v2, :done
    check-cast v1, Lkh2;
    iget-object v1, v1, Lkh2;->a:Ljava/util/List;
    if-eqz v1, :done
    invoke-interface {v1}, Ljava/util/List;->iterator()Ljava/util/Iterator;
    move-result-object v1
    sget-object v2, Lpm2;->d:Lom2;
    sget-object v3, Luh2;->a:Luh2;
    :loop
    invoke-interface {v1}, Ljava/util/Iterator;->hasNext()Z
    move-result v4
    if-eqz v4, :done
    invoke-interface {v1}, Ljava/util/Iterator;->next()Ljava/lang/Object;
    move-result-object v4
    instance-of v5, v4, Lwh2;
    if-eqz v5, :loop
    invoke-virtual {v2, v3, v4}, Lpm2;->b(Lap2;Ljava/lang/Object;)Ljava/lang/String;
    move-result-object v4
    invoke-virtual {v0, v4}, Lorg/json/JSONArray;->put(Ljava/lang/Object;)Lorg/json/JSONArray;
    goto :loop
    :done
    return-object v0
.end method
