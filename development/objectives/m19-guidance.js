// Read-only adapter grounded in M19's actual state and existing map discovery.
// The objective presenter never mutates the game, save, tokens, or geography.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory;else root.createM19Guidance=factory})(typeof globalThis!=='undefined'?globalThis:this,function createM19Guidance(presenter){
 const ids={home:'M19-O01',travel:'M19-O02',talk:'M19-O03',warning:'M19-O04',combat:'M19-O04',after:'M19-O04',tag:'M19-O04',cross:'M19-O05',puzzle:'M19-O05',ack:'M19-O05',return:'M19-O06',farewell:'M19-O06',done:'M20-O01'};
 const chain=['M19-O01','M19-O02','M19-O03','M19-O04','M19-O05','M19-O06','M20-O01'];
 function view(s,ctx){
  const stage=s.failed?s.failedFrom:s.stage;
  // Failed legacy snapshots must restore, not invent an objective from progress flags.
  const active=ids[stage];if(!active)return {main:null,completed:[],detail:'Restore the mission checkpoint.',direction:null,target:null,failed:true,tracking:'main_pinned'};
  const known=stage==='home'?['Home']:stage==='done'&&s.handoff?['Dam','Rail']:['Dam'];
  const result=presenter.present({active,completed:chain.slice(0,chain.indexOf(active)),knownAnchors:known,cinematic:false});
  let target=null,detail='',navigation='';
  const knownTarget=(p,label)=>{target=p?[...p]:null;navigation=label};
  if(s.failed)return {...result,detail:'Mission failed. Restore the checkpoint to continue the active objective.',direction:null,target:null,failed:true,navigation:''};
  switch(stage){
   case 'home':detail='Answer Walter’s radio call to receive your next assignment.';break;
   case 'travel':detail='Travel to Hawthorne Dam and speak with Walter. You may explore before committing to the conversation.';knownTarget(ctx.spots.walter,'Walter');break;
   case 'talk':detail=s.dialogue?'Continue the conversation with Walter. Stay alert to the surrounding dam.':'Speak with Walter to begin the inspection.';knownTarget(ctx.spots.walter,'Walter');break;
   case 'warning':detail='Listen to the Watcher warning. Stay with Walter and Eli; the threat is approaching.';break;
   case 'combat':
    if(s.enemy.some(Boolean))detail='Neutralize the active threats and keep Walter and Eli alive.';
    else{detail='Threats cleared. Wait for Walter, Eli and the worker to reach shelter safely.';knownTarget(ctx.spots.shelter,'Shelter')}
    break;
   case 'after':detail='Return to the shelter and speak with Walter and Eli about the attack.';knownTarget(ctx.spots.shelter,'Shelter');break;
   case 'tag':detail='Return to the workshop. Wait for Walter and Eli, then finish their station-marking explanation.';knownTarget(ctx.spots.walter,'Workshop');break;
   case 'cross':
    detail=s.dialogue?'Finish the far-bank marking discussion.':'Search the dam for the remaining communications pieces and examine the far-bank markings.';
    detail+=' Recovered: '+ctx.nearCount+'/4 near-bank, '+ctx.farCount+'/5 far-bank.';
    // Existing regional search ring only; no new plaque/token pins before discovery.
    break;
   case 'puzzle':
    if(ctx.nearCount+ctx.farCount<9)detail='Search the dam for the remaining communications pieces. Recovered: '+ctx.nearCount+'/4 near-bank, '+ctx.farCount+'/5 far-bank.';
    else if(s.terminal.result==='red')detail='The connection did not pass. Switch the terminal off and review the markings before retrying.';
    else detail='Use the recovered pieces at the communications terminal. Activate it when ready.';
    if(ctx.local==='terminal')knownTarget(ctx.spots.relay,'Discovered communications terminal');
    break;
   case 'ack':detail='Local test passed. Confirm two-way communications with both banks before leaving.';if(ctx.local==='terminal')knownTarget(ctx.spots.relay,'Communications terminal');break;
   case 'return':detail='Return to the near-bank forecourt and confirm supply readiness with Walter.';knownTarget(ctx.spots.forecourt,'Near-bank forecourt');break;
   case 'farewell':detail=s.carrier?'Finish the farewell with Walter and Eli before leaving to follow the Refuge lead.':'Speak with Walter and Eli before departing.';knownTarget(ctx.spots.forecourt,'Near-bank forecourt');break;
   case 'done':detail='Mission 19 complete. Return to Refuge to corroborate the medical transport lead. The next region is not loaded in this isolated rehearsal.';navigation='Refuge';break;
  }
  let direction=null;
  if(target){const dx=target[0]-s.pos.x,dy=target[1]-s.pos.y;
   if(Math.hypot(dx,dy)>2)direction=[Math.abs(dx)>1?(dx>0?'right':'left'):'',Math.abs(dy)>1?(dy>0?'up':'down'):''].filter(Boolean).join(' and ');
   else direction='nearby';
  }
  return {...result,detail,direction,target,navigation,failed:false};
 }
 return {view};
});
