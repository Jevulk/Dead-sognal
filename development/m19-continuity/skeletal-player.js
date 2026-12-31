/* Actual sampled R19 bone endpoints. Reference playback only, not a skinned avatar. */
function createSkeletalPlayer(data,posture=null){
 const alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/',cache=new Map();
 function decode(id){
  if(cache.has(id))return cache.get(id);
  const c=data.clips[id];if(!c)return null;
  let bytes=[],v=0,n=0;for(const ch of c.samples){if(ch==='=')break;let k=alphabet.indexOf(ch);if(k<0)throw Error('Invalid sample');v=(v<<6)|k;n+=6;if(n>=8){n-=8;bytes.push((v>>n)&255);}}
  let at=0;function read(){let x=0,s=0,b;do{if(at>=bytes.length||s>28)throw Error('Truncated sample');b=bytes[at++];x+=(b&127)*2**s;s+=7}while(b&128);return x}
  let output=new Float64Array(c.frames*data.stride),prev=new Int32Array(data.stride),i=0;
  while(i<output.length){let z=read();if(z===0){let run=read();if(!run||i+run>output.length)throw Error('Invalid zero run');while(run--){output[i]=prev[i%data.stride]/data.units_per_meter;i++;}}else{let k=i%data.stride;prev[k]+=z%2?-(z+1)/2:z/2;output[i++]=prev[k]/data.units_per_meter;}}
  if(at!==bytes.length)throw Error('Trailing data');
  cache.set(id,output);return output;
 }
 function frameFor(m,t,ms){
  let c=data.clips[m.binding.clip];if(!c)return null;
  let knots=m.kind==='power'?[[0,1],[t.grip,7],[t.throwing,10],[t.commit,14],[t.end,20]]:m.kind==='remove'?[[0,1],[t.grip,12],[t.commit,28],[t.end,37]]:[[0,1],[t.grip,10],[t.commit,26],[t.end,37]];
  ms=Math.min(t.end,Math.max(0,ms));for(let i=1;i<knots.length;i++){let [b,y]=knots[i],[a,x]=knots[i-1];if(ms<=b)return x+(y-x)*(ms-a)/(b-a)}return c.frames;
 }
 function sample(m,t,ms){
  const id=m.binding.clip,f=frameFor(m,t,ms);if(f===null)return null;
  const a=decode(id),lo=Math.floor(f)-1,hi=Math.min(data.clips[id].frames-1,lo+1),k=f-1-lo;
  const coords=Array.from({length:data.stride},(_,i)=>a[lo*data.stride+i]*(1-k)+a[hi*data.stride+i]*k);
  const offsets=posture?.clips[id]?.offsetDegrees;
  if(offsets&&offsets.length!==data.clips[id].frames)throw Error('Posture sample count mismatch');
  let degrees=offsets?offsets[lo]*(1-k)+offsets[hi]*k:0;
  if(degrees){
   const u=data.body.indexOf('upper_arm.L')*6,l=data.body.indexOf('forearm.L')*6;
   const sh=coords.slice(u,u+3),el=coords.slice(u+3,u+6),wr=coords.slice(l+3,l+6),delta=wr.map((x,i)=>x-sh[i]),len=Math.hypot(...delta);
   if(len>1e-8){
    const axis=delta.map(x=>x/len),v=el.map((x,i)=>x-sh[i]),dot=v.reduce((a,x,i)=>a+x*axis[i],0),cross=[axis[1]*v[2]-axis[2]*v[1],axis[2]*v[0]-axis[0]*v[2],axis[0]*v[1]-axis[1]*v[0]];
    function elbow(deg){const t=deg*Math.PI/180,c=Math.cos(t),si=Math.sin(t);return v.map((x,i)=>sh[i]+x*c+cross[i]*si+axis[i]*dot*(1-c));}
    const palm=(data.body.length+data.hand.indexOf('palm.L'))*6,pd=coords.slice(palm+3,palm+6).map((x,i)=>x-coords[palm+i]);
    function bend(e){const f=wr.map((x,i)=>x-e[i]);return Math.acos(Math.max(-1,Math.min(1,f.reduce((a,x,i)=>a+x*pd[i],0)/Math.hypot(...f)/Math.hypot(...pd))))*180/Math.PI}
    const ceiling=bend(el)+.05+1e-9;
    // Guard subframe interpolation: scale the candidate toward the original elbow only if bend regresses.
    if(bend(elbow(degrees))>ceiling){let low=0,high=1;for(let i=0;i<24;i++){let mid=(low+high)/2;if(bend(elbow(degrees*mid))<=ceiling)low=mid;else high=mid;}degrees*=low;}
    const refined=elbow(degrees);
    // Same two endpoints; rotate only elbow about shoulder-to-wrist axis.
    for(let i=0;i<3;i++){coords[u+3+i]=refined[i];coords[l+i]=refined[i];}
   }
  }
  return {id,frame:f,coords,postureOffsetDegrees:degrees};
 }
 function draw(ctx,s,initial){
  const w=520,h=245,body=data.body.length,hand=data.hand.length,p=s.coords,anchor=initial.coords.slice((body+hand)*6,(body+hand)*6+3);
  ctx.clearRect(0,0,w,h);ctx.fillStyle='#18201d';ctx.fillRect(0,0,w,h);
  ctx.strokeStyle='#35463d';ctx.lineWidth=1;ctx.beginPath();ctx.moveTo(228,12);ctx.lineTo(228,233);ctx.stroke();
  ctx.fillStyle='#b9c9bd';ctx.font='12px system-ui';ctx.fillText('Body reference',12,18);ctx.fillText('Hand and fixture reference',240,18);
  function drawRange(start,end,project,scale){
   for(let i=start;i<end;i++){let j=i*6,a=project(p.slice(j,j+3)),b=project(p.slice(j+3,j+6));ctx.beginPath();ctx.moveTo(...a);ctx.lineTo(...b);ctx.strokeStyle=i>=body+hand?'#d8b16d':i>=body?'#d0baa1':'#9aada3';ctx.lineWidth=i>=body+hand?3:i>=body?2.4:4;ctx.lineCap='round';ctx.stroke();ctx.beginPath();ctx.arc(...a,scale,0,Math.PI*2);ctx.fillStyle=ctx.strokeStyle;ctx.fill()}
  }
  drawRange(0,body+hand+2,([x,y,z])=>[151+(x-.25*y)*102,223-z*105+y*8],1.7);
  ctx.save();ctx.beginPath();ctx.rect(231,23,289,218);ctx.clip();const close=([x,y,z])=>[375+((x-anchor[0])-.6*(y-anchor[1]))*570,117-((z-anchor[2])+.25*(y-anchor[1]))*570];for(const name of ['upper_arm.L','forearm.L']){let i=data.body.indexOf(name);drawRange(i,i+1,close,2)}drawRange(body,body+hand+2,close,2);ctx.restore();
 }
 return {sample,draw,frameFor};
}
