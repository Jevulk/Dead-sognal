// Exact emitted page script in a mock DOM, plus the current M19 reader.
// This does not certify browser rendering or physical touch.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict'),path=require('node:path');
const noop=()=>{},map=new Map(),sessionMap=new Map(),storage=m=>({getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)});
let local=storage(map),session=storage(sessionMap),checks=0;function eq(a,b){assert.equal(a,b);checks++}
function boot(file){
 const nodes=new Map(),node=()=>({textContent:'',style:{},classList:{toggle:noop},replaceChildren:noop,append:noop,setAttribute:noop,getContext:()=>new Proxy({},{get:()=>noop}),onclick:null,click(){this.onclick?.()},hidden:false});
 const document={getElementById:id=>{if(!nodes.has(id))nodes.set(id,node());return nodes.get(id)},querySelectorAll:()=>[],createElement:node,activeElement:{tagName:'BODY'},addEventListener:noop};
 const context={document,window:{localStorage:local,sessionStorage:session},localStorage:local,sessionStorage:session,performance:{now:()=>0},requestAnimationFrame:noop,addEventListener:noop,JSON,Math,Object,confirm:()=>true};
 vm.createContext(context);const code=fs.readFileSync(path.join(__dirname,file),'utf8').split('<script>')[1].split('</script>')[0];vm.runInContext(code,context);return {ev:expr=>vm.runInContext(expr,context),nodes,context};
}
let page=boot('index.html'),ev=x=>page.ev(x),click=()=>page.nodes.get('action').click(),phase=()=>ev('game.state().phase');
eq(phase(),'approach');eq(page.nodes.get('objective').textContent,'Approach the shelter entrance to meet Eli and his mother');
ev('for(let i=0;i<12;i++)game.tick(1,0,.05);render()');click();eq(phase(),'approach');eq(page.nodes.get('action').disabled,true);ev('for(let i=0;i<50;i++)game.tick(1,0,.05);render()');eq(phase(),'meeting');eq(ev('game.state().approached'),true);eq(page.nodes.get('line').textContent,"Eli's mother: We don't know where we're supposed to go.");click();page=boot('index.html');eq(ev('game.state().line'),1);click();eq(phase(),'escort');
ev('for(let i=0;i<200&&game.state().phase==="escort";i++){let p=game.state().jack;game.tick(p.x<13?1:0,p.y<5.9?1:p.y>6.1?-1:0,.05)}render()');eq(phase(),'farewell');eq(ev('["jack","mother","eli"].every(k=>game.safe(game.state()[k]))'),true);
for(let i=0;i<4;i++)click();eq(phase(),'free');ev('for(let i=0;i<50&&game.state().jack.x>10.15;i++)game.tick(-1,0,.05)');for(let i=0;i<3;i++)click();eq(phase(),'rest');page=boot('index.html');eq(phase(),'rest');page.nodes.get('dawn').click();page=boot('index.html');eq(phase(),'dawn');eq(ev('game.state().history.completed'),false);page.nodes.get('finish').click();page=boot('index.html');eq(phase(),'complete');eq(page.nodes.get('handoff').hidden,false);let blocked=false;page.nodes.get('handoff').onclick({preventDefault:()=>blocked=true});eq(blocked,false);
let m19=boot('../m19-continuity/index.html');eq(m19.context.window.m19test.state().eliHistory,'helped');eq(m19.context.window.m19test.sceneLines('supplies').some(x=>x.includes('my mom was scared')),true);
console.log('PASS '+checks+' exact M7 page script/mock DOM/reopen and actual M19 embedded reader assertions');
