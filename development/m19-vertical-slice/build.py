"""R14 local metric playable graybox; reuses complete R13 mission state and R11 geometry."""
from pathlib import Path
import json,re
p=Path(__file__).parent
s=(p.parent/'m19-integrated/index.html').read_text()
g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
def rep(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a))
 s=s.replace(a,b,1)
def replace_between(a,b,new):
 global s
 i=s.index(a);j=s.index(b,i);s=s[:i]+new+'\n'+s[j:]
rep('aria-label="Schematic dam level with player, workers and mission markers"','aria-label="Metric dam level with player, workers and mission markers"')
s=s.replace('R11 integrated wall-mounted terminal graybox','R14 integrated metric dam graybox')
replace_between('const zones=[','function reset()', 'const geometry='+json.dumps(g,ensure_ascii=False)+';\n'+(p/'metric.js').read_text())
rep("pos:{x:70,y:230}","pos:{x:spots.entry[0],y:spots.entry[1]}")
# All mission state and dialogue remain inherited. Distances now refer to metres.
rep("const near=(p,r=30)=>Math.hypot(s.pos.x-p[0],s.pos.y-p[1])<=r;","const near=(p,r=30)=>metricNear(s.pos,p,r);")
replace_between('const contains=','function currentTarget()', '''function walkable(x,y){return metricWalkable(x,y)}
function move(dx,dy){
 if(powerBusy()||s.failed||s.stage==='home')return;
 const steps=Math.max(1,Math.ceil(Math.hypot(dx,dy)/.1));
 for(let k=0;k<steps;k++){
  let x=s.pos.x+dx/steps,y=s.pos.y+dy/steps;
  if(metricExit(x,y)){
   if(s.committed)fail('Left the dam before completion');
   else say(s.completed?'Mission complete. Free exploration restored.':'Free exploration before speaking to Walter. Return to the site when ready.');
   return;
  }
  if(!walkable(x,y))break;
  s.pos={x,y};
 }
 if(s.repair&&s.pos.x>=0&&!s.notice&&countBank('near')<4){s.notice=true;say('Near-bank pieces remain. You can return for them before powering the terminal.')}
 if(s.repair)updateInteraction();
}''')
# Match metric source props rather than the schematic projection.
rep('const tokenProps=', 'const schematicTokenProps=')
rep('const geometry=', 'const geometry=')
# Original token definitions retain narrative clues, but coordinates derive from geometry.
rep('function reset(){','const tokenProps=schematicTokenProps.map(t=>({...t,xy:geometry.props.find(p=>p.id===t.id).xy}));\nfunction reset(){')
replace_between('function paint(){','let keys=new Set()', (p/'paint.js').read_text())
rep('let v=dt*.16','let v=dt*.003')
rep("if(keys.has('up'))move(0,-v);if(keys.has('down'))move(0,v);","if(keys.has('up'))move(0,v);if(keys.has('down'))move(0,-v);")
rep('walkable,positions:spots,roster,tokenProps','walkable,metricNear,metricExit,positions:spots,roster,tokenProps')
(p/'index.html').write_text(s)
