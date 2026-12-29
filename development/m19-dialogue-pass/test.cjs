// Zero-dependency logic harness for the exact embedded browser script.
// Does not certify browser rendering, audio or touch behavior.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const code=fs.readFileSync(path.join(__dirname,'index.html'),'utf8').split('<script>')[1].split('</script>')[0];
const nodes=new Map();const noop=()=>{};const node=()=>({textContent:'',style:{},classList:{toggle:noop},replaceChildren:noop,getContext:()=>new Proxy({},{get:()=>noop}),onclick:null,click(){this.onclick?.()}});
const document={getElementById:id=>{if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)},querySelectorAll:()=>[],createElement:node,activeElement:{tagName:'BODY'}};
const sandbox={document,window:{},performance:{now:()=>0},requestAnimationFrame:noop,addEventListener:noop,JSON,Math,Object};vm.runInNewContext(code,sandbox);const t=sandbox.window.m19test;
const state=t.state;let checks=0;function eq(a,b,msg){assert.equal(a,b,msg);checks++}
function go(tx,ty){
 // Breadth-first search across actual movement/collision predicates, not teleportation.
 let p=state().pos;let step=1;const key=(x,y)=>y*901+x;const start=key(p.x,p.y),end=key(tx,ty);let q=[[p.x,p.y]],parent=new Map([[start,null]]);
 for(let i=0;i<q.length&&!parent.has(end);i++){let [x,y]=q[i];for(let [dx,dy] of [[1,0],[-1,0],[0,1],[0,-1]]){let nx=x+dx,ny=y+dy,k=key(nx,ny);if(nx>=0&&nx<=900&&ny>=0&&ny<=465&&!parent.has(k)&&t.walkable(nx,ny)){parent.set(k,[x,y]);q.push([nx,ny])}}}
 assert(parent.has(end),'No connected path to '+tx+','+ty);let path=[],v=[tx,ty];while(key(...v)!==start){path.push(v);v=parent.get(key(...v))}path.reverse();for(let [x,y] of path){let p=state().pos;t.move(x-p.x,y-p.y)}eq(state().pos.x,tx,'reachable x');eq(state().pos.y,ty,'reachable y');
}
function finish(){let n=0;while(state().dialogue&&n++<40)t.action();eq(state().dialogue,null,'dialogue completed');}
function begin(){t.action();eq(state().stage,'home');finish();eq(state().stage,'travel');go(237,188);t.action();eq(state().committed,true);eq(state().stage,'talk')}
t.action();eq(state().stage,'home');finish();go(20,230);t.move(-1,0);eq(state().failed,false);t.reset();
begin();go(20,230);t.move(-1,0);eq(state().failed,true);t.restore();eq(state().stage,'talk');
go(880,210);t.move(1,0);eq(state().failed,true);t.restore();eq(state().stage,'talk');
for(let name of ['Jack','Walter','boy']){t.death(name);eq(state().failed,true);t.restore();eq(state().protected[name],true)}
t.action();eq(state().stage,'warning');t.death('Jack');t.restore();eq(state().stage,'warning');for(let i=0;i<6;i++)t.warnStep();eq(state().stage,'combat');eq(state().watcher,false);eq(state().enemy.filter(Boolean).length,3);
for(let e of t.roster){go(e.x,e.y);t.action()}eq(state().stage,'after');eq(state().enemy.filter(Boolean).length,0);
t.death('Walter');t.restore();eq(state().stage,'after');eq(state().enemy.filter(Boolean).length,0);
go(238,280);t.action();eq(state().stage,'after');eq(state().tag,false);finish();eq(state().stage,'tag');assert(state().history.some(x=>x.includes('What were those things?')));assert(state().history.some(x=>x.includes('I need to get to the relay on the other bank')));go(237,188);t.action();eq(state().tag,false);finish();eq(state().tag,true);assert(state().history.some(x=>x.includes('I wrote it down for you')));
go(818,306);t.action();eq(state().farTag,false);finish();eq(state().stage,'puzzle');eq(state().farTag,true);eq(t.link('s1','t3'),false);eq(state().failed,false);eq(state().link,false);eq(t.link('c2','t3'),true);eq(state().stage,'ack');eq(state().link,false);eq(state().localTest,true);eq(state().carrier,false);finish();eq(state().stage,'return');eq(state().link,true);assert(state().history.some(x=>x.includes('Did our mark work?')));
t.death('boy');t.restore();eq(state().link,true);eq(state().enemy.filter(Boolean).length,0);go(93,238);t.action();eq(state().carrier,true);eq(state().supply,true);t.action();eq(state().completed,true);eq(state().committed,false);go(20,230);t.move(-1,0);eq(state().completed,true);eq(state().failed,false);
console.log('PASS: '+checks+' state/route assertions; full mission, precommit roaming, three independent deaths, boundary, checkpoint persistence, finite encounter, puzzle retry, gated supply/carrier/farewell. Full staged dialogue, boy journal clue and local-test gate verified. Browser/physical device not tested.');
