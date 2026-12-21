'use strict';
const $=id=>document.getElementById(id);
const local='http://127.0.0.1:17431';
const github='https://raw.githubusercontent.com/ryzn-eu/AuraEU/orionplay-packages/';
const identity='https://identitytoolkit.googleapis.com/v1/';
const config=fetch('horizon.json',{cache:'no-store'}).then(r=>r.json());
let session='',state,channel='test',working=false,pairing='',expiry;
if(!window.isSecureContext || window.top!==window.self){
  document.body.textContent='Apri il portale direttamente in HTTPS o sul PC di firma.';
  throw Error('Secure context required');
}
function message(text,error=false){
  if(!$('signin').hidden&&!$('welcome').hidden&&error){
    $('loginError').textContent=text;$('loginError').hidden=false;$('notice').hidden=true;return;
  }
  $('loginError').hidden=true;
  $('notice').textContent=text;
  $('notice').hidden=!text;
  $('notice').className=error?'error':'';
}
function status(id,title,ok){
  $(id).textContent=title;
  $(id).classList.toggle('ok',ok);
}
async function probe(id,label,url,check){
  try{
    const reply=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(12000)});
    if(!reply.ok)throw Error();
    const result=check(await reply.json());
    status(id,label+' · '+result[0],result[1]);
  }catch{status(id,label+' · da verificare',false)}
}
async function services(){
  const cfg=await config;
  await Promise.all([
    probe('authState','Horizon ID',identity+'projects?key='+cfg.apiKey,d=>['raggiungibile',!!d.projectId]),
    probe('gitState','GitHub',github+'channels/test.json',d=>['catalogo test',!!d.body&&!!d.signature]),
    probe('dbState','Firebase',cfg.databaseURL+'/orionplay/storeV1/channels/test.json',d=>d?['test presente',true]:['test inattivo',false])
  ]);
}
async function task(label,fn){
  if(working)return;
  working=true;
  const buttons=[...document.querySelectorAll('button:not(:disabled)')];
  buttons.forEach(b=>b.disabled=true);
  message(label);
  try{await fn()}catch(err){
    message(err instanceof TypeError?'Connessione non riuscita. Controlla rete e programma di firma. Se il browser blocca il PC, apri il portale locale.':err.message,true);
  }finally{working=false;buttons.forEach(b=>b.disabled=false)}
}
async function afterLogin(account){
  $('signin').hidden=true;
  $('logout').hidden=false;
  clearTimeout(expiry);expiry=setTimeout(logout,55*60*1000);
  if(!account.verified){
    $('verify').hidden=false;
    message('La verifica dell’indirizzo è ancora in sospeso.');return;
  }
  session=account.token;
  $('welcome').hidden=true;$('work').hidden=false;
  $('code').focus();message('');
  await bootstrapStatus();
}
$('reveal').onchange=()=>{$('password').type=$('reveal').checked?'text':'password'};
$('signin').onsubmit=e=>{
  e.preventDefault();
  task('Verifica Horizon ID…',async()=>{
    const email=$('email').value.trim().toLowerCase();
    const password=$('password').value;$('password').value='';
    $('reveal').checked=false;$('password').type='password';
    if(!window.HorizonAccess)throw Error('Modulo Firebase non caricato. Ricarica la pagina.');
    await afterLogin(await HorizonAccess.signIn(await config,email,password));
  });
};
$('sendVerify').onclick=()=>task('Invio in corso…',async()=>{
  await HorizonAccess.send();
  $('sendVerify').hidden=true;
  message('Richiesta accettata da Firebase. Controlla la posta e lo spam.');
});
$('checkVerify').onclick=()=>task('Controllo verifica…',async()=>afterLogin(await HorizonAccess.check()));
function logout(){
  clearTimeout(expiry);session='';pairing='';state=null;
  $('signin').reset();$('connect').reset();$('upload').reset();
  HorizonAccess.logout().finally(()=>location.reload());
}
$('logout').onclick=logout;
async function api(action,meta={},blob=new Uint8Array()){
  const data=btoa(String.fromCharCode(...new TextEncoder().encode(JSON.stringify(meta))));
  const res=await fetch(local+'/'+action,{method:'POST',cache:'no-store',credentials:'omit',redirect:'error',
    headers:{'Content-Type':'application/octet-stream','X-Orion-Code':pairing,'X-Orion-Meta':data,'Authorization':'Bearer '+session},
    body:blob,signal:AbortSignal.timeout(300000)});
  const result=await res.json();
  if(!res.ok)throw Error(result.error||'Il programma di firma ha rifiutato la richiesta.');
  return result;
}
async function reload(){
  state=await api('status');
  $('connect').hidden=true;$('board').hidden=false;render();
}
$('connect').onsubmit=e=>{
  e.preventDefault();pairing=$('code').value.trim();
  task('Verifica del PC, della firma e della repo…',async()=>{await reload();$('code').value='';message('')});
};
$('reload').onclick=()=>task('Lettura canali…',async()=>{await reload();message('')});
function draw(target,items,removable){
  target.replaceChildren();
  if(!items.length){target.textContent='Nessun pacchetto in questo canale.';return}
  for(const item of items){
    const row=document.createElement('div'),detail=document.createElement('div'),title=document.createElement('strong'),meta=document.createElement('small');
    row.className='row';title.textContent=item.title+'  ·  '+item.version;
    meta.textContent=item.id+'   /   '+(item.cipher==='plain'?'Pubblico':'Cifrato')+'   /   '+Math.ceil(item.bytes/1024)+' KiB';
    detail.append(title,meta);row.append(detail);
    if(removable){
      const b=document.createElement('button');b.className='quiet';b.textContent='Ritira';
      b.onclick=()=>change('remove',{id:item.id},null,'Ritirare '+item.title+' dal catalogo test?');
      row.append(b);
    }
    target.append(row);
  }
}
function render(){
  const stable=channel==='stable',feed=state.feeds[channel],live=state.active[channel];
  for(const c of ['test','stable'])$(c).setAttribute('aria-pressed',String(c===channel));
  $('rev').textContent='r'+feed.revision;
  $('live').textContent=live===null?'Da verificare':live?'r'+live:'Inattivo';
  $('total').textContent=feed.items.length;
  $('info').textContent=live===feed.revision?'Revisione attiva. Le console verificano la firma prima dell’installazione.':'GitHub e Firebase non allineati. Controlla i pacchetti e sincronizza per attivare la revisione.';
  $('upload').hidden=stable;$('release').hidden=!stable;
  $('restore').hidden=feed.revision<=1;$('number').max=feed.revision-1;
  $('tested').checked=false;
  draw($('items'),feed.items,!stable);draw($('candidate'),state.feeds.test.items,false);
}
for(const c of ['test','stable'])$(c).onclick=()=>{channel=c;render();message('')};
function change(action,fields,file,question){
  if(!confirm(question))return;
  const meta={...fields,head:state.head,channel};
  if(channel==='stable'){
    meta.confirm=prompt('Questa operazione interessa le console stabili. Scrivi PUBBLICA STABILE per confermare.');
    if(meta.confirm!=='PUBBLICA STABILE')return message('Operazione annullata.');
  }
  task('Verifica, pubblicazione su GitHub e attivazione Firebase…',async()=>{
    try{
      const data=await api(action,meta,file||undefined);
      if(action==='game'||action==='desktop'){$('upload').reset();typeChanged()}
      await reload();services();
      message('Verificata la revisione '+data.revision+' su '+data.channel+' · '+data.commit.slice(0,10));
    }catch(error){
      try{await reload()}catch{}
      throw error;
    }
  });
}
$('sync').onclick=()=>change('sync',{},null,'Attivare su Firebase la revisione GitHub di '+channel+'?');
$('restore').onsubmit=e=>{e.preventDefault();change('rollback',{revision:Number($('number').value)},null,'Ripubblicare questa revisione come nuovo aggiornamento?')};
$('release').onsubmit=e=>{e.preventDefault();change('promote',{tested:$('tested').checked},null,'Sostituire il catalogo stabile con il catalogo di test completo?')};
function visibility(){
  $('consentLabel').hidden=$('protect').checked;
  $('consent').required=!$('protect').checked;$('consent').checked=false;
}
function typeChanged(){
  const desktop=$('type').value==='desktop';
  $('slug').value=desktop?'orion-desktop':'';$('title').value=desktop?'Desktop OrionPlay':'';
  $('slug').readOnly=desktop;$('protectLabel').hidden=desktop;$('protect').checked=!desktop;
  $('file').value='';$('file').accept=desktop?'.py':'.opg';visibility();
}
$('type').onchange=typeChanged;$('protect').onchange=visibility;
$('upload').onsubmit=e=>{
  e.preventDefault();
  const file=$('file').files[0];
  if(!file?.size || file.size>48*1024*1024)return message('Dimensione non ammessa.',true);
  const fields={id:$('slug').value,title:$('title').value.trim(),version:$('version').value,private:$('protect').checked,publicConsent:$('consent').checked};
  change($('type').value,fields,file,'Inviare '+file.name+' al canale test e attivarlo sulle console di prova?');
};
services().catch(()=>message('Configurazione non disponibile. Ricarica il portale.',true));
async function bootstrapStatus(){
  try{
    const url=(await config).databaseURL+'/orionplay/storeV1/channels/test.json';
    const result=await fetch(url,{cache:'no-store',signal:AbortSignal.timeout(9000)});
    $('bootstrap').hidden=!result.ok||await result.json()!==null;
  }catch{$('bootstrap').hidden=true}
}
$('activate').onclick=()=>{
  if(!session||!confirm('Attivare solo il primo catalogo di prova su Horizon ID?'))return;
  task('Verifica del primo catalogo firmato…',async()=>{
    const cfg=await config;
    const url=cfg.databaseURL+'/orionplay/storeV1/channels/test.json';
    const record=await (await fetch('first-test.json',{cache:'no-store'})).json();
    if(record.channel!=='test'||record.revision!==1||!/^[a-f0-9]{40}$/.test(record.commit))throw Error('Attivazione inattesa');
    const git='https://raw.githubusercontent.com/ryzn-eu/AuraEU/'+record.commit+'/';
    const env=await (await fetch(git+'channels/test.json')).json();
    const data=Uint8Array.from(atob(env.body),c=>c.charCodeAt(0));
    const hash=async b=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',b))].map(x=>x.toString(16).padStart(2,'0')).join('');
    const item=JSON.parse(new TextDecoder().decode(data)).items[0];
    if(await hash(data)!==record.digest||item.id!=='campo-magnetico'||!/^[a-f0-9]{64}$/.test(item.sha256))throw Error('Catalogo di prova inatteso.');
    const game=await fetch(git+'blobs/'+item.sha256+'.bin');
    if(!game.ok||await hash(await game.arrayBuffer())!==item.sha256)throw Error('Prova GitHub non riuscita.');
    const write=await fetch(url+'?auth='+encodeURIComponent(session),{method:'PUT',headers:{'Content-Type':'application/json','If-Match':'null_etag'},body:JSON.stringify(record),redirect:'error',referrerPolicy:'no-referrer',cache:'no-store'});
    if(write.status===412){$('bootstrap').hidden=true;throw Error('Il canale risulta già inizializzato. Nessun dato sostituito.')}
    if(!write.ok)throw Error('Firebase ha rifiutato la scrittura ('+write.status+'). Verifica le regole del solo percorso orionplay/storeV1/channels/test.');
    const live=await (await fetch(url,{cache:'no-store'})).json();
    if(live?.signature!==record.signature||live.commit!==record.commit)throw Error('Rilettura pubblica non riuscita.');
    $('bootstrap').hidden=true;services();message('Catalogo Test r1 attivo e riletto da Firebase. Canale stabile invariato.');
  });
};
