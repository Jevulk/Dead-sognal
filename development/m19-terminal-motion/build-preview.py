"""Create separate R19 browser prototype from exact R16, no duplicated geography design."""
from pathlib import Path
import hashlib
p=Path(__file__).resolve().parent;source=p.parent/'m19-powerhouse/index.html'
html=source.read_text()
def replace(a,b):
 global html
 assert html.count(a)==1,(a[:80],html.count(a))
 html=html.replace(a,b)
start=html.index('let powerMotion=null;');end=html.index('const overlay=',start)
# Existing power timings preserved, token operations commit only at contact. 24fps sources are
# normalized to their accepted event times; no animation model rendered by this graybox.
html=html[:start]+"""let powerMotion=null;
const contactTiming={place:{grip:375,commit:1042,end:1500},rotate:{grip:375,commit:1042,end:1500},remove:{grip:458,commit:1125,end:1500},power:{grip:280,throwing:420,commit:560,end:800}};
const powerBusy=()=>powerMotion!==null; // existing movement and action locks cover every interaction
function contactAllowed(kind,p){
 if(!canOperate()||s.terminal.ack)return false;
 if(kind==='power')return true;
 if(s.terminal.power||!s.terminal.found.includes(p.id))return false;
 if(kind==='place')return Number.isInteger(p.slot)&&p.slot>=0&&p.slot<9;
 if(kind==='remove')return p.slot>=0&&s.terminal.cells[p.slot]===p.id;
 return kind==='rotate'&&s.terminal.cells.indexOf(p.id)===p.slot;
}
function startContact(kind,payload){
 if(powerBusy()||!contactAllowed(kind,payload))return false;
 powerMotion={kind,payload:Object.freeze({...payload}),start:performance.now(),target:!s.terminal.power,gripped:false,throwing:false,detent:false,last:-Infinity};
 renderTerminal();return true;
}
function powerTick(now){
 const m=powerMotion;if(!m||!Number.isFinite(now)||now<m.last)return;
 m.last=now;
 if(s.failed||(!m.detent&&!contactAllowed(m.kind,m.payload))){powerMotion=null;update();return}
 const elapsed=now-m.start,t=contactTiming[m.kind];
 if(elapsed>=t.grip&&!m.gripped){m.gripped=true;renderTerminal()}
 if(m.kind==='power'&&elapsed>=t.throwing&&!m.throwing){m.throwing=true;renderTerminal()}
 if(elapsed>=t.commit&&!m.detent){
  let ok=false,p=m.payload;
  if(m.kind==='place')ok=te.place(s.terminal,p.slot,p.id);
  if(m.kind==='rotate')ok=te.rotate(s.terminal,p.id);
  if(m.kind==='remove')ok=te.remove(s.terminal,p.slot);
  if(m.kind==='power')ok=te.toggle(s.terminal);
  if(!ok){powerMotion=null;update();return}
  m.detent=true;sfx.cue(m.kind==='power'?'switch':'seat');
  if(m.kind==='power'&&s.terminal.result==='green'){s.localTest=true;s.stage='ack';beginDialogue('ack','return')}
  update();
 }
 if(elapsed>=t.end){powerMotion=null;update()}
}
""" + html[end:]
replace("function placeToken(i){let ok=!powerBusy()&&canOperate()&&s.selected?te.place(s.terminal,i,s.selected):false;if(ok)sfx.cue('seat');return ok}","function placeToken(i){return startContact('place',{slot:i,id:s.selected})}")
replace("function rotateToken(){let ok=!powerBusy()&&canOperate()&&s.selected?te.rotate(s.terminal,s.selected):false;if(ok)sfx.cue('seat');return ok}","function rotateToken(){return startContact('rotate',{slot:s.terminal.cells.indexOf(s.selected),id:s.selected})}")
replace("function removeToken(){return !powerBusy()&&canOperate()&&s.selected?te.remove(s.terminal,s.terminal.cells.indexOf(s.selected)):false}","function removeToken(){return startContact('remove',{slot:s.terminal.cells.indexOf(s.selected),id:s.selected})}")
replace("function powerTerminal(){if(powerBusy()||!canOperate()||s.terminal.ack)return false;powerMotion={start:performance.now(),target:!s.terminal.power,throwing:false,detent:false};renderTerminal();return true}","function powerTerminal(){return startContact('power',{})}")
replace("busy&&!powerMotion.detent?'Operating switch…'","busy?(powerMotion.detent?'Releasing contact…':powerMotion.gripped?'Holding contact…':({place:'Positioning token…',rotate:'Reaching to rotate…',remove:'Reaching to remove…',power:'Reaching for switch…'}[powerMotion.kind]))")
# Conditional syntax above remains busy ? (...) : existing result label. Expose exact phase only for tests.
replace("powerTick,powerBusy,ringState","powerTick,powerBusy,contactState:()=>powerMotion?copy(powerMotion):null,ringState")
replace("Local metric graybox · 1m = ","Local contact graybox · 1m = ")
(p/'index.html').write_text(html)
print('R16 source sha256',hashlib.sha256(source.read_bytes()).hexdigest())
