// One policy for the private planning atlas and player-facing map rehearsal.
// Uses existing atlas pixels, never local world coordinates or unapproved pins.
(function(root){
'use strict';
function fromGeography(g){
 const o=g?.objectiveOverlays?.['M19-REPAIR-COMMS'],p=g?.atlas?.pins?.[o?.atlasAnchorKey],f=g?.canvas;
 if(!o||o.id!=='M19-REPAIR-COMMS'||o.atlasAnchorKey!=='Dam'||!p||!Array.isArray(f)||f.length!==2||f[0]!==780||f[1]!==520||g.atlas.canvas?.join()!==f.join()||o.frame?.join()!==f.join()||o.anchor?.join()!==p.slice(0,2).join()||g.coordinates?.['Hawthorne Dam']?.join()!==o.anchor.join()||!Number.isFinite(o.radius_px)||o.radius_px<=0||o.radius_px>Math.min(...f)/2||o.anchor.some((x,i)=>!Number.isFinite(x)||x-o.radius_px<0||x+o.radius_px>f[i]))throw Error('Invalid shared M19 overlay');
 return Object.freeze({id:o.id,title:o.title,anchor:Object.freeze(p.slice(0,2)),frame:Object.freeze(f.slice()),radius:o.radius_px});
}
function stateFor(model,s,view){
 const active=s?.committed===true&&s.tag===true&&s.repair===true&&!s.link&&!s.failed&&!s.completed;
 const discovered=s?.committed===true||s?.completed===true;
 // In this isolated M19 view only the dam vicinity is known; not a full campaign knowledge implementation.
 const [x,y]=model.anchor,[w,h]=model.frame,r=model.radius;
 return {regional:active?'search':'hidden',left:100*x/w,top:100*y/h,width:200*r/w,height:200*r/h,
  local:active&&s.farTag===true&&['puzzle','ack'].includes(s.stage)?'terminal':active?'search':'hidden',
  clip:view==='player'?(discovered?'ellipse('+100*(r+14)/w+'% '+100*(r+14)/h+'% at '+100*x/w+'% '+100*y/h+'%)':'inset(50%)'):'none',
  artworkVisible:view!=='player'||discovered};
}
function reviewState(phase){
 if(phase==='repair')return {committed:true,tag:true,repair:true,stage:'cross'};
 if(phase==='acknowledged')return {committed:true,tag:true,repair:false,link:true,stage:'return'};
 return {committed:true,tag:false,repair:false,stage:'combat'};
}
const api={fromGeography,stateFor,reviewState};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.M19ObjectiveMap=api;
})(typeof globalThis!=='undefined'?globalThis:this);
