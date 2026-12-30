const assert=require('node:assert/strict'),data=require('../m19-terminal/terminal.json'),e=require('../m19-terminal/engine.js')(data);
let n=0;const eq=(a,b)=>{assert.deepEqual(a,b);n++};const solve=e.solve();eq(solve.length,1);
function aligned(){let s=e.fresh();for(let [i,[id,r]] of solve[0].entries()){eq(e.find(s,id),true);eq(e.place(s,i,id),true);for(let j=0;j<r;j++)eq(e.rotate(s,id),true)}eq(s.result,'off');return s}
for(let [mode,max] of [['normal',3],['medium',2],['difficult',1]]){
 let s=e.fresh(),before=JSON.stringify({cells:s.cells,found:s.found,turns:s.turns});let hints=[];
 for(let i=0;i<max;i++){let h=e.hint(s,mode);eq(typeof h,'string');hints.push(h)}
 eq(e.hint(s,mode),null);eq(new Set(hints).size,max);eq(JSON.stringify({cells:s.cells,found:s.found,turns:s.turns}),before);
}
let s=e.fresh();eq(e.toggle(s),true);eq(s.result,'red');eq(e.ack(s),false);eq(e.toggle(s),true);eq(s.result,'off');
for(let i=0;i<9;i++)for(let step=1;step<=3;step++){s=aligned();let id=s.cells[i];for(let r=0;r<step;r++)eq(e.rotate(s,id),true);eq(s.result,'off');eq(e.toggle(s),true);eq(s.result,'red');eq(e.ack(s),false)}
for(let i=0;i<9;i++)for(let j=i+1;j<9;j++){s=aligned();eq(e.place(s,j,s.cells[i]),true);eq(s.result,'off');eq(e.toggle(s),true);eq(s.result,'red');eq(e.ack(s),false)}
s=aligned();eq(e.toggle(s),true);eq(s.result,'green');eq(s.ack,false);eq(e.ack(s),true);eq(e.toggle(s),false);
console.log('PASS '+n+' terminal-engine assertions; 27 individual orientation errors, 36 pair swaps, three hint profiles; no human difficulty acceptance claimed.')
