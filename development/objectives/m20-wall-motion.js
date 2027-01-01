// R35 contact-ordered technical rehearsal, not a rig or final character animation.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory();else root.m20WallMotion=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const fail=s=>{throw Error(s)},copy=x=>JSON.parse(JSON.stringify(x));
 const poses={
  rest:{board:true,tack:'seated',support:false,pinch:false,paper:[0,0,0],focus:'wall'},
  brace:{board:true,tack:'seated',support:true,pinch:false,paper:[0,0,0],focus:'paper'},
  grip:{board:true,tack:'seated',support:true,pinch:true,paper:[0,0,0],focus:'tack'},
  extract:{board:true,tack:'held',support:true,pinch:true,paper:[0,0,0],focus:'tack'},
  lift:{board:false,tack:'held',support:true,pinch:true,paper:[0,0.40,0],focus:'paper'},
  inspect:{board:false,tack:'held',support:true,pinch:true,paper:[0,0.65,0],focus:'mark'},
  compare:{board:false,tack:'held',support:true,pinch:true,paper:[0.22,0.65,0],focus:'mark'},
  reseat:{board:true,tack:'held',support:true,pinch:true,paper:[0,0,0],focus:'tack'},
  insert:{board:true,tack:'seated',support:true,pinch:true,paper:[0,0,0],focus:'tack'},
  release:{board:true,tack:'seated',support:true,pinch:false,paper:[0,0,0],focus:'paper'},
  trace:{board:true,tack:'seated',support:true,pinch:false,paper:[0,0,0],focus:'branch'},
 };
 const allowed={freight:['freight-a','freight-b','freight-c'],rotate:[-1,1],register:['switch','bridge','spur'],compare:[undefined],trace:['A','B','C']};
 function plan(event,value){
  if(!Object.hasOwn(allowed,event)||!allowed[event].includes(value))fail('Invalid evidence motion request');
  const pinned=['freight','rotate','register','compare'].includes(event),names=pinned?['rest','brace','grip','extract','lift','inspect','compare','reseat','insert','release','rest']:['rest','brace','trace','release','rest'];
  const interval=pinned?140:170;const frames=names.map((name,i)=>({name,ms:i*interval,...copy(poses[name])}));
  // Rotate only while supported and detached; the board receives the selected orientation before tack contact.
  if(event==='rotate'){for(let i=6;i<frames.length;i++)frames[i].paper[2]=value*90}
  // Paper supported throughout all detached frames; only withdraw tack after pinch; no release before reinsert.
  for(let i=1;i<frames.length;i++){
   const a=frames[i-1],b=frames[i];
   if(!b.board&&(!b.support||!b.pinch||b.tack!=='held'))fail('Unsupported paper');
   if(a.tack==='seated'&&b.tack==='held'&&(!a.pinch||!a.support))fail('Tack extraction without grip');
   if(a.tack==='held'&&b.tack==='seated'&&(!a.board||!a.pinch||!b.support))fail('Tack insertion without contact');
   if(a.pinch&&!b.pinch&&b.tack!=='seated')fail('Premature release');
  }
  return {event,value,frames,duration:frames.at(-1).ms,fixtureOnly:true};
 }
 function sample(sequence,ms){
  if(!Number.isFinite(ms))fail('Invalid animation time');const f=sequence.frames,t=Math.max(0,Math.min(sequence.duration,ms));let i=f.findIndex(x=>x.ms>t);if(i<0)return {...copy(f.at(-1)),done:true};i=Math.max(i,1);const a=f[i-1],b=f[i],u=(t-a.ms)/(b.ms-a.ms),e=u*u*(3-2*u);
  const movingOff=a.board&&!b.board,contact=movingOff?b:a;
  return {...copy(contact),paper:a.paper.map((v,k)=>v+(b.paper[k]-v)*e),done:false};
 }
 const emotions={null:'Concentrating', 'mark-mismatch':'Quiet frustration','freight-matched':'Recognition','alignment-mismatch':'Concentration returns','aligned':'Growing recognition','branch-mismatch':'Doubt','solved':'Relief and resolve'};
 const variants={'mark-mismatch':['No, I don’t think that’s right.','No… that mark is different.','That’s not it.'], 'alignment-mismatch':['No… the survey doesn’t line up.','Something is off here.','No, that doesn’t fit.'], 'branch-mismatch':['No, that doesn’t follow the same route.','Wrong branch.','No… not there.']};
 function reaction(w,count=0){const options=variants[w.feedback];return {emotion:emotions[w.feedback??'null']??'Concentrating',line:options?options[Math.max(0,count)%options.length]:w.jackLine,fixtureOnly:true}}
 return {plan,sample,reaction};
});
