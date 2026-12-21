"""Shell integration. No network accesses or privileged installs in GTK."""
import json,re,socket
from pathlib import Path
from gi.repository import GLib

SOCK="/run/orion-store/agent.sock"
BASE=Path("/var/lib/orion-store")


def rpc(op,**kwargs):
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(1.2)
        s.connect(SOCK)
        s.sendall(json.dumps(dict(op=op,**kwargs)).encode()+b"\n")
        with s.makefile("rb") as f:reply=json.loads(f.read(512*1024))
        if "error" in reply:raise ValueError(reply["error"])
        return reply


def location(channel,digest):
    if channel not in ("stable","test") or not re.fullmatch("[0-9a-f]{64}",digest):raise ValueError("Percorso")
    return BASE/channel/digest


def menu(app,add):
    app.heading="Orion Store"
    state=getattr(app,"store_state",None)
    add("Sincronizza","Controlla catalogo e aggiornamenti",lambda:refresh(app,"sync"),"↻")
    if not state:
        app.caption=getattr(app,"store_error","Collegamento al servizio locale…")
        if not hasattr(app,"store_error"):refresh(app,"status")
        return
    feed=state["feed"]
    app.caption=f"{state['channel'].upper()}    /    r{feed['revision']}    /    "+state["message"]
    app.note="Aggiornamento desktop al prossimo accesso" if state["desktop"].get("pending") else "A   Seleziona      •      B   Store      •      Giochi nativi PowerPC"
    if state["desktop"].get("failed"):app.note="Ripristinata la versione precedente del desktop"
    for item in feed["items"]:
        if item["kind"]!="game":continue
        ready=state["games"].get(item["id"])==item["sha256"]
        def choose(game=item,installed=ready,channel=state["channel"]):
            if installed:
                d=location(channel,game["sha256"])
                def launch():
                    app.child_return=("remote",app.pos,app.sel)
                    app.spawn([str(d/"game")],"game",cwd=str(d))
                app.ask_start(game["title"],launch,112)
            elif not getattr(app,"store_loading",False):
                app.store_selected=game
                app.page("store_confirm")
        add(item["title"],("Gioca" if ready else "Installa")+"   •   "+item["version"]+"   •   %.1f MiB"%(item["bytes"]/1048576),choose,"▷" if ready else "+")


def confirm(app,add):
    game=app.store_selected
    app.heading=game["title"]
    app.caption="Installare la versione "+game["version"]+" per PowerPC?"
    add("Annulla","Torna al catalogo",lambda:app.page("remote"),"‹")
    def install():
        app.page("remote")
        refresh(app,"install",id=game["id"],sha256=game["sha256"])
    add("Installa","Scarica e verifica il pacchetto",install,"+")


def refresh(app,op,**kwargs):
    if getattr(app,"store_loading",False):return
    app.store_loading=True
    def done(state):
        app.store_loading=False
        if isinstance(state,Exception):
            app.store_error="Servizio non disponibile. Riprova con Sincronizza."
            app.alert(app.store_error)
        else:
            app.store_state=state
        if app.mode=="remote":
            idx=app.sel
            app.page("remote",app.pos)
            app.sel=min(idx,max(0,len(app.actions)-1))
            if not isinstance(state,Exception) and state["busy"]:
                def poll():
                    if app.mode=="remote":refresh(app,"status")
                    return False
                GLib.timeout_add(900,poll)
    app.task(lambda:rpc(op,**kwargs),done)


def ready(app):
    slot=globals().get("active_slot")
    if slot:
        def ack():
            if app.get_mapped() and app.view.get_mapped() and getattr(app.view,"frame",None):
                app.task(lambda:rpc("healthy",slot=slot),lambda result:None)
            return False
        GLib.timeout_add_seconds(18,ack)
