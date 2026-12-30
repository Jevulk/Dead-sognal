// R20 render-only presentation, no authoring of new canonical locations or gameplay state.
function createPresence(g,walkable){
 const a=g.anchors,add=(v,x,y)=>[v[0]+x,v[1]+y],dist=(u,v)=>Math.hypot(u[0]-v[0],u[1]-v[1]);
 const workshop={Walter:add(a.workshop_bench,-.7,-.8),Eli:add(a.workshop_bench,.7,-.8)};
 const shelter={Walter:add(a.shelter,-.7,-.8),Eli:add(a.shelter,.7,-.8),'Worker A':add(a.shelter,-1,1)};
 const forecourt={Walter:add(a.farewell,-.7,-.8),Eli:add(a.farewell,.7,-.8),'Worker A':a.worker_A};
 const wB={home:a.worker_B,plaque:add(a.bank_B_plaque,.45,-.25),relay:add(a.relay_terminal,-.85,-1.05)};
 const room2=[[-33,-15],[-30,-15],[-30,-30],[-33,-30]];
 const paths={};
 function route(id,from,to,via){
  const pts=[from,...via,to];
  for(let i=1;i<pts.length;i++){let p=pts[i-1],q=pts[i],n=Math.ceil(dist(p,q)/.08);for(let j=0;j<=n;j++){let k=j/Math.max(n,1),x=p[0]+(q[0]-p[0])*k,y=p[1]+(q[1]-p[1])*k;if(!walkable(x,y))throw Error(id+' blocked '+x+','+y)}}
  paths[id]=pts;return pts;
 }
 for(let name of ['Walter','Eli']){
  route(name+'-shelter',workshop[name],shelter[name],room2);
  route(name+'-workshop',shelter[name],workshop[name],[...room2].reverse());
  route(name+'-forecourt',workshop[name],forecourt[name],[[-48,-15]]);
 }
 route('Worker A-shelter',a.worker_A,shelter['Worker A'],[[-48,-15],...room2]);
 route('Worker A-workshop',shelter['Worker A'],a.worker_A,[...room2].reverse().concat([[-48,-15]]));
 route('Worker B-plaque',wB.home,wB.plaque,[[224,-12],[215,-12]]);
 route('Worker B-relay',wB.plaque,wB.relay,[[216,-11.2],[221,-11.2]]);
 const names=['Walter','Eli','Worker A','Worker B'];
 let actors={},time=0,stage=null,scene=null,lastJack=null,jack={phase:0,weight:0,heading:0,speed:0,mode:'idle'},resyncs=0;
 function target(name,s){
  if(name==='Worker B'){if(s.stage==='cross'||s.dialogue?.id==='far')return wB.plaque;if(['puzzle','ack','return','farewell','done'].includes(s.stage))return wB.relay;return wB.home}
  if(['combat','after'].includes(s.stage))return shelter[name];
  if(['return','farewell','done'].includes(s.stage))return forecourt[name];
  return name==='Worker A'?a.worker_A:workshop[name];
 }
 function reset(s){time=0;stage=s.stage;scene=s.dialogue?.id||null;lastJack=[s.pos.x,s.pos.y];jack={phase:0,weight:0,heading:0,speed:0,mode:'idle'};resyncs=0;
  actors=Object.fromEntries(names.map((name,i)=>[name,{name,pos:[...target(name,s)],goal:[...target(name,s)],route:[],index:0,delay:0,speed:0,phase:i*.37,heading:0,mode:'idle',gesture:0,breath:0}]))
 }
 function transition(s){
  if(s.failed)return;
  for(let name of names){
   let c=actors[name],goal=target(name,s);if(dist(c.goal,goal)<.01)continue;
   let key;
   if(name==='Worker B')key=s.stage==='cross'?name+'-plaque':name+'-relay';
   else if(['combat','after'].includes(s.stage))key=name+'-shelter';
   else if(['return','farewell','done'].includes(s.stage))key=name==='Worker A'?null:name+'-forecourt';
   else key=name+'-workshop';
   let path=paths[key];
   // When a player skips faster than presentation travel, explicitly reconcile from old goal.
   // No gameplay or dialogue gate is added; route is visual-only.
   if(path&&dist(c.pos,path[0])>.02){c.pos=[...path[0]];resyncs++}
   if(!path&&dist(c.pos,goal)>.02){c.pos=[...goal];resyncs++}
   c.goal=[...goal];c.route=path?path.slice(1).map(p=>[...p]):[];c.index=0;c.delay=(name==='Eli'?.55:name==='Worker A'?1.1:0);
  }
 }
 const speaker=s=>{let raw=s.line||'';let m=raw.match(/^(Walter|Eli|Worker A|Worker B|Jack)(?:\s*\([^)]*\))?:/);return m?m[1]:null};
 function syncDialogue(s){
  const id=s.dialogue?.id||null;if(id===scene)return;scene=id;
  let required=id==='postbattle'?['Walter','Eli','Worker A']:id==='bench'?['Walter','Eli']:id==='far'||id==='ack'?['Worker B']:['supplies','farewell'].includes(id)?['Walter','Eli','Worker A']:[];
  for(let name of required){let c=actors[name];if(dist(c.pos,c.goal)>.02){c.pos=[...c.goal];c.route=[];c.index=0;c.speed=0;resyncs++}}
 }
 function tick(s,dt,contact=false){
  if(!stage)reset(s);if(s.failed){for(let c of Object.values(actors)){c.speed=0;c.mode='frozen'}jack.speed=0;jack.mode='frozen';return}
  dt=Math.max(0,Math.min(.10,Number.isFinite(dt)?dt:0));time+=dt;
  if(s.stage!==stage){transition(s);stage=s.stage}syncDialogue(s);
  const speaking=speaker(s);
  for(let c of Object.values(actors)){
   c.speed=0;
   if(c.delay>0)c.delay=Math.max(0,c.delay-dt);
   else if(c.index<c.route.length){
    let p=c.route[c.index],d=dist(c.pos,p),v=(['combat','after'].includes(s.stage)?2.1:1.25),step=dt*v;
    if(d>.00001){c.heading=Math.atan2(p[1]-c.pos[1],p[0]-c.pos[0]);c.speed=v}
    if(d<=step){c.pos=[...p];c.index++}else c.pos=[c.pos[0]+(p[0]-c.pos[0])*step/d,c.pos[1]+(p[1]-c.pos[1])*step/d];
   }
   const nearby=dist(c.pos,[s.pos.x,s.pos.y])<3;
   const talk=nearby&&s.dialogue&&speaking===c.name;
   const listen=nearby&&s.dialogue&&!talk;
   c.mode=c.speed>0?'walk':talk?'speak':listen?'listen':['combat','after'].includes(s.stage)&&c.name!=='Worker B'?'shelter':'idle';
   if((talk||listen)&&c.speed===0)c.heading=Math.atan2(s.pos.y-c.pos[1],s.pos.x-c.pos[0]);
   c.breath=.5+.5*Math.sin(time*2+c.phase);
   c.gesture=talk?.5+.5*Math.sin(time*4+c.phase):0;
   c.phase=(c.phase+dt*(c.speed>0?c.speed*4:.18))%(2*Math.PI);
  }
  const j=[s.pos.x,s.pos.y],d=dist(j,lastJack);if(d>.0001)jack.heading=Math.atan2(j[1]-lastJack[1],j[0]-lastJack[0]);
  jack.speed=dt>0?Math.min(4,d/dt):0;jack.weight+=(Math.min(1,jack.speed/1.3)-jack.weight)*Math.min(1,dt*9);
  jack.phase=(jack.phase+dt*jack.speed*4)%(2*Math.PI);lastJack=j;
  jack.mode=contact?'interact':jack.weight>.10?'walk':s.dialogue?'listen':'idle';
 }
 function snapshot(){return JSON.parse(JSON.stringify({actors,jack,time,resyncs}))}
 return {reset,tick,snapshot,paths}
}
function presenceMix(g,s){
 if(s.stage==='home'||s.failed||s.completed)return {water:0,machine:0};
 const x=s.pos.x,y=s.pos.y,inside=r=>x>=r[0]&&x<=r[2]&&y>=r[1]&&y<=r[3];
 const room=g.rooms.find(r=>['P','B','E2','H','D','DE','DV'].includes(r.id)&&inside(r.rect));
 if(room){let m={P:.50,B:.16,E2:.07,H:.20,D:.13,DE:.10,DV:.10}[room.id];return {water:room.id==='P'?.12:.045,machine:m}}
 return {water:x>=0&&x<=200?.60:.22,machine:.07};
}
if(typeof module!=='undefined')module.exports={createPresence,presenceMix};
