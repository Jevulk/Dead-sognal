// R33: isolated finite encounter and presentation-state rehearsal, not final combat or footage.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory();else root.m20Encounter=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const version='R33-encounter-v1',fail=m=>{throw Error(m)},copy=x=>JSON.parse(JSON.stringify(x));
 const draft=[
  'Claire (recording): Jack, if this reaches you… Emma is here with me. We’re both alive.',
  'Emma (recording): Dad. We’re still together.',
  'Claire (recording): Voss needs my work. I can’t tell you where we are. I hope you can see enough.'
 ];
 const reflection='Jack: Claire… Emma. That was a recording. I need to take that marking home and see what it means.';
 function initial(){return {version,history:[]}}
 function fresh(){return {phase:'idle',health:3,cover:[2,2,2],position:0,personnel:2,ordinary:1,hindered:[],hostileObserved:false,reversed:false,designatedDown:false,attackerFailed:false,recordingIndex:0,clue:false,gateOpen:true,breaker:false,responder:false}}
 function step(v,event){
  const s=copy(v);
  if(s.phase==='idle'){if(event!=='start')fail('Start the staged encounter only when playback is ready');s.phase='battle';s.gateOpen=false;s.hostileObserved=true;return s}
  if(s.phase==='battle'){
   if(event==='relocate'){const next=s.cover.map((n,i)=>({n,i})).filter(c=>c.i!==s.position&&c.n>0).sort((a,b)=>b.n-a.n||a.i-b.i)[0]?.i??-1;if(next<0)fail('No alternate intact cover remaining');s.position=next}
   else if(event==='resolve-personnel'){if(!s.personnel)fail('Ordinary personnel opposition already resolved');s.personnel--}
   else if(event==='resolve-ordinary'){if(!s.ordinary)fail('Ordinary machine opposition already resolved');s.ordinary--}
   else if(['hinder-attacker','hinder-designated-a','hinder-designated-b'].includes(event)){if(s.hindered.includes(event))fail('Disruption already recorded');s.hindered.push(event)}
   else if(event!=='hold')fail('Encounter action unavailable');
   if(s.cover[s.position]>0)s.cover[s.position]--;else s.health--;
   if(s.health<=0){s.phase='failed';return s}
   // Same already hostile attacker, reserved defeat of designated machines; no required low health.
   if(s.ordinary===0&&s.personnel===0){s.reversed=true;s.designatedDown=true;s.attackerFailed=true;s.phase='playback';s.recordingIndex=0}
   return s;
  }
  if(s.phase==='failed')fail('Retry the encounter from readiness');
  if(s.phase==='playback'){
   if(event==='skip-recording'||(event==='advance-recording'&&s.recordingIndex===draft.length-1)){s.recordingIndex=draft.length;s.clue=true;s.phase='reflection';return s}
   if(event==='advance-recording'){s.recordingIndex++;return s}fail('Recording is playing; finish or use the accessible skip')
  }
  if(s.phase==='reflection'&&event==='reflect'){s.phase='breaker';return s}
  if(s.phase==='breaker'&&event==='breaker-clear'){s.breaker=true;s.gateOpen=true;s.phase='responder';return s}
  if(s.phase==='responder'&&event==='responder-aid'){s.responder=true;s.phase='complete';return s}
  fail('Finish the current encounter or presentation step first');
 }
 function replay(r){if(!r||Object.keys(r).sort().join(',')!=='history,version'||r.version!==version||!Array.isArray(r.history)||r.history.length>40)fail('Encounter rehearsal checkpoint invalid');let s=fresh();for(const e of r.history)s=step(s,e);return s}
 function advance(r,event){const s=replay(r);if(event==='retry'){if(s.phase!=='failed')fail('Retry unavailable');return {version,history:['start']}}step(s,event);return {version,history:[...r.history,event]}}
 function view(r){
  const s=replay(r),objectives={idle:'Survive the Refuge encounter',battle:'Survive the Refuge encounter',failed:'Retry the Refuge encounter',playback:'Review Claire’s recording',reflection:'Reflect on the recording',breaker:'Wait for the route to be cleared',responder:'Receive HAVEN assistance',complete:'Return to the Mercer residence with the recorded clue'};
  const events=s.phase==='idle'?['start']:s.phase==='battle'?[...(s.personnel?['resolve-personnel']:[]),...(s.ordinary?['resolve-ordinary']:[]),...['hinder-attacker','hinder-designated-a','hinder-designated-b'].filter(x=>!s.hindered.includes(x)),...(s.cover.some((n,i)=>n>0&&i!==s.position)?['relocate']:[]),'hold']:s.phase==='failed'?['retry']:s.phase==='playback'?['advance-recording','skip-recording']:s.phase==='reflection'?['reflect']:s.phase==='breaker'?['breaker-clear']:s.phase==='responder'?['responder-aid']:[];
  return {...s,objective:objectives[s.phase],events,started:s.phase!=='idle',complete:s.phase==='complete',committed:s.phase!=='idle'&&s.phase!=='complete',line:s.phase==='playback'?draft[s.recordingIndex]:s.phase==='reflection'?reflection:null,storyClue:s.clue?'Working footage clue: dated survival, Voss program and unidentified laboratory marking. Address, current condition and physical delivery medium not established. Separate from the medical transport evidence.':null,facility:null,liveContact:false,knownSabotageCause:false};
 }
 return {initial,validate:r=>{replay(r);return r},advance,view};
});
