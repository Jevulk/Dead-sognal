"""Apply R13 interaction timing to existing generated graybox without altering terminal data."""
def integrate(s):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a,s.count(a))
  s=s.replace(a,b,1)
 rep("const sfx=repairSounds();", """const sfx=repairSounds();
let powerMotion=null;
const powerBusy=()=>powerMotion!==null;
function powerTick(now){
 if(!powerMotion)return;
 if(s.failed){powerMotion=null;return}
 let elapsed=now-powerMotion.start;
 if(elapsed>=420&&!powerMotion.throwing){powerMotion.throwing=true;renderTerminal()}
 if(elapsed>=560&&!powerMotion.detent){
  powerMotion.detent=true;
  if(!canOperate()||!te.toggle(s.terminal)){powerMotion=null;update();return}
  sfx.cue('switch');
  if(s.terminal.result==='green'){s.localTest=true;s.stage='ack';beginDialogue('ack','return')}
  update();
 }
 if(elapsed>=800){powerMotion=null;update()}
}
""")
 rep("function powerTerminal(){if(!canOperate()||!te.toggle(s.terminal))return false;sfx.cue('switch');if(s.terminal.result==='green'){s.localTest=true;s.stage='ack';beginDialogue('ack','return')}update();return true}","function powerTerminal(){if(powerBusy()||!canOperate()||s.terminal.ack)return false;powerMotion={start:performance.now(),target:!s.terminal.power,throwing:false,detent:false};renderTerminal();return true}")
 rep("function move(dx,dy){if(s.failed||s.stage==='home')return;","function move(dx,dy){if(powerBusy()||s.failed||s.stage==='home')return;")
 rep("function action(){if(s.failed||s.completed)return;","function action(){if(powerBusy()||s.failed||s.completed)return;")
 rep("function fail(reason){if(s.completed||s.failed)return;","function fail(reason){if(s.completed||s.failed)return;powerMotion=null;")
 rep("function restore(){if(!checkpoint)return;","function restore(){powerMotion=null;if(!checkpoint)return;")
 rep("$('restart').onclick=()=>{s=reset();","$('restart').onclick=()=>{powerMotion=null;s=reset();")
 rep("function selectToken(id){if(!canOperate()","function selectToken(id){if(powerBusy()||!canOperate()")
 for n in ['placeToken(i)','rotateToken()']:
  rep("function "+n+"{let ok=canOperate()", "function "+n+"{let ok=!powerBusy()&&canOperate()")
 rep("function removeToken(){return canOperate()", "function removeToken(){return !powerBusy()&&canOperate()")
 rep("function readHint(mode){return canSearch()", "function readHint(mode){return !powerBusy()&&canSearch()")
 rep("const powered=s.terminal.power;","const powered=s.terminal.power,busy=powerBusy();")
 # All edits disabled throughout movement, but lamps still reflect only engine state.
 rep("b.disabled=powered;b.setAttribute","b.disabled=powered||busy;b.setAttribute")
 rep("b.disabled=powered;b.onclick","b.disabled=powered||busy;b.onclick")
 rep("$('terminalPower').textContent=powered?'POWER ON':'POWER OFF';$('terminalPower').disabled=s.stage==='ack';$('rotateToken').disabled=powered||!s.selected;$('removeToken').disabled=powered||!s.selected||!s.terminal.cells.includes(s.selected);","""$('terminalPower').textContent=powered?'POWER ON':'POWER OFF';$('terminalPower').classList.toggle('lever-on',powerMotion?.throwing?powerMotion.target:powered);$('terminalPower').disabled=busy||s.stage==='ack';$('terminalPower').setAttribute('aria-busy',String(busy));$('rotateToken').disabled=busy||powered||!s.selected;$('removeToken').disabled=busy||powered||!s.selected||!s.terminal.cells.includes(s.selected);""")
 rep("s.terminal.result==='green'?'GREEN — awaiting both-bank acknowledgement':s.terminal.result==='red'?'RED — connection unsuccessful; power off and retry':'Power off · '+s.terminal.found.length+'/9 recovered'","busy&&!powerMotion.detent?'Operating switch…':s.terminal.result==='green'?'GREEN — awaiting both-bank acknowledgement':s.terminal.result==='red'?'RED — connection unsuccessful; power off and retry':'Power off · '+s.terminal.found.length+'/9 recovered'")
 rep("if(timer&&now>=timer)warnStep();paint();","if(timer&&now>=timer)warnStep();powerTick(now);paint();")
 rep("move,action,powerTerminal,ringState","move,action,powerTerminal,powerTick,powerBusy,ringState")
 rep("</style>", """#terminalPower{padding-top:20px;position:absolute;min-height:44px}#terminalPower::before{content:'';position:absolute;top:6px;left:calc(50% - 3px);width:6px;height:12px;background:linear-gradient(#c9cabe,#73766b);border:1px solid #252b27;border-radius:2px;transform-origin:50% 80%;transform:rotate(-30deg);transition:transform 140ms ease-in-out}#terminalPower.lever-on::before{transform:rotate(30deg)}@media(prefers-reduced-motion:reduce){#terminalPower::before{transition:none}}</style>""")
 return s
