// Renderer + opt-in zone ambience. No NPC decisions or action semantics are mutated.
function createZoneAudio(makeAudio,button){
 let enabled=false,hidden=false,tracks=null,epoch=0,volumes={water:0,machine:0};
 function stop(){if(tracks)for(const a of Object.values(tracks)){a.pause();a.volume=0}volumes={water:0,machine:0}}
 function label(text){if(button){button.textContent=text;button.setAttribute('aria-pressed',String(enabled))}}
 function play(){
  const run=++epoch;
  if(!tracks)tracks={water:makeAudio('water-wind.mp3'),machine:makeAudio('../m19-powerhouse/powerhouse-roomtone.mp3')};
  for(const a of Object.values(tracks)){a.loop=true;a.volume=0}
  Promise.all(Object.values(tracks).map(a=>Promise.resolve(a.play()))).catch(()=>{if(run===epoch){enabled=false;stop();label('Environment sound: unavailable')}})
 }
 function toggle(){enabled=!enabled;epoch++;if(enabled&&!hidden)play();else stop();label('Environment sound: '+(enabled?'on':'off'));return enabled}
 function visibility(v){hidden=v;epoch++;if(hidden)stop();else if(enabled)play()}
 function tick(mix,dt){if(!tracks||!enabled||hidden)return;for(let k of ['water','machine']){volumes[k]+=(mix[k]-volumes[k])*Math.min(1,Math.max(0,dt)*3);tracks[k].volume=Math.max(0,Math.min(1,volumes[k]))}}
 return {toggle,visibility,tick,state:()=>({enabled,hidden,...volumes})}
}
function drawLivingEnvironment(ctx,px,py,t,reduce){
 // Derived from candidate R15 reservoir downstream/upstream bounds; clipped by canvas and later room fills.
 for(let [lo,hi] of [[5,95],[-65,-5]]){
  ctx.fillStyle='#23464f';ctx.fillRect(px(0),py(hi),px(200)-px(0),py(lo)-py(hi));
  ctx.strokeStyle='#385e64';ctx.lineWidth=1;
  for(let y=lo+1;y<hi;y+=3)for(let x=0;x<200;x+=8){
   let i=px(x+(reduce?0:(t*.5+y*.2)%5));if(i<-40||i>940||py(y)<0||py(y)>465)continue;
   ctx.beginPath();ctx.moveTo(i,py(y));ctx.lineTo(i+28,py(y));ctx.stroke();
  }
 }
}
function drawFans(ctx,px,py,geometry,t,reduce){
 for(let o of geometry.collision_rects.filter(o=>o.id.startsWith('generating_housing_'))){
  let [a,b,c,d]=o.rect,x=px((a+c)/2),y=py((b+d)/2);
  if(x<-55||x>955||y<-55||y>520)continue;
  ctx.strokeStyle='#738285';ctx.lineWidth=2;ctx.beginPath();ctx.arc(x,y,19,0,Math.PI*2);ctx.stroke();
  ctx.strokeStyle='#909e9e';for(let i=0;i<4;i++){let angle=i*Math.PI/2+(reduce?0:t*2);ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+15*Math.cos(angle),y+15*Math.sin(angle));ctx.stroke()}
 }
}
function drawPresence(ctx,px,py,c,color,reduce){
 const x=px(c.pos[0]),y=py(c.pos[1]);if(x<-70||x>970||y<-25||y>490)return;
 const a=-c.heading,stretch=reduce?0:(c.mode==='walk'?Math.sin(c.phase||0)*3:0),breath=reduce?0:(c.breath||0)*.5,gesture=reduce?0:(c.gesture||0)*4;
 ctx.save();ctx.translate(x,y);ctx.rotate(a);
 ctx.fillStyle='#0d171b88';ctx.beginPath();ctx.ellipse(0,3,9,6,0,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle=color;ctx.lineWidth=3;ctx.lineCap='round';
 ctx.beginPath();ctx.moveTo(-2,2);ctx.lineTo(-5+stretch,5);ctx.moveTo(-2,-2);ctx.lineTo(-5-stretch,-5);ctx.stroke();
 ctx.fillStyle=color;ctx.beginPath();ctx.ellipse(0,0,6+breath,5,0,0,Math.PI*2);ctx.fill();
 ctx.beginPath();ctx.arc(5,0,3.3,0,Math.PI*2);ctx.fill();
 ctx.strokeStyle=color;ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(0,4);ctx.lineTo(4+gesture-stretch,7);ctx.moveTo(0,-4);ctx.lineTo(4-stretch,-7);ctx.stroke();ctx.restore();
 if(c.mode==='speak'){ctx.strokeStyle='#e7c994';ctx.lineWidth=1.4;ctx.beginPath();ctx.arc(x,y,13,0,Math.PI*2);ctx.stroke()}

}
function drawPresenceLabels(ctx,px,py,actors){
 const boxes=[];ctx.font='12px system-ui';ctx.textAlign='center';
 for(let c of actors){
  const x=px(c.pos[0]),y=py(c.pos[1]);if(x<0||x>900||y<0||y>465)continue;
  const w=(ctx.measureText(c.name)?.width||c.name.length*7)+10,h=17;
  let chosen=null;
  for(let [dx,dy] of [[0,-20],[0,19],[-50,-20],[50,-20],[-50,19],[50,19],[0,-40],[0,39]]){
   let bx=Math.max(3,Math.min(897-w,x+dx-w/2)),by=Math.max(3,Math.min(462-h,y+dy-h/2));const box=[bx,by,bx+w,by+h];
   if(!boxes.some(b=>!(box[2]+3<b[0]||box[0]-3>b[2]||box[3]+3<b[1]||box[1]-3>b[3]))){chosen=box;break}
  }
  if(!chosen)continue;boxes.push(chosen);let [a,b,d,e]=chosen,cx=(a+d)/2,cy=(b+e)/2;
  ctx.strokeStyle='#d7e0dc99';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(cx,cy);ctx.stroke();
  ctx.fillStyle='#101719dd';ctx.fillRect(a,b,d-a,e-b);ctx.fillStyle='#e9f0ed';ctx.fillText(c.name,cx,b+12);
 }
}
if(typeof module!=='undefined')module.exports={createZoneAudio,drawLivingEnvironment,drawFans,drawPresence,drawPresenceLabels};
