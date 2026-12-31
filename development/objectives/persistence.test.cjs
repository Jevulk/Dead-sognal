const assert=require('node:assert/strict'),data=require('./campaign.json'),create=require('./persistence.js'),presenter=require('./guidance.js')(data);
let checks=0;const eq=(a,b)=>{assert.deepEqual(a,b);checks++},throws=(f,re)=>{assert.throws(f,re);checks++};
const main=data.nodes.filter(n=>n.mode!=='optional'),map=new Map(),storage={getItem:k=>map.get(k)??null,setItem:(k,v)=>map.set(k,v)},slot='fixture-a',graphRevision='R24b-inventory-1';
let permission=null;const authorize=(kind,state,payload)=>permission?.kind===kind&&permission.active===state.active&&JSON.stringify(permission.payload)===JSON.stringify(payload);
const open=(opts={})=>create({data,presenter,storage,slot,graphRevision,authorize,...opts});
const permit=(g,kind,payload,fn)=>{permission={kind,active:g.snapshot().active,payload};try{return fn()}finally{permission=null}};
let g=open();throws(()=>g.load(),/No objective save/);g.begin();throws(()=>open().begin(),/exists/);eq(g.snapshot().active,main[0].id);
eq(g.present().main,null);throws(()=>g.advance(main[0].completionEvent),/Unverified/);throws(()=>g.advance(main[1].completionEvent),/Out-of-order/);
throws(()=>g.discover('Dam'),/future/);throws(()=>g.acceptSide('M07-O03'),/Unavailable/);throws(()=>g.selectSide('M07-O03'),/not accepted/);
const key=[...map.keys()][0];let stale=open();stale.load();
let transitionCount=0,hidden=0,visible=0;
for(let i=0;i<main.length;i++){
 const n=main[i];eq(g.snapshot().active,n.id);eq(g.snapshot().completed,main.slice(0,i).map(x=>x.id));const before=g.snapshot();
 for(let j=0;j<4;j++){g.present();g.present({cinematic:true});}eq(g.snapshot(),before);
 eq(g.present({cinematic:true}).main,null);
 if(n.mode==='cinematic'){eq(g.present().main,null);hidden++}else if(n.text){eq(g.present().main.id,n.id);visible++}
 if(n.marker?.anchor&&!g.snapshot().discovered.some(x=>x.id===n.marker.anchor)){
  eq(g.present().main?.anchor??null,null);throws(()=>g.discover(n.marker.anchor),/Unverified/);
  permit(g,'discover',{id:n.marker.anchor},()=>g.discover(n.marker.anchor));if(g.present().main)eq(g.present().main.anchor,n.marker.anchor);
 }
 if(n.id==='M07-O04'){permit(g,'acceptSide',{id:'M07-O03'},()=>g.acceptSide('M07-O03'));g.selectSide('M07-O03');eq(g.present().side.id,'M07-O03');eq(g.present().main.id,n.id);const r=open();r.load();eq(r.present().side.id,'M07-O03');g.selectSide(null);eq(g.present().side,null)}
 if(n.id==='M19-O05'){eq(g.present().main.text,'Repair Dam Communications');eq(g.present().main.markerPolicy,'discovery_gated_existing_dam_ring')}
 // Only authored, matching checkpoint may drive a retry. Tracking and reading never create one.
 eq(g.snapshot().checkpoint,null);throws(()=>g.checkpoint('world-'+i),/Unverified/);
 permit(g,'retry',{policy:'safe_local'},()=>eq(g.retry('safe_local'),{policy:'safe_local',active:n.id,worldRef:null}));
 permit(g,'retry',{policy:'encounter'},()=>throws(()=>g.retry('encounter'),/Matching authored/));
 permit(g,'checkpoint',{worldRef:'world-'+i},()=>g.checkpoint('world-'+i));
 for(const policy of ['encounter','critical_traversal'])permit(g,'retry',{policy},()=>eq(g.retry(policy),{policy,active:n.id,worldRef:'world-'+i}));
 throws(()=>g.retry('encounter'),/Unverified/);
 const indep='clue-'+i;permit(g,'secureIndependent',{id:indep},()=>g.secureIndependent(indep));throws(()=>g.secureIndependent(indep),/duplicate/);
 const r=open();r.load();eq(r.snapshot(),g.snapshot());eq(r.present(),g.present());g=r;
 if(n.next){let evidence=['success-'+i];permit(g,'complete',{event:n.completionEvent,evidence},()=>g.advance(n.completionEvent,{evidence}));transitionCount++;throws(()=>g.advance(n.completionEvent),/Out-of-order/);eq(g.snapshot().checkpoint,null);eq(g.snapshot().evidence.find(x=>x.id===evidence[0]).kind,'objective_success')}
 else throws(()=>g.advance(n.completionEvent),/unsupported/);
}
eq(transitionCount,95);eq(g.snapshot().active,'M20-O01');eq(g.present().main.text,'Return to Refuge');eq(g.snapshot().evidence.length,191);
permit(stale,'checkpoint',{worldRef:'stale-world'},()=>throws(()=>stale.checkpoint('stale-world'),/Stale/));
const clean=map.get(key),good=JSON.parse(clean);
for(const mutate of [s=>s.schema=2,s=>s.graphRevision='other',s=>s.graphFingerprint='other',s=>s.slot='other',s=>s.active='M99-O01',s=>s.completed.pop(),s=>s.completed.reverse(),s=>s.discovered.push({id:'unknown',at:s.active}),s=>s.discovered.push({id:'Dam',at:'M01-O01'}),s=>s.selectedSide='unaccepted',s=>s.evidence.push({id:'invalid',at:s.active,kind:'objective_success'}),s=>s.checkpoint.active='M19-O06']){
 const bad=JSON.parse(clean);mutate(bad);map.set(key,JSON.stringify(bad));throws(()=>open().load(),/Cannot load/);
}
map.set(key,'{broken');throws(()=>open().load(),/Cannot load/);map.set(key,clean);
const other=open({slot:'fixture-b'});other.begin();eq(other.snapshot().active,main[0].id);eq(other.snapshot().evidence,[]);eq(g.snapshot().active,'M20-O01');
throws(()=>open({graphRevision:'new-graph'}).load(),/incompatible/);
const changed=JSON.parse(JSON.stringify(data));changed.nodes[0].successEvidence+=' changed';
throws(()=>open({data:changed}).load(),/incompatible/);
const corrupted=open();corrupted.load();map.set(key,'{broken');throws(()=>corrupted.load(),/Cannot load/);throws(()=>corrupted.present(),/Open a save first/);map.set(key,clean);
const denied=open({authorize:()=>false});denied.load();throws(()=>denied.checkpoint('unverified'),/Unverified/);
let failWrite=false;const broken={getItem:k=>storage.getItem(k),setItem:(k,v)=>{if(failWrite)throw Error('quota');storage.setItem(k,v)}};
const q=open({slot:'quota',storage:broken});q.begin();let before=q.snapshot();failWrite=true;permit(q,'checkpoint',{worldRef:'test'},()=>throws(()=>q.checkpoint('test'),/quota/));eq(q.snapshot(),before);eq(open({slot:'quota'}).load(),before);
console.log('PASS',checks,'objective persistence assertions;',transitionCount,'fixture transitions;',hidden,'cinematic nodes;',visible,'visible nodes; no production event producers invoked.');
