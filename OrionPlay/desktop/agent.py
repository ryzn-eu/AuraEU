"""Non-root store daemon. HTTPS fetch, verification, storage. No package execution."""
from pathlib import Path
import contextlib, hashlib, json, os, re, shutil, socketserver, sys, tempfile, threading, time, urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parent))
import protocol as p

BASE=Path("/var/lib/orion-store")
CONFIG=Path("/etc/orion-store")
SOCKET=Path("/run/orion-store/agent.sock")
KEY=Path(__file__).with_name("publisher.pub")


def save(path,data,mode=0o644):
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
        try:
            out.write(data)
            os.fchmod(out.fileno(),mode)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            Path(out.name).unlink(missing_ok=True)
            raise
    os.replace(out.name,path)
    fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try:os.fsync(fd)
    finally:os.close(fd)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args):return None


def fetch(url,limit):
    with urllib.request.build_opener(NoRedirect).open(urllib.request.Request(url,headers={"Cache-Control":"no-cache"}),timeout=30) as resp:
        data=resp.read(limit+1)
        p.require(len(data)<=limit,"Risposta troppo grande")
        return data


class Store:
    def __init__(self,home,channel,key,config=CONFIG,get=fetch,db=p.DATABASE,raw=p.RAW_ROOT):
        p.require(channel in p.CHANNELS,"Canale sconosciuto")
        self.get,self.key,self.config,self.db,self.raw=get,key,config,db,raw
        self.channel=channel
        self.root=home/channel
        self.root.mkdir(parents=True,exist_ok=True,mode=0o755)
        self.statefile=self.root/"state.json"
        self.state=json.loads(self.statefile.read_bytes()) if self.statefile.exists() else {"games":{},"desktop":{}}
        self.busy=threading.Lock()
        self.io=threading.RLock()
        self.message="Archivio locale"
        self.last=0
        self.started=None
        if "record" in self.state:self.current()
        for d in self.root.glob(".part-*"):
            if d.is_dir():shutil.rmtree(d)

    def update(self,**kwargs):
        with self.io:
            state=dict(self.state,**kwargs)
            save(self.statefile,p.canonical(state))
            self.state=state

    def current(self):
        if "record" not in self.state:return {"revision":0,"items":[]}
        return p.check_pair(self.state["record"],self.state["envelope"],self.channel,self.key)

    def status(self):
        with self.io:
            return dict(channel=self.channel,feed=self.current(),games=self.state["games"],desktop=self.state["desktop"],
                        message=self.message,busy=self.busy.locked())

    def stage(self,record,item):
        digest=item["sha256"]
        target=self.root/digest
        if target.is_dir() and (target/".verified").exists():return digest
        p.require(shutil.disk_usage(self.root).free>128*1024*1024+item["bytes"],"Spazio libero insufficiente")
        blob=self.get(self.raw+record["commit"]+"/blobs/"+digest+".bin",item["bytes"])
        secret=(self.config/"games.key").read_bytes() if item["cipher"]!="plain" and (self.config/"games.key").is_file() else None
        payload=p.unwrap(item,blob,secret)
        stage=Path(tempfile.mkdtemp(dir=self.root,prefix=".part-"))
        try:
            if item["kind"]=="game":
                for name,data in p.files(payload):
                    f=stage/name
                    f.parent.mkdir(mode=0o755,parents=True,exist_ok=True)
                    save(f,data,0o755 if name=="game" else 0o644)
            else:
                p.desktop_check(payload)
                save(stage/"shell.py",payload)
            save(stage/".verified",p.canonical(item))
            stage.chmod(0o755)
            os.replace(stage,target)
            return digest
        finally:
            if stage.exists():shutil.rmtree(stage)

    def sync(self):
        doc=json.loads(self.get(self.db+self.channel+".json",8192))
        info=p.check_record(doc,self.channel,self.key)
        env=json.loads(self.get(self.raw+info["commit"]+"/channels/"+self.channel+".json",p.MAX_FEED))
        feed=p.check_pair(doc,env,self.channel,self.key)
        p.check_update(self.current(),feed)
        games={}
        shell=None
        for item in feed["items"]:
            ident=item["id"]
            if ident==p.DESKTOP:
                shell=self.stage(doc,item)
            elif ident in self.state["games"]:
                games[ident]=self.stage(doc,item)
        with self.io:
            old=self.state["desktop"]
            desktop=old.copy()
            if shell is None:
                desktop={}
            elif shell not in (old.get("active"),old.get("failed"),old.get("trying")):
                desktop["pending"]=shell
            else:desktop.pop("pending",None)
            self.update(record=doc,envelope=env,games=games,desktop=desktop)
            self.message="Catalogo verificato • r"+str(feed["revision"])
            self.clean()

    def clean(self):
        # Retain recent game versions for active processes, plus all current slots.
        keep=set(self.state["games"].values())|set(self.state["desktop"].values())
        for d in self.root.iterdir():
            if p.valid_hash(d.name) and d.name not in keep and d.is_dir() and d.stat().st_mtime<time.time()-7*86400:
                shutil.rmtree(d)

    def install(self,ident,digest):
        item=next((x for x in self.current()["items"] if x["id"]==ident and x["kind"]=="game" and x["sha256"]==digest),None)
        p.require(item,"La versione è cambiata. Aggiorna lo store.")
        self.stage(self.state["record"],item)
        self.update(games=dict(self.state["games"],**{ident:digest}))
        self.message=item["title"]+" installato"

    def boot(self):
        with self.io:
            s=self.state["desktop"].copy()
            if s.get("trying"):
                s["failed"]=s.pop("trying")
                self.message="Desktop ripristinato dopo avvio incompleto"
            if s.get("pending"):
                s["trying"]=s.pop("pending")
                self.started=time.monotonic()
            if s!=self.state["desktop"]:self.update(desktop=s)
            return {"slot":s.get("trying") or s.get("active"),"channel":self.channel}

    def healthy(self,slot):
        with self.io:
            s=self.state["desktop"].copy()
            if slot and s.get("trying")==slot and self.started and time.monotonic()-self.started>=12:
                if s.get("active"):s["previous"]=s["active"]
                s["active"]=s.pop("trying")
                self.update(desktop=s)
                return {"ok":True}
            return {"ok":False}

    def task(self,cmd):
        try:
            self.message="Controllo in corso…"
            if cmd["op"]=="sync":self.sync()
            else:self.install(cmd["id"],cmd["sha256"])
        except Exception as e:
            self.message="Archivio precedente conservato • "+(str(e)[:90] if type(e)==ValueError else type(e).__name__)
        finally:self.busy.release()

    def command(self,cmd):
        op=cmd["op"]
        if op=="status":return self.status()
        if op=="boot":return self.boot()
        if op=="healthy":return self.healthy(cmd["slot"])
        p.require(op=="sync" or (op=="install" and p.valid_id(cmd["id"]) and p.valid_hash(cmd["sha256"])),"Comando rifiutato")
        if op=="sync" and time.monotonic()-self.last<15:return self.status()
        if self.busy.acquire(False):
            if op=="sync":self.last=time.monotonic()
            threading.Thread(target=self.task,args=(cmd,),daemon=True).start()
        return self.status()


def serve(store,sock):
    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            self.connection.settimeout(3)
            try:
                cmd=json.loads(self.rfile.readline(512))
                self.wfile.write(p.canonical(store.command(cmd)))
            except Exception:
                with contextlib.suppress(OSError):self.wfile.write(b'{"error":"Rifiutato"}')
    sock.unlink(missing_ok=True)
    with socketserver.UnixStreamServer(str(sock),Handler) as server:
        sock.chmod(0o666)
        def periodic():
            while True:
                store.command({"op":"sync"})
                time.sleep(3600)
        threading.Thread(target=periodic,daemon=True).start()
        server.serve_forever()


if __name__=="__main__":
    p.require(os.geteuid()!=0 and sys.byteorder=="big" and os.uname().machine=="ppc64","Utente o architettura errati")
    channel=(CONFIG/"channel").read_text().strip() if (CONFIG/"channel").is_file() else "stable"
    serve(Store(BASE,channel,p.public(KEY)),SOCKET)
