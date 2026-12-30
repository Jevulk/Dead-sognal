// R22b candidate presentation trajectory. Existing local geometry, finite roster, no new art.
// Coordinates are local proxy metres; speed/timing are provisional and not actor-certified.
const GROUND_SPEED=5,DESTRUCTION_AT=39.2,ENCOUNTER_END=60;
const WARNING_AT=[.9,2.3,3.7,5.1,38.0];
const approachStarts=[204,210,216];
// Single-file candidate path through existing E3 opening into P, no spawn inside.
const groundPaths=roster.map((e,i)=>[[approachStarts[i],0],[0,0],[-1.5,0],[-1.5,-15],[-4.5,-15],[e.x,e.y]]);
function pathPosition(path,distance){
 let remaining=Math.max(0,distance);
 for(let i=1;i<path.length;i++){let a=path[i-1],b=path[i],len=Math.hypot(b[0]-a[0],b[1]-a[1]);if(remaining<len)return [a[0]+(b[0]-a[0])*remaining/len,a[1]+(b[1]-a[1])*remaining/len];remaining-=len}
 return path[path.length-1].slice();
}
function groundContact(i,t){return pathPosition(groundPaths[i],Math.max(0,t??0)*GROUND_SPEED)}
// Unarmed Observer is aerial reconnaissance; it leaves independently and is not an objective.
function observerContact(t){if(t>=55)return null;return t<DESTRUCTION_AT?[Math.max(20,206-t*5),3.2]:[20+(t-DESTRUCTION_AT)*8,3.2+(t-DESTRUCTION_AT)*2.5]}
