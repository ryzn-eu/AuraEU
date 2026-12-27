exec(open('release96/verify.py').read().split('\ntry:\n',1)[0])
import base64
def capture(name):
 ns=ui(name)
 print('VIEW',name,' '.join(label(n)+str(bounds(n)) for n in ns if label(n))[:1800],flush=True)
 screen(name)
 if True:
  raw=base64.b64encode((Q/(name+".png")).read_bytes()).decode()
  for i in range(0,len(raw),500): print("PIX"+name+"="+raw[i:i+500])
 return ns
try:
 shell('wm','size','780x1688');shell('wm','density','320')
 shell('cmd','uimode','night','yes')
 launch();clear_dialogs()
 ns=capture('start')
 assert 'versionCode=100' in shell('dumpsys','package',PKG)
 tap(find(ns,'Discover','Scopri',exact=True)); time.sleep(10)
 ns=capture('disc')
 assert find(ns,'Tendenze Spotify') is not None
 top=find(ns,'Top 50')
 if top is not None:
  tap(top);time.sleep(10)
  swipe(27,1280,575); ns=capture('top')
  btn=find(ns,'Chiudi')
  if btn is not None:tap(btn)
  else:
   swipe(20,470,1320);ns=ui('up')
   top=find(ns,'Top 50')
   if top is not None:tap(top)
  time.sleep(2)
 for i in range(3):
  swipe(20,1320,560)
  ns=capture('below'+str(i))
  if find(ns,'Album affini','Nuovi album') is not None:break
 if find(ns,'Album affini','Nuovi album') is not None:
  swipe(20,1280,640); ns=capture('albums')
  btn=find(ns,'Album affini','Nuovi album')
  if btn is not None and bounds(btn)[3]<1160:
   shell('input','tap',150,bounds(btn)[3]+100);time.sleep(3)
   capture('detail')
 launch();clear_dialogs()
 for i in range(7):
  swipe(22,1260,590)
  ns=ui('s'+str(i))
  if find(ns,'Aura Exclusive','Christmas','Natale') is not None:
   capture('season');break
 assert find(ns,'Home',exact=True) is not None
finally:
 print(adb('logcat','-b','crash','-d',check=False).decode()[-4000:])
