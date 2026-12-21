"""Use only an isolated demo Firebase project and a throwaway Git remote."""
import json, tempfile, subprocess, sys, secrets, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import publisher as pub
from publisher import p
from agent import Store

PROJECT="demo-orionplay"
ID="http://127.0.0.1:9099/identitytoolkit.googleapis.com/v1/"
DB="http://127.0.0.1:9000/orionplay/storeV1/channels/"
NS=PROJECT+"-default-rtdb"


def create(email,password=None):
    password=password or secrets.token_urlsafe(24)
    def call(path,body,admin=False):
        h={"Content-Type":"application/json"}
        if admin:h["Authorization"]="Bearer owner"
        return json.loads(pub.request(ID+path+"?key=fake",p.canonical(body),h)[0])
    body={"email":email,"password":password,"returnSecureToken":True}
    created=call("accounts:signUp",body)
    try:pub.identity(created["idToken"],ID+"accounts:lookup?key=fake",PROJECT)
    except ValueError:pass
    else:raise AssertionError("Unverified email accepted")
    call("accounts:update",{"localId":created["localId"],"emailVerified":True},True)
    return call("accounts:signInWithPassword",body)["idToken"]


def start(password=None):
    assert PROJECT.startswith("demo-")
    pub.request("http://127.0.0.1:9099/emulator/v1/projects/"+PROJECT+"/accounts",headers={"Authorization":"Bearer owner"},method="DELETE")
    for c in p.CHANNELS:
        pub.request(DB+c+".json?ns="+NS,b"null",{"Authorization":"Bearer owner"},"PUT")
    token=create(p.ADMIN,password)
    other=create("tester@example.com")
    try:pub.identity(other,ID+"accounts:lookup?key=fake",PROJECT)
    except ValueError:pass
    else:raise AssertionError("Other email accepted")
    print("Auth verificata",bool(pub.identity(token,ID+"accounts:lookup?key=fake",PROJECT)))
    return token,other




def exercise(keys,source,shell,payload):
    import time
    from unittest.mock import patch
    token,other=start()
    with tempfile.TemporaryDirectory() as d:
        d=Path(d)
        repository=d/"packages.git"
        subprocess.run(["git","clone","-q","--bare","--single-branch","-b",p.BRANCH,source,repository],check=True)
        a=pub.Publisher(keys,remote=str(repository),raw="git://fixture/",db=DB,namespace=NS)
        real=pub.request
        def get(url,limit):
            if url.startswith(DB):return real(url+"?ns="+NS,limit=limit)[0]
            assert url.startswith("git://fixture/")
            commit,path=url[14:].split("/",1)
            return pub.git(repository,"show",commit+":"+path)
        def read(url,*args,**kwargs):
            if url.startswith("git://fixture/"):return get(url,kwargs.get("limit",p.MAX_FEED)),{}
            return real(url,*args,**kwargs)
        store=Store(d,"test",a.pub,keys,get,DB,a.raw)
        stable=Store(d,"stable",a.pub,keys,get,DB,a.raw)
        def op(name,channel="test",body=b"",**kwargs):
            state=a.process("status",{},b"",token)
            return a.process(name,dict(channel=channel,head=state["head"],**kwargs),body,token)
        with patch.object(pub,"request",read):
            try:a.pointer("test",other,{"bogus":1},"null_etag")
            except ValueError:pass
            else:raise AssertionError("Unauthorized DB write")
            op("sync")
            store.sync()
            item=store.current()["items"][0]
            store.install(item["id"],item["sha256"])
            assert (store.root/item["sha256"]/"game").stat().st_mode&0o111
            op("game",body=payload,id="private-demo",version="1.0.0",title="Privato",private=True)
            store.sync()
            game=store.current()["items"][1]
            store.install(game["id"],game["sha256"])
            assert (store.root/game["sha256"]/"game").read_bytes()==(store.root/item["sha256"]/"game").read_bytes()
            op("desktop",body=shell,id=p.DESKTOP,version="0.9.1",title="Desktop",publicConsent=True)
            store.sync()
            assert store.boot()["slot"]==p.sha(shell)
            assert store.boot()["slot"] is None
            store.sync()
            assert store.boot()["slot"] is None
            try:op("promote","stable",tested=False,confirm="PUBBLICA STABILE")
            except ValueError:pass
            else:raise AssertionError("Missing tests accepted")
            op("promote","stable",tested=True,confirm="PUBBLICA STABILE")
            stable.sync()
            slot=stable.boot()["slot"]
            assert slot==p.sha(shell)
            stable.started=time.monotonic()-20
            assert stable.healthy(slot)["ok"]
            assert stable.boot()["slot"]==slot
            last=stable.current()
            op("rollback","stable",revision=1,confirm="PUBBLICA STABILE")
            stable.sync()
            assert stable.current()["revision"]>last["revision"] and stable.boot()["slot"] is None
            op("remove",id="private-demo")
            store.sync()
            assert "private-demo" not in store.status()["games"]
            print("PASS Firebase Auth + RTDB, Git, installazione, cifratura, promozione, controllo avvio e rollback")


if __name__=="__main__":
    exercise(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]).read_bytes(),Path(sys.argv[4]).read_bytes())
