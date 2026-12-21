import os, sys, tempfile, unittest, io, zipfile, json, struct, time
from pathlib import Path
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature, InvalidTag
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"desktop"))
import protocol as p
from agent import Store


def archive(name="game",body=None):
    if body is None:
        b=bytearray(125)
        b[:7]=b"\x7fELF\x02\x02\x01"
        struct.pack_into(">HHIQQ",b,16,2,21,1,1,64)
        struct.pack_into(">HH",b,54,56,1)
        struct.pack_into(">IIQQQQ",b,64,1,5,0,0,0,125)
        body=bytes(b)
    data=io.BytesIO()
    with zipfile.ZipFile(data,"w") as z:z.writestr(name,body)
    return data.getvalue()


def entry(b,name="platform"):
    return dict(id=name,title="Sample",version="1.0.0",kind="desktop" if name==p.DESKTOP else "game",
                sha256=p.sha(b),bytes=len(b),cipher="plain",arch=p.ARCH)


class Protocol(unittest.TestCase):
    def setUp(self):
        self.home=tempfile.TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        self.priv=Ed25519PrivateKey.generate()
        self.key=self.priv.public_key()
        self.commit="a"*40
        self.game=archive()
        self.item=entry(self.game)
        self.data={}
        self.store=Store(Path(self.home.name),"test",self.key,get=self.read)
        self.publish(1,self.item,self.game)

    def publish(self,version,item,blob):
        feed={"api":1,"channel":"test","revision":version,"items":[item]}
        self.env=p.sign(feed,self.priv)
        self.record=p.activation(feed,self.commit,self.priv)
        self.data[p.DATABASE+"test.json"]=p.canonical(self.record)
        self.data[p.RAW_ROOT+self.commit+"/channels/test.json"]=p.canonical(self.env)
        self.data[p.RAW_ROOT+self.commit+"/blobs/"+item["sha256"]+".bin"]=blob

    def read(self,url,n):
        value=self.data[url]
        self.assertLessEqual(len(value),n)
        return value

    def test_signed_fixture(self):
        docs=Path(__file__).resolve().parents[2]/"docs"
        r=json.loads((docs/"first-test.json").read_bytes())
        self.assertEqual(p.check_record(r,"test",p.public(docs/"publisher.pub"))["commit"],p.BOOT_COMMIT)

    def test_channel(self):
        with self.assertRaises(ValueError):p.verify(self.env,"stable",self.key)

    def test_tampering(self):
        with self.assertRaises(InvalidSignature):p.check_record(dict(self.record,commit="d"*40),"test",self.key)
        with self.assertRaises(InvalidSignature):p.verify(dict(self.env,body="QUJD"),"test",self.key)
        with self.assertRaises(InvalidSignature):p.verify(self.env,"test",Ed25519PrivateKey.generate().public_key())

    def test_mismatch(self):
        r=self.record
        self.publish(2,self.item,self.game)
        with self.assertRaises(ValueError):p.check_pair(r,self.env,"test",self.key)

    def test_rollback_prevention(self):
        self.publish(3,self.item,self.game)
        self.store.sync()
        for rev in (1,2,3):
            self.publish(rev,dict(self.item,title="Changed"),self.game)
            with self.assertRaises(ValueError):self.store.sync()
        self.assertEqual(self.store.current()["revision"],3)

    def test_invalid_archive(self):
        for name in ("/game","../game","data/../../game","data/a\\b","data/.env","data/","data/a//t","data/b:","data/x"):
            with self.subTest(name=name),self.assertRaises(ValueError):list(p.files(archive(name)))
        link=zipfile.ZipInfo("game")
        link.external_attr=0o120777<<16
        with self.assertRaises(ValueError):list(p.files(archive(link)))

    def test_wrong_abi(self):
        for b in (b"",b"\x7fELF\x02\x01\x01"+bytes(64),b"#!/bin/bash",bytes(90)):
            with self.assertRaises(ValueError):list(p.files(archive(body=b)))

    def test_bad_metadata(self):
        for fields in ({"arch":"ppc64le"},{"id":".."},{"bytes":p.LIMIT+1},{"version":"release"},{"title":"a\nb"},{"kind":"desktop"}):
            with self.assertRaises(ValueError):p.validate_entry(dict(self.item,**fields))

    def test_broken_update_keeps_old_game(self):
        self.store.sync()
        self.store.install(self.item["id"],self.item["sha256"])
        path=self.store.root/self.item["sha256"]/"game"
        self.assertTrue(path.is_file())
        self.assertFalse(path.stat().st_mode & 0o022)
        old=self.store.statefile.read_bytes()
        self.publish(2,entry(b"broken"),b"broken")
        with self.assertRaises(zipfile.BadZipFile):self.store.sync()
        self.assertEqual(self.store.statefile.read_bytes(),old)
        self.assertTrue(path.is_file())
        self.assertFalse(list(self.store.root.glob(".part-*")))
        self.data.clear()
        with self.assertRaises(KeyError):self.store.sync()
        self.assertEqual(self.store.statefile.read_bytes(),old)

    def test_hash_and_encryption(self):
        with self.assertRaises(ValueError):p.unwrap(self.item,b"other")
        enc=dict(self.item,cipher="aes256gcm")
        with self.assertRaises(ValueError):p.unwrap(enc,self.game)
        with self.assertRaises(InvalidTag):p.unwrap(enc,self.game,os.urandom(32))

    def test_install_checks_selection(self):
        self.store.sync()
        with self.assertRaises(ValueError):self.store.install(self.item["id"],"a"*64)
        with self.assertRaises(ValueError):self.store.command({"op":"execute"})

    def test_desktop_unhealthy(self):
        blob=b"ORION_STORE_API = 1\n# remote_store.ready()\n"
        self.publish(2,entry(blob,p.DESKTOP),blob)
        self.store.sync()
        slot=self.store.boot()["slot"]
        self.assertEqual(p.sha(blob),slot)
        self.assertFalse(self.store.healthy(slot)["ok"])
        self.assertIsNone(self.store.boot()["slot"])
        self.store.sync()
        self.assertIsNone(self.store.boot()["slot"])

    def test_desktop_syntax(self):
        with self.assertRaises(ValueError):p.desktop_check(b"pass")
        with self.assertRaises(SyntaxError):p.desktop_check(b"ORION_STORE_API = 1\nremote_store.(")

if __name__=="__main__":unittest.main()
