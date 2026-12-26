exec(open('release96/verify.py').read().split('\ntry:\n',1)[0])
import base64
def capture(name):
 ns=ui(name)
 print('VIEW',name,' '.join(label(n)+str(bounds(n)) for n in ns if label(n))[:1800],flush=True)
 screen(name)
 raw=base64.b64encode((Q/(name+'.png')).read_bytes()).decode()
 print("SCREEN="+name,flush=True)
 for i in range(0,len(raw),500):print('PIX='+raw[i:i+500])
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
