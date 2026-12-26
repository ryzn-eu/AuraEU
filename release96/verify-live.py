# Use the same actual-device helpers without triggering the core test twice.
exec(open('release93/qa.py').read().split('\ntry:\n',1)[0])
import wave

def require(name,*keys,exact=False):
 for i in range(5):
  ns=ui(name+'-'+str(i));p=find(ns,*keys,exact=exact)
  if p is not None:return ns,p
  time.sleep(2)
 raise AssertionError('Missing '+name+': '+str([label(n) for n in ns if label(n)]))

def tap_named(name,*keys,exact=False):
 _,p=require(name,*keys,exact=exact);tap(p);time.sleep(3)

def intersect(a,b):return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])

try:
 shell('wm','size','720x1600');shell('wm','density','360');shell('cmd','uimode','night','yes');launch();clear_dialogs()
 ns,season=native_label('newyear-season','Capodanno');screen('newyear-season')
 assert find(ns,'2027') is not None,'Missing 2027 seasonal text'
 # A silent local PCM file exercises real playback without fetching or playing commercial music.
 with wave.open('Aura-QA-Silence.wav','wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\x00\x00'*(16000*180))
 shell('mkdir','-p','/sdcard/Music');adb('push','Aura-QA-Silence.wav','/sdcard/Music/Aura-QA-Silence.wav')
 shell('am','broadcast','-a','android.intent.action.MEDIA_SCANNER_SCAN_FILE','-d','file:///sdcard/Music/Aura-QA-Silence.wav');time.sleep(4)
 tap_named('library','Library','Libreria',exact=True)
 tap_named('local','Local','Locale',exact=True);clear_dialogs()
 tap_named('local-song','Aura-QA-Silence');time.sleep(5);screen('silent-player')
 ns=ui('silent-player');home=find(ns,'Home',exact=True)
 if home is None:shell('input','keyevent','4');time.sleep(3)
 tap_named('home-player','Home',exact=True)
 ns=ui('mini-player');assert find(ns,'Aura-QA-Silence') is not None,'Actual local mini-player did not appear'
 screen('mini-player-home')
 for key in ['Il tuo ascolto totale','Aura AI']:
  ns,p=native_label('mini-'+key.replace(' ','-'),key)
  mini=find(ns,'Aura-QA-Silence');nav=find(ns,'Home',exact=True)
  assert mini is not None and nav is not None,'Mini player/nav not visible during scroll'
  assert bounds(p)[3] <= min(bounds(mini)[1],bounds(nav)[1]),('Banner overlaps player/nav',key,bounds(p),bounds(mini),bounds(nav))
  screen('mini-'+key.replace(' ','-'))
 print('PASS: seasonal ribbon and both native banners with local music mini-player',flush=True)
 # Test the scheduled live slot on-device, without attempting to play the stream.
 shell('am','force-stop',PKG);adb('root',check=False);adb('wait-for-device');shell('settings','put','global','auto_time','0')
 shell('date','-u','-s',"'2026-12-31 12:15:00'")
 stamp=shell('date','-u','+%Y-%m-%d');assert '2026-12-31' in stamp,'Could not set simulated New Year live date'
 launch();clear_dialogs()
 for i in range(10):
  ns=ui('live-search-'+str(i));beam=find(ns,'Espandi diretta','Ricarica diretta',exact=True)
  if beam is not None and 160<bounds(beam)[1]<1250:break
  swipe(10,1250,680)
 else:raise AssertionError('Scheduled live player not visible on Dec 31')
 screen('live-slot');ns=ui('live-slot');nav=find(ns,'Home',exact=True)
 assert nav is not None
 web=[n for n in ns if n.get('class')=='android.webkit.WebView']
 for w in web:
  area=bounds(w)
  assert area[3]<=bounds(nav)[1],('Live player overlaps navigation',area,bounds(nav))
  for key in ['Il tuo ascolto totale','Aura AI','Capodanno']:
   card=find(ns,key)
   if card is not None:assert not intersect(area,bounds(card)),('Live player overlaps native home banner',key,area,bounds(card))
 screen('live-slot-safe')
 ns,p=native_label('live-orion','Aura AI');screen('live-orion');assert bounds(p)[3]<=bounds(find(ns,'Home',exact=True))[1]
 print('PASS: scheduled live card reserves space, Aura AI remains native and scrollable',flush=True)
 (Q/'PASS-newyear').write_text('Actual emulator seasonal UI, local music mini-player and scheduled live layout.')
finally:
 screen('newyear-final');(Q/'newyear-logcat.txt').write_bytes(adb('logcat','-d','-t','4000',check=False))
 shell('settings','put','global','auto_time','1')
