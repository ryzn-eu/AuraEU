"""Run under Xvfb with /usr/bin/python3 on an extracted desktop build."""
import sys,time,tempfile,threading,hashlib
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/"usr/lib/orionplay"))
sys.path.insert(0,str(root/"usr/lib/orionplay/store"))
import gi
gi.require_version("Gtk","3.0")
gi.require_version("Gdk","3.0")
from gi.repository import Gtk,Gdk,GLib
import bundled_shell as desktop
import agent,remote_store,protocol as p
from cryptography.hazmat.primitives.serialization import load_pem_private_key

def wait(test,timeout=8):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        while Gtk.events_pending():Gtk.main_iteration_do(False)
        if test():return
        time.sleep(.025)
    raise RuntimeError("Attesa scaduta")

def render(filename):
    s.view.queue_draw()
    wait(lambda:s.view.frame==s.focus_key())
    win=s.get_window()
    width,height=win.get_width(),win.get_height()
    Gdk.pixbuf_get_from_window(win,0,0,width,height).savev(str(output/filename),"png",[],[])

with tempfile.TemporaryDirectory() as tmp:
    output=Path(sys.argv[3]).resolve()
    remote_store.SOCK=str(Path(tmp)/"agent.sock")
    remote_store.BASE=Path(tmp)
    key=p.public(agent.KEY)
    priv=load_pem_private_key(Path(sys.argv[2],"publisher.pem").read_bytes(),None)
    env=agent.fetch(p.RAW_ROOT+p.BOOT_COMMIT+"/channels/test.json",p.MAX_FEED)
    import json
    feed=p.verify(json.loads(env),"test",key)
    record=p.activation(feed,p.BOOT_COMMIT,priv)
    def get(url,n):
        if url==p.DATABASE+"test.json":return p.canonical(record)
        return agent.fetch(url,n)
    store=agent.Store(Path(tmp),"test",key,get=get)
    threading.Thread(target=agent.serve,args=(store,Path(remote_store.SOCK)),daemon=True).start()
    wait(lambda:store.current()["revision"]==1,45)
    s=desktop.Shell()
    s.resize(1366,768)
    wait(lambda:s.view.frame and not s.scanning)
    render("Home.png")
    assert desktop.DOCK==("store","settings")
    s.page('store');render("Store.png")
    assert len(s.actions)==12
    s.choose(10)
    wait(lambda:getattr(s,'store_state',None) and len(s.actions)==2)
    assert s.mode=="remote" and s.actions[1][0]=="Campo magnetico"
    s.choose(1)
    assert s.mode=="store_confirm" and s.actions[0][0]=="Annulla"
    s.choose(1)
    wait(lambda:not s.store_loading and len(s.actions)==2 and s.actions[1][1].startswith("Gioca"),45)
    s.sel=1
    render("OrionStore.png")
    s.choose(1)
    assert s.pending and s.confirm_choice==0
    s.answer(False)
    s.back();assert s.mode=="store"
    for mode in ("settings","system","network","audio","display","account","library","local","search","home"):
        s.page(mode);wait(lambda:s.view.frame==s.focus_key())
        assert not any(a[0] in ("File","Programmi personali","Foto profilo","Firefox ESR") for a in s.actions)
    for mode in ("avatar","personal","browser"):
        s.page(mode);assert s.mode=="home"
    print("PASS navigazione GTK, GitHub reale, puntatore simulato, socket, installazione, conferma")
