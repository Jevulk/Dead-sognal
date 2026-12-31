// Fictional local candidate only. Reuse exact runtime walkability, never edit canonical geometry.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
const source=JSON.parse(html.match(/const geometry=(\{[^\n]+\});/)[1]);
const physical=require('../m19-physical/geometry.json'),overlay=require('../m19-powerhouse/candidate.json'),layout=require('../m19-scale/layout.json');
assert.deepEqual(source.rooms,physical.rooms);assert.deepEqual(source.walls,physical.walls);
assert.deepEqual(source.anchors,physical.anchors);assert.deepEqual(source.props,physical.props);
assert.deepEqual(source.openings,physical.openings);
assert.deepEqual(source.collision_rects.filter(x=>!overlay.footprints.some(p=>p.id===x.id)),physical.collision_rects);
for(const p of overlay.footprints)assert.deepEqual(source.collision_rects.find(o=>o.id===p.id).rect,p.rect);
const exact=html.slice(html.indexOf('const radius=geometry.player.radius'),html.indexOf('// R22e2: existing collision-checked actor paths'));
assert(exact.includes('function metricWalkable')&&exact.includes('function metricNear'));
const a=source.anchors,points={entry:[-63,0],bench:a.workshop_bench,inspection:a.inspection_point,shelter:a.shelter,plaque:a.bank_B_plaque,relay:a.relay_terminal,farewell:a.farewell,workerB:a.worker_B,nearCrest:a.near_crest,farCrest:a.far_crest};
for(const p of source.props)points['token_'+p.id]=p.xy;
const names=Object.keys(points),step=.25,minX=-66,minY=-36,nx=1225,ny=169,N=nx*ny;
const xy=i=>[minX+(i%nx)*step,minY+Math.floor(i/nx)*step],index=(x,y)=>Math.round((y-minY)/step)*nx+Math.round((x-minX)/step);
const round=x=>Math.round(x*100)/100;
function variant(g,kind){
 const {metricWalkable:walk,metricNear:near}=new Function('geometry',exact+';return {metricWalkable,metricNear}')(g);
 const ok=new Uint8Array(N);let nodes=0;
 for(let i=0;i<N;i++){let [x,y]=xy(i);if(walk(x,y)){ok[i]=1;nodes++}}
 const edge=new Uint8Array(N),dirs=[[1,0],[-1,0],[0,1],[0,-1],[1,1],[1,-1],[-1,1],[-1,-1]];
 for(let i=0;i<N;i++)if(ok[i]){
  let [x,y]=xy(i),ix=i%nx,iy=Math.floor(i/nx);
  dirs.forEach(([dx,dy],k)=>{if(ix+dx<0||ix+dx>=nx||iy+dy<0||iy+dy>=ny)return;let j=i+dx+dy*nx;
   if(ok[j]&&[.25,.5,.75].every(f=>walk(x+dx*step*f,y+dy*step*f)))edge[i]|=1<<k;});
 }
 const mapped={};for(const [name,p] of Object.entries(points)){
  assert(walk(...p),kind+' anchor '+name);let i=index(...p),q=xy(i);
  assert(ok[i]&&[.25,.5,.75].every(f=>walk(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f)),kind+' grid link '+name);
  mapped[name]={i,offset:Math.hypot(p[0]-q[0],p[1]-q[1])};
 }
 const dist={};let reachable=0;
 for(const name of names){
  const D=new Float64Array(N);D.fill(Infinity);const Q=[];const push=(i,d)=>{let k=Q.length;Q.push([i,d]);while(k){let p=(k-1)>>1;if(Q[p][1]<=d)break;Q[k]=Q[p];k=p}Q[k]=[i,d]};
  const pop=()=>{let top=Q[0],v=Q.pop();if(Q.length){let k=0;while(k*2+1<Q.length){let j=k*2+1;if(j+1<Q.length&&Q[j+1][1]<Q[j][1])j++;if(Q[j][1]>=v[1])break;Q[k]=Q[j];k=j}Q[k]=v}return top};
  D[mapped[name].i]=0;push(mapped[name].i,0);let visited=0;
  while(Q.length){let [i,d]=pop();if(d!==D[i])continue;visited++;
   for(let k=0;k<8;k++)if(edge[i]&(1<<k)){let [dx,dy]=dirs[k],j=i+dx+dy*nx,v=d+step*(k<4?1:Math.SQRT2);if(v<D[j]){D[j]=v;push(j,v)}}}
  if(name==='entry')reachable=visited;
  dist[name]={};for(let n of names){assert(Number.isFinite(D[mapped[n].i]),kind+' unreachable '+name+' '+n);dist[name][n]=n===name?0:D[mapped[n].i]+mapped[name].offset+mapped[n].offset;}
 }
 for(let x of names)for(let y of names)assert(Math.abs(dist[x][y]-dist[y][x])<1e-6);
 for(let p of source.props)assert(near({x:p.xy[0],y:p.xy[1]},p.xy,12),kind+' pickup range '+p.id);
 assert(near({x:a.relay_terminal[0],y:a.relay_terminal[1]},a.relay_terminal,13));
 const sum=route=>route.slice(1).reduce((v,n,i)=>v+dist[route[i]][n],0);
 // Exhaustive small-set ordering for minimum navigation comparison, never shown in player UI.
 function best(start,items,end){if(!items.length)return dist[start][end];return Math.min(...items.map((n,i)=>dist[start][n]+best(n,items.filter((_,k)=>k!==i),end)))}
 const nearTokens=source.props.filter(x=>x.xy[0]<0).map(x=>'token_'+x.id),farTokens=source.props.filter(x=>x.xy[0]>=0).map(x=>'token_'+x.id);
 const spine=['entry','bench','shelter','bench','plaque','relay','farewell'],authored=['entry','bench','inspection','shelter','bench','plaque','relay','farewell'];
 const pickup=dist.entry.bench+dist.bench.shelter+dist.shelter.bench+best('bench',nearTokens,'plaque')+best('plaque',farTokens,'relay')+dist.relay.farewell;
 return {kind,grid_nodes:nodes,entry_reachable_nodes:reachable,verified_anchors:names.length,all_pair_reachable:true,near_tokens:nearTokens.length,far_tokens:farTokens.length,legs_m:Object.fromEntries(authored.slice(1).map((n,i)=>[authored[i]+'_to_'+n,round(dist[authored[i]][n])])),current_spine_m:round(sum(spine)),authored_inspection_spine_m:round(sum(authored)),pickup_route_m:round(pickup),pickup_plus_inspection_m:round(pickup+dist.bench.inspection+dist.inspection.shelter-dist.bench.shelter),window_minutes_at_walk_1_4:round(pickup/1.4/60),window_minutes_at_brisk_2_4:round(pickup/2.4/60),crest_crossing_m:round(dist.nearCrest.farCrest)};
}
const baseline=variant(source,'unchanged candidate E1');
const alternate=JSON.parse(JSON.stringify(source)),opening=layout.opening_candidates.I5;
assert.equal(opening.status,'new candidate opening, not approved; if rejected reroute via E1');
const idx=alternate.walls.findIndex(w=>w.room==='H'&&w.axis==='y'&&w.fixed===opening.at[1]);
assert(idx>=0);let w=alternate.walls[idx],half=opening.clear_width/2;
alternate.walls.splice(idx,1,{...w,hi:opening.at[0]-half},{...w,lo:opening.at[0]+half});
const i5=variant(alternate,'hypothetical I5 only; not implemented');
assert.deepEqual(source.walls,physical.walls);assert.equal(baseline.crest_crossing_m,200);
let result={status:'candidate navigation audit only; no canonical geometry change',sample_spacing_m:step,player_radius_m:source.player.radius,baseline,i5,delta_m:{current_spine:round(baseline.current_spine_m-i5.current_spine_m),authored_inspection:round(baseline.authored_inspection_spine_m-i5.authored_inspection_spine_m),pickup:round(baseline.pickup_route_m-i5.pickup_route_m),pickup_plus_inspection:round(baseline.pickup_plus_inspection_m-i5.pickup_plus_inspection_m)},limits:'Grid-sampled shortest paths between exact interaction anchors with intermediate collision samples. Not measured human gameplay, continuous optimum, actor spacing, production doors, sightlines or camera. Excludes engagement, dialogue, clue search, puzzles, regional travel, optional exploration and animation speed tuning. I5 simulated solely in memory.'};
console.log(JSON.stringify(result,null,2));
