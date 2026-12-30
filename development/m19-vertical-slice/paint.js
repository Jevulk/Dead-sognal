// Local follow camera renders the measured geometry; not a new atlas.
function paint(){
 const W=900,H=465,scale=12,px=x=>W/2+(x-s.pos.x)*scale,py=y=>H/2-(y-s.pos.y)*scale;
 ctx.fillStyle='#203740';ctx.fillRect(0,0,W,H);ctx.textAlign='center';
 for(let room of geometry.rooms){const [a,b,c,d]=room.rect;ctx.fillStyle=room.color;ctx.fillRect(px(a),py(d),(c-a)*scale,(d-b)*scale);ctx.strokeStyle='#64756c';ctx.strokeRect(px(a),py(d),(c-a)*scale,(d-b)*scale);if((c-a)*scale>75){ctx.fillStyle='#e6e8df';ctx.font='12px system-ui';ctx.fillText(room.name,px((a+c)/2),py(d)+14)}}
 ctx.strokeStyle='#171f20';ctx.lineWidth=3;for(let w of geometry.walls){ctx.beginPath();if(w.axis==='x'){ctx.moveTo(px(w.fixed),py(w.lo));ctx.lineTo(px(w.fixed),py(w.hi))}else{ctx.moveTo(px(w.lo),py(w.fixed));ctx.lineTo(px(w.hi),py(w.fixed))}ctx.stroke()}
 for(let o of geometry.collision_rects){let [a,b,c,d]=o.rect;ctx.fillStyle='#373d37';ctx.fillRect(px(a),py(d),(c-a)*scale,(d-b)*scale)}
 const mark=(p,color,label)=>dot(px(p[0]),py(p[1]),color,label);
 const shelter=['combat','after'].includes(s.stage),base=shelter?spots.shelter:spots.walter;
 mark([base[0]-.7,base[1]-.8],'#9bcda5','Walter');mark([base[0]+.7,base[1]-.8],'#9bcda5','Eli');
 mark(shelter?[ga.shelter[0]-1,ga.shelter[1]+1]:spots.workerA,'#9bcda5','Worker A');mark(spots.workerB,'#9bcda5','Worker B');
 if(s.watcher)mark(spots.watcher,'#abcce0','Watcher');
 if(s.stage==='warning')mark([190-s.warningIndex*20,0],'#e47c68','Approach');
 if(s.stage==='combat')roster.forEach((e,i)=>{if(s.enemy[i])mark([e.x,e.y],'#e47c68',e.name)});
 if(canSearch())for(let t of tokenProps)if(!s.terminal.found.includes(t.id)&&near(t.xy,35))mark(t.xy,'#b8b0a1','');
 if(s.farTag)mark(spots.plaque,'#d5c6a3','BANK B');
 let target=currentTarget();if(target){ctx.strokeStyle='#e8bf79';ctx.beginPath();ctx.arc(px(target[0]),py(target[1]),10,0,Math.PI*2);ctx.stroke()}
 mark([s.pos.x,s.pos.y],'#60cde3','Jack');
 ctx.fillStyle='#e6eeeb';ctx.font='14px system-ui';ctx.textAlign='left';ctx.fillText('Local metric graybox · 1m = '+scale+'px',12,20);
 if(s.stage==='home'||s.failed){ctx.fillStyle='#101719e8';ctx.fillRect(0,0,W,H);ctx.fillStyle='#e6eeeb';ctx.font='24px system-ui';ctx.textAlign='center';ctx.fillText(s.failed?'MISSION FAILED':'MERCER RESIDENCE',450,207);ctx.font='16px system-ui';ctx.fillText(s.failed?'Restore the last valid checkpoint.':'Answer Walter’s radio call.',450,239)}
}
