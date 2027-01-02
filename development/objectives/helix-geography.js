// R46: active designation over unchanged recovered atlas geometry.
(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.helixGeography=factory()})(globalThis,function(){
 const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 function resolve(g){
  const f=g?.facilityResolution,p=g?.atlas?.pins;
  if(!f||f.name!=='Helix'||f.anchor!=='Lab'||f.retiredAnchor!=='Helix'||f.siteZeroAnchor!=='Zero'||!f.soleResearchFacility||f.discoverAfter!=='E07'||!eq(f.position,[658,177])||!eq(f.retiredPosition,[706,131])||!eq(f.siteZeroPosition,[432,45])||!eq(f.frame,g.canvas)||!eq(p?.Lab?.slice(0,2),f.position)||!eq(p?.Helix?.slice(0,2),f.retiredPosition)||!eq(p?.Zero?.slice(0,2),f.siteZeroPosition)||!eq(g.coordinates?.Helix,f.position)||!eq(g.coordinates?.['Helix Campus'],f.position)||f.approachRoadVerified||f.worldCoordinatesVerified||!f.productionReleaseBlocked)throw Error('R46 facility designation mismatch');
  const a=g.facilityArrivalR50;
  if(!a||a.markerRole!=='arrival-approach'||a.name!==f.name||a.anchor!==f.anchor||a.baseFacilityResolutionRevision!==f.revision||!eq(a.arrivalPosition,f.position)||!eq(a.campusArtReferencePosition,f.retiredPosition)||a.campusReferenceIsActivePin||!a.sameInstallation||!a.soleResearchFacility||!a.siteZeroSeparate||a.discoverAfter!=='E07'||a.approachRoadVerified||a.physicalFootprintVerified||a.worldCoordinatesVerified||!a.productionReleaseBlocked)throw Error('R50 Helix arrival designation mismatch');
  return f;
 }
 function activePins(g,{authorReveal=false,e07Discovered=false}={}){
  const f=resolve(g),out={};for(const [k,v] of Object.entries(g.atlas.pins)){if(k===f.retiredAnchor||k===f.anchor&&!authorReveal&&!e07Discovered)continue;out[k]=k===f.anchor?[...f.position,19,f.name]:[...v]}return out;
 }
 function destination(g,e07Discovered){const f=resolve(g);return e07Discovered?{label:f.name,position:[...f.position],frame:[...f.frame]}:null}
 return {resolve,activePins,destination};
});
