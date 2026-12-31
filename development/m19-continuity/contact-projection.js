/* R22i: fixture-only projection from R19 metadata. No skeletal playback. */
function createContactProjection(clips,verification){
 const sources=new Map(clips.clips.map(c=>[c.id,c])),checks=new Map(verification.results.map(c=>[c.clip,c]));
 if(sources.size!==29||checks.size!==29)throw Error('Incomplete R19 contact library');
 function bind(kind,p,s){
  const slot=p.slot,turn=s.turns[p.id]||0,old=s.cells.indexOf(p.id);
  const plain=kind==='power'||slot>=0&&slot<9&&turn===0&&(kind!=='place'||old<0&&!s.cells[slot]);
  const id=kind==='power'?'R19_POWER_'+(s.power?'off':'on'):['place','rotate','remove'].includes(kind)&&slot>=0&&slot<9?'R19_S'+String(slot+1).padStart(2,'0')+'_'+kind:null;
  const c=plain&&id?sources.get(id):null,v=c&&checks.get(id);
  if(c&&(!v||c.frames!==v.frames))throw Error('R19 clip evidence mismatch '+id);
  return {clip:c?.id||null,frames:c?.frames||null,actions:c?.actions||[],mode:c?'verified-source-reference':'technical-fallback',turn,old,slot,travelM:c&&kind!=='power'&&kind!=='rotate'?v.translation_m:null,rotationDegrees:c&&['power','rotate'].includes(kind)?v.rotation_degrees:null};
 }
 function sample(m,t,elapsed){
  const b=m.binding,phase=elapsed<t.grip?'approach':elapsed<t.commit?'contact':elapsed<t.end?'release':'complete';
  let k=Math.max(0,Math.min(1,(elapsed-t.grip)/(t.commit-t.grip)));k=k*k*(3-2*k);
  return {phase,progress:k,frame:b.frames===null?null:1+Math.min(1,Math.max(0,elapsed/t.end))*(b.frames-1),angle:b.turn*90+(m.kind==='rotate'?90*k:0),depth:m.kind==='place'?1-k:m.kind==='remove'?k:0};
 }
 return {bind,sample};
}
