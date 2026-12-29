// Fictional token system; no real communications or dam controls.
function terminalEngine(data){
 const byId = Object.fromEntries(data.tokens.map(t=>[t.id,t]));
 const fresh=()=>({found:[],cells:Array(9).fill(null),turns:{},power:false,result:'off',ack:false,hints:0});
 const find=(s,id)=>{if(s.power||!byId[id]||s.found.includes(id))return false;s.found.push(id);s.turns[id]=0;return true};
 const place=(s,i,id)=>{if(s.power||!Number.isInteger(i)||i<0||i>=9||!s.found.includes(id))return false;let old=s.cells.indexOf(id);if(old>=0)s.cells[old]=s.cells[i];s.cells[i]=id;return true};
 const remove=(s,i)=>{if(s.power||!Number.isInteger(i)||i<0||i>=9)return false;s.cells[i]=null;return true};
 const rotate=(s,id)=>{if(s.power||!s.found.includes(id))return false;s.turns[id]=(s.turns[id]+1)%4;return true};
 function matches(t,slot,r,prev){return t.inGlyph===prev&&(t.entry+r)%4===slot.entry&&(t.exit+r)%4===slot.exit&&(t.notch+r)%4===slot.notch&&(!slot.boundaryOut||t.outGlyph===slot.boundaryOut)}
 function valid(s){let prev=data.endpoints[0];if(new Set(s.cells).size!==9)return false;for(let i=0;i<9;i++){let t=byId[s.cells[i]];if(!t||!s.found.includes(t.id)||!matches(t,data.slots[i],s.turns[t.id],prev))return false;prev=t.outGlyph}return prev===data.endpoints[1]}
 function toggle(s){if(s.ack)return false;if(s.power){s.power=false;s.result='off'}else{s.power=true;s.result=valid(s)?'green':'red'}return true}
 function ack(s){if(s.result!=='green'||!s.power)return false;s.ack=true;return true}
 let notes=['Start with the two bank marks Walter showed us.','Follow the engraved line. The marks facing one another should agree.','Check the little index notch on each piece against its socket. A piece can fit but be turned wrong.'];
 function hint(s,mode){let n=mode==='difficult'?1:mode==='medium'?2:3;return s.hints<n?notes[s.hints++]:null}
 function solve(){let out=[];function walk(i,prev,used,arr){if(i===9){if(prev===data.endpoints[1])out.push(arr);return}for(let t of data.tokens){if(used.includes(t.id))continue;for(let r=0;r<4;r++)if(matches(t,data.slots[i],r,prev))walk(i+1,t.outGlyph,[...used,t.id],[...arr,[t.id,r]])}}walk(0,data.endpoints[0],[],[]);return out}
 return {fresh,find,place,remove,rotate,valid,toggle,ack,hint,solve};
}
if(typeof module!=='undefined')module.exports=terminalEngine;
