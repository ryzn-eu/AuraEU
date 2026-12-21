"""OrionPlay Store v1. The database and Git transport are not trust anchors."""
import base64
import hashlib
import io
import json
import re
import stat
import struct
import zipfile
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

BRANCH = "orionplay-packages"
REPO = "ryzn-eu/AuraEU"
REMOTE = "https://github.com/" + REPO + ".git"
RAW = "https://raw.githubusercontent.com/" + REPO + "/" + BRANCH
DATABASE = "https://horizon-id-core-default-rtdb.europe-west1.firebasedatabase.app/orionplay/storeV1/channels/"
ADMIN = "dev@infohorizon.it"
CHANNELS = ("test", "stable")
LIMIT = 48 * 1024 * 1024
MAX_FEED = 384 * 1024
ARCH = "ppc64-be"
API = 1
DESKTOP = "orion-desktop"
DOMAIN = b"orionplay-store-v1\0"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def valid_id(name):
    return isinstance(name, str) and re.fullmatch(r"[a-z][a-z0-9-]{1,39}", name)


def valid_hash(h):
    return isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h)


def validate_entry(item):
    require(isinstance(item, dict) and set(item) == {"id","title","version","kind","sha256","bytes","arch","cipher"}, "Campi pacchetto")
    require(valid_id(item["id"]) and valid_hash(item["sha256"]), "ID o impronta")
    require(item["arch"] == ARCH and type(item["bytes"]) is int and 0 < item["bytes"] <= LIMIT, "Dimensioni o CPU")
    require(isinstance(item["title"],str) and item["title"].isprintable() and 1 <= len(item["title"].strip()) <= 52, "Titolo")
    require(isinstance(item["version"],str) and re.fullmatch(r"(?:0|[1-9][0-9]{0,4})(?:\.(?:0|[1-9][0-9]{0,4})){2}", item["version"]), "Versione richiesta x.y.z")
    require(item["kind"] == ("desktop" if item["id"] == DESKTOP else "game"), "Tipo")
    require(item["cipher"] in ("plain","aes256gcm"), "Formato protezione")
    if item["kind"] == "desktop":
        require(item["bytes"] <= 512*1024 and item["cipher"] == "plain", "Desktop non valido")
    return item


def validate(feed, channel):
    require(channel in CHANNELS and isinstance(feed,dict) and set(feed)=={"api","channel","revision","items"}, "Catalogo")
    require(feed["api"] == API and feed["channel"] == channel, "Canale o API incompatibili")
    require(type(feed["revision"]) is int and 0 < feed["revision"] < 2**53, "Revisione")
    items=feed["items"]
    require(isinstance(items,list) and len(items)<=300, "Numero di elementi")
    require(len({validate_entry(e)["id"] for e in items})==len(items),"ID duplicati")
    return feed


def sign(feed, key):
    raw=canonical(validate(feed,feed["channel"]))
    return {"body":base64.b64encode(raw).decode(),"signature":base64.b64encode(key.sign(DOMAIN+raw)).decode()}


def public(path):
    key=serialization.load_pem_public_key(Path(path).read_bytes())
    require(isinstance(key,Ed25519PublicKey),"Chiave non valida")
    return key


def verify(envelope,channel,key):
    require(isinstance(envelope,dict) and set(envelope)=={"body","signature"} and len(canonical(envelope))<=MAX_FEED,"Busta non valida")
    data=base64.b64decode(envelope["body"],validate=True)
    key.verify(base64.b64decode(envelope["signature"],validate=True),DOMAIN+data)
    return validate(json.loads(data),channel)


def check_update(old,new):
    require(new["revision"]>old["revision"] or old==new,"Revisione già superata o in conflitto")


def check_elf(data):
    require(len(data)>=64 and data[:7]==b"\x7fELF\x02\x02\x01","Serve un eseguibile ELF64 big endian")
    typ,mach=struct.unpack_from(">HH",data,16)
    flags=struct.unpack_from(">I",data,48)[0]
    require(typ in (2,3) and mach==21 and flags & 3 in (0,1), "Serve PPC64 ELFv1, non ppc64le")
    entry,offset=struct.unpack_from(">QQ",data,24)
    size,n=struct.unpack_from(">HH",data,54)
    require(entry and size==56 and 0<n<=128 and offset+size*n<=len(data),"ELF incompleto")
    executable=False
    for i in range(n):
        kind,perm,start,_,_,length=struct.unpack_from(">IIQQQQ",data,offset+i*size)
        require(start+length<=len(data),"Segmento ELF troncato")
        if kind==1 and perm & 1 and length:executable=True
        if kind==3:require(data[start:start+length] in (b"/lib64/ld64.so.1\0",b"/lib/powerpc64-linux-gnu/ld64.so.1\0"),"Loader non supportato")
    require(executable,"Nessun segmento di codice")


def files(payload):
    """Only flat launcher plus data files. No symlinks, special files, archive modes or paths."""
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        members=z.infolist()
        require(0<len(members)<=1024 and sum(f.file_size for f in members)<=96*1024*1024,"Archivio troppo grande")
        seen=set()
        for f in members:
            name=f.filename
            require(name==f.orig_filename and len(name)<=180 and name not in seen and
                    (name=="game" or name.startswith("data/")) and all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*",s) for s in name.split("/")),"Percorso non consentito")
            require(stat.S_IFMT(f.external_attr>>16) in (0,stat.S_IFREG) and f.compress_type in (0,8) and not f.flag_bits&1,"File speciale")
            seen.add(name)
            content=z.read(f)
            if name=="game":check_elf(content)
            yield name,content
        require("game" in seen,"Eseguibile game mancante")
        for name in seen:
            require(not any(str(p) in seen for p in Path(name).parents),"Conflitto cartella")


def desktop_check(source):
    require(len(source)<=512*1024 and b"ORION_STORE_API = 1" in source and b"remote_store." in source,"Serve shell.py con integrazione Store API 1")
    compile(source,"shell.py","exec",dont_inherit=True)


def unwrap(entry,blob,secret=None):
    validate_entry(entry)
    require(len(blob)==entry["bytes"] and sha(blob)==entry["sha256"],"Pacchetto incompleto o modificato")
    if entry["cipher"]=="aes256gcm":
        require(secret and len(secret)==32,"Chiave giochi assente")
        blob=AESGCM(secret).decrypt(blob[:12],blob[12:],DOMAIN+entry["id"].encode())
    return blob

BOOT_COMMIT="b662d5c4ec7a176c561efc8159eaad847b51b200"
RAW_ROOT = "https://raw.githubusercontent.com/"+REPO+"/"
ACTIVATE = b"orion-activation-v1\0"


def activation(feed,commit,key):
    record={"commit":commit,"channel":feed["channel"],"revision":feed["revision"],"digest":sha(canonical(feed))}
    record["signature"]=base64.b64encode(key.sign(ACTIVATE+canonical(record))).decode()
    return record


def check_record(record,channel,key):
    require(isinstance(record,dict) and set(record)=={"commit","channel","revision","digest","signature"},"Attivazione Firebase assente")
    item=record.copy()
    sig=base64.b64decode(item.pop("signature"),validate=True)
    key.verify(sig,ACTIVATE+canonical(item))
    require(item["channel"]==channel and channel in CHANNELS and re.fullmatch("[0-9a-f]{40}",item["commit"]) and valid_hash(item["digest"]),"Attivazione non valida")
    return item


def check_pair(record,envelope,channel,key):
    info=check_record(record,channel,key)
    feed=verify(envelope,channel,key)
    require(info["digest"]==sha(canonical(feed)) and info["revision"]==feed["revision"],"GitHub e Firebase non coincidono")
    return feed
