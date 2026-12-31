// R25: objective save contract, isolated namespace. Not a production campaign save adapter.
// Only trusted scene producers may authorize changes. Storage is single-writer;
// structural validation is not anti-tamper authentication or a world-state save.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory;else root.createObjectivePersistence=factory})(typeof globalThis!=='undefined'?globalThis:this,function createObjectivePersistence({data,presenter,storage,slot,graphRevision,authorize=()=>false}){
 const fail=m=>{throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x)),validId=x=>typeof x==='string'&&/^[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}$/.test(x);
 if(!validId(slot)||!validId(graphRevision)||!storage||!presenter)fail('Invalid save configuration');
 const nodes=data.nodes,by=new Map(nodes.map(n=>[n.id,n])),main=nodes.filter(n=>n.mode!=='optional'),idx=new Map(main.map((n,i)=>[n.id,i]));
 if(!main.length||by.size!==nodes.length||main.some((n,i)=>n.activationAfter!==(main[i-1]?.id??null)||n.next!==(main[i+1]?.id??null)))fail('Invalid objective graph');
 // Compatibility fingerprint detects accidental graph changes even with a reused revision label.
 // Not a signature or integrity protection against deliberate file edits.
 let fingerprint=2166136261;for(const c of JSON.stringify(data.nodes)){fingerprint=Math.imul(fingerprint^c.charCodeAt(0),16777619)>>>0}
 const graphFingerprint=fingerprint.toString(16);
 const key='dead-signal.objectives.rehearsal.v1.'+slot;
 const permittedAnchor=(a,at)=>idx.has(at)&&main.slice(0,idx.get(at)+1).some(n=>n.marker?.anchor===a);
 const sideAllowed=(id,at)=>by.get(id)?.mode==='optional'&&idx.has(at)&&by.get(id).mission<=by.get(at).mission;
 const unique=(a,field)=>Array.isArray(a)&&new Set(a.map(x=>x?.[field])).size===a.length;
 function validate(s){
  if(!s||s.schema!==1||s.slot!==slot||s.graphRevision!==graphRevision||s.graphFingerprint!==graphFingerprint||!Number.isSafeInteger(s.revision)||s.revision<0||!idx.has(s.active))fail('Invalid or incompatible objective save');
  const i=idx.get(s.active);
  if(!Array.isArray(s.completed)||s.completed.length!==i||s.completed.some((id,j)=>id!==main[j].id))fail('Invalid committed objective prefix');
  if(!unique(s.discovered,'id')||s.discovered.some(x=>!x||!permittedAnchor(x.id,x.at)||idx.get(x.at)>i))fail('Invalid marker discovery');
  if(!unique(s.sides,'id')||s.sides.some(x=>!x||!sideAllowed(x.id,x.at)||idx.get(x.at)>i)||!(s.selectedSide===null||s.sides.some(x=>x.id===s.selectedSide)))fail('Invalid side tracking');
  if(!unique(s.evidence,'id')||s.evidence.some(x=>!x||!validId(x.id)||!idx.has(x.at)||idx.get(x.at)>i||!['independent','objective_success'].includes(x.kind)||(x.kind==='objective_success'&&idx.get(x.at)>=i)))fail('Invalid evidence record');
  if(s.checkpoint!==null&&(!s.checkpoint||s.checkpoint.active!==s.active||!validId(s.checkpoint.worldRef)))fail('Invalid checkpoint association');
  return s;
 }
 let state=null,raw=null;
 function read(){return storage.getItem(key)}
 function begin(){if(state)fail('Slot already open');if(read()!==null)fail('Slot exists; load explicitly');return commit({schema:1,slot,graphRevision,graphFingerprint,revision:0,active:main[0].id,completed:[],discovered:[],sides:[],selectedSide:null,evidence:[],checkpoint:null},null)}
 function load(){state=null;raw=null;const r=read();if(r===null)fail('No objective save');let s;try{s=validate(JSON.parse(r))}catch(e){fail('Cannot load objective save: '+e.message)}state=copy(s);raw=r;return snapshot()}
 function current(){if(!state)fail('Open a save first');return state}
 function snapshot(){return copy(current())}
 function commit(next,expected=raw){
  validate(next);const value=JSON.stringify(next);
  if(read()!==expected)fail('Stale objective save; reload');
  storage.setItem(key,value);if(read()!==value)fail('Save not confirmed; reload');
  state=copy(next);raw=value;return snapshot();
 }
 function change(kind,payload,mutate){
  const s=current();if(authorize(kind,copy(s),copy(payload))!==true)fail('Unverified gameplay producer: '+kind);
  const next=copy(s);mutate(next);next.revision++;return commit(next);
 }
 function advance(event,{evidence=[]}={}){
  const s=current(),node=by.get(s.active);
  if(!node.next||event!==node.completionEvent)fail('Out-of-order or unsupported objective completion');
  if(!Array.isArray(evidence)||new Set(evidence).size!==evidence.length||evidence.some(id=>!validId(id)||s.evidence.some(x=>x.id===id)))fail('Invalid completion evidence');
  return change('complete',{event,evidence},n=>{n.completed.push(s.active);n.active=node.next;n.checkpoint=null;n.evidence.push(...evidence.map(id=>({id,at:s.active,kind:'objective_success'})))});
 }
 function discover(id){const s=current();if(!permittedAnchor(id,s.active))fail('Undiscovered future or unknown anchor');if(s.discovered.some(x=>x.id===id))return snapshot();return change('discover',{id},n=>n.discovered.push({id,at:s.active}))}
 function acceptSide(id){const s=current();if(!sideAllowed(id,s.active))fail('Unavailable side objective');if(s.sides.some(x=>x.id===id))return snapshot();return change('acceptSide',{id},n=>n.sides.push({id,at:s.active}))}
 function selectSide(id){const s=current();if(id!==null&&!s.sides.some(x=>x.id===id))fail('Side objective not accepted');if(id===s.selectedSide)return snapshot();const n=copy(s);n.selectedSide=id;n.revision++;return commit(n)}
 function secureIndependent(id){const s=current();if(!validId(id)||s.evidence.some(x=>x.id===id))fail('Invalid or duplicate evidence');return change('secureIndependent',{id},n=>n.evidence.push({id,at:s.active,kind:'independent'}))}
 function checkpoint(worldRef){if(!validId(worldRef))fail('Invalid world snapshot reference');return change('checkpoint',{worldRef},n=>{n.checkpoint={active:n.active,worldRef}})}
 function retry(policy){
  const s=current();if(!['safe_local','encounter','critical_traversal'].includes(policy)||authorize('retry',copy(s),{policy})!==true)fail('Unverified retry policy');
  if(policy==='safe_local')return {policy,active:s.active,worldRef:null};
  if(!s.checkpoint)fail('Matching authored world checkpoint required');
  return {policy,active:s.active,worldRef:s.checkpoint.worldRef};
 }
 function present({cinematic=false}={}){const s=current();return presenter.present({active:s.active,completed:s.completed,knownAnchors:s.discovered.map(x=>x.id),acceptedSides:s.sides.map(x=>x.id),selectedSide:s.selectedSide,cinematic})}
 return {begin,load,snapshot,advance,discover,acceptSide,selectSide,secureIndependent,checkpoint,retry,present};
});
