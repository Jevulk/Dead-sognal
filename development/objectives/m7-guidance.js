// Map actual encounter phases to objective IDs and source-based local directions.
// This is an integration adapter, not a parallel mission progression state.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory;else root.createM7Guidance=factory})(typeof globalThis!=='undefined'?globalThis:this,function createM7Guidance(presenter){
 const ids={approach:'M07-O06',meeting:'M07-O07',escort:'M07-O08',farewell:'M07-O09',free:'M07-O10',restTalk:'M07-O11',rest:'M07-O12',dawn:'M07-O13',complete:'M08-O01'};
 const ordered=Object.values(ids);
 function view(s,layout){
  const active=ids[s.phase];if(!active)throw Error('Unknown encounter phase');
  const completed=ordered.slice(0,ordered.indexOf(active));
  const result=presenter.present({active,completed,knownAnchors:['Shelter'],cinematic:s.phase==='rest'});
  let target=null,detail='';
  switch(s.phase){
   case 'approach':target=[(layout.approach[0]+layout.approach[2])/2,6];detail='Walk to the open loading door. The conversation starts when Jack is within range of both people.';break;
   case 'meeting':detail='Finish the conversation to begin escorting them.';break;
   case 'escort':target=s.jack.x<10?[10,6]:[13.7,6];detail=s.jack.x<10?'Lead them through the open loading door. Stay close so they can follow.':'Wait for both people to reach the sheltered area.';break;
   case 'farewell':detail='Complete the conversation after both have reached safety.';break;
   case 'free':target=layout.rest;detail='You may explore locally. Return to the open loading door whenever you are ready to continue the main story.';break;
   case 'restTalk':detail='Complete the conversation with the recovery crew.';break;
   case 'rest':detail='Overnight recovery transition. Main objective resumes at dawn; the isolated rehearsal uses its explicit transition control.';break;
   case 'dawn':detail='Confirm the crew has exposed the service door and complete the dawn handoff.';break;
   case 'complete':detail='Mission 8 is the next main-story objective. Its south service door level is not loaded in this isolated rehearsal.';break;
  }
  if(!result.main)target=null;
  // If a straight route crosses the provisional wall outside its doorway,
  // guide to the near-side doorway first; never draw a route through the wall.
  let routeTarget=target;
  if(target&&((s.jack.x<9&&target[0]>9)||(s.jack.x>9&&target[0]<9))){
   const dx=target[0]-s.jack.x,atX=x=>s.jack.y+(target[1]-s.jack.y)*(x-s.jack.x)/dx;
   const samples=[8.62,9,9.38].filter(x=>x>=Math.min(s.jack.x,target[0])&&x<=Math.max(s.jack.x,target[0])).map(atX);
   if(samples.some(y=>y<4.3||y>7.7))routeTarget=[s.jack.x<9?8.35:9.65,6];
  }
  let direction=null;
  if(routeTarget){let dx=routeTarget[0]-s.jack.x,dy=routeTarget[1]-s.jack.y;if(Math.hypot(dx,dy)>.4)direction=[Math.abs(dx)>.4?(dx>0?'right':'left'):'',Math.abs(dy)>.4?(dy>0?'down':'up'):''].filter(Boolean).join(' and ');else direction='at the objective'}
  return {...result,target,routeTarget,detail,direction};
 }
 return {view};
});
