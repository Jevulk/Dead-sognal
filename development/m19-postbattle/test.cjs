// Execute existing full R14/R16 mission walkthrough against R19 derived script,
// plus delayed event and cancel/recovery assertions. No browser/device claim.
const fs=require('node:fs'),path=require('node:path'),Module=require('node:module');
let source=fs.readFileSync(path.join(__dirname,'../m19-vertical-slice/test.cjs'),'utf8');
function replace(a,b){if(!source.includes(a))throw Error('test source changed '+a.slice(0,70));source=source.replace(a,b)}
replace("const state=t.state;","const state=t.state;const rawPlace=t.placeToken,rawRotate=t.rotateToken,rawRemove=t.removeToken;function finishContact(fn,...args){let ok=fn(...args);if(ok)t.powerTick(1500);return ok}t.placeToken=(i)=>finishContact(rawPlace,i);t.rotateToken=()=>finishContact(rawRotate);t.removeToken=()=>finishContact(rawRemove);");
replace("const geom=require('../m19-physical/geometry.json');", "const geom=require('../m19-physical/geometry.json');const candidate=require('../m19-powerhouse/candidate.json');for(const p of candidate.footprints){const [a,b,c,d]=p.rect;eq(t.walkable((a+c)/2,(b+d)/2),false);eq(t.walkable(c+.65,(b+d)/2),true)}for(const p of Object.values(candidate.required_locations))eq(t.walkable(...p),true);");
replace("for(let [i,[id,r]] of sol[0].entries())", `
const id0=sol[0][0][0],id1=sol[0][1][0];
eq(t.selectToken(id0),true);eq(rawPlace(0),true);eq(t.powerBusy(),true);eq(t.contactState().kind,'place');eq(state().terminal.cells[0],null);t.powerTick(374);eq(t.contactState().gripped,false);t.powerTick(375);eq(t.contactState().gripped,true);eq(state().terminal.cells[0],null);
eq(t.selectToken(id1),false);eq(rawRotate(),false);eq(rawRemove(),false);eq(t.powerTerminal(),false);let lock=state().pos;t.move(.2,0);eq(state().pos.x,lock.x);t.powerTick(1041);eq(state().terminal.cells[0],null);t.powerTick(1042);eq(state().terminal.cells[0],id0);eq(state().terminal.turns[id0],0);t.powerTick(1042);eq(state().terminal.cells[0],id0);eq(t.powerBusy(),true);t.powerTick(1500);eq(t.powerBusy(),false);
eq(rawRotate(),true);t.powerTick(1041);eq(state().terminal.turns[id0],0);t.powerTick(1042);eq(state().terminal.turns[id0],1);t.powerTick(1042);eq(state().terminal.turns[id0],1);t.powerTick(1500);
eq(rawRemove(),true);t.powerTick(1124);eq(state().terminal.cells[0],id0);t.powerTick(1125);eq(state().terminal.cells[0],null);t.powerTick(1500);eq(state().terminal.found.includes(id0),true);
for(let j=0;j<3;j++)eq(t.rotateToken(),true);eq(state().terminal.turns[id0],0);
eq(rawPlace(0),true);t.powerTick(375);t.death('Walter');eq(t.powerBusy(),false);t.powerTick(2000);eq(state().terminal.cells[0],null);eq(state().failed,true);t.restore();eq(state().terminal.found.length,9);eq(t.powerBusy(),false);go(...t.positions.relay);
for(let [i,[id,r]] of sol[0].entries())`);
const file=path.join(__dirname,'test.cjs'),m=new Module(file,module);m.filename=file;m.paths=module.paths;m._compile(source,file);
