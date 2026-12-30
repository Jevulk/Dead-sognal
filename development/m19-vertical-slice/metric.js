// Candidate local actor blocking; all physical infrastructure derives from the existing geometry.
const ga=geometry.anchors,spots={entry:[-63,0],walter:ga.workshop_bench,shelter:ga.shelter,watcher:ga.watcher,relay:ga.relay_terminal,plaque:ga.bank_B_plaque,forecourt:ga.farewell,workerA:ga.worker_A,workerB:ga.worker_B};
// Existing three abstract gameplay proxies; candidate metric staging, not additional canon.
const roster=[{name:'Sentinel 1',x:-12,y:-16},{name:'Sentinel 2',x:-18,y:-22},{name:'Sentinel 3',x:-8,y:-24}];
const radius=geometry.player.radius,rects=geometry.rooms.map(r=>r.rect);
function metricWalkable(x,y){
 if(![[0,0],[radius,0],[-radius,0],[0,radius],[0,-radius]].every(([dx,dy])=>rects.some(([a,b,c,d])=>x+dx>=a&&x+dx<=c&&y+dy>=b&&y+dy<=d)))return false;
 if(geometry.collision_rects.some(o=>{let [a,b,c,d]=o.rect;return Math.hypot(Math.max(a-x,0,x-c),Math.max(b-y,0,y-d))<radius}))return false;
 return !geometry.walls.some(w=>{let a=w.axis==='x'?x:y,b=w.axis==='x'?y:x;return Math.hypot(a-w.fixed,Math.max(w.lo-b,0,b-w.hi))<radius+.08});
}
function metricExit(x,y){return Math.abs(y)<=4.2&&(x< -65.7||x>239.7)}
function metricNear(pos,p,legacy){
 const metre={12:1.4,13:1.3,30:2,35:3,45:3.5}[legacy]??2;
 const d=Math.hypot(pos.x-p[0],pos.y-p[1]);if(d>metre)return false;
 // Reject interactions through walls; target may be within a prop, so use wall-only ray.
 const n=Math.max(1,Math.ceil(d/.1));
 for(let i=0;i<=n;i++){let x=pos.x+(p[0]-pos.x)*i/n,y=pos.y+(p[1]-pos.y)*i/n;
 if(geometry.walls.some(w=>{let a=w.axis==='x'?x:y,b=w.axis==='x'?y:x;return Math.hypot(a-w.fixed,Math.max(w.lo-b,0,b-w.hi))<.08}))return false}
 return true;
}
