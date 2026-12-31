const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const data=require('./skeletal-samples.json'),create=vm.runInNewContext(fs.readFileSync(path.join(__dirname,'skeletal-player.js'),'utf8')+'\ncreateSkeletalPlayer'),player=create(data);
let count=0,frames=0,wristMax=0,footMax=0,seatError=0;const ok=(v,msg)=>{assert.ok(v,msg);count++};const dist=(a,b)=>Math.hypot(...a.map((x,i)=>x-b[i]));const b=data.body.length,h=data.hand.length;
function end(a,i,tail=false){return a.slice(i*6+(tail?3:0),i*6+(tail?6:3))}
for(const [id,clip] of Object.entries(data.clips)){
 const kind=id.includes('POWER')?'power':id.split('_').at(-1),t=kind==='power'?{grip:280,throwing:420,commit:560,end:800}:kind==='remove'?{grip:458,commit:1125,end:1500}:{grip:375,commit:1042,end:1500},m={kind,binding:{clip:id}};
 const knots=kind==='power'?[[0,1],[280,7],[420,10],[560,14],[800,20]]:kind==='remove'?[[0,1],[458,12],[1125,28],[1500,37]]:[[0,1],[375,10],[1042,26],[1500,37]];
 const initial=player.sample(m,t,0).coords;let last;
 for(let f=1;f<=clip.frames;f++){
  let i=knots.findIndex((v,i)=>i>0&&f<=v[1]);let [a,x]=knots[i-1],[z,y]=knots[i],ms=a+(z-a)*(f-x)/(y-x);
  const s=player.sample(m,t,ms);ok(Math.abs(s.frame-f)<1e-9,id);ok(s.coords.length===data.stride&&s.coords.every(Number.isFinite),id);
  const wrist=dist(end(s.coords,data.body.indexOf('forearm.L'),true),end(s.coords,b+data.hand.indexOf('palm.L')));
  wristMax=Math.max(wristMax,wrist);ok(wrist<.00025,id+' wrist');
  for(const name of ['foot.L','foot.R']){const n=data.body.indexOf(name),drift=dist(end(s.coords,n),end(initial,n));footMax=Math.max(footMax,drift);ok(drift<.00025,id+' foot')}
  last=s.coords;frames++;
 }
 let d=dist(end(initial,b+h),end(last,b+h));if(kind==='place'||kind==='remove'){seatError=Math.max(seatError,Math.abs(d-.1));ok(Math.abs(d-.1)<.0003,id+' travel')}else ok(d<.0003,id+' stationary center');
}
ok(frames===1039,'frame count');ok(player.sample({kind:'rotate',binding:{clip:null}},{},0)===null,'fallback');
console.log(JSON.stringify({assertions:count,frames,wristMax,footMax,seatError}));
if(process.argv.includes('--canvas')){
 const {createCanvas}=require('@napi-rs/canvas'),crypto=require('node:crypto'),canvas=createCanvas(520,245),ctx=canvas.getContext('2d'),m={kind:'rotate',binding:{clip:'R19_S05_rotate'}},t={grip:375,commit:1042,end:1500};
 const hashes=[0,375,700,1042,1500].map(ms=>{player.draw(ctx,player.sample(m,t,ms),player.sample(m,t,0));return crypto.createHash('sha256').update(canvas.toBuffer('image/png')).digest('hex')});
 assert.equal(new Set(hashes).size,5);console.log('PASS 5 distinct native canvas frames');
}
