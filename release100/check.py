exec(open('release96/verify.py').read().split('\ntry:\n',1)[0])
import base64
def capture(name):
 ns=ui(name)
 print('VIEW',name,' '.join(label(n)+str(bounds(n)) for n in ns if label(n))[:1800],flush=True)
 screen(name)
 if name in ('start','season','disc','top','albums'):
  raw=base64.b64encode((Q/(name+".png")).read_bytes()).decode()
  for i in range(0,len(raw),2000): print("PIX"+name+"="+raw[i:i+2000])
 return ns
try:
 shell('wm','size','780x1688');shell('wm','density','320')
 shell('cmd','uimode','night','yes')
 launch();clear_dialogs()
 ns=capture('start')
 assert 'versionCode=100' in shell('dumpsys','package',PKG)
 for i in range(7):
  swipe(20,1260,610)
  ns=ui('s'+str(i))
  if find(ns,'Aura Exclusive','Christmas','Natale') is not None:
   capture('season');break
 assert find(ns,'Home',exact=True) is not None
 tap(find(ns,'Discover','Scopri',exact=True)); time.sleep(8)
 ns=capture('disc')
 assert find(ns,'Tendenze Spotify') is not None
 for i in range(6):
  btn=find(ns,'Album affini','Nuovi album')
  if btn is not None and bounds(btn)[3]<1160:
   capture('albums')
   shell('input','tap',150,bounds(btn)[3]+100);time.sleep(4)
   capture('detail')
   break
  swipe(20,1260,610)
  ns=ui('a'+str(i))
 else:raise AssertionError('missing albums')
finally:
 crash=adb('logcat','-b','crash','-d',check=False).decode()
 print(crash[:3000])
 assert 'FATAL EXCEPTION' not in crash
