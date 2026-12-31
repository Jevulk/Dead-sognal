// R26: single-record M7 E06 rehearsal checkpoint transaction. Does not create
// earlier campaign completions or touch existing V2 rehearsal/campaign slots.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory(require('./persistence.js'),require('./guidance.js'));else root.createM7LinkedSave=factory(root.createObjectivePersistence,root.createObjectiveGuidance)})(typeof globalThis!=='undefined'?globalThis:this,function(createPersistence,createGuidance){
 const phases=['approach','meeting','escort','farewell','free','restTalk','rest','dawn','complete'];
 const ids=['M07-O06','M07-O07','M07-O08','M07-O09','M07-O10','M07-O11','M07-O12','M07-O13','M08-O01'];
 const fail=m=>{throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x));
 return function({storage,data,validateWorld,id='review'}){
  if(!/^[a-zA-Z0-9_-]{1,40}$/.test(id)||!storage||typeof validateWorld!=='function')fail('Invalid linked checkpoint configuration');
  const key='dead-signal-m7-e06-linked-v1:'+id,worldKey='dead-signal-m7-e06-rehearsal-v2:'+id;
  const presenter=createGuidance(data);
  if(JSON.stringify(data.nodes.map(n=>n.id))!==JSON.stringify(ids))fail('Unexpected protected rehearsal slice');
  let expected=storage.getItem(key);
  const legacyAvailable=storage.getItem(worldKey)!==null;
  function open(raw){
   let value=raw,allow=null;
   const mem={getItem:()=>value,setItem:(_k,v)=>{value=v}};
   const ledger=createPersistence({data,presenter,storage:mem,slot:'m7-linked-'+id,graphRevision:'R26-E06-1',authorize:(kind,_s,p)=>allow?.kind===kind&&JSON.stringify(allow.p)===JSON.stringify(p)});
   if(raw===null)ledger.begin();else ledger.load();
   function action(kind,p,fn){allow={kind,p};try{return fn()}finally{allow=null}}
   return {ledger,action,raw:()=>value};
  }
  function parse(raw){
   if(raw===null)return null;
   const env=JSON.parse(raw);
   if(env?.version!==1||!Number.isSafeInteger(env.generation)||env.generation<1||typeof env.objectives!=='string'||!validateWorld(env.world))fail('Invalid linked world snapshot');
   const l=open(env.objectives).ledger,s=l.snapshot(),i=phases.indexOf(env.world.phase);
   if(i<0||s.active!==ids[i]||s.checkpoint?.worldRef!=='m7-world-'+env.generation||s.discovered.length!==1||s.discovered[0].id!=='Shelter'||s.discovered[0].at!==ids[0]||s.sides.length||s.evidence.length)fail('World and objectives do not match');
   return env;
  }
  function read(k){if(k!==worldKey)fail('Unexpected world key');if(storage.getItem(key)!==expected)fail('Stale linked checkpoint; reload');const e=parse(expected);return e?JSON.stringify(e.world):null}
  function write(k,v){
   if(k!==worldKey||storage.getItem(key)!==expected)fail('Stale or mismatched linked checkpoint');
   const world=JSON.parse(v);if(!validateWorld(world))fail('Invalid world state');
   const old=parse(expected),idx=phases.indexOf(world.phase),prev=old?phases.indexOf(old.world.phase):0;
   if(!old&&idx!==0||idx<prev||idx>prev+1)fail('Unexpected gameplay transition; no objective completion granted');
   // Every invocation originates from the existing encounter's validated save path.
   // No fake prefix for preceding campaign objectives; no arbitrary seek into the slice.
   const txn=open(old?.objectives??null),l=txn.ledger;
   if(!old)txn.action('discover',{id:'Shelter'},()=>l.discover('Shelter'));
   if(idx!==prev){const event=data.nodes[prev].completionEvent;txn.action('complete',{event,evidence:[]},()=>l.advance(event))}
   const generation=(old?.generation??0)+1,worldRef='m7-world-'+generation;
   txn.action('checkpoint',{worldRef},()=>l.checkpoint(worldRef));
   const next=JSON.stringify({version:1,generation,world,objectives:txn.raw()});
   parse(next);if(storage.getItem(key)!==expected)fail('Stale linked checkpoint');
   storage.setItem(key,next);if(storage.getItem(key)!==next)fail('Linked save write not confirmed');expected=next;
  }
  function reset(){if(storage.getItem(key)!==expected)fail('Stale linked checkpoint; reload');storage.removeItem(key);if(storage.getItem(key)!==null)fail('Linked reset failed');expected=null}
  function inspect(){if(storage.getItem(key)!==expected)fail('Stale linked checkpoint; reload');const e=parse(expected);if(!e)return null;let l=open(e.objectives).ledger;return {world:copy(e.world),objectives:l.snapshot(),view:l.present()}}
  return {storage:{getItem:read,setItem:write},reset,inspect,legacyAvailable};
 };
});
