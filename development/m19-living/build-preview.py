from pathlib import Path
import hashlib
p=Path(__file__).resolve().parent;src=p.parent/'m19-terminal-motion/index.html';html=src.read_text()
def rep(a,b):
 global html
 assert html.count(a)==1,(a[:100],html.count(a))
 html=html.replace(a,b)
# Code embedded for same single-file test harness. The only external media are local audio assets.
lib=(p/'presence.js').read_text()+'\n'+(p/'runtime.js').read_text()
rep("const tokenProps=schematicTokenProps",lib+"\nconst presence=createPresence(geometry,metricWalkable);\nconst tokenProps=schematicTokenProps")
rep("let s=reset(), checkpoint=null, speech=false,timer=0;","let s=reset(), checkpoint=null, speech=false,timer=0;presence.reset(s);\nconst zoneAudio=createZoneAudio(path=>new Audio(path),$('environmentSound'));\nconst reducedMotion=()=>typeof matchMedia==='function'&&matchMedia('(prefers-reduced-motion: reduce)').matches;")
rep("R16 candidate powerhouse collision graybox","R20 living environment graybox")
rep('<button id="repairSound">Mechanical sound: off</button>','<button id="repairSound">Mechanical sound: off</button><button id="environmentSound" aria-pressed="false">Environment sound: off</button>')
rep("s=copy(checkpoint);timer=", "s=copy(checkpoint);presence.reset(s);timer=")
rep("s=reset();checkpoint=null;timer=0;", "s=reset();presence.reset(s);checkpoint=null;timer=0;")
rep("function update(){", "function update(){ presence.tick(s,0,powerBusy());")
rep("ctx.fillStyle='#203740';ctx.fillRect(0,0,W,H);ctx.textAlign='center';","ctx.fillStyle='#203740';ctx.fillRect(0,0,W,H);ctx.textAlign='center';const motion=presence.snapshot(),reduced=reducedMotion();drawLivingEnvironment(ctx,px,py,motion.time,reduced);")
old=""" const shelter=['combat','after'].includes(s.stage),base=shelter?spots.shelter:spots.walter;
 mark([base[0]-.7,base[1]-.8],'#9bcda5','Walter');mark([base[0]+.7,base[1]-.8],'#9bcda5','Eli');
 mark(shelter?[ga.shelter[0]-1,ga.shelter[1]+1]:spots.workerA,'#9bcda5','Worker A');mark(spots.workerB,'#9bcda5','Worker B');"""
rep(old," drawFans(ctx,px,py,geometry,motion.time,reduced);\n for(let c of Object.values(motion.actors))drawPresence(ctx,px,py,c,'#9bcda5',reduced);")
rep("mark([s.pos.x,s.pos.y],'#60cde3','Jack');","const jackVisual={...motion.jack,pos:[s.pos.x,s.pos.y],name:'Jack'};drawPresence(ctx,px,py,jackVisual,'#60cde3',reduced);drawPresenceLabels(ctx,px,py,[jackVisual,...Object.values(motion.actors)]);")
rep("powerTick(now);paint();requestAnimationFrame(frame)","powerTick(now);presence.tick(s,dt/1000,powerBusy());zoneAudio.tick(presenceMix(geometry,s),dt/1000);paint();requestAnimationFrame(frame)")
rep("$('voice').onclick=()=>", "$('environmentSound').onclick=()=>zoneAudio.toggle();if(typeof document.addEventListener==='function')document.addEventListener('visibilitychange',()=>zoneAudio.visibility(!!document.hidden));$('voice').onclick=()=>")
rep("contactState:()=>powerMotion?copy(powerMotion):null,","contactState:()=>powerMotion?copy(powerMotion):null,presenceState:()=>presence.snapshot(),presenceTick:dt=>presence.tick(s,dt,powerBusy()),presenceMix:()=>presenceMix(geometry,s),")
rep("Local contact graybox · 1m = ","Local living graybox · 1m = ")
(p/'index.html').write_text(html)
print('R19 source SHA256',hashlib.sha256(src.read_bytes()).hexdigest())
