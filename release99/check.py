exec(open('release96/verify.py').read().split('\ntry:\n',1)[0])
import base64
def capture(name):
 ns=ui(name)
 print('VIEW',name,' '.join(label(n)+str(bounds(n)) for n in ns if label(n))[:1800],flush=True)
 screen(name)
 if name.startswith(("home","music")):
  raw=base64.b64encode((Q/(name+".png")).read_bytes()).decode()
  for i in range(0,len(raw),3000): print("PIX"+name+"="+raw[i:i+3000])
 return ns
def view_home(ns):
 assert find(ns,'Home',exact=True) is not None
 assert find(ns,'Quick picks','Selezioni rapide') is not None
def arrow(ns):
 btn=find(ns,'Indietro','Back','Go back',exact=True)
 if btn is not None:tap(btn)
 else:shell('input','tap',65,177)
 time.sleep(2)
try:
 shell('wm','size','780x1688');shell('wm','density','320')
 shell('cmd','uimode','night','yes')
 shell('dumpsys','deviceidle','whitelist','+'+PKG)
 launch();clear_dialogs()
 ns=capture('home');view_home(ns)
 assert 'versionCode=99' in shell('dumpsys','package',PKG)
 a=find(ns,'Capodanno');b=find(ns,'Quick picks','Selezioni rapide')
 if a is not None:assert bounds(a)[3]<bounds(b)[1]
 for n in range(6):
  swipe(18,1220,610)
  ns=ui('grid')
  stats=find(ns,'Il tuo ascolto totale')
  if stats is not None and 160<bounds(stats)[1]<1170:break
 capture('grid')
 assert stats is not None
 print('PASS home ordering',flush=True)
 seen=[]
 targets=['Aura+','Aura Exclusive','Aura AI','Relax','Energia','Concentrazione','Pop','Rap','Rock','Indie']
 for i in range(13):
  swipe(15,1310,525)
  ns=ui('section'+str(i))
  print('LABELS',i,[label(n)[:55] for n in ns if label(n)][:50],flush=True)
  match=[x for x in targets if find(ns,x,exact=True) is not None]
  if any(k not in seen for k in match):
   capture('music'+str(i))
   seen.extend(k for k in match if k not in seen)
  if 'Indie' in seen:break
 print('SECTIONS',seen,flush=True)
 assert all(x in seen for x in targets if x!='Aura AI'),seen
 print('PASS mood and genre sections',flush=True)
 launch();clear_dialogs()
 shell('input','tap',620,105);time.sleep(2)
 ns=capture('search')
 for n,term in enumerate(('aurora','mare')):
  edit=next((x for x in ns if x.get('class')=='android.widget.EditText'),None)
  if edit is not None:tap(edit)
  shell('input','text',term)
  shell('input','keyevent','66');time.sleep(4)
  ns=capture('results'+str(n))
  if n==0:
   item=find(ns,term)
   if item is not None:tap(item)
   else:shell('input','tap',395,197)
   time.sleep(2)
   ns=capture('next')
 arrow(ns)
 ns=capture('returned')
 view_home(ns)
 print('PASS back to Home',flush=True)
finally:
 print(adb('logcat','-b','crash','-d',check=False).decode()[-2300:])
