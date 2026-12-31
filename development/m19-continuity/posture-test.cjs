const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const data=require('./skeletal-samples.json'),ref=require('./posture-refinement.json');
const create=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'skeletal-player.js'),'utf8')+'\ncreateSkeletalPlayer');
const base=create(data),player=create(data,ref),ui=data.body.indexOf('upper_arm.L')*6,li=data.body.indexOf('forearm.L')*6,pi=(data.body.length+data.hand.indexOf('palm.L'))*6;
let checks=0,frames=0,interpolated=0,peak=0,maxRegression=0,maxDisplacement=0,changed=new Set();
function ok(v,msg){assert.ok(v,msg);checks++}
const sub=(a,b)=>a.map((x,i)=>x-b[i]),dist=(a,b)=>Math.hypot(...sub(a,b)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),angle=(a,b)=>Math.acos(Math.max(-1,Math.min(1,dot(a,b)/Math.hypot(...a)/Math.hypot(...b))))*180/Math.PI;
const get=(p,i)=>p.slice(i,i+3);
function bend(p){return angle(sub(get(p,li+3),get(p,li)),sub(get(p,pi+3),get(p,pi)))}
function pointseg(p,a,b){let v=sub(b,a),q=Math.min(1,Math.max(0,dot(sub(p,a),v)/dot(v,v)));return dist(p,a.map((x,i)=>x+q*v[i]))}
function torso(p,e){return Math.min(...['spine','chest','neck'].map(n=>{let i=data.body.indexOf(n)*6;return pointseg(e,get(p,i),get(p,i+3))}))}
for(const [id,c] of Object.entries(data.clips)){
 const kind=id.includes('POWER')?'power':id.split('_').at(-1),t=kind==='power'?{grip:280,throwing:420,commit:560,end:800}:kind==='remove'?{grip:458,commit:1125,end:1500}:{grip:375,commit:1042,end:1500},m={kind,binding:{clip:id}};
 const knots=kind==='power'?[[0,1],[280,7],[420,10],[560,14],[800,20]]:kind==='remove'?[[0,1],[458,12],[1125,28],[1500,37]]:[[0,1],[375,10],[1042,26],[1500,37]];
 let prev=null,prevSource=null,prevOffset=null,lastSub=null,lastSubSource=null,lastSubOffset=null,sourceMax=0,refMax=0;
 for(let f=1;f<=c.frames;f+=.25){
  let i=knots.findIndex((v,i)=>i>0&&f<=v[1]);let [a,x]=knots[i-1],[z,y]=knots[i],ms=a+(z-a)*(f-x)/(y-x),old=base.sample(m,t,ms),now=player.sample(m,t,ms),o=old.coords,p=now.coords;
  ok(p.every(Number.isFinite),id);ok(p.every((x,j)=>j>=ui+3&&j<ui+6||j>=li&&j<li+3||x===o[j]),id+' only elbow changed');
  const e=get(p,ui+3),e0=get(o,ui+3),sh=get(p,ui),w=get(p,li+3);
  ok(dist(e,get(p,li))<1e-8,id+' attachment');
  ok(Math.abs(dist(sh,e)-dist(sh,e0))<1e-8&&Math.abs(dist(w,e)-dist(w,e0))<1e-8,id+' limb length');
  let change=dist(e,e0);maxDisplacement=Math.max(maxDisplacement,change);ok(change<=.131,id+' displacement');if(change>1e-6)changed.add(id);
  ok(torso(p,e)>=torso(o,e0)-.011&&torso(p,e)>=.079,id+' torso centerline');
  ok(Math.max(e[0],w[0])<=-.149,id+' fixture plane');
  let regression=bend(p)-bend(o);maxRegression=Math.max(maxRegression,regression);ok(regression<.3,id+' wrist regression');
  if(lastSub){ok(dist(e,lastSub)<=Math.max(.012,dist(e0,lastSubSource)+.006),id+" interpolated elbow step");ok(Math.abs(now.postureOffsetDegrees-lastSubOffset)<=5,id+" interpolated pole step")}lastSub=e;lastSubSource=e0;lastSubOffset=now.postureOffsetDegrees;
  if(Number.isInteger(f)){frames++;sourceMax=Math.max(sourceMax,bend(o));refMax=Math.max(refMax,bend(p));if(prev){ok(dist(e,prev)<=Math.max(.035,dist(e0,prevSource)+.012)+1e-8,id+' smooth step');ok(Math.abs(now.postureOffsetDegrees-prevOffset)<=10.000001,id+' smooth pole')}prev=e;prevSource=e0;prevOffset=now.postureOffsetDegrees;}else interpolated++;
 }
 peak=Math.max(peak,refMax);ok(Math.abs(sourceMax-ref.clips[id].baselineMaxBendDegrees)<1e-7,id+' source measurement');ok(Math.abs(refMax-ref.clips[id].refinedMaxBendDegrees)<1e-7,id+' candidate measurement');
}
ok(frames===1039&&changed.size===19,'coverage');
ok(ref.summary.alternativeCases===81&&ref.summary.alternativesPassed===0,'blind retarget screening');
for(const rows of Object.values(ref.alternativeStartScreen))for(const r of rows)ok(!r.passesBlindRetargetScreen&&(r.unreachableFrames>0||r.maxReachableWristBendDegrees>90),'fail closed');
console.log(JSON.stringify({checks,frames,interpolated,changedClips:changed.size,peak,maxRegression,maxDisplacement}));
if(process.argv.includes('--canvas')){
 const {createCanvas}=require('@napi-rs/canvas'),crypto=require('node:crypto'),canvas=createCanvas(520,245),ctx=canvas.getContext('2d'),m={kind:'rotate',binding:{clip:'R19_S05_rotate'}},t={grip:375,commit:1042,end:1500};
 const render=(p,ms)=>{p.draw(ctx,p.sample(m,t,ms),p.sample(m,t,0));return crypto.createHash('sha256').update(canvas.toBuffer('image/png')).digest('hex')};
 ok([375,700,1042].some(ms=>render(base,ms)!==render(player,ms)),'rendered refinement visible');ok(new Set([0,375,700,1042,1500].map(ms=>render(player,ms))).size===5,'motion changes');console.log('PASS native canvas reference comparison');
}
