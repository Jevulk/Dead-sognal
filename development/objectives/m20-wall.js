// R34: paper deduction fixture. Sample marks, fragments and candidates are not recovered production evidence.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory();else root.m20Wall=factory()})(typeof globalThis!=='undefined'?globalThis:this,function(){
 const version='R34-wall-v1',copy=x=>JSON.parse(JSON.stringify(x)),fail=m=>{throw Error(m)};
 const steps=24,recordIds=['freight-a','freight-b','freight-c'],registerIds=['switch','bridge','spur'],branchIds=['A','B','C'];
 function initial(){return {version,step:0,phase:'freight',freight:null,turn:0,registration:null,branch:null,feedback:null}}
 function validate(s){
  if(!s||Object.keys(s).sort().join(',')!=='branch,feedback,freight,phase,registration,step,turn,version'||s.version!==version||!Number.isInteger(s.step)||s.step<0||s.step>steps||!['freight','align','trace','solved'].includes(s.phase)||!Number.isInteger(s.turn)||s.turn<0||s.turn>3||!(s.freight===null||recordIds.includes(s.freight))||!(s.registration===null||registerIds.includes(s.registration))||!(s.branch===null||branchIds.includes(s.branch))||![null,'mark-mismatch','freight-matched','alignment-mismatch','aligned','branch-mismatch','solved'].includes(s.feedback))fail('Evidence-wall rehearsal checkpoint invalid');
  if(s.phase!=='freight'&&s.freight!=='freight-b'||['trace','solved'].includes(s.phase)&&(s.turn!==1||s.registration!=='bridge')||s.phase==='solved'&&s.branch!=='B'||s.phase==='solved'&&s.step!==steps||s.phase==='freight'&&(s.turn!==0||s.registration!==null||s.branch!==null)||s.phase==='align'&&s.branch!==null)fail('Evidence-wall prerequisites invalid');return s
 }
 function move(s,d){validate(s);if(s.phase==='solved')fail('Rescue objective already launched');if(![1,-1].includes(d))fail('Invalid home movement');return {...s,step:Math.max(0,Math.min(steps,s.step+d))}}
 function act(s,event,value){validate(s);if(s.step!==steps||s.phase==='solved')fail('Reach the evidence wall before manipulating it');const n=copy(s);
  if(s.phase==='freight'&&event==='freight'&&recordIds.includes(value)){n.freight=value;n.feedback=value==='freight-b'?'freight-matched':'mark-mismatch';if(value==='freight-b')n.phase='align'}
  else if(s.phase==='align'&&event==='rotate'&&[1,-1].includes(value)){n.turn=(n.turn+value+4)%4;n.feedback=null}
  else if(s.phase==='align'&&event==='register'&&registerIds.includes(value)){n.registration=value;n.feedback=null}
  else if(s.phase==='align'&&event==='compare'){if(s.registration===null)fail('Choose a matching survey registration');if(s.turn===1&&s.registration==='bridge'){n.phase='trace';n.feedback='aligned'}else n.feedback='alignment-mismatch'}
  else if(s.phase==='trace'&&event==='trace'&&branchIds.includes(value)){n.branch=value;n.feedback=value==='B'?'solved':'branch-mismatch';if(value==='B')n.phase='solved'}
  else fail('Complete the current evidence operation first');return validate(n)
 }
 const lines={'mark-mismatch':'No, I don’t think that’s right.','freight-matched':'There it is. Same marking on Claire’s recording and this freight record.','alignment-mismatch':'No… the survey doesn’t line up.','aligned':'That bend matches. Now, where does this branch go?','branch-mismatch':'No, that doesn’t follow the same route.','solved':'That’s where it leads. I need to get there.'};
 function view(s){validate(s);const objectives={freight:'Match the recorded laboratory marking to the freight record',align:'Align the freight route and utility survey',trace:'Trace the matching service branch',solved:'Mission 21 — Bring Them Home'};return {...copy(s),steps,atHome:s.step===steps,solved:s.phase==='solved',objective:s.step!==steps?'Return to the Mercer residence with the recorded clue':objectives[s.phase],jackLine:s.step===steps?(lines[s.feedback]??(s.phase==='freight'?'Alright. What was that marking Claire showed me?':s.phase==='align'?'Let’s see how these fit together.':'Follow the service route.')):null,fixtureOnly:true}}
 return {initial,validate,move,act,view};
});
