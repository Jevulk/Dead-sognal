// Candidate event adapter; not wired to the live mission. Existing terminal engine owns all puzzle state.
const timing=Object.freeze({place:{grip:280,commit:650,end:950},rotate:{grip:280,commit:1150,end:1500},power:{grip:280,commit:560,end:800}});
function createBridge({allowed,apply,cue=()=>{}}){
 let active=null;
 const busy=()=>active!==null;
 function begin(kind,payload,now){
  if(busy()||!Object.hasOwn(timing,kind)||!Number.isFinite(now)||!allowed(kind,payload))return false;
  // Capture immutable request data, never read a later UI selection.
  active={kind,payload:Object.freeze({...payload}),start:now,last:now,gripped:false,committed:false};return true;
 }
 function cancel(){const a=active;active=null;return a?{committed:a.committed}:null}
 function tick(now){
  const a=active;if(!a||!Number.isFinite(now)||now<a.last)return;
  a.last=now;const times=timing[a.kind],elapsed=now-a.start;
  if(!a.committed&&!allowed(a.kind,a.payload)){cancel();return}
  if(elapsed>=times.grip&&!a.gripped){a.gripped=true;cue('grip',a.kind)}
  if(elapsed>=times.commit&&!a.committed){
   if(!apply(a.kind,a.payload)){cancel();return}
   a.committed=true;cue('detent',a.kind)
  }
  if(elapsed>=times.end){active=null;cue('release',a.kind)}
 }
 return {begin,tick,cancel,busy};
}
module.exports={createBridge,timing};
