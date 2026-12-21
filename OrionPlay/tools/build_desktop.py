"""Reproducible Debian rebuild. The input archives are verified and never executed."""
import ast, argparse, hashlib, os, re, shutil, subprocess, tempfile, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
DEB="4b938d95d8e40a30844b7925572fcdc606833ce338a9fa711bf12317cf290a3b"
FIX="04f520b6eb26137c821f7cb0489e80e7d91e596c46731171c9a611f281d6b920"
VERSION="0.9.0~rc1"


def check(path,digest):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError("File inatteso "+str(path))


def edit(path,*pairs):
    text=path.read_text()
    for before,after in pairs:
        if before not in text:raise ValueError("Punto di integrazione assente "+before)
        text=text.replace(before,after)
    if path.suffix==".py":compile(text,str(path),"exec")
    path.write_text(text)


def build(deb,fix,out):
    check(deb,DEB);check(fix,FIX)
    with zipfile.ZipFile(fix) as z:
        parsed=ast.parse(z.read("patch081.py"))
    dictionaries={node.targets[0].id:ast.literal_eval(node.value) for node in parsed.body if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("ORIGINAL","SOURCES")}
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)/"pkg"
        subprocess.run(["dpkg-deb","-R",str(deb),str(stage)],check=True)
        dst=stage/"usr/lib/orionplay"
        for name,value in dictionaries["SOURCES"].items():
            check(dst/name,dictionaries["ORIGINAL"][name])
            compile(value,name,"exec")
            (dst/name).write_text(value)
        edit(dst/"apps.py",
            ("DOCK=('youtube','pluto','netflix','aura','web','music','files','cloud','settings')","DOCK=('store','settings')"),
            ("'files':'thunar',",""),("'files':('thunar',),",""),
            ("    def open_app(self,k):","    def open_app(self,k):\n        if k not in DOCK:return self.alert('App non abilitata')"))
        edit(dst/"aurora.py",("'Libreria','Cloud','Sistema'","'Libreria','Orion','Sistema'"))
        edit(dst/"identity.py",("            add('Foto profilo','Importa JPEG o PNG',go('avatar'),'◐')",""),("            add('Account Xbox','Sessione Microsoft privata',lambda:self.web('xbox'),101)",""))
        edit(dst/"shell.py",("import gamepad","import gamepad\nimport remote_store\nORION_STORE_API = 1"),
            ("OrionPlay 0.8.1","OrionPlay 0.9.0 RC1"),
            ("        self.show_all()","        self.show_all()\n        remote_store.ready(self)"),
            ("'home','store','library','browser','settings','account'","'home','store','library','remote','settings','account'"),
            ("'browser':3","'browser':3,'remote':3,'store_confirm':3"),
            ("    def page(self,mode,pos=0):","    def page(self,mode,pos=0):\n        if mode in ('approve','personal','avatar','browser','online','logout','videos'):return self.alert('Non disponibile sulla console')\n        if mode=='remote' and self.mode not in ('remote','store_confirm'):\n            self.store_state=None\n            if hasattr(self,'store_error'):del self.store_error"),
            ("        elif mode=='store':","        elif mode=='remote':remote_store.menu(self,add)\n        elif mode=='store_confirm':remote_store.confirm(self,add)\n        elif mode=='store':"),
            ("add('Online e Web','Giochi e servizi',go('online'),'cloud')","add('Orion Store','Giochi e aggiornamenti',go('remote'),'cloud')"),
            ("self.page({'local':'store'","self.page({'remote':'store','store_confirm':'remote','local':'store'"),
            ("'Raccolta','Installati','Preferiti','Online','Inclusi'","'Raccolta','Installati','Preferiti','Inclusi'"),
            ("[owned+links+[-1,-2],owned,[i for i in self.pins if 0<=i<len(catalog)],links+list(GAMES),[-1,-2]][self.filter_index%5]","[owned+[-1,-2],owned,[i for i in self.pins if 0<=i<len(catalog)],[-1,-2]][self.filter_index%4]"),
            ("if i<BASE and i not in (104,105)","if i<100"),
            ("add(t,'Apri' if available(k) else 'Installa con APT',lambda:self.open_app(k),icon)","return"),
            ("add('Applicazioni','Pacchetti e codec',go('tools'),'▤')","add('Orion Store','Giochi e aggiornamenti',go('remote'),'▤')"),
            ("    def web(self,mode):","    def web(self,mode):\n        return self.alert('Browser non disponibile')"),
            ("    def launch_binary(self,path):","    def launch_binary(self,path):\n        return self.alert('Programmi personali disabilitati')"),
            ("    def spawn(self,args,kind,cwd=None,environment=None):","    def spawn(self,args,kind,cwd=None,environment=None):\n        if kind not in ('game','x86'):return self.alert('Avvio non consentito')"),
            ("    def manage(self,*args):","    def manage(self,*args):\n        if not args or args[0]!='install':return self.alert('Richiede amministratore')"),
            ("    def launch_now(self,i):","    def launch_now(self,i):\n        if i==-3 or 100<=i<BASE:return self.alert('Non disponibile sulla console')"))
        source=(dst/"shell.py").read_text()
        source=source[:source.index("        elif mode=='personal'")]+source[source.index("        self.gallery=mode in"):]
        source=source[:source.index("    def personal(self,add):")]+source[source.index("def main():"):]
        source=source[:source.index("            elif mode=='tools':")]+source[source.index("            else:\n                add('OrionPlay 0.9.0"):]
        source=source[:source.index("        key='xbox' if mode")]+source[source.index("    def spawn(self,args,kind"):]
        compile(source,"shell.py","exec")
        (dst/"bundled_shell.py").write_text(source)
        (dst/"store").mkdir()
        for name in ["protocol.py","agent.py"]:shutil.copyfile(ROOT/"desktop"/name,dst/"store"/name)
        shutil.copyfile(ROOT.parent/"docs/publisher.pub",dst/"store/publisher.pub")
        shutil.copyfile(ROOT/"desktop/remote_store.py",dst/"remote_store.py")
        shutil.copyfile(ROOT/"desktop/loader.py",dst/"shell.py")
        units=stage/"usr/lib/systemd/system"
        units.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/"desktop/orion-store.service",units/"orion-store.service")
        ctrl=stage/"DEBIAN"
        edit(ctrl/"control",("Version: 0.8.0","Version: "+VERSION),("Depends: python3 ","Depends: python3-cryptography, adduser, init-system-helpers, python3 "))
        for n in ("postinst","prerm"):
            shutil.copyfile(ROOT/"desktop"/n,ctrl/n)
            (ctrl/n).chmod(0o755)
        for f in stage.rglob("*"):
            if f.is_dir():f.chmod(0o755)
            elif not f.stat().st_mode&0o111:f.chmod(0o644)
        stage.chmod(0o755)
        out.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(dst/"bundled_shell.py",out/"shell.py")
        subprocess.run(["dpkg-deb","--root-owner-group","--build","-Zxz","-z4",str(stage),str(out/f"orionplay-desktop_{VERSION}_ppc64.deb")],check=True,env=dict(os.environ,SOURCE_DATE_EPOCH="1704067200"))


if __name__=="__main__":
    a=argparse.ArgumentParser()
    for name in ("deb","fix","output"):a.add_argument(name,type=Path)
    opt=a.parse_args()
    build(opt.deb,opt.fix,opt.output)
