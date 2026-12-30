import json,re
from pathlib import Path
p=Path(__file__).parent
base=p.parent
s=(base/'m19-puzzle/index.html').read_text()
data=json.loads((base/'m19-terminal/terminal.json').read_text())
layout=json.loads((base/'m19-scale/layout.json').read_text())
# Existing local candidate -> original schematic zones, no change to atlas or room geometry.
ranges={'B':[170,75,130,145],'H':[300,75,62,265],'P':[362,155,157,185],'DE':[753,242,33,122],'D':[786,242,61,122],'DV':[847,242,33,122]}
rooms={r['id']:r['rect'] for r in layout['rooms']}
props=[]
for t in data['tokens']:
 r=t['location']['room'];x,y=t['location']['xy'];a,b,c,d=rooms[r];u,v,w,h=ranges[r]
 props.append({'id':t['id'],'room':r,'xy':[round(u+(x-a)/(c-a)*w),round(v+(d-y)/(d-b)*h)],'name':t['location']['prop'],'clue':t['location']['clue'].replace('Boy','Eli'),'bank':'near' if r in ['B','H','P'] else 'far'})
(r:=p/'prop-projection.json').write_text(json.dumps(props,indent=2)+'\n')
def rep(a,b):
 global s
 assert a in s,a[:100]
 s=s.replace(a,b,1)
rep('R7 communications puzzle prototype','R11 integrated wall-mounted terminal graybox')
def project(point):
 x,y=point;a,b,c,d=rooms['D'];u,v,w,h=ranges['D'];return [round(u+(x-a)/(c-a)*w),round(v+(d-y)/(d-b)*h)]
relay=project(data['terminal']['xy']);plaque=project(data['terminal']['wall_mount']['plaque_xy'])
rep('relay:[818,306]','relay:'+str(relay)+',plaque:'+str(plaque))

# Preserve previous compiled geography and scene; remove superseded puzzle interface.
start=s.index('<div id="puzzle">');end=s.index('<p id="status">',start)
rt=(base/'m19-terminal/template.html').read_text()
panel=rt[rt.index('<div class="panel" id="panel">'):rt.index('<div class="row inventory"')]
panel=panel.replace('class="panel" id="panel"','class="relay-cabinet" id="relayCabinet"').replace('id="switch"','id="terminalPower"').replace('id="slots"','id="terminalSlots"')
s=s[:start]+'''<div id="puzzle"><h2>Far-bank communications terminal</h2><p class="note">Follow the engraved connection. Recovered pieces can be rotated and seated while power is off.</p>'''+panel+'''<div id="tokenRack" class="token-rack"></div><div class="terminal-actions"><button id="rotateToken">Rotate selected 90°</button><button id="removeToken">Remove selected</button></div><p id="terminalFeedback" role="status"></p></div><section id="notes"><label>Hint difficulty <select id="difficulty"><option value="normal">Normal</option><option value="medium">Medium</option><option value="difficult">Difficult</option></select></label><button id="boyHint">Read Eli’s notes</button><p id="hintText" aria-live="polite"></p></section>'''+s[end:]
css=rt[rt.index('.panel{'):rt.index('.row{')].replace('.panel','.relay-cabinet')
rep('</style>',css+'''#puzzle{margin:12px 0}#puzzle .slot{width:12%;min-height:0;padding:0}#puzzle .power{width:auto;min-height:36px}#puzzle .relay-cabinet{min-height:180px}#tokenRack{display:flex;flex-wrap:wrap;gap:5px;margin-top:8px}#tokenRack button{width:auto;min-width:44px;padding:4px}#tokenRack button[aria-pressed=true]{outline:2px solid #e8bf79}.terminal-actions{display:flex;gap:5px}#terminalFeedback{min-height:24px;color:#e8d3a8}#notes{display:none;margin-top:12px}#notes button{margin-top:6px}#puzzle .coin{font-size:clamp(10px,2vw,15px)}@media(max-width:700px){#puzzle .relay-cabinet{max-width:480px;margin:auto}} </style>''')
start=s.index('function puzzleEngine(');end=s.index('const overlay=',start)
s=s[:start]+(base/'m19-terminal/engine.js').read_text().split("if(typeof module")[0]+'\nconst terminalData='+json.dumps(data,ensure_ascii=False)+';const tokenProps='+json.dumps(props,ensure_ascii=False)+';const te=terminalEngine(terminalData);'+s[end:]
rep('const pe=puzzleEngine(puzzleBoard);','')
rep('puzzle:pe.fresh()','terminal:te.fresh(),selected:null,notice:false')
# Canonical name; keep technical protected key renamed too.
s=s.replace('Boy:', 'Eli:').replace('Boy (','Eli (').replace('The boy points','Eli points').replace('the boy','Eli').replace('the Boy','Eli').replace("'Boy'","'Eli'").replace('boy:true','Eli:true').replace('with boy','with Eli')
rep('Okay. I wrote down the things Walter showed me about checking the pieces, in case you get stuck.',"Walter keeps the spare pieces in little tins and drawers. I found one over here.")
rep('"Jack: Good catch. Keep that with Walter. I\'ll check the other end.",','"Jack: Good catch. Keep that with Walter. I\'ll check the other end.",')
rep('if(d.id===\'bench\'){s.tag=true;s.repair=true;}if(d.id===\'far\')s.farTag=true;if(d.id===\'ack\'){s.localTest=false;s.link=true;s.repair=false;save()}','''if(d.id==='bench'){s.tag=true;s.repair=true;save()}if(d.id==='far'){s.farTag=true;save()}if(d.id==='ack'){if(!te.ack(s.terminal))throw Error('Acknowledgement without green');s.localTest=false;s.link=true;s.repair=false;save()}if(d.id==='supplies'){s.supply=true;s.carrier=true;save()}if(d.id==='farewell'){s.completed=true;s.committed=false;say('Mission complete — return to Refuge and follow the carrier lead.');save()}''')
# Use explicit approved exchange in addition to previous plaque clues.
rep('look', 'look') if False else None
start=s.index('const scenes=');end=s.index(';\nconst warnings=',start)
sc=json.loads(s[start+len('const scenes='):end]);sc['bench'] += ["Jack: Good work. Show me what you've got.","Eli: Look at the markings. Walter showed me how they're supposed to connect.","Jack: All right. I'll take it from here. Stay with Walter."]
sc['farewell']=["Walter: Refuge has a match. A carrier ID.","Jack: They know where it's going?","Walter: Not yet. They've got the number. They want to talk to you.","Jack: Then I need to get back to Refuge.","Walter: Go. We'll keep this running.","Eli: You coming back?","Jack: I will.","Eli: Good luck, Jack.","Jack: Keep listening to Walter.","Walter: I'll try not to teach him any bad habits."]
sc['supplies']=["Worker A: The other bank has confirmed they’re ready to receive the supplies.","Eli: Thanks for getting us through today.","Jack: People are going to start hearing from each other again.","Walter: That's the idea.","Jack: I know what that's worth.","Walter: Yeah."]
sc['ack'][0]="Jack: The terminal's green. Let's see if both banks can hear each other."
s=s[:start]+'const scenes='+json.dumps(sc,ensure_ascii=False)+s[end:]
rep("if(walkable(x,y))s.pos={x,y}","""if(walkable(x,y)){s.pos={x,y};if(s.repair&&x>=519&&!s.notice&&countBank('near')<4){s.notice=true;say('Near-bank pieces remain. You can return for them before powering the terminal.')}if(s.repair)updateInteraction()}""")
rep("if(s.dialogue){advanceDialogue();update();return}","if(s.dialogue){if(s.dialogue.id==='ack'&&!near(spots.relay,13))return;if(['supplies','farewell'].includes(s.dialogue.id)&&!near(spots.forecourt,30))return;advanceDialogue();update();return}if(pickNearby()){update();return}")
rep("case'cross':if(near(spots.relay)){beginDialogue('far','puzzle')}break;","case'cross':if(near(spots.plaque,13)){beginDialogue('far','puzzle')}break;case'puzzle':break;")
rep("case'return':if(near(spots.forecourt)){s.supply=true;s.carrier=true;s.stage='farewell';say('Walter: Refuge has a match. A carrier ID. Eli: You coming back?');}break;","case'return':if(near(spots.forecourt)&&s.link){beginDialogue('supplies','farewell')}break;")
rep("case'farewell':if(near(spots.forecourt)&&s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)){s.completed=true;s.committed=false;s.stage='done';say('Jack: I will. Keep listening to Walter. Mission complete.');save()}break","case'farewell':if(near(spots.forecourt)&&s.link&&s.supply&&s.carrier&&Object.values(s.protected).every(Boolean)){beginDialogue('farewell','done')}break")

start=s.index('function link(');end=s.index('function renderMap()',start)
s=s[:start]+'''function countBank(bank){return tokenProps.filter(t=>t.bank===bank&&s.terminal.found.includes(t.id)).length}
function canSearch(){return s.repair&&!s.failed&&!s.dialogue&&['cross','puzzle'].includes(s.stage)}
function nearbyProp(){return canSearch()?tokenProps.filter(t=>!s.terminal.found.includes(t.id)&&near(t.xy,12)).sort((a,b)=>Math.hypot(s.pos.x-a.xy[0],s.pos.y-a.xy[1])-Math.hypot(s.pos.x-b.xy[0],s.pos.y-b.xy[1]))[0]:null}
function pickNearby(){let t=nearbyProp();if(!t)return false;if(s.terminal.power){say('Switch the relay off before collecting further tokens.');return true}if(!te.find(s.terminal,t.id))return false;say('Recovered service token from '+t.name+'.');save();return true}
function canOperate(){return s.stage==='puzzle'&&s.tag&&s.farTag&&!s.failed&&!s.dialogue&&near(spots.relay,13)}
function selectToken(id){if(!canOperate()||s.terminal.power||!s.terminal.found.includes(id))return false;s.selected=id;return true}
function placeToken(i){return canOperate()&&s.selected?te.place(s.terminal,i,s.selected):false}
function rotateToken(){return canOperate()&&s.selected?te.rotate(s.terminal,s.selected):false}
function removeToken(){return canOperate()&&s.selected?te.remove(s.terminal,s.terminal.cells.indexOf(s.selected)):false}
function powerTerminal(){if(!canOperate()||!te.toggle(s.terminal))return false;if(s.terminal.result==='green'){s.localTest=true;s.stage='ack';beginDialogue('ack','return')}update();return true}
function readHint(mode){return canSearch()&&!s.terminal.power?te.hint(s.terminal,mode):null}
function ringState(){return s.repair&&!s.failed&&!s.completed?'search':'hidden'}
const glyph=terminalData.legend;
function coin(id){let t=terminalData.tokens.find(t=>t.id===id),side=['n','e','s','w'];let d=document.createElement('div');d.className='coin';d.style.setProperty?.('--turn',(s.terminal.turns[id]*90)+'deg');for(let [pos,val] of [[t.entry,glyph[t.inGlyph]],[t.exit,glyph[t.outGlyph]]]){let span=document.createElement('span');span.className=side[pos];span.textContent=val;d.append(span)}let notch=document.createElement('i');notch.className='notch';notch.style.transform='rotate('+(t.notch*90)+'deg)';notch.style.transformOrigin='50% 350%';d.append(notch);return d}
function renderTerminal(){let show=canOperate()||s.stage==='ack'&&near(spots.relay,13);$('puzzle').style.display=show?'block':'none';if(!show)return;const powered=s.terminal.power;
$('terminalSlots').replaceChildren(...terminalData.slots.map((slot,i)=>{let b=document.createElement('button'),id=s.terminal.cells[i];b.className='slot'+(id?' filled':'');b.style.left=slot.xy[0]+'%';b.style.top=slot.xy[1]+'%';b.disabled=powered;b.setAttribute('aria-label','Socket '+(i+1)+(id?' occupied: '+glyph[terminalData.tokens.find(t=>t.id===id).inGlyph]+' to '+glyph[terminalData.tokens.find(t=>t.id===id).outGlyph]+' rotated '+s.terminal.turns[id]*90+' degrees':' empty'));if(id)b.append(coin(id));else b.textContent='·';b.onclick=()=>{if(s.selected&&s.selected!==id)placeToken(i);else if(id)selectToken(id);renderTerminal()};return b}));
$('tokenRack').replaceChildren(...s.terminal.found.map(id=>{let b=document.createElement('button'),t=terminalData.tokens.find(t=>t.id===id);b.textContent=glyph[t.inGlyph]+' → '+glyph[t.outGlyph]+' '+(s.terminal.turns[id]*90)+'°'+(s.terminal.cells.includes(id)?' · seated':'');b.setAttribute('aria-pressed',String(id===s.selected));b.disabled=powered;b.onclick=()=>{selectToken(id);renderTerminal()};return b}));
$('green').classList.toggle('on',s.terminal.result==='green');$('red').classList.toggle('on',s.terminal.result==='red');$('terminalPower').textContent=powered?'POWER ON':'POWER OFF';$('terminalPower').disabled=s.stage==='ack';$('rotateToken').disabled=powered||!s.selected;$('removeToken').disabled=powered||!s.selected||!s.terminal.cells.includes(s.selected);
$('terminalFeedback').textContent=s.terminal.result==='green'?'GREEN — awaiting both-bank acknowledgement':s.terminal.result==='red'?'RED — connection unsuccessful; power off and retry':'Power off · '+s.terminal.found.length+'/9 recovered'}
let lastInteraction='';
function updateInteraction(){let t=nearbyProp(),key=[s.stage,!!s.dialogue,t?.id,canOperate(),near(spots.relay,13)].join('|');if(key===lastInteraction)return;lastInteraction=key;renderTerminal();$('action').disabled=s.failed||s.completed||s.stage==='warning'||s.stage==='puzzle'&&!t&&!s.dialogue;$('action').textContent=s.dialogue?'Continue dialogue':t?'Inspect '+t.name:s.stage==='cross'?'Inspect relay plaque':s.stage==='puzzle'?'Search nearby props':$('action').textContent}
''' +s[end:]
# Replace state-rendering function (retain inherited status, logs and controls)
rep("$('puzzle').style.display=s.stage==='puzzle'?'block':'none';$('weave').style.display=s.stage==='puzzle'&&s.puzzle.identified?'block':'none';renderWeave();renderMap();","$('journal').textContent+=' · Tokens: near '+countBank('near')+'/4; far '+countBank('far')+'/5.';$('notes').style.display=canSearch()?'block':'none';if(!s.terminal.hints){$('hintText').textContent='';$('difficulty').value=s.hintMode}renderTerminal();renderMap();")
rep("s.stage==='warning'||s.stage==='puzzle';","s.stage==='warning'||s.stage==='puzzle'&&!nearbyProp()&&!s.dialogue;")
rep("||'Interact';$('log')","||'Interact';lastInteraction='';updateInteraction();$('log')")
rep("let target=currentTarget();","""if(canSearch()){for(let t of tokenProps){if(!s.terminal.found.includes(t.id)&&near(t.xy,35)){ctx.fillStyle='#b8b0a1';ctx.fillRect(t.xy[0]-4,t.xy[1]-4,8,8)}}}let target=currentTarget();""")
rep("ctx.fillText(s.farTag?'BANK B  △ ≡':'BANK B · inspect',761,285);","ctx.fillText(s.farTag?'BANK B  △ ≡':'BANK B · inspect',spots.plaque[0]-12,spots.plaque[1]-9);")
# no exact marker after far plaque unless already discovered (existing behavior); show ROOM divisions, no collision change.
rep("ctx.fillStyle='#182224';for(let w of walls)","ctx.strokeStyle='#8f9a91';ctx.setLineDash([3,3]);ctx.strokeRect(753,242,33,122);ctx.strokeRect(786,242,61,122);ctx.strokeRect(847,242,33,122);ctx.setLineDash([]);ctx.fillStyle='#182224';for(let w of walls)")
start=s.index("$('testLink').onclick=");end=s.index("$('atlasView').onclick=",start)
s=s[:start]+"""$('terminalPower').onclick=powerTerminal;$('rotateToken').onclick=()=>{rotateToken();renderTerminal()};$('removeToken').onclick=()=>{removeToken();renderTerminal()};$('difficulty').onchange=()=>{if(s.terminal.hints===0)s.hintMode=$('difficulty').value;else $('difficulty').value=s.hintMode};$('boyHint').onclick=()=>{$('hintText').textContent=readHint(s.hintMode)||'No further notes. Follow the engraved connection.';};"""+s[end:]
start=s.index('window.m19test=');end=s.index(';',start)
s=s[:start]+"window.m19test={state:()=>copy(s),move,action,powerTerminal,ringState,selectToken,rotateToken,placeToken,removeToken,hint:readHint,nearbyProp,warnStep,death,restore,reset:()=>{$('restart').click()},walkable,positions:spots,roster,tokenProps}"+s[end:]
# Improve UI feedback after optional movement and hide unused historical CSS.
# Optional procedural non-musical interaction audio, no synthesis until user opts in.
if (base/'m19-physical/sound.js').exists():
 s=s.replace('<button id="voice">Voice preview: off</button>','<button id="voice">Voice preview: off</button><button id="repairSound">Mechanical sound: off</button>')
 s=s.replace("const te=terminalEngine(terminalData);", "const te=terminalEngine(terminalData);"+(base/'m19-physical/sound.js').read_text()+"\nconst sfx=repairSounds();")
 s=s.replace("say('Recovered service token from '+t.name+'.');save();","say('Recovered service token from '+t.name+'.');sfx.cue('pickup');save();")
 s=s.replace("return canOperate()&&s.selected?te.place(s.terminal,i,s.selected):false","let ok=canOperate()&&s.selected?te.place(s.terminal,i,s.selected):false;if(ok)sfx.cue('seat');return ok")
 s=s.replace("return canOperate()&&s.selected?te.rotate(s.terminal,s.selected):false","let ok=canOperate()&&s.selected?te.rotate(s.terminal,s.selected):false;if(ok)sfx.cue('seat');return ok")
 s=s.replace("if(!canOperate()||!te.toggle(s.terminal))return false;","if(!canOperate()||!te.toggle(s.terminal))return false;sfx.cue('switch');")
 s=s.replace("$('terminalPower').onclick=powerTerminal;","$('repairSound').onclick=()=>{$('repairSound').textContent='Mechanical sound: '+(sfx.enable()?'on':'off')};$('terminalPower').onclick=powerTerminal;")
from importlib.machinery import SourceFileLoader
s=SourceFileLoader('power_motion',str(p/'power-motion.py')).load_module().integrate(s)
(p/'index.html').write_text(s)
