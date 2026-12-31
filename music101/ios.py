import json, plistlib, subprocess
from pathlib import Path
app=Path('Payload/AuraIOS.app')
info=app/'Info.plist'
p=plistlib.loads(info.read_bytes())
assert (p['CFBundleIdentifier'],p['CFBundleVersion'],p['CFBundleShortVersionString'])==('europee.aura.horizon.ios','100','8.4.9')
names=json.loads(Path('music101/names.json').read_text())
p.update(CFBundleDisplayName='Music',CFBundleName='Music',CFBundleVersion='101',CFBundleShortVersionString='8.4.10',CFBundleLocalizations=list(names))
for lang,label in names.items():
 f=app/(lang+'.lproj')/'InfoPlist.strings'
 f.parent.mkdir(exist_ok=True)
 assert not f.exists()
 f.write_bytes(plistlib.dumps(dict(CFBundleDisplayName=label,CFBundleName=label),fmt=plistlib.FMT_BINARY))
# Resolve explicit PNG files independently of the bundled artwork catalog.
for key,files in [('CFBundleIcons',['Music60','Music40','Music29']),('CFBundleIcons~ipad',['Music76','Music83.5','Music40','Music29'])]:
 p[key]={'CFBundlePrimaryIcon':{'CFBundleIconFiles':files}}
for name,n in {'Music60@2x':120,'Music60@3x':180,'Music76@2x~ipad':152,'Music83.5@2x~ipad':167,'Music40@2x':80,'Music40@3x':120,'Music29@2x':58,'Music29@3x':87,'AppIcon60x60@2x':120,'AppIcon76x76@2x~ipad':152}.items():
 subprocess.run(['sips','-z',str(n),str(n),'music101/Music.png','--out',str(app/(name+'.png'))],check=True)
info.write_bytes(plistlib.dumps(p,fmt=plistlib.FMT_BINARY))
