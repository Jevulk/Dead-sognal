const assert=require('node:assert/strict'),e=require('./engine.js')(require('./terminal.json')),d=require('./terminal.json'),layout=require('../m19-scale/layout.json');
let n=0;function check(x){assert.ok(x);n++};
for(let t of d.tokens){let r=layout.rooms.find(r=>r.id===t.location.room).rect,[x,y]=t.location.xy;check(x>r[0]&&x<r[2]&&y>r[1]&&y<r[3])}
check(JSON.stringify(d.terminal.xy)===JSON.stringify(layout.anchors.relay_terminal));
let sol=e.solve();check(sol.length===1);let s=e.fresh();
check(!e.place(s,0,sol[0][0][0]));check(!e.ack(s));check(e.toggle(s));check(s.result==='red');check(!e.find(s,'A'));check(e.toggle(s));check(s.result==='off');
for(let t of d.tokens){check(e.find(s,t.id));check(!e.find(s,t.id))}
for(let [i,[id,r]] of sol[0].entries()){check(e.place(s,i,id));for(let j=0;j<r;j++)check(e.rotate(s,id))}
check(s.result==='off');check(e.valid(s));check(e.rotate(s,sol[0][0][0]));check(e.toggle(s));check(s.result==='red');check(!e.rotate(s,sol[0][0][0]));check(!e.ack(s));check(e.toggle(s));for(let j=0;j<3;j++)check(e.rotate(s,sol[0][0][0]));check(e.valid(s));check(e.toggle(s));check(s.result==='green');check(!e.remove(s,0));check(e.ack(s));check(!e.toggle(s));
for(let [mode,max] of [['normal',3],['medium',2],['difficult',1]]){let p=e.fresh();for(let j=0;j<max;j++)check(!!e.hint(p,mode));check(e.hint(p,mode)===null);check(p.cells.every(x=>x===null))}
console.log(n+' assertions passed; unique solution',JSON.stringify(sol[0]));
