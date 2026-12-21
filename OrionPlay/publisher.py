"""OrionPlay local publishing bridge. No credentials in the Pages repository."""
import argparse, base64, json, os, re, secrets, subprocess, sys, tempfile, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading
from urllib.parse import urlencode
from urllib.request import build_opener, HTTPRedirectHandler, Request
from urllib.error import HTTPError, URLError
from cryptography.hazmat.primitives.serialization import load_pem_private_key
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT=Path(__file__).resolve().parent
SITE=ROOT.parent/"docs"
sys.path.insert(0,str(ROOT/"desktop"))
import protocol as p

CONFIG=json.loads((SITE/"horizon.json").read_text())
LOOKUP="https://identitytoolkit.googleapis.com/v1/accounts:lookup?key="+CONFIG["apiKey"]
PORT=17431
LOCAL="http://127.0.0.1:"+str(PORT)
ORIGINS={LOCAL,"https://ryzn-eu.github.io"}


class FixedHost(HTTPRedirectHandler):
    def redirect_request(self,*a):
        return None


def request(url, body=None, headers=None, method=None, limit=p.MAX_FEED):
    req=Request(url,data=body,headers=headers or {},method=method)
    try:
        with build_opener(FixedHost).open(req,timeout=45) as response:
            data=response.read(limit+1)
            p.require(len(data)<=limit,"Risposta fuori limite")
            return data,response.headers
    except HTTPError as e:
        if e.code==412:raise ValueError("Il canale è cambiato. Aggiorna prima di riprovare.") from None
        raise ValueError(f"{req.host} • HTTP {e.code}. Verifica accesso, regole e disponibilità.") from None
    except (TimeoutError,URLError):
        raise ValueError(f"{req.host} non raggiungibile") from None


def identity(token,lookup=LOOKUP,project=CONFIG["projectId"]):
    # accounts:lookup verifies the token remotely. Never trust a client supplied email.
    p.require(len(token)<12000 and token.count(".")==2,"Accedi di nuovo")
    data,_=request(lookup,p.canonical({"idToken":token}),{"Content-Type":"application/json"})
    users=json.loads(data).get("users",[])
    p.require(len(users)==1,"Sessione scaduta")
    user=users[0]
    claims=json.loads(base64.urlsafe_b64decode(token.split(".")[1]+"==="))
    uid=user.get("localId")
    p.require(uid and claims.get("sub")==uid and claims.get("aud")==project and claims.get("iss")=="https://securetoken.google.com/"+project,"Progetto Horizon ID diverso")
    p.require(user.get("email")==claims.get("email")==p.ADMIN and user.get("emailVerified") is True and claims.get("email_verified") is True and not user.get("disabled"),"Serve l’account sviluppatore con email verificata")
    p.require(claims.get("firebase",{}).get("sign_in_provider")=="password" and time.time()<claims["exp"] and -120<=time.time()-claims["auth_time"]<3600,"Accedi di nuovo con email e password")
    return uid


def git(where,*args,data=None):
    cmd=["git","-C",str(where),"-c","user.name=OrionPlay Publisher","-c","user.email=243882500+ryzn-eu@users.noreply.github.com",*args]
    try:
        return subprocess.run(cmd,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=210,check=True,
                              env=dict(os.environ,GIT_TERMINAL_PROMPT="0",GCM_INTERACTIVE="never")).stdout
    except (subprocess.CalledProcessError,subprocess.TimeoutExpired):
        raise ValueError("Operazione Git non riuscita. Verifica git, gh auth setup-git, permessi AuraEU e revisione.") from None


class Repository:
    def __init__(self, path,remote=p.REMOTE):
        self.path=path
        git(path,"init","--bare","-q")
        git(path,"remote","add","origin",remote)
        git(path,"fetch","--depth=1","--filter=blob:none","origin","refs/heads/"+p.BRANCH)
        self.head=git(path,"rev-parse","FETCH_HEAD").decode().strip()

    def get(self,name):
        return git(self.path,"show",self.head+":"+name)

    def commit(self,changes,description):
        git(self.path,"read-tree",self.head)
        for name,content in changes.items():
            obj=git(self.path,"hash-object","-w","--stdin",data=content).decode().strip()
            git(self.path,"update-index","--add","--cacheinfo","100644",obj,name)
        tree=git(self.path,"write-tree").decode().strip()
        head=git(self.path,"commit-tree",tree,"-p",self.head,"-m",description).decode().strip()
        git(self.path,"push","origin",head+":refs/heads/"+p.BRANCH)
        self.head=head


class Publisher:
    def __init__(self,home,remote=p.REMOTE,raw=p.RAW_ROOT,db=p.DATABASE,namespace=""):
        self.home=Path(home)
        self.remote,self.raw,self.db,self.namespace=remote,raw,db,namespace
        self.pub=p.public(SITE/"publisher.pub")

    def private(self):
        key=load_pem_private_key((self.home/"publisher.pem").read_bytes(),None)
        self.pub.verify(key.sign(b"check"),b"check")
        return key

    def pointer(self,c,token=None,record=None,etag=None):
        opts={}
        if token:opts["auth"]=token
        if self.namespace:opts["ns"]=self.namespace
        url=self.db+c+".json"+("?"+urlencode(opts) if opts else "")
        if record is None:
            data,h=request(url,headers={"X-Firebase-ETag":"true","Cache-Control":"no-cache"},limit=8192)
            return json.loads(data),h.get("ETag")
        p.require(etag,"ETag Firebase assente")
        request(url,p.canonical(record),{"Content-Type":"application/json","If-Match":etag},"PUT",limit=8192)

    def artifact(self,kind,meta,body):
        if kind=="game":
            for _ in p.files(body):pass
            cipher="aes256gcm" if meta.get("private") is True else "plain"
            p.require(meta.get("private") is True or meta.get("publicConsent") is True,"Conferma visibilità pubblica")
        else:
            p.require(kind=="desktop" and meta.get("publicConsent") is True,"Conferma pubblicazione shell")
            p.desktop_check(body)
            cipher="plain"
        item={k:meta[k] for k in ("id","version","title")}
        p.require(p.valid_id(item["id"]),"ID non valido")
        if cipher!="plain":
            nonce=secrets.token_bytes(12)
            body=nonce+AESGCM((self.home/"games.key").read_bytes()).encrypt(nonce,body,p.DOMAIN+item["id"].encode())
        item.update(kind=kind,bytes=len(body),sha256=p.sha(body),cipher=cipher,arch=p.ARCH)
        return p.validate_entry(item),body

    def process(self,op,meta,body,token):
        channel=meta.get("channel","test")
        p.require(channel in p.CHANNELS,"Canale sconosciuto")
        with tempfile.TemporaryDirectory() as d:
            repo=Repository(d,self.remote)
            feeds={c:p.verify(json.loads(repo.get("channels/"+c+".json")),c,self.pub) for c in p.CHANNELS}
            old=feeds[channel]
            if op=="status":
                active={}
                for c in p.CHANNELS:
                    try:
                        a,_=self.pointer(c)
                        active[c]=p.check_record(a,c,self.pub)["revision"] if a else 0
                    except Exception:active[c]=None
                return dict(feeds=feeds,active=active,head=repo.head)
            p.require(meta.get("head")==repo.head,"La repo è cambiata. Aggiorna lo stato.")
            key=self.private()
            changes={}
            items={i["id"]:i for i in old["items"]}
            if op in ("game","desktop"):
                p.require(channel=="test","Prima carica sul canale test")
                item,blob=self.artifact(op,meta,body)
                previous=items.get(item["id"])
                if previous:
                    version=lambda i:tuple(map(int,i["version"].split(".")))
                    p.require(version(item)>version(previous),"Aumenta la versione")
                items[item["id"]]=item
                changes["blobs/"+item["sha256"]+".bin"]=blob
            elif op=="remove":
                p.require(channel=="test" and meta["id"] in items,"Elemento assente")
                del items[meta["id"]]
            elif op=="promote":
                p.require(channel=="stable" and meta.get("tested") is True,"Verifica console richiesta")
                record,_=self.pointer("test")
                p.check_pair(record,json.loads(repo.get("channels/test.json")),"test",self.pub)
                items={i["id"]:i for i in feeds["test"]["items"]}
            elif op=="rollback":
                n=meta.get("revision")
                p.require(type(n) is int and 1<=n<old["revision"],"Revisione non disponibile")
                history=p.verify(json.loads(repo.get(f"history/{channel}-{n}.json")),channel,self.pub)
                p.require(history["revision"]==n,"Cronologia errata")
                items={i["id"]:i for i in history["items"]}
            else:p.require(op=="sync","Operazione non valida")
            if channel=="stable":
                p.require(meta.get("confirm")=="PUBBLICA STABILE","Conferma stabile richiesta")
            current,etag=self.pointer(channel,token)
            if current:
                rec=p.check_record(current,channel,self.pub)
                p.require(rec["revision"]<=old["revision"] and (rec["revision"]!=old["revision"] or rec["digest"]==p.sha(p.canonical(old))),"Conflitto tra Firebase e GitHub")
            if op!="sync":
                p.require(not current or rec["revision"]==old["revision"],"Sincronizza prima la revisione in sospeso")
                feed=dict(channel=channel,api=p.API,revision=old["revision"]+1,items=list(items.values()))
                payload=p.canonical(p.sign(feed,key))
                changes["channels/"+channel+".json"]=payload
                changes[f"history/{channel}-{feed['revision']}.json"]=payload
                repo.commit(changes,f"OrionPlay {channel} r{feed['revision']} / {op}")
            else:feed=old
            # Validate the immutable public GitHub commit before switching the RTDB pointer.
            base=self.raw+repo.head+"/"
            data,_=request(base+"channels/"+channel+".json")
            env=json.loads(data)
            p.require(p.verify(env,channel,self.pub)==feed,"GitHub non ancora aggiornato")
            for item in feed["items"]:
                blob,_=request(base+"blobs/"+item["sha256"]+".bin",limit=item["bytes"])
                p.require(len(blob)==item["bytes"] and p.sha(blob)==item["sha256"],"Blob non valido")
            record=p.activation(feed,repo.head,key)
            self.pointer(channel,token,record,etag)
            live,_=self.pointer(channel)
            p.check_pair(live,env,channel,self.pub)
            p.require(record==live,"Verifica pubblica Firebase non riuscita")
            return dict(revision=feed["revision"],commit=repo.head,channel=channel)


def handler(publisher,code,authenticate=identity,site=SITE):
    lock=threading.Lock()

    class Bridge(BaseHTTPRequestHandler):
        def log_message(self,*a):pass

        def respond(self,status,blob=b"",mime="application/json"):
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(len(blob)))
            self.send_header("Cache-Control","no-store")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("X-Frame-Options","DENY")
            if self.headers.get("Origin") in ORIGINS:
                self.send_header("Access-Control-Allow-Origin",self.headers["Origin"])
                self.send_header("Access-Control-Allow-Private-Network","true")
                self.send_header("Access-Control-Allow-Methods","POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers","Content-Type, Authorization, X-Orion-Code, X-Orion-Meta")
            self.end_headers()
            self.wfile.write(blob)

        def do_OPTIONS(self):
            self.respond(204)

        def do_GET(self):
            mime={"/":"text/html; charset=utf-8","/app.js":"text/javascript","/horizon-auth.js":"text/javascript","/style.css":"text/css","/horizon.json":"application/json","/publisher.pub":"text/plain","/mark.svg":"image/svg+xml","/first-test.json":"application/json"}
            self.path=self.path.split("?",1)[0]
            if self.headers.get("Host")!=LOCAL[7:] or self.path not in mime:return self.respond(404)
            self.respond(200,(site/("index.html" if self.path=="/" else self.path[1:])).read_bytes(),mime[self.path])

        def do_POST(self):
            try:
                p.require(self.headers.get("Host")==LOCAL[7:] and self.headers.get("Origin") in ORIGINS,"Origine non permessa")
                p.require(secrets.compare_digest(code,self.headers.get("X-Orion-Code","")),"Codice di collegamento errato")
                auth=self.headers.get("Authorization","")
                p.require(auth.startswith("Bearer "),"Identità mancante")
                token=auth[7:]
                uid=authenticate(token)
                pin=publisher.home/"uid.txt"
                if not pin.exists():
                    publisher.private()
                    with pin.open("x",encoding="utf-8") as f:f.write(uid)
                p.require(pin.read_text().strip()==uid,"UID differente dall’account associato")
                n=int(self.headers["Content-Length"])
                p.require(0<=n<=p.LIMIT and "Transfer-Encoding" not in self.headers,"Dimensioni non valide")
                meta=json.loads(base64.b64decode(self.headers["X-Orion-Meta"],validate=True))
                self.connection.settimeout(45)
                body=self.rfile.read(n)
                p.require(len(body)==n,"Trasferimento incompleto")
                if not lock.acquire(False):return self.respond(409,p.canonical({"error":"Operazione già in corso"}))
                try:result=publisher.process(self.path[1:],meta,body,token)
                finally:lock.release()
                self.respond(200,p.canonical(result))
            except Exception as e:
                msg=str(e) if type(e)==ValueError else "Controllo non riuscito • "+type(e).__name__
                self.respond(400,p.canonical({"error":msg[:240]}))
    return Bridge


if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--keys",type=Path,default=Path.home()/".orionplay-publisher")
    opt=a.parse_args()
    publisher=Publisher(opt.keys)
    publisher.private()
    code=secrets.token_hex(8)
    server=ThreadingHTTPServer(("127.0.0.1",PORT),handler(publisher,code))
    print("Portale",LOCAL," • Codice per questa sessione",code,flush=True)
    server.serve_forever()
