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
  shell('uiautomator','dump','/sdcard/qa93.xml')
  data=adb('exec-out','cat','/sdcard/qa93.xml',check=False)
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
  p=find(ns,'consenti','allow','continue','continua','ho capito','ok','allow all the time','consentire',exact=True)
  if p is None:
   if find(ns,'riproduzione in background','background playback','battery optimization'):
    raise AssertionError('Onboarding still blocking: '+str([label(n) for n in ns if label(n)]))
   return ns
  tap(p);time.sleep(2)
 raise AssertionError('Unresolved onboarding')
def web_card(ns,key):
 matches=[n for n in ns if key.lower() in label(n).lower()]
 assert matches,'Missing '+key
 v=[n for n in ns if n.get('class')=='android.webkit.WebView' and any(bounds(n)[0]<=bounds(m)[0] and bounds(n)[1]<=bounds(m)[1]<=bounds(n)[3] for m in matches)]
 assert v,'No WebView enclosing '+key
 return max(v,key=lambda n:(bounds(n)[2]-bounds(n)[0])*(bounds(n)[3]-bounds(n)[1]))
def locate(key,name):
 for i in range(8):
  ns=ui(name+'-'+str(i))
  if find(ns,key):
   try:return ns,web_card(ns,key)
   except AssertionError:pass
  swipe(10,1250,560)
 raise AssertionError('Banner not found '+key)

def visible_card(key,name):
 # Scroll from the screen margin, outside both WebViews, when locating the target.
 for i in range(10):
  ns=ui(name+'-'+str(i))
  p=find(ns,key)
  if p is not None:
   try:
    v=web_card(ns,key);b=bounds(v)
    if 120<b[1] and b[3]<1430 and b[3]-b[1]>75:return ns,v
    if b[1]<=120:swipe(10,450,780);continue
   except AssertionError:pass
  swipe(10,1280,550)
 raise AssertionError('Cannot find complete banner: '+key)
def gesture(key,name):
 ns,v=visible_card(key,name)
 screen(name+'-before')
 a=bounds(v);before=bounds(find(ns,key))
 print('BEFORE',key,a,before,flush=True)
 x=(a[0]+a[2])//2;y=min(a[3]-16,1325)
 assert y>max(a[1]+24,180),('Bad gesture start',a)
 swipe(x,y,max(100,y-470));screen(name+'-after')
 post=ui(name+'-after');after=find(post,key)
 assert after is None or bounds(after)[1] < before[1]-20,('Home failed to scroll',key,before,bounds(after) if after is not None else None)
 return a
try:
 shell('wm','size','720x1600');shell('wm','density','360')
 shell('settings','put','system','font_scale','1.0')
 print(adb('install','-r','-g','previous91.apk').decode(),flush=True)
 shell('dumpsys','deviceidle','whitelist','+'+PKG)
 launch();clear_dialogs()
 screen('91-home')
 ns,v=visible_card('Il tuo ascolto totale','91-stats')
 old=bounds(v);screen('91-upper');print('original upper',old,flush=True)
 shell('am','force-stop',PKG)
 print(adb('install','-r','-g','previous92.apk').decode(),flush=True)
 print(adb('install','-r','-g','candidate.apk').decode(),flush=True)
 assert 'versionCode=93' in shell('dumpsys','package',PKG)
 shell('dumpsys','deviceidle','whitelist','+'+PKG)
 for theme in ['no','yes']:
  shell('cmd','uimode','night',theme)
  launch();clear_dialogs();screen(theme+'-home')
  upper=gesture('Il tuo ascolto totale',theme+'-upper')
  assert abs((upper[2]-upper[0])-(old[2]-old[0]))<=2,('upper width changed',old,upper)
  assert abs((upper[3]-upper[1])-(old[3]-old[1]))<=3,('upper slot height changed',old,upper)
  # Start the lower-card check at the Home top, then locate it from outside the card.
  launch();clear_dialogs()
  lower=gesture('OrionBeat',theme+'-lower')
  assert abs((upper[2]-upper[0])-(lower[2]-lower[0]))<=2,('banner width mismatch',upper,lower)
  assert (lower[3]-lower[1])/2.25<=185,'Empty lower banner too tall'
  shell('am','force-stop',PKG)
 print('PASS: update 91->92->93; upper dimensions preserved; both home drag gestures; both themes',flush=True)
 (Q/'PASS').write_text('Android 14 guest test; both banners swipe and dimensions checks.')
finally:
 screen('final')
 (Q/'logcat.txt').write_bytes(adb('logcat','-d','-t','4000',check=False))
