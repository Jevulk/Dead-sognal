// Isolated Hawthorne Dam checkpoint store. One local record for progress,
// resume snapshot and the separate authored failure/retry checkpoint.
// No campaign migration, world geometry mutation or mid-animation resume.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./persistence.js'),require('./guidance.js'));else root.createM19LinkedSave=factory(root.createObjectivePersistence,root.createObjectiveGuidance)})(typeof globalThis!=='undefined'?globalThis:this,function(createPersistence,createGuidance){
 const ids=['M19-O01','M19-O02','M19-O03','M19-O04','M19-O05','M19-O06','M20-O01'];
 const active={home:ids[0],travel:ids[1],talk:ids[2],warning:ids[3],combat:ids[3],after:ids[3],tag:ids[3],cross:ids[4],puzzle:ids[4],ack:ids[4],return:ids[5],farewell:ids[5],done:ids[6]};
 const fail=m=>{throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x));
 return function({storage,data,validateWorld,validatePresence,id='review'}){
  if(!storage||!/^[-a-zA-Z0-9_]{1,40}$/.test(id)||JSON.stringify(data.nodes.map(n=>n.id))!==JSON.stringify(ids))fail('Invalid dam rehearsal save configuration');
  const key='dead-signal-m19-linked-v1:'+id,presenter=createGuidance(data);let expected=storage.getItem(key);
  const known=i=>i===0?['Home']:i===6?['Home','Dam','Rail']:['Home','Dam'];
  function open(raw){let value=raw,allow=null;const mem={getItem:()=>value,setItem:(_k,v)=>value=v};
   const ledger=createPersistence({data,presenter,storage:mem,slot:'m19-linked-'+id,graphRevision:'R27-M19-1',authorize:(kind,_s,p)=>allow?.kind===kind&&JSON.stringify(p)===JSON.stringify(allow.p)});
   if(raw===null)ledger.begin();else ledger.load();
   function doIt(kind,p,fn){allow={kind,p};try{return fn()}finally{allow=null}}
   return {ledger,doIt,raw:()=>value};
  }
  function worldIndex(w){if(!validateWorld(w))fail('Invalid Dam world state');const i=ids.indexOf(active[w.stage]);if(i<0)fail('Invalid Dam objective stage');return i}
  function pair(p){if(!p||!validatePresence(p.presence))fail('Invalid actor checkpoint');return worldIndex(p.world)}
  function compatible(a,b){return a.terminal.found.length===b.terminal.found.length&&a.terminal.found.every(x=>b.terminal.found.includes(x))&&a.terminal.hints===b.terminal.hints&&JSON.stringify(a.hintNotes)===JSON.stringify(b.hintNotes)&&a.eliHistory===b.eliHistory&&a.hintMode===b.hintMode&&a.link===b.link&&a.completed===b.completed}
  function parse(raw){if(raw===null)return null;const e=JSON.parse(raw);
   if(e?.version!==1||!Number.isSafeInteger(e.generation)||e.generation<1||typeof e.objectives!=='string')fail('Invalid linked Dam record');
   const i=pair(e.retry),j=pair(e.resume);if(i!==j||!compatible(e.retry.world,e.resume.world))fail('Retry and resume progress do not match');
   const l=open(e.objectives).ledger,s=l.snapshot();
   if(s.active!==ids[i]||s.checkpoint?.worldRef!=='dam-retry-'+e.generation||JSON.stringify(s.discovered.map(x=>x.id))!==JSON.stringify(known(i))||s.sides.length||s.evidence.length)fail('Dam world and objective checkpoint disagree');
   return e;
  }
  function write(retry,resume=retry){
   if(storage.getItem(key)!==expected)fail('Stale linked Dam record; reload');
   const old=parse(expected),i=pair(retry),j=pair(resume),prev=old?pair(old.retry):0;
   if(i!==j||!compatible(retry.world,resume.world)||!old&&i!==0||i<prev||i>prev+1)fail('Unverified or out-of-order Dam progression');
   const txn=open(old?.objectives??null),l=txn.ledger;
   if(i!==prev){const event=data.nodes[prev].completionEvent;txn.doIt('complete',{event,evidence:[]},()=>l.advance(event))}
   for(const k of known(i))if(!l.snapshot().discovered.some(x=>x.id===k))txn.doIt('discover',{id:k},()=>l.discover(k));
   const generation=(old?.generation??0)+1,worldRef='dam-retry-'+generation;
   txn.doIt('checkpoint',{worldRef},()=>l.checkpoint(worldRef));
   const next=JSON.stringify({version:1,generation,retry,resume,objectives:txn.raw()});
   parse(next);if(storage.getItem(key)!==expected)fail('Stale linked Dam record');
   storage.setItem(key,next);if(storage.getItem(key)!==next)fail('Dam save not confirmed');expected=next;
  }
  function inspect(){if(storage.getItem(key)!==expected)fail('Stale linked Dam record; reload');const e=parse(expected);if(!e)return null;const l=open(e.objectives).ledger;return {retry:copy(e.retry),resume:copy(e.resume),objectives:l.snapshot(),view:l.present()}}
  function reset(){if(storage.getItem(key)!==expected)fail('Stale linked Dam record; reload');storage.removeItem(key);if(storage.getItem(key)!==null)fail('Dam reset not confirmed');expected=null}
  return {write,inspect,reset};
 };
});
