// Isolated cross-mission persistence contract. The production M7 safe-area
// arrival and conversation-complete events must come from authored gameplay.
const initial=()=>({version:1,met:false,safe:false,farewell:false});
function transition(state,event){
  const s={...state};
  if(event==='meet')s.met=true;
  if(event==='reachSafety'&&s.met)s.safe=true;
  if(event==='farewell'&&s.met&&s.safe)s.farewell=true;
  return s;
}
const canFinishM7=s=>s?.version===1&&s.met===true&&s.safe===true&&s.farewell===true;
const historyForM19=s=>canFinishM7(s)?'helped':s?.version===1&&s.met===true?'met':'unknown';
module.exports={initial,transition,canFinishM7,historyForM19};
