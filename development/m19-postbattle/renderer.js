// Local CPU perspective projection of actual exported 3D meshes. No external dependencies.
function createPostbattleRenderer(asset,ctx){
 const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),mul=(a,k)=>a.map(x=>x*k),dot=(a,b)=>a.reduce((z,x,i)=>z+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>mul(a,1/(Math.hypot(...a)||1)),lerp=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t);
 const origin=asset.origin,room={x0:-8,x1:7,y0:-6,y1:5},near=.12,phases=new Map(),W=900,H=465;let orbit=0;
 const inside=p=>p.x>=origin[0]+room.x0+.30&&p.x<=origin[0]+room.x1-.30&&p.y>=origin[1]+room.y0+.30&&p.y<=origin[1]+room.y1-.30;
 const active=s=>s.stage==='after'&&inside(s.pos)&&!s.failed&&!s.completed;
 function reset(){orbit=0;phases.clear()}
 function turn(d){orbit=(orbit+d)%(2*Math.PI)}
 function cameraPlan(s,motion){
  const p=[s.pos.x-origin[0],s.pos.y-origin[1],0];let heading=motion.jack.heading||0;
  if(s.dialogue?.id==='postbattle'&&motion.jack.weight<.1)heading=Math.atan2(-.25-p[1],-.4-p[0]);
  const a=heading+Math.PI+orbit,eye=[p[0]+Math.cos(a)*3.6,p[1]+Math.sin(a)*3.6,2.05];
  function clamp(q){q[0]=Math.max(room.x0+.34,Math.min(room.x1-.34,q[0]));q[1]=Math.max(room.y0+.34,Math.min(room.y1-.34,q[1]));return q}
  clamp(eye);const target=clamp([p[0]+Math.cos(heading)*.8,p[1]+Math.sin(heading)*.8,1.07]);
  const forward=unit(sub(target,eye)),right=unit(cross(forward,[0,0,1])),up=unit(cross(right,forward));return {eye,target,forward,right,up,focal:W*.70};
 }
 function toCam(p,c){const v=sub(p,c.eye);return [dot(v,c.right),dot(v,c.up),dot(v,c.forward)]}
 function project(v,c){return [W/2+v[0]*c.focal/v[2],H/2-v[1]*c.focal/v[2]]}
 function clip(poly){let out=[];for(let i=0;i<poly.length;i++){let a=poly[i],b=poly[(i+1)%poly.length],aa=a[2]>=near,bb=b[2]>=near;if(aa)out.push(a);if(aa!==bb){let q=lerp(a,b,(near-a[2])/(b[2]-a[2]));q[2]=near;out.push(q)}}return out}
 function worldPoint(m,v){return [m[0]*v[0]+m[1]*v[1]+m[2]*v[2]+m[3],m[4]*v[0]+m[5]*v[1]+m[6]*v[2]+m[7],m[8]*v[0]+m[9]*v[1]+m[10]*v[2]+m[11]]}
 function tone(base,tri,center){const n=unit(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0]))),l=unit(sub([-.5,-.5,3.15],center));let k=.56+.44*Math.max(0,dot(n,l));return 'rgb('+base.map(v=>Math.round(Math.max(0,Math.min(255,Math.pow(Math.max(0,v*k),.65)*255)))).join(',')+')'}
 function meshTriangles(mesh,vertices,color,c,list){
  const cv=vertices.map(v=>toCam(v,c));
  for(let ind of mesh.t){const w=ind.map(i=>vertices[i]),v=ind.map(i=>cv[i]);if(v.every(a=>a[2]<near))continue;
   if(dot(cross(sub(w[1],w[0]),sub(w[2],w[0])),sub(c.eye,w[0]))<=0)continue;
   let poly=clip(v);if(poly.length<3)continue;let points=poly.map(v=>project(v,c));if(points.every(p=>p[0]<0)||points.every(p=>p[0]>W)||points.every(p=>p[1]<0)||points.every(p=>p[1]>H))continue;
   list.push({points,z:poly.reduce((z,v)=>z+v[2],0)/poly.length,color:tone(color,w,mul(add(add(w[0],w[1]),w[2]),1/3))})
  }
 }
 function paint(list){list.sort((a,b)=>b.z-a.z);for(let p of list){ctx.beginPath();ctx.moveTo(...p.points[0]);for(let i=1;i<p.points.length;i++)ctx.lineTo(...p.points[i]);ctx.closePath();ctx.fillStyle=p.color;ctx.fill();ctx.strokeStyle=p.color;ctx.lineWidth=.30;ctx.stroke()}}
 const tints={Walter:[.72,.75,.69],Eli:[.69,.80,.89],'Worker A':[.88,.73,.48]};
 function actor(c,state,time,speaker,cam,list,reduce){
  if(!inside({x:c.pos[0],y:c.pos[1]}))return false;
  let p=phases.get(c.name)||{last:c.pos,travel:0,weight:0,time},d=Math.hypot(c.pos[0]-p.last[0],c.pos[1]-p.last[1]),dt=Math.max(0,Math.min(.1,time-p.time));if(d>2)p.travel=0;else p.travel+=d;p.last=[...c.pos];p.time=time;
  let moving=c.name==='Jack'?(c.weight||0):(c.mode==='walk'?1:0);p.weight+=(moving-p.weight)*Math.min(1,dt*8);if(dt===0&&d>0)p.weight=moving;phases.set(c.name,p);
  let idx=Math.floor((p.travel/1.04%1)*25),walk=asset.walk[Math.max(0,Math.min(25,idx))],scale=c.name==='Eli'?.86:1,heading=c.heading||0;
  if(c.name==='Jack'&&state.dialogue?.id==='postbattle'&&moving<.1)heading=Math.atan2(-30.25-c.pos[1],-40.4-c.pos[0]);
  const a=heading-Math.PI/2,cs=Math.cos(a),sn=Math.sin(a),base=[c.pos[0]-origin[0],c.pos[1]-origin[1],0],talk=speaker===c.name&&p.weight<.1&&!reduce;
  for(let i=0;i<asset.body.length;i++){
   let mesh=asset.body[i],m=lerp(asset.idle[i],walk[i],p.weight),name=mesh.name;
   let vs=mesh.v.map(v=>{let q=worldPoint(m,v);
    if(p.weight<.1&&!reduce){
     if(/(?:arm|hand)\.R/.test(name)){let angle=talk?-.16-.14*Math.sin(time*4):0,y=q[1],z=q[2]-1.33;q[1]=y*Math.cos(angle)-z*Math.sin(angle);q[2]=1.33+y*Math.sin(angle)+z*Math.cos(angle)}
     // Small continuous upper-body displacement, no artificial stretching across the pelvis.
     q[2]+=.006*Math.sin(time*2+c.name.length*.4)*Math.max(0,Math.min(1,(q[2]-.95)/.25))
    }
    q=mul(q,scale);return add(base,[cs*q[0]-sn*q[1],sn*q[0]+cs*q[1],q[2]])
   });
   meshTriangles(mesh,vs,tints[c.name]?mesh.c.map((x,i)=>Math.min(1,x*.62+tints[c.name][i]*.38)):mesh.c,cam,list)
  }
  return {name:c.name,point:add(base,[0,0,1.79*scale])}
 }
 function render(s,motion,reduce=false){
  if(!active(s))return {active:false,triangles:0};
  const camera=cameraPlan(s,motion);ctx.fillStyle='#141b1e';ctx.fillRect(0,0,W,H);let rooms=[],bodies=[],labels=[];
  for(let m of asset.room)meshTriangles(m,m.v,m.c,camera,rooms);
  let speaker=(s.line||'').match(/^(Walter|Eli|Worker A|Jack)(?:\s*\([^)]*\))?:/)?.[1]||null;
  let all=[{...motion.jack,name:'Jack',pos:[s.pos.x,s.pos.y]},...Object.values(motion.actors).filter(c=>['Walter','Eli','Worker A'].includes(c.name))];
  for(let a of all){let label=actor(a,s,motion.time,speaker,camera,bodies,reduce);if(label)labels.push(label)}
  paint(rooms);paint(bodies); // approximated painter occlusion within the convex room shell
  ctx.font='13px system-ui';ctx.textAlign='center';let boxes=[];
  for(let k of labels){const v=toCam(k.point,camera);if(v[2]<near)continue;let [x,y]=project(v,camera);if(x<0||x>W||y<0||y>H)continue;let text=k.name+(k.name==='Jack'?' (rig)':' (proxy)'),w=(ctx.measureText(text)?.width||70)+12;let bx=Math.max(2,Math.min(W-w-2,x-w/2)),by=y-18;
   while(boxes.some(b=>!(bx+w<b[0]||bx>b[2]||by+19<b[1]||by>b[3])))by-=21;if(by<1)continue;boxes.push([bx,by,bx+w,by+19]);ctx.fillStyle='#101719dd';ctx.fillRect(bx,by,w,19);ctx.fillStyle=k.name===speaker?'#f7d39d':'#e1ebe7';ctx.fillText(text,bx+w/2,by+13)
  }
  return {active:true,triangles:rooms.length+bodies.length,roomTriangles:rooms.length,bodyTriangles:bodies.length,camera:{eye:camera.eye,target:camera.target},actors:labels.map(x=>x.name)};
 }
 return {active,reset,turn,render,cameraPlan,clip,toCam,project}
}
if(typeof module!=='undefined')module.exports={createPostbattleRenderer};
