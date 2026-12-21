import {initializeApp} from "firebase/app";
import {getIdToken, initializeAuth, inMemoryPersistence, reload, sendEmailVerification,
  signInWithEmailAndPassword, signOut} from "firebase/auth";

const admin='dev@infohorizon.it';
let auth;
const hints = {
  'invalid-credential': 'Horizon ID non ha accettato questa combinazione di email e password. Controlla se lo stesso account accede al sito Horizon ID, anche se funziona su Aura.',
  'invalid-login-credentials': 'Le credenziali non sono state accettate dal progetto Horizon ID.',
  'user-not-found':'Account non trovato nel progetto Horizon ID.',
  'invalid-email':'Controlla il formato dell’indirizzo.',
  'wrong-password':'La password non è stata accettata da Horizon ID.',
  'user-disabled':'L’account è disabilitato in Firebase Authentication.',
  'too-many-requests':'Firebase ha limitato i tentativi. Attendi prima di riprovare.',
  'operation-not-allowed':'Il login email e password è disabilitato nel progetto Firebase.',
  'network-request-failed':'Firebase non è raggiungibile. Controlla connessione, filtri di rete e browser.',
  'unauthorized-domain':'Il dominio del portale non è autorizzato nel progetto Firebase.',
  'invalid-api-key':'La chiave web del progetto Horizon ID non è valida.',
  'app-not-authorized':'Firebase non ha autorizzato questa app o il suo dominio.',
  'multi-factor-auth-required':'L’account richiede un secondo fattore. Questa versione del portale non gestisce MFA.',
  'user-token-expired':'Sessione scaduta. Accedi nuovamente.',
  'requires-recent-login':'Per questa operazione accedi di nuovo.',
  'captcha-check-failed':'Verifica di sicurezza Firebase non completata.',
  'internal-error':'Il servizio Firebase ha restituito un errore interno.'
};
function explain(error){
  const code=/^auth\/[a-z0-9-]+$/.test(error?.code||'')?error.code:'auth/request-failed';
  return new Error((hints[code.slice(5)]||'Horizon ID non ha completato la richiesta.')+'  ['+code+']');
}
async function account(){
  const user=auth.currentUser;
  if(user?.email?.toLowerCase()!==admin){
    await signOut(auth);
    throw Error('Il profilo autenticato non è quello autorizzato.');
  }
  if(!user.emailVerified)return {verified:false};
  try{return {verified:true,token:await getIdToken(user)}}catch(e){throw explain(e)}
}
window.HorizonAccess={
  async signIn(config,email,password){
    if(email!==admin)throw Error('Indirizzo non autorizzato per questo portale. Usa dev@infohorizon.it.');
    if(config.projectId!=='horizon-id-core')throw Error('Configurazione Horizon ID inattesa.');
    if(!auth)auth=initializeAuth(initializeApp(config,'OrionPlayDeveloper'),{persistence:inMemoryPersistence});
    try{await signInWithEmailAndPassword(auth,email,password)}catch(e){throw explain(e)}
    return account();
  },
  async send(){
    if(!auth?.currentUser||auth.currentUser.email.toLowerCase()!==admin||auth.currentUser.emailVerified)throw Error('Accedi di nuovo.');
    try{
      auth.languageCode='it';
      await sendEmailVerification(auth.currentUser);
    }catch(e){throw explain(e)}
  },
  async check(){
    try{
      await reload(auth.currentUser);
      if(auth.currentUser.emailVerified)await getIdToken(auth.currentUser,true);
    }catch(e){throw explain(e)}
    return account();
  },
  async logout(){if(auth)await signOut(auth)}
};
