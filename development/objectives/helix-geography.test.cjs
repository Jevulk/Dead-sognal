const assert=require('node:assert/strict'),g=require('../ashford_geography.json'),h=require('./helix-geography.js');
assert.equal(h.resolve(g).name,'Helix');
assert(!h.activePins(g).Lab);assert(!h.activePins(g).Helix);
assert(!h.activePins(g,{authorReveal:true}).Helix);
for(const options of [{authorReveal:true},{e07Discovered:true}]){
 const p=h.activePins(g,options);assert.deepEqual(p.Lab,[658,177,19,'Helix']);assert.deepEqual(p.Zero.slice(0,2),[432,45]);assert(!p.Helix);
}
assert.equal(h.destination(g,false),null);
assert.deepEqual(h.destination(g,true),{label:'Helix',position:[658,177],frame:[780,520]});
for(const [k,v] of [['name','Lab'],['anchor','Helix'],['retiredAnchor','Lab'],['siteZeroAnchor','Lab'],['soleResearchFacility',false],['discoverAfter','E06'],['approachRoadVerified',true],['worldCoordinatesVerified',true],['productionReleaseBlocked',false]]){
 const bad=structuredClone(g);bad.facilityResolution[k]=v;assert.throws(()=>h.activePins(bad));
}
console.log('R46 map designation, disclosure and 9 negative controls passed');

for(const [k,v] of [['markerRole','building'],['arrivalPosition',[706,131]],['campusReferenceIsActivePin',true],['sameInstallation',false],['siteZeroSeparate',false],['discoverAfter','E06'],['approachRoadVerified',true],['physicalFootprintVerified',true],['productionReleaseBlocked',false]]){const bad=structuredClone(g);bad.facilityArrivalR50[k]=v;assert.throws(()=>h.activePins(bad));}
console.log('R50 arrival semantics: nine negative controls passed');
