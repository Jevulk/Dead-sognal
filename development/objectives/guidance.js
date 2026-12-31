// Shared read-only objective projection. Gameplay owns transitions/checkpoints;
// this module never grants success, moves the player, or reveals future content.
(function(root,factory){if(typeof module!=='undefined'&&module.exports)module.exports=factory;else root.createObjectiveGuidance=factory})(typeof globalThis!=='undefined'?globalThis:this,function createObjectiveGuidance(data){
 const by=new Map(data.nodes.map(n=>[n.id,n]));
 if(by.size!==data.nodes.length)throw Error('Duplicate objective ID');
 function publicNode(n,known){
  if(!n||!n.text)return null;
  const anchor=n.marker?.anchor,visible=anchor&&known.has(anchor);
  return {id:n.id,mission:n.mission,text:n.text,anchor:visible?anchor:null,markerPolicy:visible?n.marker.visibility:null};
 }
 function present({active,completed=[],knownAnchors=[],acceptedSides=[],selectedSide=null,cinematic=false}){
  const known=new Set(knownAnchors),n=by.get(active);
  if(!n||n.mode==='optional')throw Error('Invalid main objective');
  const past=[],seen=new Set();let predecessor=n.activationAfter;
  while(predecessor&&!seen.has(predecessor)){seen.add(predecessor);const p=by.get(predecessor);if(!p)throw Error('Broken predecessor');predecessor=p.activationAfter}
  for(const id of completed){const p=by.get(id);if(seen.has(id)&&p?.text&&!past.some(x=>x.id===id))past.push({id,text:p.text,mission:p.mission})}
  const optional=by.get(selectedSide);
  const side=optional?.mode==='optional'&&acceptedSides.includes(selectedSide)&&optional.mission<=n.mission?publicNode(optional,known):null;
  const hide=cinematic||n.mode==='cinematic'||!n.text;
  return {main:hide?null:publicNode(n,known),side:hide?null:side,completed:past,tracking:'main_pinned',transition:hide};
 }
 return {present};
});
