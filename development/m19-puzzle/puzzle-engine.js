// Fictional software symbol puzzle. No physical or operational dam controls.
function puzzleEngine(board) {
 const glyph={blank:'—',circle:'○',triangle:'△',square:'□',wave:'≈',star:'✦',moon:'☾',bankA:'○ ═',bankB:'△ ≡'};
 const tiles=new Map(board.tiles.map(t=>[t.id,t.edges]));
 const fresh=()=>({cells:Array(9).fill(null),turns:Object.fromEntries(board.tiles.map(t=>[t.id,0])),selected:null,identified:false,attempts:0,hints:0});
 const edges=(id,turn)=>tiles.get(id).map((_,i)=>tiles.get(id)[(i-turn+4)%4]);
 const frame=(i,d)=>{let r=Math.floor(i/3),c=i%3;if(!(d===0&&r===0||d===1&&c===2||d===2&&r===2||d===3&&c===0))return null;return board.frame.find(f=>f.row===r&&f.col===c&&f.side===d)?.symbol||'blank'};
 function select(p,id){if(!p.identified||!tiles.has(id))return false;p.selected=id;return true}
 function rotate(p,id=p.selected){if(!p.identified||!tiles.has(id))return false;p.turns[id]=(p.turns[id]+1)%4;return true}
 function place(p,i){if(!p.identified||!tiles.has(p.selected)||!Number.isInteger(i)||i<0||i>=9)return false;const old=p.cells.indexOf(p.selected), displaced=p.cells[i];if(old===i)return true;if(old>=0)p.cells[old]=displaced||null;p.cells[i]=p.selected;p.selected=null;return true}
 function remove(p,i){if(p.identified&&Number.isInteger(i)&&i>=0&&i<9){p.cells[i]=null;return true}return false}
 function check(p){if(!p.identified||p.cells.some(x=>!tiles.has(x))||new Set(p.cells).size!==9)return 'incomplete';let e=p.cells.map(id=>edges(id,p.turns[id]));for(let i=0;i<9;i++){for(let d=0;d<4;d++){let f=frame(i,d);if(f!==null&&e[i][d]!==f)return 'mismatch'}if(i%3<2&&e[i][1]!==e[i+1][3])return 'mismatch';if(i<6&&e[i][2]!==e[i+3][0])return 'mismatch'}return 'valid'}
 const hints=[
  "Boy's notebook: Look at the outside of the frame first. The marks around it are there for a reason.",
  "Boy's notebook: Walter said the edges that touch have to agree. Try checking two neighboring pieces at a time.",
  "Boy's notebook: If something fits on one side but not the other, turn it or try a different piece. Don't force it."
 ];
 function hint(p,mode){if(!p.identified)return null;const limit=mode==='difficult'?1:mode==='medium'?2:3;if(p.hints>=limit)return null;return hints[p.hints++]}
 return {fresh,edges,frame,select,rotate,place,remove,check,hint,glyph}
}
if(typeof module!=='undefined')module.exports=puzzleEngine;
