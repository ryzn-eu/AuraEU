from pathlib import Path
import subprocess as s, re, time, xml.etree.ElementTree as ET
Q=Path('qa'); Q.mkdir(exist_ok=True)
PKG='europee.aura.horizon.global'
COMP=PKG+'/app.vitune.android.MainActivity'
def adb(*args,check=True):
 return s.run(['adb',*map(str,args)],capture_output=True,check=check).stdout
def shell(*args):return adb('shell',*args).decode(errors='replace')
def screen(name):
 (Q/(name+'.png')).write_bytes(adb('exec-out','screencap','-p'))
def ui(name):
 for _ in range(5):
  shell('uiautomator','dump','/sdcard/qa93native.xml')
  data=adb('exec-out','cat','/sdcard/qa93native.xml',check=False)
  try:
   root=ET.fromstring(data);(Q/(name+'.xml')).write_bytes(data);return list(root.iter('node'))
  except ET.ParseError:time.sleep(1)
 raise AssertionError('No valid UI dump: '+name)
def bounds(n):return tuple(map(int,re.findall(r'\d+',n.get('bounds',''))))
def label(n):return (n.get('text','')+' '+n.get('content-desc','')).strip()
def find(nodes,*values,exact=False):
 for n in nodes:
  if any((label(n).lower()==v.lower() if exact else v.lower() in label(n).lower()) for v in values):return n
 return None
def tap(n):
 x,y,X,Y=bounds(n)
 assert X>x and Y>y, n.attrib
 shell('input','tap',(x+X)//2,(y+Y)//2)
def swipe(x,y,Y):shell('input','swipe',x,y,x,Y,650);time.sleep(2)
def launch():
 shell('am','force-stop',PKG)
 shell('am','start','-W','-n',COMP)
 time.sleep(8)
def clear_dialogs():
 for i in range(12):
  ns=ui('onboarding-'+str(i))
  p=find(ns,'consenti','allow','continue','continua','ho capito','ok',exact=True)
  if p is None:
   if find(ns,'riproduzione in background','background playback','battery optimization'):
    raise AssertionError('Onboarding still blocking: '+str([label(n) for n in ns if label(n)]))
   return ns
  tap(p);time.sleep(2)
 raise AssertionError('Unresolved onboarding')

def native_label(name,key):
 for i in range(10):
  ns=ui(name+'-'+str(i))
  p=find(ns,key)
  if p is not None:
   a=bounds(p)
   if a[1]>100 and a[3]<1430 and a[2]>a[0]:
    # The target label and all of its ancestors must not be a WebView.
    root=ET.parse(Q/(name+'-'+str(i)+'.xml')).getroot()
    parent={c:p for p in root.iter() for c in p}
    candidates=[v for v in root.iter('node') if label(v)==label(p) and v.get('bounds')==p.get('bounds')]
    for v in candidates:
     while v is not None:
      assert v.get('class')!='android.webkit.WebView','A Home banner is still a WebView'
      v=parent.get(v)
    return ns,p
   if a[1]<=100:swipe(10,380,800);continue
  swipe(10,1270,560)
 raise AssertionError('Cannot find native banner '+key)
def gesture(key,name):
 ns,p=native_label(name,key);screen(name+'-before')
 a=bounds(p);x=(a[0]+a[2])//2;y=(a[1]+a[3])//2
 if y<380:
  # Move content downward to guarantee the drag has room.
  swipe(10,400,760)
  ns,p=native_label(name+'-positioned',key);a=bounds(p);x=(a[0]+a[2])//2;y=(a[1]+a[3])//2
 print('Native',key,a,flush=True)
 swipe(x,y,max(110,y-420));screen(name+'-after');post=ui(name+'-after')
 after=find(post,key);assert after is None or bounds(after)[1] < a[1]-20,('Home failed to scroll from native banner',key,a,bounds(after) if after is not None else None)
def dialog(name):
 time.sleep(8);screen(name);ns=ui(name)
 webs=[n for n in ns if n.get('class')=='android.webkit.WebView']
 assert webs,'Missing portal'
 b=bounds(max(webs,key=lambda n:bounds(n)[3]-bounds(n)[1]));print('Panel safe bounds',name,b,flush=True)
 assert b[1]>=45 and b[3]<=1560,('Panel overlaps bars',name,b)
 return ns
try:
 shell('wm','size','720x1600');shell('wm','density','360');shell('settings','put','system','font_scale','1.0')
 print(adb('install','-r','-g','previous92.apk').decode(),flush=True)
 print(adb('install','-r','-g','candidate.apk').decode(),flush=True)
 assert 'versionCode=93' in shell('dumpsys','package',PKG)
 shell('dumpsys','deviceidle','whitelist','+'+PKG)
 for theme in ['no','yes']:
  shell('cmd','uimode','night',theme);launch();clear_dialogs();screen(theme+'-home')
  gesture('Il tuo ascolto totale',theme+'-upper')
  launch();clear_dialogs();gesture('OrionBeat',theme+'-lower')
  launch();clear_dialogs();ns=ui(theme+'-account-start');account=find(ns,'Account',exact=True)
  assert account is not None,'Missing Account';tap(account)
  ns=dialog(theme+'-account')
  # Android 14 WebView exposes only a container in UIAutomator. Test the actual visible gear.
  wb=bounds(next(n for n in ns if n.get('class')=='android.webkit.WebView'))
  shell('input','tap',wb[2]-75,wb[1]+68);time.sleep(4);screen(theme+'-settings')
  settings=ui(theme+'-settings');assert find(settings,'Settings','Impostazioni'),'Account gear did not open native Settings'
  shell('input','keyevent','4');time.sleep(2);launch();clear_dialogs()
  ns,p=native_label(theme+'-chat-start','OrionBeat');ch=find(ns,'Chat',exact=True)
  assert ch is not None,'Missing Chat';tap(ch)
  dialog(theme+'-chat')
  shell('am','force-stop',PKG)
 # Independent synthetic recommendation state, never included in the release APK.
 shell('cmd','uimode','night','no')
 print(adb('install','-r','-g','release93/fixture.apk').decode(),flush=True)
 with (Q/'fixture-log.txt').open('wb') as log:
  process=s.Popen(['adb','shell','am','instrument','-w','aura.qa.nativebanner/aura.qa.Fixture'],stdout=log,stderr=s.STDOUT)
  try:
   for _ in range(35):
    if 'fixture=READY' in (Q/'fixture-log.txt').read_text(errors='replace'):break
    if process.poll() is not None:raise AssertionError('Fixture instrumentation exited early')
    time.sleep(1)
   else:raise AssertionError('Fixture instrumentation did not become ready')
   ns,p=native_label('fixture','OrionBeat')
   for i in range(6):
    ns=ui('fixture-tracks-'+str(i));a=find(ns,'Brano prova uno');b=find(ns,'Brano prova due')
    if a is not None and b is not None:break
    swipe(10,1250,850)
   else:raise AssertionError('Missing populated native recommendation cards')
   x,y,X,Y=bounds(a);u,v,U,V=bounds(b)
   assert X<=u and abs(y-v)<35,('Recommendations must be side by side',bounds(a),bounds(b))
   screen('fixture-populated')
   print('PASS: two synthetic native recommendations side by side',bounds(a),bounds(b),flush=True)
  finally:
   shell('am','force-stop',PKG)
   process.terminate()
 print('PASS: native Compose banners, both scroll gestures, account/chat safe area, 320dp, both themes',flush=True)
 (Q/'PASS').write_text('Actual Android guest UI; native Home banners and safe portal bounds.')
finally:
 screen('final')
 (Q/'logcat.txt').write_bytes(adb('logcat','-d','-t','4000',check=False))
