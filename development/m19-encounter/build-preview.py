"""Derive R22b from R21. No source mutation; no new canonical geography or assets."""
from pathlib import Path
import hashlib
here=Path(__file__).resolve().parent
source=here.parent/'m19-postbattle/index.html'
s=source.read_text()
def change(a,b):
    global s
    assert s.count(a)==1,a[:100]
    s=s.replace(a,b)
change('<script src="asset.js"></script><script src="renderer.js"></script>',
       '<script src="../m19-postbattle/asset.js"></script><script src="../m19-postbattle/renderer.js"></script>')
# Candidate positions use the existing measured road, E3 and existing P endpoints.
anchor="const roster=[{name:'Sentinel 1',x:-12,y:-16},{name:'Sentinel 2',x:-18,y:-22},{name:'Sentinel 3',x:-8,y:-24}];"
encounter=(here/'encounter.js').read_text()
change(anchor,anchor+'\n'+encounter)
change("warningIndex:0,dialogue:null", "warningIndex:0,encounterElapsed:null,watcherDestroyedBy:null,dialogue:null")
change('timer=s.stage==="warning"?performance.now()+900:0;', 'timer=0;')
change("case'combat':return roster.find((e,i)=>s.enemy[i])?[roster.find((e,i)=>s.enemy[i]).x,roster.find((e,i)=>s.enemy[i]).y]:spots.shelter;",
       "case'combat':{let i=s.enemy.findIndex(Boolean);return i<0?spots.shelter:groundContact(i,s.encounterElapsed)}")
change("s.stage='warning';s.warningIndex=0;save();timer=performance.now()+900",
       "s.stage='warning';s.warningIndex=0;s.encounterElapsed=0;save();timer=0")
change("let i=roster.findIndex((e,i)=>s.enemy[i]&&near([e.x,e.y],45));",
       "let i=roster.findIndex((e,i)=>s.enemy[i]&&near(groundContact(i,s.encounterElapsed),45));")
change("if(!s.enemy.some(Boolean)){s.stage='after';",
       "if(!s.enemy.some(Boolean)&&Object.values(s.protected).every(Boolean)){s.stage='after';")
old="function warnStep(){if(s.stage!=='warning')return;if(s.warningIndex<warnings.length){say(warnings[s.warningIndex++]);timer=performance.now()+1400}else{s.watcher=false;s.stage='combat';say('The warning cuts out. Jack: Walter, get him inside. Walter: Come on. Stay with me.');timer=0}update()}"
change(old,'''function encounterTick(dt){
 if(s.failed||s.completed||s.encounterElapsed===null)return;
 s.encounterElapsed=Math.min(ENCOUNTER_END,s.encounterElapsed+Math.max(0,dt));
 if(s.stage!=='warning')return;
 let prior=s.warningIndex;
 while(s.warningIndex<warnings.length&&s.encounterElapsed>=WARNING_AT[s.warningIndex])say(warnings[s.warningIndex++]);
 if(s.encounterElapsed>=DESTRUCTION_AT){s.watcher=false;s.watcherDestroyedBy='Sentinel 1';s.stage='combat';say('Sentinel 1 destroys the Watcher. The warning cuts out. Jack: Walter, get him inside. Walter: Come on. Stay with me.');update()}
 else if(s.warningIndex!==prior){$('line').textContent=s.line;$('log').replaceChildren(...s.history.slice(-7).map(v=>{const li=document.createElement('li');li.textContent=v;return li}))}
}
// Deterministic test hook: advance to the next authored cue, not a runtime player shortcut.
function warnStep(){if(s.stage!=='warning')return;let next=WARNING_AT[s.warningIndex]??DESTRUCTION_AT;encounterTick(Math.max(0,next-s.encounterElapsed)+1e-7)}''')
change(" if(s.watcher)mark(spots.watcher,'#abcce0','Watcher');\n if(s.stage==='warning')mark([190-s.warningIndex*20,0],'#e47c68','Approach');\n if(s.stage==='combat')roster.forEach((e,i)=>{if(s.enemy[i])mark([e.x,e.y],'#e47c68',e.name)});",
''' if(s.watcher)mark(spots.watcher,'#abcce0','Watcher');
 else if(s.watcherDestroyedBy)mark(spots.watcher,'#666d70','Watcher · destroyed');
 if(s.encounterElapsed!==null){
   if(['warning','combat'].includes(s.stage))roster.forEach((e,i)=>{if(s.enemy[i])mark(groundContact(i,s.encounterElapsed),'#e47c68',e.name)});
   const o=observerContact(s.encounterElapsed);if(o)mark(o,'#ffc17c','Observer · aerial');
   if(['warning','combat'].includes(s.stage)){ctx.fillStyle='#f5d1ae';ctx.font='13px system-ui';ctx.textAlign='left';ctx.fillText('Ground: '+s.enemy.filter(Boolean).length+' · Aerial: '+(o?'1 (unarmed)':'departed'),12,39)}
 }''')
change("if(timer&&now>=timer)warnStep();powerTick(now);","encounterTick(dt/1000);powerTick(now);")
change("ringState,selectToken", "ringState,encounterTick,encounterSample:t=>({ground:roster.map((e,i)=>groundContact(i,t)),observer:observerContact(t)}),encounterState:()=>({elapsed:s.encounterElapsed,ground:s.encounterElapsed===null?[]:roster.map((e,i)=>({name:e.name,pos:groundContact(i,s.encounterElapsed),active:s.enemy[i]})),observer:s.encounterElapsed===null?null:observerContact(s.encounterElapsed),destroyedBy:s.watcherDestroyedBy}),selectToken")
change('Interaction-based combat placeholders are not weapon physics.', 'R22b candidate road approach and aerial contact; combat remains interaction-based, not weapon physics.')
(here/'index.html').write_text(s)
print('Derived from R21 SHA256',hashlib.sha256(source.read_bytes()).hexdigest())
