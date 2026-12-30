// Zero-dependency logic harness for the exact embedded browser script.
// Does not certify browser rendering, audio or touch behavior.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const code=fs.readFileSync(path.join(__dirname,'index.html'),'utf8').split('<script>')[1].split('</script>')[0];
const nodes=new Map();const noop=()=>{};const node=()=>({textContent:'',style:{},classList:{toggle:noop},replaceChildren:noop,append:noop,setAttribute:noop,getContext:()=>new Proxy({},{get:()=>noop}),onclick:null,click(){this.onclick?.()}});
const document={getElementById:id=>{if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)},querySelectorAll:()=>[],createElement:node,activeElement:{tagName:'BODY'}};
const sandbox={document,window:{},performance:{now:()=>0},requestAnimationFrame:noop,addEventListener:noop,JSON,Math,Object};vm.runInNewContext(code,sandbox);const t=sandbox.window.m19test;
const state=t.state;function completePower(){let ok=t.powerTerminal();if(ok){t.powerTick(560);t.powerTick(800)}return ok}let checks=0;function eq(a,b,msg){assert.equal(a,b,msg);checks++}
function go(tx,ty){
 // Breadth-first search across actual movement/collision predicates, not teleportation.
 let p=state().pos;let step=1;const key=(x,y)=>y*901+x;const start=key(p.x,p.y),end=key(tx,ty);let q=[[p.x,p.y]],parent=new Map([[start,null]]);
 for(let i=0;i<q.length&&!parent.has(end);i++){let [x,y]=q[i];for(let [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let nx=x+dx,ny=y+dy,k=key(nx,ny);if(nx>=0&&nx<=900&&ny>=0&&ny<=465&&!parent.has(k)&&t.walkable(nx,ny)){parent.set(k,[x,y]);q.push([nx,ny])}}}
 assert(parent.has(end),'No connected path to '+tx+','+ty);let path=[],v=[tx,ty];while(key(...v)!==start){path.push(v);v=parent.get(key(...v))}path.reverse();for(let [x,y] of path){let p=state().pos;t.move(x-p.x,y-p.y)}eq(state().pos.x,tx,'reachable x');eq(state().pos.y,ty,'reachable y');
}
function finish(){let n=0;while(state().dialogue&&n++<40)t.action();eq(state().dialogue,null,'dialogue completed');}
function begin(){t.action();eq(state().stage,'home');finish();eq(state().stage,'travel');go(237,188);t.action();eq(state().committed,true);eq(state().stage,'talk')}

t.action();finish();go(222,137);t.action();eq(state().terminal.found.length,0);t.reset();
begin();go(20,230);t.move(-1,0);eq(state().failed,true);t.restore();eq(state().stage,'talk');
go(880,210);t.move(1,0);eq(state().failed,true);t.restore();
for(let name of ['Jack','Walter','Eli']){t.death(name);eq(state().failed,true);t.restore();eq(state().protected[name],true)}
t.action();for(let i=0;i<6;i++)t.warnStep();eq(state().stage,'combat');eq(state().watcher,false);
for(let e of t.roster){go(e.x,e.y);t.action()}eq(state().stage,'after');eq(t.ringState(),'hidden');
go(238,280);t.action();finish();eq(state().stage,'tag');go(237,188);t.action();finish();eq(state().tag,true);eq(t.ringState(),'search');eq(state().terminal.found.length,0);
eq(t.powerTerminal(),false);eq(t.selectToken('A'),false);
for(let p of t.tokenProps.filter(p=>p.bank==='near').slice(0,3)){eq(t.walkable(...p.xy),true);go(...p.xy);eq(t.nearbyProp().id,p.id);t.action();let n=state().terminal.found.length;t.action();eq(state().terminal.found.length,n)}
let count=state().terminal.found.length;t.death('Eli');t.restore();eq(state().terminal.found.length,count);
go(...t.positions.plaque);eq(state().notice,true);t.action();finish();eq(state().stage,'puzzle');eq(state().farTag,true);eq(t.powerTerminal(),false);go(...t.positions.relay);eq(t.powerTerminal(),true);t.powerTick(420);t.death('Jack');eq(t.powerBusy(),false);t.powerTick(900);eq(state().terminal.result,'off');eq(state().failed,true);t.restore();eq(state().terminal.result,'off');eq(t.powerBusy(),false);go(...t.positions.relay);eq(t.powerTerminal(),true);eq(t.powerBusy(),true);eq(t.powerTerminal(),false);eq(state().terminal.result,'off');t.powerTick(419);eq(state().terminal.result,'off');t.powerTick(420);eq(state().terminal.result,'off');eq(t.selectToken(state().terminal.found[0]),false);let pos=state().pos;t.move(1,0);eq(state().pos.x,pos.x);t.powerTick(559);eq(state().terminal.result,'off');t.powerTick(560);eq(state().terminal.result,'red');eq(state().link,false);eq(t.powerBusy(),true);t.powerTick(800);eq(t.powerBusy(),false);eq(completePower(),true);eq(state().terminal.result,'off');
for(let p of t.tokenProps.filter(p=>!state().terminal.found.includes(p.id))){eq(t.walkable(...p.xy),true);go(...p.xy);eq(t.nearbyProp().id,p.id);t.action()}
eq(state().terminal.found.length,9);eq(t.ringState(),'search');eq(t.powerTerminal(),false); // last prop is not at terminal
go(...t.positions.relay);eq(t.hint('normal')!==null,true);eq(t.hint('normal')!==null,true);eq(t.hint('normal')!==null,true);eq(t.hint('normal'),null);
const data=require('../m19-terminal/terminal.json'),engine=require('../m19-terminal/engine.js')(data),sol=engine.solve();eq(sol.length,1);
for(let [i,[id,r]] of sol[0].entries()){eq(t.selectToken(id),true);eq(t.placeToken(i),true);for(let j=0;j<r;j++)eq(t.rotateToken(),true)}
eq(state().terminal.result,'off');t.selectToken(sol[0][0][0]);t.rotateToken();completePower();eq(state().terminal.result,'red');eq(t.rotateToken(),false);eq(state().failed,false);completePower();for(let j=0;j<3;j++)t.rotateToken();
eq(t.powerTerminal(),true);t.powerTick(559);eq(state().terminal.result,'off');t.powerTick(560);eq(state().terminal.result,'green');eq(t.powerBusy(),true);let dlg=JSON.stringify(state().dialogue);t.action();eq(JSON.stringify(state().dialogue),dlg);t.powerTick(800);eq(t.powerBusy(),false);eq(state().stage,'ack');eq(state().link,false);eq(state().carrier,false);finish();eq(state().link,true);eq(state().terminal.ack,true);eq(t.ringState(),'hidden');
t.death('Jack');t.restore();eq(state().link,true);eq(state().terminal.found.length,9);go(93,238);t.action();eq(state().carrier,false);finish();eq(state().carrier,true);eq(state().supply,true);t.action();eq(state().completed,false);finish();eq(state().completed,true);eq(state().committed,false);go(20,230);t.move(-1,0);eq(state().failed,false);
console.log('PASS '+checks+' integrated state, collection, route, checkpoint and terminal assertions');
