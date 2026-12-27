from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import struct
assert sha256(Path('base.apk').read_bytes()).hexdigest()=='3f60937aef75b1153e94573860753edff7cd3576a3fd007dfc6ee3ef66a51283'
with ZipFile('base.apk') as old, ZipFile('unsigned.apk','w') as new:
 for info in old.infolist():
  f=info.filename
  if f in ('META-INF/TESTKEY.SF','META-INF/TESTKEY.RSA','META-INF/MANIFEST.MF','assets/fox/daily.json'):continue
  if f in ('classes.dex','classes3.dex','classes5.dex','classes6.dex','classes7.dex'):
   data=Path('unpack/build/apk',f).read_bytes()
   assert struct.unpack_from('<I',data,32)[0]==len(data)
  elif f=='AndroidManifest.xml':data=Path('unpack',f).read_bytes()
  else:data=old.read(info)
  info.extra=b''
  if not info.compress_type:
   alignment=16384 if f.endswith('.so') else 4
   n=(-(new.fp.tell()+30+len(f.encode())+4))%alignment
   info.extra=struct.pack('<HH',0xd935,n)+bytes(n)
  new.writestr(info,data)
 new.writestr('classes8.dex',Path('dex100/classes.dex').read_bytes(),compress_type=8)
 for asset in ['global-dec25.tsv','aura_cover_default.png']:
  new.writestr('assets/'+asset,Path(__file__).with_name(asset).read_bytes(),compress_type=8)
